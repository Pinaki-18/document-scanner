from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import shutil
import os
import json
from datetime import datetime
import cv2
from image_processing import convert_grayscale, deskew_image, apply_threshold, extract_text, extract_structured_data, refine_with_gemini
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
os.makedirs("processed", exist_ok=True)

METADATA_FILE = "metadata.json"

if not os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "w") as f:
        json.dump([], f)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    with open(METADATA_FILE, "r") as f:
        metadata = json.load(f)
    metadata.append({
        "filename": file.filename,
        "uploaded_at": datetime.now().isoformat()
    })
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=4)
    return {"filename": file.filename, "message": "File uploaded successfully"}

@app.get("/grayscale/{filename}")
async def grayscale(filename: str):
    file_path = f"uploads/{filename}"
    image = cv2.imread(file_path)
    gray = convert_grayscale(image)
    output_path = f"processed/gray_{filename}"
    cv2.imwrite(output_path, gray)
    return FileResponse(output_path)

@app.get("/deskew/{filename}")
async def deskew(filename: str):
    file_path = f"uploads/{filename}"
    image = cv2.imread(file_path)
    result = deskew_image(image)
    output_path = f"processed/deskew_{filename}"
    cv2.imwrite(output_path, result)
    return FileResponse(output_path)

@app.get("/threshold/{filename}")
async def threshold(filename: str):
    file_path = f"uploads/{filename}"
    image = cv2.imread(file_path)
    result = apply_threshold(image)
    output_path = f"processed/thresh_{filename}"
    cv2.imwrite(output_path, result)
    return FileResponse(output_path)

from image_processing import convert_grayscale, deskew_image, apply_threshold, extract_text

@app.get("/extract-text/{filename}")
async def extract_text_route(filename: str):
    file_path = f"uploads/{filename}"
    text = extract_text(file_path)
    return {"filename": filename, "text": text}

    from image_processing import convert_grayscale, deskew_image, apply_threshold, extract_text, extract_structured_data

@app.get("/extract-structured/{filename}")
async def extract_structured_route(filename: str):
    file_path = f"uploads/{filename}"
    text = extract_text(file_path)
    structured = extract_structured_data(text)
    return {"filename": filename, "raw_text": text, "structured_data": structured}

@app.get("/refine-text/{filename}")
async def refine_text_route(filename: str, api_key: str):
    file_path = f"uploads/{filename}"
    text = extract_text(file_path)
    refined = refine_with_gemini(text, api_key)
    return {"filename": filename, "refined_data": refined}