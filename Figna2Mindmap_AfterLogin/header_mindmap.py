import os
import json
import re
import base64
import textwrap
from io import BytesIO
from typing import List, Dict
import xml.etree.ElementTree as ET
from dotenv import load_dotenv
from openai import OpenAI
from opik import configure as opik_configure
from opik.integrations.openai import track_openai
from PIL import Image
import time
import asyncio

# Optional token encoder
try:
    import tiktoken
    from tiktoken import encoding_for_model
    TIKTOKEN_AVAILABLE = True
except Exception:
    TIKTOKEN_AVAILABLE = False

# -------------------------
# GLOBAL CONFIG
# -------------------------
MAX_INPUT_TOKENS = 1_000_000
DEFAULT_MODEL = "gpt-4.1"
IMAGE_TOKEN_OVERHEAD = 85
IMAGE_BYTES_PER_TOKEN = 771

# Prevent undefined variable crash
all_links: List[str] = []

# -------------------------
# OpenAI + Opik
# -------------------------
async def configure_openai_with_opik() -> OpenAI:
    load_dotenv()
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY not set.")
    opik_configure()
    client = OpenAI(api_key=key)
    return track_openai(client)

# -------------------------
# XML Cleanup
# -------------------------
def replace_ampersand_with_space(input_file, output_file=None):
    if output_file is None:
        output_file = input_file

    with open(input_file, "r", encoding="utf-8") as f:
        xml_text = f.read()

    xml_text = re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;)', '&amp;', xml_text)
    root = ET.fromstring(xml_text)

    for node in root.iter("node"):
        text = node.get("TEXT")
        if text and "&" in text:
            node.set("TEXT", text.replace("&", " "))

    ET.ElementTree(root).write(output_file, encoding="utf-8", xml_declaration=True)

# -------------------------
# Image Handling
# -------------------------
async def compress_image_to_base64(path, max_width=1200):
    with Image.open(path) as img:
        if img.width > max_width:
            ratio = max_width / img.width
            img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)

        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode()

async def load_images_as_base64(folder_path, compress=True):
    if not os.path.exists(folder_path):
        return []

    valid_ext = {".png", ".jpg", ".jpeg", ".webp"}
    images = []

    for f in sorted(os.listdir(folder_path)):
        if not any(f.lower().endswith(ext) for ext in valid_ext):
            continue
        fp = os.path.join(folder_path, f)
        if compress:
            b64 = await compress_image_to_base64(fp)
            raw = base64.b64decode(b64)
        else:
            raw = open(fp, "rb").read()
            b64 = base64.b64encode(raw).decode()

        images.append({
            "filename": f,
            "base64": b64,
            "bytes_len": len(raw)
        })
    return images

# -------------------------
# Token Estimation
# -------------------------
def estimate_image_tokens_from_bytes(size):
    return IMAGE_TOKEN_OVERHEAD + (size // IMAGE_BYTES_PER_TOKEN)

def count_text_tokens(model, text):
    if not TIKTOKEN_AVAILABLE:
        return len(text) // 4
    try:
        enc = encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))

def truncate_text(model, text, max_tokens):
    if not text:
        return ""
    if not TIKTOKEN_AVAILABLE:
        return text[-max_tokens * 4:]
    enc = encoding_for_model(model)
    tokens = enc.encode(text)
    return enc.decode(tokens[-max_tokens:])

