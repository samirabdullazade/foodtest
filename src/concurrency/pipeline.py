import asyncio
import logging
from typing import List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from src.config import settings
from src.storage.repository import FoodAnalyzerRepository
from src.models import MealAnalysisResult, IngredientNutrition

from ai.vlm import identify_ingredients
from ai.nutrition import get_nutrition_provider
from ai.calculator import compute_totals

logger = logging.getLogger(__name__)

class FoodAnalyzerPipeline:
    def __init__(self, repo: FoodAnalyzerRepository):
        self.repo = repo
        self.semaphore = asyncio.Semaphore(5)
        self.nutrition_provider = get_nutrition_provider()


    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((asyncio.TimeoutError, RuntimeError)),
        reraise=True
    )
    async def _fetch_single_ingredient_facts(self, ingredient_name: str):
        cached_facts = await self.repo.get_cached_nutrition(ingredient_name)
        if cached_facts:
            return cached_facts

        async with self.semaphore:
            logger.info(f"Fetching from USDA API: {ingredient_name}")
            facts = await asyncio.wait_for(
                self.nutrition_provider.get_facts_async(ingredient_name), 
                timeout=8.0
            )
            if facts:
                await self.repo.set_nutrition_cache(ingredient_name, facts)
            return facts

    async def execute_pipeline(self, image_path: str) -> MealAnalysisResult:
        logger.info(f"Starting pipeline execution for: {image_path}")
        loop = asyncio.get_running_loop()
        ingredients = await loop.run_in_executor(None, identify_ingredients, image_path)
        
        if not ingredients:
            return MealAnalysisResult(
                image_path=image_path, ingredients=[], 
                total_kcal=0, total_protein=0, total_carbs=0, total_fat=0
            )

        tasks = [self._fetch_single_ingredient_facts(ing.name) for ing in ingredients]
        facts_results = await asyncio.gather(*tasks, return_exceptions=True)

        valid_ingredients_nutrition: List[IngredientNutrition] = []
        clean_facts_dict = {}

        for ing, facts in zip(ingredients, facts_results):
            if isinstance(facts, Exception):
                logger.error(f"Error fetching provider data for {ing.name}: {facts}")
                continue
            if facts:
                clean_facts_dict[ing.name] = facts
                single_totals = compute_totals([ing], {ing.name: facts})
                valid_ingredients_nutrition.append(
                    IngredientNutrition(
                        name=ing.name, estimated_grams=ing.estimated_grams,
                        kcal=single_totals.kcal, protein=single_totals.protein,
                        carbs=single_totals.carbs, fat=single_totals.fat
                    )
                )

        final_totals = compute_totals(ingredients, clean_facts_dict)
        result = MealAnalysisResult(
            image_path=image_path, ingredients=valid_ingredients_nutrition,
            total_kcal=final_totals.kcal, total_protein=final_totals.protein,
            total_carbs=final_totals.carbs, total_fat=final_totals.fat
        )
        await self.repo.save_meal_analysis(result)
        return result
