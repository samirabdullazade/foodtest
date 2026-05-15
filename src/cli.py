import argparse
import asyncio
import sys
from tabulate import tabulate
from src.storage.repository import FoodAnalyzerRepository
from src.concurrency.pipeline import FoodAnalyzerPipeline

async def main_async(image_path: str):
    repo = FoodAnalyzerRepository()
    await repo.init_db()
    pipeline = FoodAnalyzerPipeline(repo)
    
    result = await pipeline.execute_pipeline(image_path)
    if not result.ingredients:
        print("Analysis failed or no ingredients found.")
        return

    table_data = []
    for ing in result.ingredients:
        table_data.append([ing.name, f"{ing.estimated_grams}g", f"{ing.kcal:.1f}", f"{ing.protein:.1f}g", f"{ing.carbs:.1f}g", f"{ing.fat:.1f}g"])
    
    table_data.append(["TOTAL", "-", f"{result.total_kcal:.1f}", f"{result.total_protein:.1f}g", f"{result.total_carbs:.1f}g", f"{result.total_fat:.1f}g"])
    print(tabulate(table_data, headers=["Ingredient", "Grams", "Kcal", "Protein", "Carbs", "Fat"], tablefmt="grid"))

def main():
    parser = argparse.ArgumentParser(description="AI Food Analyzer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze_parser = subparsers.add_parser("analyze")
    analyze_parser.add_argument("path", type=str)
    
    args = parser.parse_args()
    if args.command == "analyze":
        asyncio.run(main_async(args.path))

if __name__ == "__main__":
    main()
