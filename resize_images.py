from PIL import Image
import os

# Set your target size here (120x120 for career, 24x24 for icons)
TARGET_SIZE = (120, 120)

# Path to your images
FOLDER = "assets/images"

for filename in os.listdir(FOLDER):
    if filename.endswith(".png"):
        path = os.path.join(FOLDER, filename)
        with Image.open(path) as img:
            resized = img.resize(TARGET_SIZE, Image.LANCZOS)  # best quality resize filter
            resized.save(path)
            print(f"Resized: {filename}")
