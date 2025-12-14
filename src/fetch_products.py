"""
Fetch food products data from Open Food Facts API.
Stores product information including nutrition grade and calories.
"""

import sqlite3
import requests

DB_PATH = "data/food_drinks.db"
API_BASE = "https://world.openfoodfacts.org"
BATCH_SIZE = 25


def get_connection():
    ##Returns a database connection and creates tables if needed
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            barcode TEXT UNIQUE,
            name TEXT,
            brand TEXT,
            categories TEXT,
            nutrition_grade TEXT,
            energy_kcal REAL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products_progress (
            id INTEGER PRIMARY KEY,
            current_page INTEGER
        )
    """)
    conn.commit()
    return conn


def get_current_page(conn):
    ##Returns the current page number, or 1 if starting fresh
    cur = conn.execute("SELECT current_page FROM products_progress WHERE id = 1")
    row = cur.fetchone()
    return row[0] if row else 1


def save_progress(conn, page):
    ##Saves the current page progress
    conn.execute(
        "INSERT OR REPLACE INTO products_progress (id, current_page) VALUES (1, ?)",
        (page,)
    )
    conn.commit()


def fetch_products_batch(conn):
    """
    Fetches up to 25 products from Open Food Facts.
    Only saves up to 25 new products each time this runs.
    Returns the number of new products added.
    """
    page = get_current_page(conn)
    added = 0

    while added < BATCH_SIZE:
        url = f"{API_BASE}/cgi/search.pl"
        params = {
            "search_terms": "food",
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": BATCH_SIZE,
            "page": page
        }

        resp = requests.get(url, params=params, timeout=30)
        data = resp.json()
        products = data.get("products") or []

        if not products:
            break

        for product in products:
            if added >= BATCH_SIZE:
                break

            barcode = product.get("code")
            if not barcode:
                continue

            cur = conn.execute("SELECT 1 FROM products WHERE barcode = ?", (barcode,))
            if cur.fetchone():
                continue

            name = product.get("product_name") or "Unknown"
            if len(name) < 2:
                continue

            brand = product.get("brands") or ""
            categories = product.get("categories") or ""
            nutrition_grade = product.get("nutrition_grades") or ""
            energy = product.get("nutriments", {}).get("energy-kcal_100g")

            conn.execute(
                "INSERT INTO products (barcode, name, brand, categories, nutrition_grade, energy_kcal) VALUES (?, ?, ?, ?, ?, ?)",
                (barcode, name[:100], brand[:100], categories[:200], nutrition_grade, energy)
            )
            added += 1

        page += 1
        save_progress(conn, page)

        if added >= BATCH_SIZE:
            break

    conn.commit()
    return added


def get_product_count(conn):
    ##Returns total number of products in database
    cur = conn.execute("SELECT COUNT(*) FROM products")
    return cur.fetchone()[0]


def fetch_products():
    ##Main entry point. Fetches one batch of products and returns count added and total
    conn = get_connection()
    added = fetch_products_batch(conn)
    total = get_product_count(conn)
    conn.close()
    print(f"Products: Added {added} new products. Total: {total}")
    return added, total


if __name__ == "__main__":
    fetch_products()
