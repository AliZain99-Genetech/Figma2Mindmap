# import os
# import json
# import requests
# import re
# from dotenv import load_dotenv
# from PIL import Image
# from io import BytesIO
# from config import FILE_KEY

# # ================= LOAD ENV =================
# load_dotenv()
# TOKEN = os.getenv("FIGMA_TOKEN")
# if not TOKEN:
#     raise Exception("FIGMA_TOKEN not found in .env file")

# HEADERS = {"X-Figma-Token": TOKEN}

# FRAME_NAMES_FILE = r"header_tabs_after_login.json"
# OUTPUT_ROOT = r"screenshots"
# os.makedirs(OUTPUT_ROOT, exist_ok=True)

# # ================= HELPERS =================
# def safe_name(name):
#     return re.sub(r'[\\/:*?"<>|]', "_", name).strip()

# def split_image_into_chunks(img, min_chunks=2, max_chunks=4):
#     width, height = img.size
#     if height < 3000:
#         chunks = min_chunks
#     elif height < 4000:
#         chunks = 3
#     else:
#         chunks = max_chunks

#     chunk_height = height // chunks
#     images = []

#     for i in range(chunks):
#         top = i * chunk_height
#         bottom = height if i == chunks - 1 else (i + 1) * chunk_height
#         images.append(img.crop((0, top, width, bottom)))

#     return images

# def find_frames_by_name(node, name, results):
#     if node.get("type") == "FRAME" and node.get("name", "").lower().startswith(name.lower()):
#         results.append(node["id"])

#     for child in node.get("children", []):
#         find_frames_by_name(child, name, results)

# # ================= LOAD FRAME NAMES =================
# with open(FRAME_NAMES_FILE, "r", encoding="utf-8") as f:
#     FRAME_NAMES = json.load(f)

# # ================= FETCH FIGMA FILE =================
# url = f"https://api.figma.com/v1/files/{FILE_KEY}"
# resp = requests.get(url, headers=HEADERS)
# if resp.status_code != 200:
#     raise Exception(resp.text)

# file_data = resp.json()

# # ================= PROCESS FRAMES =================
# for frame_name in FRAME_NAMES:
#     print(f"\n🔍 Processing: {frame_name}")
#     frame_ids = []

#     for page in file_data["document"]["children"]:
#         find_frames_by_name(page, frame_name, frame_ids)

#     if not frame_ids:
#         print(f"⚠ No frames found for {frame_name}")
#         continue

#     output_dir = os.path.join(OUTPUT_ROOT, safe_name(frame_name))
#     os.makedirs(output_dir, exist_ok=True)

#     for index, frame_id in enumerate(frame_ids, start=1):
#         img_api = (
#             f"https://api.figma.com/v1/images/{FILE_KEY}"
#             f"?ids={frame_id}&format=png&scale=2&use_absolute_bounds=true"
#         )

#         img_resp = requests.get(img_api, headers=HEADERS).json()
#         image_url = img_resp.get("images", {}).get(frame_id)

#         if not image_url:
#             print(f"⚠ No image for frame {frame_id}")
#             continue

#         img_bytes = requests.get(image_url).content
#         img = Image.open(BytesIO(img_bytes)).convert("RGBA")

#         bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
#         final = Image.alpha_composite(bg, img)

#         if final.height > 2100:
#             chunks = split_image_into_chunks(final)
#             for chunk_index, chunk_img in enumerate(chunks, start=1):
#                 filename = f"{safe_name(frame_name)}_{index}_chunk{chunk_index}.png"
#                 chunk_img.save(os.path.join(output_dir, filename))
#                 print(f"✔ Saved {filename}")
#         else:
#             filename = f"{safe_name(frame_name)}_{index}.png"
#             final.save(os.path.join(output_dir, filename))
#             print(f"✔ Saved {filename}")

# print("\n🎉 All frames exported successfully!")

import os
import json
import re
import requests
from io import BytesIO
from typing import List
from dotenv import load_dotenv
from PIL import Image


