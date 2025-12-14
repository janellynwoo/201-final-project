"""
Main orchestrator for the Food & Drinks Analysis project.
Fetches data from all 4 APIs (25 items per batch) until 100+ items each,
then processes data and creates visualizations.
"""

import sys
import os
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from fetch_meals import fetch_meals
from fetch_cocktails import fetch_cocktails
from fetch_products import fetch_products
from fetch_breweries import fetch_breweries
from process_data import process_data

MIN_ITEMS = 100
MAX_BATCHES = 20


def ensure_directories():
    """Creates data and output directories, cleaning them if they exist."""
    for folder in ["data", "output"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)


def fetch_all_data():
    """Fetches data from all APIs until each has 100+ items."""
    print("=" * 60)
    print("FETCHING DATA FROM APIs")
    print("=" * 60)

    meals_done = False
    cocktails_done = False
    products_done = False
    breweries_done = False

    for batch in range(1, MAX_BATCHES + 1):
        print(f"\n--- Batch {batch} ---")

        if not meals_done:
            added, total = fetch_meals()
            if total >= MIN_ITEMS or added == 0:
                meals_done = True
                print(f"  -> Meals collection complete ({total} items)")

        if not cocktails_done:
            added, total = fetch_cocktails()
            if total >= MIN_ITEMS or added == 0:
                cocktails_done = True
                print(f"  -> Cocktails collection complete ({total} items)")

        if not products_done:
            added, total = fetch_products()
            if total >= MIN_ITEMS or added == 0:
                products_done = True
                print(f"  -> Products collection complete ({total} items)")

        if not breweries_done:
            added, total = fetch_breweries()
            if total >= MIN_ITEMS or added == 0:
                breweries_done = True
                print(f"  -> Breweries collection complete ({total} items)")

        if meals_done and cocktails_done and products_done and breweries_done:
            print("\nAll data collection complete!")
            break

    print("\n" + "=" * 60)


def main():
    """Main entry point."""
    print("\n" + "=" * 60)
    print("  FOOD & DRINKS ANALYSIS PROJECT")
    print("  SI 201 Final Project")
    print("=" * 60)

    ensure_directories()
    fetch_all_data()

    print("\nPROCESSING DATA AND CREATING VISUALIZATIONS")
    print("=" * 60)
    process_data()

    print("\n" + "=" * 60)
    print("  PROJECT COMPLETE!")
    print("  Check output/ folder for results")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
