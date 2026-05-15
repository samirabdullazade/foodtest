import json
import logging
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column, String, Float, Integer, DateTime, Text
from src.config import settings
from src.models import MealAnalysisResult

# Fayla və konsola yazan loq sistemi tənzimlənir
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/app.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
Base = declarative_base()

class MealHistoryTable(Base):
    __tablename__ = "meal_history"
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    image_path = Column(String, nullable=False)
    ingredients_json = Column(Text, nullable=False)
    total_kcal = Column(Float, nullable=False)
    total_protein = Column(Float, nullable=False)
    total_carbs = Column(Float, nullable=False)
    total_fat = Column(Float, nullable=False)

class NutritionCacheTable(Base):
    __tablename__ = "nutrition_cache"
    ingredient_name = Column(String, primary_key=True)
    facts_json = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class FoodAnalyzerRepository:
    def __init__(self):
        self.engine = create_async_engine(settings.DATABASE_URL, echo=False)
        self.async_session = sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)

    async def init_db(self):
        start_time = time.time()
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info(f"[DB_INIT] Verilənlər bazası strukturu quruldu. Müddət: {time.time() - start_time:.4f} san.")

    async def save_meal_analysis(self, result: MealAnalysisResult):
        start_time = time.time()
        async with self.async_session() as session:
            async with session.begin():
                ingredients_list = [ing.model_dump() for ing in result.ingredients]
                meal_record = MealHistoryTable(
                    timestamp=result.timestamp,
                    image_path=result.image_path,
                    ingredients_json=json.dumps(ingredients_list),
                    total_kcal=result.total_kcal,
                    total_protein=result.total_protein,
                    total_carbs=result.total_carbs,
                    total_fat=result.total_fat
                )
                session.add(meal_record)
        logger.info(f"[DB_SAVE] Analiz tarixçəyə yazıldı: {result.image_path}. Müddət: {time.time() - start_time:.4f} san.")

    async def get_cached_nutrition(self, ingredient_name: str) -> Optional[Dict[str, Any]]:
        clean_name = ingredient_name.strip().lower()
        async with self.async_session() as session:
            cache_entry = await session.get(NutritionCacheTable, clean_name)
            if cache_entry:
                expiration = cache_entry.updated_at + timedelta(seconds=settings.CACHE_TTL_SECONDS)
                if datetime.utcnow() < expiration:
                    logger.info(f"[CACHE_HIT] Keş tapıldı: '{clean_name}'")
                    return json.loads(cache_entry.facts_json)
                logger.info(f"[CACHE_EXPIRED] Keş müddəti bitib: '{clean_name}'")
            else:
                logger.info(f"[CACHE_MISS] Keş tapılmadı: '{clean_name}'")
            return None

    async def set_nutrition_cache(self, ingredient_name: str, facts: Dict[str, Any]):
        clean_name = ingredient_name.strip().lower()
        async with self.async_session() as session:
            async with session.begin():
                cache_entry = await session.get(NutritionCacheTable, clean_name)
                facts_str = json.dumps(facts)
                if cache_entry:
                    cache_entry.facts_json = facts_str
                    cache_entry.updated_at = datetime.utcnow()
                else:
                    session.add(NutritionCacheTable(ingredient_name=clean_name, facts_json=facts_str))
        logger.info(f"[CACHE_SET] Məlumat keşə qeyd olundu: '{clean_name}'")
