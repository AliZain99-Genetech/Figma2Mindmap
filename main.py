# import json
# import asyncio
# import logging
# import os
# import sys
# import traceback
# from dotenv import load_dotenv
# from flask import (
#     Flask,
#     request,
#     jsonify,
#     render_template,
#     send_from_directory,
#     abort
# )
# FOLDER_NAME="GlobalCensus"
# # =======================================================================Global===========================================================
# screenshots_folder=r"Figna2Mindmap_AfterLogin\screenshots\Home"
# output_mm_file=r"Figna2Mindmap_AfterLogin\Home.mm"
# DEFAULT_MODEL = "gpt-4.1" 
# # =========================================================================================================================================
# # from Figna2Mindmap_AfterLogin\config.py import FILE_KEY 
# from Figna2Mindmap_AfterLogin import(
#     export_figma_frames,
#     FILE_KEY,
#     home_page,
#     merge_home_login,
#     extract_from_first_image,
#     export_figma_frames_from_json,
#     generate_mindmaps_for_frames,
#     merge_mindmaps
# )

# export_figma_frames(
#     file_key=FILE_KEY,
#     frame_name_prefix="Login",
#     folder_name=FOLDER_NAME
# )
# asyncio.run( home_page(
#         frame_name_prefix="Login",
#         folder_name=FOLDER_NAME,
#         compress_images=True,
#         model=DEFAULT_MODEL
#     ))
# export_figma_frames(
#     file_key=FILE_KEY,
#     frame_name_prefix="Home",
#     folder_name=FOLDER_NAME
# )
# asyncio.run( home_page(
#         folder_name=FOLDER_NAME,
#         frame_name_prefix="Home",
#         compress_images=True,
#         model=DEFAULT_MODEL
#     ))                                                                    
# extract_from_first_image(
#     folder_name=FOLDER_NAME
# )
# export_figma_frames_from_json(
#     file_key=FILE_KEY,
#     folder_name=FOLDER_NAME
# )
# asyncio.run(
#     generate_mindmaps_for_frames(
#         folder_name=FOLDER_NAME
#     )
# )
# merge_mindmaps(
#     folder_name=FOLDER_NAME
# )
# merge_home_login(folder_name=FOLDER_NAME)



# app.py
import os
import asyncio
import logging
from flask import Flask, request, render_template, jsonify
from dotenv import load_dotenv

# ─── Import your processing functions ────────────────────────────────
from Figna2Mindmap_AfterLogin import (
    export_figma_frames,
    home_page,
    merge_home_login,
    extract_from_first_image,
    export_figma_frames_from_json,
    generate_mindmaps_for_frames,
    merge_mindmaps,
    FILE_KEY     # ← we'll override this one
)

load_dotenv()  # if you still want to load some defaults from .env

app = Flask(__name__)

# Optional: better logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gpt-4o"   # ← update to whatever you prefer nowadays


@app.route("/", methods=["GET", "POST"])
def index():
    result_message = ""
    error = None

    if request.method == "POST":
        folder_name = request.form.get("folder_name", "").strip()
        file_key = request.form.get("file_key", "").strip()

        if not folder_name or not file_key:
            error = "Both Folder Name and File Key are required!"
        else:
            try:
                logger.info(f"Starting processing for folder: {folder_name}")

                # ─── The whole pipeline ─────────────────────────────────────
                # 1. Login frames
                export_figma_frames(
                    file_key=file_key,
                    frame_name_prefix="Login",
                    folder_name=folder_name
                )

                asyncio.run(
                    home_page(
                        frame_name_prefix="Login",
                        folder_name=folder_name,
                        compress_images=True,
                        model=DEFAULT_MODEL
                    )
                )

                # 2. Home frames
                export_figma_frames(
                    file_key=file_key,
                    frame_name_prefix="Home",
                    folder_name=folder_name
                )

                asyncio.run(
                    home_page(
                        folder_name=folder_name,
                        frame_name_prefix="Home",
                        compress_images=True,
                        model=DEFAULT_MODEL
                    )
                )

                # 3. Rest of the pipeline
                extract_from_first_image(folder_name=folder_name)

                export_figma_frames_from_json(
                    file_key=file_key,
                    folder_name=folder_name
                )

                asyncio.run(
                    generate_mindmaps_for_frames(folder_name=folder_name)
                )

                merge_mindmaps(folder_name=folder_name)
                merge_home_login(folder_name=folder_name)

                result_message = f"Processing completed successfully!<br>Output should be in folder: <b>{folder_name}</b>"

            except Exception as e:
                logger.exception("Error during processing")
                error = f"Something went wrong: {str(e)}"

    return render_template(
        "index.html",
        result_message=result_message,
        error=error
    )


@app.route("/download/<path:filename>")
def download_file(filename):
    """Optional: let user download final .mm file"""
    folder = request.args.get("folder", "")
    if not folder:
        return "Folder not specified", 400

    directory = os.path.join(os.getcwd(), folder)
    try:
        return send_from_directory(directory, filename, as_attachment=True)
    except Exception:
        return "File not found", 404


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