# -------------------------
# Prompt Builder
# -------------------------
def build_mindmap_prompt(page_name: str) -> str:
    return textwrap.dedent(f"""
    you are an intelligent assistant specialized in generating structured, professional website mind maps
            in valid FreeMind (.mm) XML format.

            ### 🎯 Objective
            Analyze the provided webpage screenshot, context, and extracted links to create a clear, hierarchical mind map 
            that accurately represents the *page content and structure* of the website.

            The generated mind map will help visualize the layout, navigation, and interactive elements of the webpage.

            ---

            ### 🧭 Core Rules & Structure
            1. The **root node** must always be the page title: "{page_name}".
            2. **Exclude** all elements that belong to the **Header** or **Footer**.
            - Do not include header menus, site logos, navigation bars, or footer links.
            - Use the provided screenshot as a reference to visually identify and exclude these.
            3. Focus only on **page-specific visible content** (the body section).
            - Include meaningful text sections, visible links, content blocks, images, and widgets.
            - Don't include all content of text, only the main headings and sections summary in one line.
            - Don't use more then two nodes for content , if any link or buttonn is present in the visible section then use that as the new node text.
            - Make sure to make visible sections heading based on content inside it 
            - Don't duplicate it 
            4. The hierarchy should follow the logical layout of the page:
            - Page Title
                - Main Content
                - Visible Sections
                - Forms (if any)
                - Buttons (if any)
            5. **Forms**:
            - Represent each form as a node.
            - Add its fields (e.g., text inputs, dropdowns, submit buttons) as child nodes.
            6. **Buttons**:
            - Represent each button as a node.
            - Use the visible button text or function as its subnode.
            7. **Links**:
            - Only include links that exist in the provided list below:
                {json.dumps(all_links, indent=2)}
            - Skip duplicate or irrelevant links.
            8. Every visible major section of the webpage should be represented as a main node.
            9. Each node must be enriched with relevant **links**, **buttons**, and **form fields** 
            based on the provided data and visible content.
        🧩  Output Formatting Rules
            Output only valid FreeMind XML — no markdown, explanations, or comments.

            The structure must begin with:

            xml
            Copy code
            <map version="1.0.1">
                <node TEXT="{page_name}">
                    ...
                </node>
            </map>
            All nodes must use proper indentation and XML escaping for special characters.

            Ensure the output is fully parsable by FreeMind or Freeplane (no syntax errors).

            🪄 Summary
            Your goal:

            Accurately extract and represent all visible, meaningful, and interactive elements of the page content.

            Exclude any part of the header or footer.

            Return only the valid .mm XML output.
    """).strip()

# -------------------------
# OpenAI Message Builder
# -------------------------
def build_messages(prompt, previous_output, images):
    content = [{"type": "text", "text": prompt}]
    if previous_output:
        content.append({"type": "text", "text": previous_output})

    for img in images:
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{img['base64']}"}
        })

    return [
        {"role": "system", "content": "You generate FreeMind XML only."},
        {"role": "user", "content": content}
    ]

# -------------------------
# Multi-stage Generator
# -------------------------
async def generate_mindmap(client, model, prompt, images, output_file):
    previous_output = ""

    messages = build_messages(prompt, "", images)
    resp = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=messages
    )

    final_output = resp.choices[0].message.content
    start = final_output.find("<map")
    if start == -1:
        raise ValueError("No <map> tag found.")

    xml = final_output[start:].replace("```", "").strip()
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(xml)

    replace_ampersand_with_space(output_file)

# -------------------------
# Load Frames
# -------------------------
def load_frames(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

# -------------------------
# MAIN ORCHESTRATOR
# -------------------------
async def generate_mindmaps_for_frames(
    folder_name,
    compress_images=True,
    model=DEFAULT_MODEL
):
    frames_json=os.path.join(folder_name,"header_tabs_after_login.json")
    screenshots_root=os.path.join(folder_name,"screenshots")
    output_root=os.path.join(folder_name,"mindmap")
    frames = load_frames(frames_json)
    client = await configure_openai_with_opik()

    for frame in frames:
        print(f"\n🧩 Processing: {frame}")

        screenshots = os.path.join(screenshots_root, frame)
        output_mm = os.path.join(output_root, f"{frame}.mm")

        images = await load_images_as_base64(screenshots, compress_images)
        if not images:
            print("⚠️ No screenshots found, skipping.")
            continue
        print(f"Frame name is {frame}")
        if frame=="Home":
            continue
        prompt = build_mindmap_prompt(frame)
        await generate_mindmap(client, model, prompt, images, output_mm)

        print(f"✅ Saved → {output_mm}")

# -------------------------
# ENTRY POINT
# -------------------------
if __name__ == "__main__":
    asyncio.run(
        generate_mindmaps_for_frames(
            frames_json="header_tabs_after_login.json",
            screenshots_root="screenshots",
            output_root="mindmap",
            compress_images=True,
            model=DEFAULT_MODEL
        )
    )
