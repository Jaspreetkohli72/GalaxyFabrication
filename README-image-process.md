Image processing helper

This repository includes `tools/process_images.py`, a script to download, upscale and convert images used by the site.

Quick start (Windows PowerShell):

1. Create and activate a Python environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the processor from the repo root:

```powershell
python tools\process_images.py
```

What it does:

- Scans `.html` and `.css` files for image references (`<img src>`, `background-image: url(...)`, `url(...)` in CSS).
- Downloads remote images or reads local files.
- Upscales images by 4x using Pillow's Lanczos resampling.
- Saves converted WebP files under `assets/images/`.
- Replaces references in the HTML/CSS files to point to the new `assets/images/*.webp` files.
- Creates backups of modified files under `backup_files/`.

Notes and warnings:

- The script will download external images — ensure you have permission to store/convert them.
- Large images and upscaling will consume disk space and CPU/time.
- Review the `backup_files/` folder after running before committing changes.

If you want me to run the script and update the files for you, grant me explicit permission and I will proceed (I can only create the script here; you must run it in your environment), or paste the images and I'll convert locally in the repo if you prefer.
