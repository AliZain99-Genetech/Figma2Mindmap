import base64
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
import re

# Load API key
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def encode_image_to_data_url(image_path):
    with open(image_path, "rb") as img:
        base64_data = base64.b64encode(img.read()).decode("utf-8")
    # Assuming PNG; adjust mime type if needed (e.g., jpeg)
    return f"data:image/png;base64,{base64_data}"

def extract_header_tabs(image_path):
    image_data_url = encode_image_to_data_url(image_path)

    response = client.responses.create(
        model="gpt-4o",  # Use a vision-capable model (gpt-4o or gpt-4o-mini recommended)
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
                        "type": "input_image",  # Correct type for Responses API vision
                        "image_url": image_data_url  # Full data URL
                    }
                ]
            }
        ],
    )

    # The text output is aggregated in response.output_text (convenience property)
    output_text = response.output_text.strip()
    cleaned = re.sub(r"^```json\s*|\s*```$", "", output_text, flags=re.MULTILINE).strip()

    # Safe JSON parsing
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        print("Model did not return valid JSON:", output_text)
        return []

if __name__ == "__main__":
    headers = extract_header_tabs(r"Figme2Mindmap\Home.png")
    print(headers)
    output_file = "header_tabs.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(headers, f, indent=2, ensure_ascii=False)