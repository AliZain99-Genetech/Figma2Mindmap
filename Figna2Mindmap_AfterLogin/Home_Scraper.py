import os
import requests
import re
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO
from config import FILE_KEY

# ================= LOAD ENV =================
load_dotenv()
TOKEN = os.getenv("FIGMA_TOKEN")
if not TOKEN:
    raise Exception("FIGMA_TOKEN not found in .env file")

# ================= CONFIG =================
FILE_KEY = FILE_KEY
FRAME_NAME_PREFIX = "Home after login"  # match frames starting with this
OUTPUT_DIR = r"screenshots\Home"
os.makedirs(OUTPUT_DIR, exist_ok=True)

HEADERS = {"X-Figma-Token": TOKEN}

# ================= HELPERS =================
def safe_filename(name):
    """Make Windows-safe folder/file names"""
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()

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

# ================= FETCH FILE =================
url = f"https://api.figma.com/v1/files/{FILE_KEY}"
response = requests.get(url, headers=HEADERS)
if response.status_code != 200:
    raise Exception(f"Error fetching file: {response.status_code} {response.text}")

file_data = response.json()

# ================= FIND ALL MATCHING FRAMES =================
def find_frames_by_prefix(node, prefix, results):
    if node.get("type") == "FRAME" and node.get("name", "").startswith(prefix):
        results.append(node["id"])

    for child in node.get("children", []):
        find_frames_by_prefix(child, prefix, results)

frame_ids = []
for page in file_data.get("document", {}).get("children", []):
    find_frames_by_prefix(page, FRAME_NAME_PREFIX, frame_ids)

if not frame_ids:
    raise Exception(f"No frames found starting with '{FRAME_NAME_PREFIX}'")

print(f"🖼 Found {len(frame_ids)} frame(s)")

safe_prefix = safe_filename(FRAME_NAME_PREFIX)

# ================= DOWNLOAD & CHUNK EACH FRAME =================
for index, frame_id in enumerate(frame_ids, start=1):
    img_url = (
        f"https://api.figma.com/v1/images/{FILE_KEY}"
        f"?ids={frame_id}&format=png&scale=2&use_absolute_bounds=true"
    )

    r = requests.get(img_url, headers=HEADERS).json()
    image_url = r.get("images", {}).get(frame_id)

    if not image_url:
        print(f"⚠ Skipping frame {frame_id} (no image)")
        continue

    response = requests.get(image_url)
    img = Image.open(BytesIO(response.content)).convert("RGBA")

    # White background
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    final = Image.alpha_composite(bg, img)

    # ================= SPLIT INTO CHUNKS =================
    chunks = split_image_into_chunks(final, min_chunks=2, max_chunks=4)

    for chunk_index, chunk_img in enumerate(chunks, start=1):
        filename = f"{safe_prefix}_image{index}_chunk{chunk_index}.png"
        chunk_img.save(os.path.join(OUTPUT_DIR, filename), "PNG")
        print(f"✔ Saved {filename}")

print("✅ All Home frames exported and chunked successfully")
