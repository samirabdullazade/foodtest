import pytest
from unittest.mock import MagicMock
from src.storage.repository import FoodAnalyzerRepository, NutritionCacheTable
from src.models import MealAnalysisResult

@pytest.mark.asyncio
async def test_repository_cache_set_and_get(mock_repo):
    """Keşə yazma və oxuma məntiqinin doğruluğunu test edir."""
    ingredient = "test_apple"
    facts = {"calories": 52, "protein": 0.3}
    
    # Keşə yazırıq
    await mock_repo.set_nutrition_cache(ingredient, facts)
    
    # Keşdən oxuyuruq
    cached_data = await mock_repo.get_cached_nutrition(ingredient)
    
    assert cached_data is not None
    assert cached_data["calories"] == 52

@pytest.mark.asyncio
async def test_repository_save_meal_history(mock_repo):
    """Yemək analizi tarixçəsinin verilənlər bazasına xətasız yazılmasını test edir."""
    result = MealAnalysisResult(
        image_path="data/test.png",
        ingredients=[],
        total_kcal=120.0,
        total_protein=5.0,
        total_carbs=20.0,
        total_fat=2.0
    )
    
    # Heç bir xəta atmadan icra olunmalıdır
    await mock_repo.save_meal_analysis(result)
