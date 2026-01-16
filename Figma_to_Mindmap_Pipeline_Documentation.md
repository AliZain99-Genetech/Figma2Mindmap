# Figma to Mindmap Conversion Pipeline Documentation

## Overview

This document describes the complete Figma-to-mindmap conversion pipeline from web form submission to final website structure. The pipeline processes Figma designs through AI-powered analysis to generate comprehensive mindmaps representing website navigation and content structure.

## Pipeline Architecture

### 1. Web Request Processing

**Location**: `main.py:96`

The Flask web interface serves as the entry point for the conversion pipeline:

- **Server Initialization**: `app.run()` starts the Flask server
- **Route Handler**: `@app.route("/", methods=["GET","POST"])` handles web requests
- **Form Processing**: Extracts user input including folder name and Figma file key
- **Pipeline Trigger**: Initiates the conversion sequence

**Key Components**:
- **Form Submission Handler** (`main.py:110`): Processes POST requests to start conversion
- **User Input Extraction** (`main.py:111`): Gets folder name and file key from form data
- **Login Export Start** (`main.py:122`): Begins pipeline with Login frame export

### 2. Figma Login Frame Export

**Location**: `Login_Frame_Exporter.py:58`

This module connects to the Figma API to download Login frame screenshots:

**Process Flow**:
1. **Environment Setup**: Load Figma API token and configuration
2. **API Integration**: Fetch file structure from Figma API
3. **Frame Discovery**: Find frames matching 'Login' prefix using `find_frames_by_prefix()`
4. **Image Download**: Retrieve frame images from Figma URLs
5. **Image Processing**: Crop and merge images as needed
6. **Local Storage**: Save processed screenshots to designated directories

**Key Functions**:
- **Figma API Call** (`Login_Frame_Exporter.py:89`): Fetch file structure from Figma
- **Find Login Frames** (`Login_Frame_Exporter.py:100`): Locate frames matching 'Login' prefix
- **Download Images** (`Login_Frame_Exporter.py:123`): Download frame images from Figma URLs
- **Save Screenshots** (`Login_Frame_Exporter.py:138`): Save processed images to local directory

### 3. Login Mindmap AI Generation

**Location**: `login_mindmap.py:354`

Uses OpenAI vision capabilities to analyze Login screenshots and generate mindmap structure:

**AI Processing Pipeline**:
1. **OpenAI Configuration**: Set up OpenAI client with Opik tracking
2. **Image Preparation**: Convert screenshots to base64 format for AI processing
3. **Multi-stage Generation**: Process images in chunks to respect token limits
4. **API Communication**: Send images and prompts to OpenAI for analysis
5. **XML Generation**: Receive and process FreeMind XML structure
6. **File Output**: Save generated mindmap to file system

**Technical Details**:
- **Image Loading** (`login_mindmap.py:368`): Convert screenshots to base64 for AI processing
- **AI Client Initialization** (`login_mindmap.py:365`): Set up OpenAI client with Opik tracking
- **Mindmap Generation** (`login_mindmap.py:265`): Send images to OpenAI for mindmap generation
- **XML Saving** (`login_mindmap.py:296`): Save generated FreeMind XML file

### 4. Home Frame Processing

**Location**: `main.py:110`

Processes Home frames using the same pipeline as Login frames:

**Process Steps**:
1. **Frame Export**: Export frames with 'Home' prefix from Figma
2. **Async Processing**: Use asyncio wrapper for efficient processing
3. **Image Analysis**: Load and process Home screenshots through AI
4. **Mindmap Generation**: Create Home mindmap XML structure

**Key Components**:
- **Export Home Frames** (`main.py:138`): Export frames with 'Home' prefix
- **Generate Home Mindmap** (`main.py:144`): Process Home screenshots through AI

### 5. Header Navigation Extraction

**Location**: `header_extractor_after_login.py:1`

AI analyzes Home screenshot to identify navigation tabs for dynamic frame processing:

**Extraction Process**:
1. **Image Selection**: Get first Home screenshot for header analysis
2. **AI Analysis**: Use GPT-4o to extract navigation tab names
3. **JSON Output**: Save extracted headers to structured JSON file
4. **Pipeline Integration**: Provide header list for subsequent frame processing

**Implementation Details**:
- **Extract Headers** (`main.py:154`): Extract navigation tabs from Home image
- **Get First Image** (`header_extractor_after_login.py:66`): Use first Home screenshot for header analysis
- **AI Header Analysis** (`header_extractor_after_login.py:26`): Use GPT-4o to extract navigation tab names
- **Save Header JSON** (`header_extractor_after_login.py:73`): Save extracted headers to JSON file

### 6. Dynamic Frame Export Based on Headers

**Location**: `header_screenshots_after_login.py:192`

Exports additional Figma frames matching extracted navigation tabs:

**Dynamic Export Pipeline**:
1. **Header Loading**: Load navigation tab names from JSON file
2. **Frame Discovery**: For each header name, find matching frames in Figma document
3. **API Integration**: Fetch file structure and search for frame matches
4. **Image Processing**: Download and save frame images for each header
5. **Directory Organization**: Store screenshots in organized folder structure

**Key Functions**:
- **Export Header Frames** (`main.py:156`): Export frames for each navigation tab
- **Load Header Names** (`header_screenshots_after_login.py:182`): Read navigation tab names from JSON
- **Find Matching Frames** (`header_screenshots_after_login.py:197`): Find frames matching each header name

### 7. Individual Header Mindmap Generation

**Location**: `header_mindmap.py:257`

Creates mindmaps for each navigation tab/section:

**Generation Pipeline**:
1. **Frame Loading**: Load frame list from header_tabs_after_login.json
2. **Async Processing**: Process each header frame asynchronously
3. **Image Preparation**: Load and compress images for each header section
4. **AI Analysis**: Generate mindmap structure for each header using OpenAI
5. **File Organization**: Save individual .mm files to mindmap/ directory

