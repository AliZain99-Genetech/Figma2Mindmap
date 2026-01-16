import os
from dotenv import load_dotenv
from openai import OpenAI
from opik import configure as opik_configure
from opik.integrations.openai import track_openai

# ---------------- CONFIGURATION ----------------
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY not set in environment (.env)")

# Initialize Opik
opik_configure()

# Create OpenAI client wrapped by Opik
client = track_openai(OpenAI(api_key=api_key))


# ---------------- HELPER FUNCTION ----------------
def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# ---------------- GPT-4.1 MERGE FUNCTION ----------------
def merge_mindmaps(login_mm: str, home_mm: str) -> str:
    prompt = f"""
You are an expert in FreeMind (.mm) mindmap structures and XML.

Task:
Merge the following two FreeMind mindmap XML files into a single valid .mm file representing a user flow.

Rules:
1. Preserve FreeMind XML compatibility (version 1.0.1).
2. Keep the Login mindmap as the entry point.
3. The "Button: Login" must lead to the Home mindmap.
4. Maintain all existing nodes and hierarchy.
5. Output ONLY the final merged XML (.mm file), no explanation.
6. Do not write ```xml at the beginning and ``` at the end

Login Mindmap XML:
{login_mm}

Home Mindmap XML:
{home_mm}

Return a single merged FreeMind (.mm) XML where Login flows into Home.
"""

    # Synchronous call instead of async
    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "system", "content": "You are an expert mindmap XML generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    merged_xml = response.choices[0].message.content
    return merged_xml

# ---------------- MAIN SCRIPT ----------------

def merge_home_login(folder_name: str) -> None:
    """
    Merge Login and Home mindmaps into a final combined mindmap.

    Args:
        folder_name: Base project folder
    """

    # ---------------- Paths ----------------
    # Global-Census\Landing_page_midmap\Login
    landing_dir = os.path.join(folder_name, "Landing_page_midmap")
    final_dir = os.path.join(folder_name, "Final_Mindmap")
    os.makedirs(final_dir, exist_ok=True)

    login_mm_path = os.path.join(landing_dir, "Login.mm")
    home_mm_path = os.path.join(final_dir, "Merged_Website_Structure_with_home.mm")
    merged_mm_path = os.path.join(
        folder_name,
        "Full_Website_Structure.mm"
    )

    # ---------------- Ensure folders exist ----------------
    if not os.path.isdir(landing_dir):
        raise FileNotFoundError(
            f"Required folder not found: {landing_dir}"
        )


    # ---------------- Ensure files exist ----------------
    if not os.path.isfile(login_mm_path):
        raise FileNotFoundError(f"Login mindmap not found: {login_mm_path}")

    if not os.path.isfile(home_mm_path):
        raise FileNotFoundError(f"Home mindmap not found: {home_mm_path}")

    # ---------------- Read files ----------------
    login_mm = read_file(login_mm_path)
    home_mm = read_file(home_mm_path)

    # ---------------- Merge ----------------
    merged_mm = merge_mindmaps(login_mm, home_mm)

    # ---------------- Save ----------------
    with open(merged_mm_path, "w", encoding="utf-8") as f:
        f.write(merged_mm)

    print(f"✅ Merged mindmap saved to: {merged_mm_path}")
if __name__ == "__main__":
    merge_home_login(r"Figna2Mindmap_AfterLogin\Landing_page_midmap\Login.mm",r"Figna2Mindmap_AfterLogin\Landing_page_midmap\Home.mm",r"Figna2Mindmap_AfterLogin\Final_Mindmap\Merged_Website_Structure_login_and_home.mm")
