import base64
import os
import json
import re
from dotenv import load_dotenv
from openai import OpenAI

# ---------------- CONFIG ----------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")

# ---------------- HELPERS ----------------
def encode_image_to_data_url(image_path):
    with open(image_path, "rb") as img:
        base64_data = base64.b64encode(img.read()).decode("utf-8")

    ext = os.path.splitext(image_path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64_data}"

def extract_header_tabs_from_image(image_path):
    image_data_url = encode_image_to_data_url(image_path)

    response = client.responses.create(
        model="gpt-4o",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            "Extract ONLY the names of the top header navigation tabs "
                            "visible in this UI image. "
                            "Return STRICTLY a JSON array of strings. No explanation."
                        )
                    },
                    {
                        "type": "input_image",
                        "image_url": image_data_url
                    }
                ]
            }
        ],
    )

    output_text = response.output_text.strip()
    cleaned = re.sub(r"^```json\s*|\s*```$", "", output_text, flags=re.MULTILINE).strip()

    return json.loads(cleaned)

# ---------------- MAIN ----------------
def extract_from_first_image(folder_name):
    folder_path=os.path.join(folder_name,"screenshots","Home")
    output_json_path=os.path.join(folder_name,"header_tabs_after_login.json")
    images = sorted(
        f for f in os.listdir(folder_path)
        if f.lower().endswith(IMAGE_EXTENSIONS)
    )

    if not images:
        raise RuntimeError("No images found in folder.")

    first_image_path = os.path.join(folder_path, images[0])
    print(f"Processing first image only: {first_image_path}")

    headers = extract_header_tabs_from_image(first_image_path)

    # Save output
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(headers, f, indent=2, ensure_ascii=False)

    print("\n✅ Extracted header tabs:")
    print(headers)
    return headers

# ---------------- RUN ----------------
if __name__ == "__main__":
    folder_path = r"screenshots\Home"
    output_file = "header_tabs_after_login.json"

    extract_from_first_image(folder_path, output_file)
