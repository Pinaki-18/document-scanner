from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
import json
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)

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