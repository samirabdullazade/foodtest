import os
import shutil
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from src.config import settings
from src.storage.repository import FoodAnalyzerRepository
from src.concurrency.pipeline import FoodAnalyzerPipeline
from src.models import MealAnalysisResult

app = FastAPI(title="AI Food Analyzer API")

# Singleton obyektləri uvicorn tərəfindən təmiz oxunması üçün funksiya daxilinə alırıq
def get_pipeline() -> FoodAnalyzerPipeline:
    repo = FoodAnalyzerRepository()
    return FoodAnalyzerPipeline(repo)

@app.on_event("startup")
async def startup_event():
    repo = FoodAnalyzerRepository()
    await repo.init_db()
    os.makedirs("data/uploads", exist_ok=True)

@app.post("/analyze", response_model=MealAnalysisResult)
async def analyze_meal(file: UploadFile = File(...), pipeline: FoodAnalyzerPipeline = Depends(get_pipeline)):
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Only JPEG or PNG images allowed.")

    file_path = f"data/uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    if os.path.getsize(file_path) > 5 * 1024 * 1024:
        os.remove(file_path)
        raise HTTPException(status_code=400, detail="File size cannot exceed 5MB.")

    try:
        return await pipeline.execute_pipeline(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
