import os
from PIL import Image

def convert_images_to_webp(directory):
    for filename in os.listdir(directory):
        if filename.endswith(".jpeg"):
            filepath = os.path.join(directory, filename)
            img = Image.open(filepath)
            webp_filepath = os.path.join(directory, os.path.splitext(filename)[0] + ".webp")
            img.save(webp_filepath, "webp")
            os.remove(filepath)
            print(f"Converted {filename} to WebP and removed the original.")

if __name__ == "__main__":
    convert_images_to_webp("gallary")
