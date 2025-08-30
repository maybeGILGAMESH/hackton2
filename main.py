from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import os
import tempfile
from typing import List, Optional
import uvicorn
from rag_searcher import RAGSearcher
import torch

app = FastAPI(title="Metro Objects Recognition API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG searcher
device = "cuda" if torch.cuda.is_available() else "cpu"
searcher = RAGSearcher(device, "index.faiss")

# Load metro objects metadata
with open("metro_objects.json", "r", encoding="utf-8") as f:
    metro_objects = json.load(f)

@app.get("/")
async def root():
    return {"message": "Metro Objects Recognition API"}

@app.post("/api/recognize")
async def recognize_object(file: UploadFile = File(...)):
    """Recognize metro object from uploaded image"""
    try:
        # Validate file type
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Recognize object
            object_id = searcher.search(temp_file_path)
            confidence = searcher.get_confidence_score(temp_file_path)
            
            if object_id is None:
                return JSONResponse(
                    status_code=404,
                    content={
                        "success": False,
                        "message": "Object not recognized",
                        "confidence": 0.0
                    }
                )
            
            # Get object description
            object_key = str(object_id)
            if object_key in metro_objects:
                description = metro_objects[object_key]
            else:
                description = "Описание объекта не найдено"
            
            return {
                "success": True,
                "object_id": object_id,
                "description": description,
                "confidence": confidence
            }
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/objects")
async def get_objects():
    """Get catalog of all metro objects"""
    objects_list = []
    for obj_id, description in metro_objects.items():
        objects_list.append({
            "id": int(obj_id),
            "description": description
        })
    return {"objects": objects_list}

@app.get("/api/objects/{object_id}")
async def get_object(object_id: int):
    """Get specific metro object by ID"""
    object_key = str(object_id)
    if object_key in metro_objects:
        return {
            "id": object_id,
            "description": metro_objects[object_key]
        }
    else:
        raise HTTPException(status_code=404, detail="Object not found")

@app.get("/api/stats")
async def get_stats():
    """Get API usage statistics"""
    return {
        "total_objects": len(metro_objects),
        "api_version": "1.0.0",
        "device": device
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