def export_figma_frames_from_json(
    file_key: str,
    folder_name:str,
    scale: int = 2,
    split_height_threshold: int = 2100
) -> None:
    """
    Export Figma frames whose names start with values listed in a JSON file.

    Args:
        file_key: Figma file key
        frame_names_json: Path to JSON file containing frame name prefixes
        output_root: Root directory to save screenshots
        scale: Image scale factor
        split_height_threshold: Height above which images are split into chunks
    """

    # ================= LOAD ENV =================
    frame_names_json=os.path.join(folder_name,"header_tabs_after_login.json")
    output_root=os.path.join(folder_name,"screenshots")
    load_dotenv()
    token = os.getenv("FIGMA_TOKEN")
    if not token:
        raise RuntimeError("FIGMA_TOKEN not found in .env file")

    headers = {"X-Figma-Token": token}
    os.makedirs(output_root, exist_ok=True)

    # ================= HELPERS =================
    def safe_name(name: str) -> str:
        return re.sub(r'[\\/:*?"<>|]', "_", name).strip()

    def split_image_into_chunks(
        img: Image.Image,
        min_chunks: int = 2,
        max_chunks: int = 4
    ) -> List[Image.Image]:
        width, height = img.size

        if height < 3000:
            chunks = min_chunks
        elif height < 4000:
            chunks = 3
        else:
            chunks = max_chunks

        chunk_height = height // chunks
        return [
            img.crop((0, i * chunk_height, width,
                     height if i == chunks - 1 else (i + 1) * chunk_height))
            for i in range(chunks)
        ]

    def find_frames_by_name(node: dict, name: str, results: List[str]) -> None:
        if node.get("type") == "FRAME" and node.get("name", "").lower().startswith(name.lower()):
            results.append(node["id"])

        for child in node.get("children", []):
            find_frames_by_name(child, name, results)

    # ================= LOAD FRAME NAMES =================
    with open(frame_names_json, "r", encoding="utf-8") as f:
        frame_names = json.load(f)

    # ================= FETCH FIGMA FILE =================
    file_url = f"https://api.figma.com/v1/files/{file_key}"
    response = requests.get(file_url, headers=headers)
    response.raise_for_status()
    file_data = response.json()

    # ================= PROCESS FRAMES =================
    for frame_name in frame_names:
        print(f"\n🔍 Processing: {frame_name}")
        frame_ids: List[str] = []

        for page in file_data["document"]["children"]:
            find_frames_by_name(page, frame_name, frame_ids)

        if not frame_ids:
            print(f"⚠ No frames found for {frame_name}")
            continue

        output_dir = os.path.join(output_root, safe_name(frame_name))
        os.makedirs(output_dir, exist_ok=True)

        for index, frame_id in enumerate(frame_ids, start=1):
            image_api = (
                f"https://api.figma.com/v1/images/{file_key}"
                f"?ids={frame_id}&format=png&scale={scale}&use_absolute_bounds=true"
            )

            img_data = requests.get(image_api, headers=headers).json()
            image_url = img_data.get("images", {}).get(frame_id)

            if not image_url:
                print(f"⚠ No image for frame {frame_id}")
                continue

            img_bytes = requests.get(image_url).content
            img = Image.open(BytesIO(img_bytes)).convert("RGBA")

            # White background
            bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
            final_img = Image.alpha_composite(bg, img)

            if final_img.height > split_height_threshold:
                chunks = split_image_into_chunks(final_img)
                for chunk_index, chunk in enumerate(chunks, start=1):
                    filename = f"{safe_name(frame_name)}_{index}_chunk{chunk_index}.png"
                    chunk.save(os.path.join(output_dir, filename))
                    print(f"✔ Saved {filename}")
            else:
                filename = f"{safe_name(frame_name)}_{index}.png"
                final_img.save(os.path.join(output_dir, filename))
                print(f"✔ Saved {filename}")

    print("\n🎉 All frames exported successfully!")
