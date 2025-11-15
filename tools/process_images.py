#!/usr/bin/env python3
"""
Batch image downloader, upscaler (4x) and WebP converter.

Usage:
  1. Install dependencies: `pip install -r requirements.txt` (or `pip install requests pillow beautifulsoup4 cssutils`) 
  2. Run: `python tools/process_images.py` from the repository root.

What it does:
  - Scans .html and .css files in the workspace for image references:
      - <img src="...">, inline style background-image: url(...), and url(...) in CSS files.
  - Downloads remote images and reads local images.
  - Upscales images by 4x using Pillow (Lanczos) and saves as WebP under `assets/images/`.
  - Makes backups of files it will modify under `backup_files/`.
  - Replaces references in HTML/CSS to point to the new local WebP files.

Notes:
  - Large images will increase disk usage. WebP output quality defaults to 85.
  - The script attempts to preserve names; if multiple images share a basename it will use unique numbered filenames.

"""

import os
import re
import sys
import hashlib
import shutil
from pathlib import Path
from urllib.parse import urlparse

import requests
from PIL import Image
from bs4 import BeautifulSoup
import cssutils

# Config
ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT / "assets" / "images"
BACKUP_DIR = ROOT / "backup_files"
HTML_EXTS = (".html", ".htm")
CSS_EXTS = (".css",)
UPSCALE_FACTOR = 4
WEBP_QUALITY = 85
USER_AGENT = "Mozilla/5.0 (compatible; ImageProcessor/1.0)"

# Patterns
URL_IN_CSS_RE = re.compile(r'url\((?:"|\')?(.*?)(?:"|\')?\)', re.IGNORECASE)


def ensure_dirs():
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def sha1_of_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:12]


def download_url(url: str) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    return resp.content


def save_webp_from_bytes(img_bytes: bytes, out_path: Path) -> None:
    with Image.open(BytesIOWrapper(img_bytes)) as im:
        # Convert to RGB when needed (webp works with RGB)
        if im.mode in ("RGBA", "P"):
            im = im.convert("RGBA")
            # preserve alpha when saving webp
            im.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)
        else:
            im = im.convert("RGB")
            im.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)


class BytesIOWrapper:
    """Simple wrapper to allow Pillow to read from bytes. Pillow accepts BytesIO, but to avoid importing io at many places we wrap."""
    def __init__(self, b: bytes):
        import io
        self._bio = io.BytesIO(b)

    def __enter__(self):
        return self._bio

    def __exit__(self, exc_type, exc, tb):
        self._bio.close()


def process_image_bytes(img_bytes: bytes, upscale_factor: int) -> Image.Image:
    from io import BytesIO
    bio = BytesIO(img_bytes)
    im = Image.open(bio)
    # Convert to RGBA or RGB as appropriate
    mode = im.mode
    if mode not in ("RGB", "RGBA"):
        try:
            im = im.convert("RGBA" if "A" in mode else "RGB")
        except Exception:
            im = im.convert("RGB")
    # Upscale
    new_size = (im.width * upscale_factor, im.height * upscale_factor)
    im = im.resize(new_size, Image.LANCZOS)
    return im


def persist_image(im: Image.Image, out_path: Path):
    # Ensure parent
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # If image has alpha, Pillow will save webp with alpha channel
    save_kwargs = {"quality": WEBP_QUALITY, "method": 6}
    im.save(out_path, "WEBP", **save_kwargs)


def candidate_name_from_url(url: str) -> str:
    parsed = urlparse(url)
    name = Path(parsed.path).name
    if not name:
        name = parsed.netloc
    # remove query
    name = name.split("?")[0]
    return name


def make_unique_name(base: str, used: set) -> str:
    name = base
    counter = 1
    while name in used:
        name = f"{Path(base).stem}-{counter}{Path(base).suffix}"
        counter += 1
    used.add(name)
    return name


def find_files_to_scan(root: Path):
    files = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in HTML_EXTS + CSS_EXTS:
            files.append(p)
    return files


def extract_image_urls_from_html(path: Path):
    urls = []
    text = path.read_text(encoding="utf-8")
    soup = BeautifulSoup(text, "html.parser")
    # <img src=>
    for img in soup.find_all("img"):
        src = img.get("src")
        if src:
            urls.append((src, path))
    # inline style background-image
    for tag in soup.find_all(style=True):
        style = tag["style"]
        for m in URL_IN_CSS_RE.finditer(style):
            urls.append((m.group(1), path))
    return urls


def extract_image_urls_from_css(path: Path):
    urls = []
    text = path.read_text(encoding="utf-8")
    for m in URL_IN_CSS_RE.finditer(text):
        urls.append((m.group(1), path))
    return urls


def is_remote(url: str) -> bool:
    return url.startswith("http://") or url.startswith("https://")


def safe_write_backup(path: Path):
    rel = path.relative_to(ROOT)
    dest = BACKUP_DIR / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)


def main():
    print("Starting image processing batch (download, upscale 4x, convert to webp)")
    ensure_dirs()

    files = find_files_to_scan(ROOT)
    print(f"Scanning {len(files)} HTML/CSS files for images...")

    # collect unique image refs -> list of (url, file)
    refs = []
    for f in files:
        if f.suffix.lower() in HTML_EXTS:
            refs.extend(extract_image_urls_from_html(f))
        elif f.suffix.lower() in CSS_EXTS:
            refs.extend(extract_image_urls_from_css(f))

    print(f"Found {len(refs)} image references (may include duplicates)")

    # map original -> new relative path
    replaced = {}
    used_names = set()

    for url, source_file in refs:
        orig = url.strip()
        if orig in replaced:
            continue

        try:
            if is_remote(orig):
                print(f"Downloading: {orig}")
                b = download_url(orig)
                img = process_image_bytes(b, UPSCALE_FACTOR)
                # guess name
                base = candidate_name_from_url(orig)
                if not Path(base).suffix:
                    # assign png as default; we'll save as webp anyway
                    base = base + ".png"
                base_stem = Path(base).stem
                safe_name = make_unique_name(base_stem + ".webp", used_names)
                out_path = ASSETS_DIR / safe_name
                persist_image(img, out_path)
                replaced[orig] = os.path.relpath(out_path, ROOT).replace("\\", "/")
            else:
                # local path (relative)
                local_path = (source_file.parent / orig).resolve()
                if not local_path.exists():
                    print(f"Warning: Local image not found: {local_path} (skipping)")
                    continue
                with open(local_path, "rb") as fh:
                    b = fh.read()
                img = process_image_bytes(b, UPSCALE_FACTOR)
                base = local_path.name
                base_stem = Path(base).stem
                safe_name = make_unique_name(base_stem + ".webp", used_names)
                out_path = ASSETS_DIR / safe_name
                persist_image(img, out_path)
                replaced[orig] = os.path.relpath(out_path, ROOT).replace("\\", "/")
        except Exception as e:
            print(f"Failed processing {orig}: {e}")

    # Backup and replace in files
    for f in files:
        text = f.read_text(encoding="utf-8")
        modified = False
        for orig, new_rel in replaced.items():
            # replace exact occurrences (src="orig", url('orig'), url("orig"))
            if orig in text:
                text = text.replace(orig, new_rel)
                modified = True
        if modified:
            print(f"Updating references in {f.relative_to(ROOT)}")
            safe_write_backup(f)
            f.write_text(text, encoding="utf-8")

    print("Done. Processed images are under assets/images/. Backups are under backup_files/.")
    print("Please review changes and test the site locally.")


if __name__ == '__main__':
    main()