**Technical Implementation**:
- **Generate All Mindmaps** (`main.py:161`): Create mindmaps for all header frames
- **Load Frame List** (`header_mindmap.py:265`): Load header names for processing
- **Load Frame Images** (`header_mindmap.py:274`): Load images for each header section
- **Generate Individual Mindmap** (`header_mindmap.py:282`): Create mindmap for each header section

### 8. Mindmap Merging System

**Location**: `merge_all_header.py:129`

Combines all individual mindmaps into comprehensive website structure:

**Merging Algorithm**:
1. **Master Structure**: Load master mindmap with Header node
2. **Frame Processing**: Process individual mindmap files from JSON
3. **Smart Matching**: Use intelligent algorithm to match pages to header nodes
4. **Content Integration**: Merge child nodes under appropriate headers
5. **Link Conversion**: Convert and format links within mindmap
6. **Final Output**: Save merged structure with proper XML formatting

**Matching Logic**:
- **Exact Match Check**: Direct string comparison
- **Singular/Plural Match**: Handle variations in word forms
- **Word Containment Check**: Partial matching for flexibility
- **Best Match Selection**: Return highest confidence match

**Key Components**:
- **Merge All Mindmaps** (`main.py:165`): Combine header mindmaps with Home
- **Smart Header Matching** (`merge_all_header.py:179`): Match pages to header nodes intelligently
- **Merge Child Nodes** (`merge_all_header.py:193`): Append page content under matching headers
- **Save Merged Structure** (`merge_all_header.py:202`): Save combined website structure

### 9. Final Login-Home Integration

**Location**: `merge_home_login.py:65`

Creates complete user flow by merging Login and Home mindmaps:

**Integration Process**:
1. **File Loading**: Read Login and Home mindmap XML files
2. **AI-Powered Merge**: Use GPT-4.1 to intelligently merge user flows
3. **Structure Combination**: Integrate login and home navigation paths
4. **Final Output**: Save complete website structure mindmap

**Implementation Details**:
- **Final Integration** (`main.py:166`): Merge Login and Home into complete flow
- **Load Login Mindmap** (`merge_home_login.py:101`): Read Login mindmap XML
- **Load Home Mindmap** (`merge_home_login.py:102`): Read merged Home mindmap XML
- **AI-Powered Merge** (`merge_home_login.py:105`): Use GPT-4.1 to intelligently merge flows
- **Save Final Output** (`merge_home_login.py:108`): Save complete website structure

## File Structure

```
Figma_Mindmap/
├── main.py                           # Flask web application and pipeline orchestrator
├── Figna2Mindmap_AfterLogin/
│   ├── Login_Frame_Exporter.py       # Figma API integration and frame export
│   ├── login_mindmap.py              # Login mindmap AI generation
│   ├── header_extractor_after_login.py  # Navigation header extraction
│   ├── header_screenshots_after_login.py  # Dynamic frame export
│   ├── header_mindmap.py             # Individual header mindmap generation
│   ├── merge_all_header.py           # Mindmap merging system
│   └── merge_home_login.py           # Final Login-Home integration
├── templates/
│   └── index.html                    # Web interface template
├── requirements.txt                  # Python dependencies
└── .env                             # Environment configuration
```

## Key Technologies

- **Flask**: Web framework for user interface
- **Figma API**: Design file and frame access
- **OpenAI GPT-4/GPT-4o**: AI-powered analysis and generation
- **OpenAI Vision**: Image processing and understanding
- **FreeMind XML**: Mindmap format for structured output
- **Asyncio**: Asynchronous processing for efficiency
- **Opik**: AI tracking and monitoring

## Pipeline Execution Flow

1. **User Input**: Web form receives folder name and Figma file key
2. **Login Processing**: Export and analyze Login frames
3. **Home Processing**: Export and analyze Home frames
4. **Header Extraction**: AI identifies navigation structure
5. **Dynamic Export**: Export frames for each navigation tab
6. **Individual Generation**: Create mindmaps for each section
7. **Smart Merging**: Combine all mindmaps intelligently
8. **Final Integration**: Merge Login and Home for complete user journey
9. **Output Delivery**: Provide comprehensive website structure mindmap

## Output Files

- **Login Mindmap**: `Landing_page_midmap/Login.mm`
- **Home Mindmap**: `Landing_page_midmap/Home.mm`
- **Header Mindmaps**: `mindmap/[HeaderName].mm`
- **Merged Structure**: `Final_Mindmap/Merged_Website_Structure_login_and_home.mm`
- **Header Data**: `header_tabs_after_login.json`

## Error Handling

The pipeline includes comprehensive error handling for:
- Figma API connectivity issues
- Image processing failures
- OpenAI API rate limits and errors
- File system permissions and paths
- XML parsing and validation

## Performance Considerations

- **Async Processing**: Uses asyncio for concurrent AI operations
- **Image Compression**: Optimizes images for AI processing
- **Token Management**: Chunks large inputs to respect API limits
- **Caching**: Stores intermediate results for efficiency
- **Resource Management**: Proper cleanup of temporary files

## Configuration

Environment variables required:
- `FIGMA_API_TOKEN`: Figma API access token
- `OPENAI_API_KEY`: OpenAI API key for AI processing
- Additional configuration in `.env` file

## Usage

1. Start the Flask web application
2. Access the web interface at `http://localhost:5000`
3. Enter folder name and Figma file key
4. Click submit to start the conversion pipeline
5. Monitor progress through console output
6. Access generated mindmaps in output directories

This comprehensive pipeline transforms Figma designs into structured mindmaps, providing detailed website navigation and content organization through AI-powered analysis.
