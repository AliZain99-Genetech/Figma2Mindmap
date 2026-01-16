import os
import json
import requests
from dotenv import load_dotenv
from PIL import Image
from config import FILE_KEY
from io import BytesIO
import re


def split_image_into_chunks(img, min_chunks=2, max_chunks=4):
    """
    Split image vertically into 2–4 chunks based on height
    """
    width, height = img.size
    print(f"height of an image is {height}")
    if height<2000:
        chunks=1
    elif height < 3000:
        chunks = min_chunks
    elif height < 4000:
        chunks = 3
    else:
        chunks = max_chunks

    chunk_height = height // chunks
    images = []

    for i in range(chunks):
        top = i * chunk_height
        bottom = height if i == chunks - 1 else (i + 1) * chunk_height
        images.append(img.crop((0, top, width, bottom)))

    return images
def safe_filename(name):
    # Replace invalid Windows characters with underscore
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()
# ================= LOAD ENV =================
load_dotenv()
TOKEN = os.getenv("FIGMA_TOKEN")
if not TOKEN:
    raise Exception("FIGMA_TOKEN not found in .env file")

# ================= CONFIG =================
FILE_KEY = FILE_KEY

FRAME_NAMES_FILE = r"login_tabs.json"
OUTPUT_ROOT = r"Login"

HEADERS = {"X-Figma-Token": TOKEN}
os.makedirs(OUTPUT_ROOT, exist_ok=True)

# ================= LOAD FRAME NAMES =================
with open(FRAME_NAMES_FILE, "r", encoding="utf-8") as f:
    FRAME_NAMES = json.load(f)

# ================= FETCH FILE =================
url = f"https://api.figma.com/v1/files/{FILE_KEY}"
response = requests.get(url, headers=HEADERS)
if response.status_code != 200:
    raise Exception(f"Error fetching file: {response.status_code} {response.text}")

file_data = response.json()

# ================= FIND FRAMES (MULTIPLE) =================
def find_frames_by_name(node, name, results):
    if node.get("type") == "FRAME" and node.get("name") == name:
        results.append(node.get("id"))
    for child in node.get("children", []):
        find_frames_by_name(child, name, results)

# ================= PROCESS EACH FRAME NAME =================
for frame_name in FRAME_NAMES:
    frame_ids = []

    for page in file_data.get("document", {}).get("children", []):
        find_frames_by_name(page, frame_name, frame_ids)

    if not frame_ids:
        print(f"⚠ No frames found for '{frame_name}'")
        continue

    print(f"🖼 Found {len(frame_ids)} frame(s) for '{frame_name}'")

    # Create folder for this frame name
    safe_name = safe_filename(frame_name)
    output_dir = os.path.join(OUTPUT_ROOT, safe_name)
    os.makedirs(output_dir, exist_ok=True)

    # ================= DOWNLOAD EACH FRAME =================
    ids = ",".join(frame_ids)
    img_url = (
        f"https://api.figma.com/v1/images/{FILE_KEY}"
        f"?ids={ids}&format=png&scale=2&use_absolute_bounds=true"
    )

    images_response = requests.get(img_url, headers=HEADERS).json()
    images = images_response.get("images", {})

    for index, frame_id in enumerate(frame_ids, start=1):
        image_url = images.get(frame_id)
        if not image_url:
            print(f"❌ No image for frame ID {frame_id}")
            continue

        img_response = requests.get(image_url)
        img = Image.open(BytesIO(img_response.content)).convert("RGBA")

        # Add white background
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        final = Image.alpha_composite(bg, img)
        safe_file=safe_filename(frame_name)
        filename = f"{safe_file}_{index}.png"
        final.save(os.path.join(output_dir, filename), "PNG")

        print(f"✔ Saved: {output_dir}/{filename}")

print("\n🎉 All frames exported successfully!")
