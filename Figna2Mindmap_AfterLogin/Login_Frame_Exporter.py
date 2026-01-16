import os
import re
import requests
from typing import List
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO


# ===================== UTILS =====================

def safe_filename(name: str) -> str:
    """Make Windows-safe folder/file names"""
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()


def split_image_into_chunks(
    img: Image.Image,
    min_chunks: int = 2,
    max_chunks: int = 4
) -> List[Image.Image]:
    """
    Split an image vertically into 2–4 chunks based on height
    """
    width, height = img.size

    if height < 3000:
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


def find_frames_by_prefix(node: dict, prefix: str, results: List[str]) -> None:
    """
    Recursively find FRAME nodes whose names start with a prefix
    """
    if node.get("type") == "FRAME" and node.get("name", "").startswith(prefix):
        results.append(node["id"])

    for child in node.get("children", []):
        find_frames_by_prefix(child, prefix, results)


# ===================== MAIN FUNCTION =====================

def export_figma_frames(
    file_key: str,
    frame_name_prefix: str,
    folder_name: str,
    scale: int = 2,
    split_height_threshold: int = 2100
) -> None:
    """
    Export all Figma frames starting with a given prefix as PNG images.

    Args:
        file_key: Figma file key
        frame_name_prefix: Prefix of frame names to match
        output_dir: Directory to save images
        scale: Image scale factor
        split_height_threshold: Height above which image is split into chunks
    """

    # Load environment
    # output_dir=os.path.join(folder_name,r"screenshots\Login")
    output_dir=os.path.join(folder_name,"screenshots",frame_name_prefix)
    print(f"output directory is {output_dir}")
    load_dotenv()
    token = os.getenv("FIGMA_TOKEN")
    if not token:
        raise RuntimeError("FIGMA_TOKEN not found in .env file")

    headers = {"X-Figma-Token": token}
    os.makedirs(output_dir, exist_ok=True)

    # ================= FETCH FILE =================
    file_url = f"https://api.figma.com/v1/files/{file_key}"
    response = requests.get(file_url, headers=headers)
    response.raise_for_status()

    file_data = response.json()

    # ================= FIND FRAMES =================
    frame_ids: List[str] = []
    document = file_data.get("document", {})

    for page in document.get("children", []):
        find_frames_by_prefix(page, frame_name_prefix, frame_ids)

    if not frame_ids:
        raise ValueError(f"No frames found starting with '{frame_name_prefix}'")

    print(f"🖼 Found {len(frame_ids)} frame(s)")

    safe_prefix = safe_filename(frame_name_prefix)

    # ================= DOWNLOAD FRAMES =================
    for index, frame_id in enumerate(frame_ids, start=1):
        img_api_url = (
            f"https://api.figma.com/v1/images/{file_key}"
            f"?ids={frame_id}&format=png&scale={scale}&use_absolute_bounds=true"
        )

        image_data = requests.get(img_api_url, headers=headers).json()
        image_url = image_data.get("images", {}).get(frame_id)

        if not image_url:
            print(f"⚠ Skipping frame {frame_id} (no image)")
            continue

        image_response = requests.get(image_url)
        img = Image.open(BytesIO(image_response.content)).convert("RGBA")

        # White background
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        final_img = Image.alpha_composite(bg, img)

        if final_img.height > split_height_threshold:
            chunks = split_image_into_chunks(final_img)
            for chunk_index, chunk in enumerate(chunks, start=1):
                filename = f"{safe_prefix}_image{index}_chunk{chunk_index}.png"
                chunk.save(os.path.join(output_dir, filename), "PNG")
                print(f"✔ Saved {filename}")
        else:
            filename = f"{safe_prefix}_image{index}.png"
            final_img.save(os.path.join(output_dir, filename), "PNG")
            print(f"✔ Saved {filename}")

    print("✅ All frames exported successfully")
