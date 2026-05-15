from pydantic import BaseModel, Field
from datetime import datetime
from typing import List

class IngredientNutrition(BaseModel):
    name: str
    estimated_grams: float
    kcal: float
    protein: float
    carbs: float
    fat: float

class MealAnalysisResult(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    image_path: str
    ingredients: List[IngredientNutrition]
    total_kcal: float
    total_protein: float
    total_carbs: float
    total_fat: float
