"""
Fetch meals data from TheMealDB API.
Stores meals and categories in the database with a shared integer key.
"""

import sqlite3
import requests

DB_PATH = "data/food_drinks.db"
API_BASE = "https://www.themealdb.com/api/json/v1/1"
BATCH_SIZE = 25


def get_connection():
    """Returns a database connection and creates tables if needed."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meal_categories (
            id INTEGER PRIMARY KEY,
            name TEXT UNIQUE,
            description TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY,
            name TEXT,
            category_id INTEGER,
            area TEXT,
            instructions TEXT,
            FOREIGN KEY (category_id) REFERENCES meal_categories(id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fetch_progress (
            api TEXT PRIMARY KEY,
            current_letter TEXT
        )
    """)
    conn.commit()
    return conn


def fetch_categories(conn):
    """Fetches all meal categories from API and stores them."""
    resp = requests.get(f"{API_BASE}/categories.php")
    data = resp.json()

    if not data.get("categories"):
        return

    for cat in data["categories"]:
        conn.execute(
            "INSERT OR IGNORE INTO meal_categories (id, name, description) VALUES (?, ?, ?)",
            (int(cat["idCategory"]), cat["strCategory"], cat["strCategoryDescription"][:200])
        )
    conn.commit()


def get_category_id(conn, category_name):
    """Returns the category_id for a given category name."""
    cur = conn.execute("SELECT id FROM meal_categories WHERE name = ?", (category_name,))
    row = cur.fetchone()
    return row[0] if row else None


def get_current_letter(conn):
    """Returns the current letter being fetched, or 'a' if starting fresh."""
    cur = conn.execute("SELECT current_letter FROM fetch_progress WHERE api = 'meals'")
    row = cur.fetchone()
    return row[0] if row else 'a'


def save_progress(conn, letter):
    """Saves the current letter progress."""
    conn.execute(
        "INSERT OR REPLACE INTO fetch_progress (api, current_letter) VALUES ('meals', ?)",
        (letter,)
    )
    conn.commit()


def fetch_meals_batch(conn):
    """
    Fetches up to 25 meals from TheMealDB.
    Iterates through letters a-z, storing meals with their category_id.
    Returns the number of new meals added.
    """
    fetch_categories(conn)

    letter = get_current_letter(conn)
    added = 0

    while letter <= 'z' and added < BATCH_SIZE:
        resp = requests.get(f"{API_BASE}/search.php?f={letter}")
        data = resp.json()
        meals = data.get("meals") or []

        for meal in meals:
            if added >= BATCH_SIZE:
                break

            meal_id = int(meal["idMeal"])
            cur = conn.execute("SELECT 1 FROM meals WHERE id = ?", (meal_id,))
            if cur.fetchone():
                continue

            category_id = get_category_id(conn, meal["strCategory"])
            conn.execute(
                "INSERT INTO meals (id, name, category_id, area, instructions) VALUES (?, ?, ?, ?, ?)",
                (meal_id, meal["strMeal"], category_id, meal["strArea"], meal["strInstructions"][:500])
            )
            added += 1

        letter = chr(ord(letter) + 1)
        save_progress(conn, letter)

    conn.commit()
    return added


def get_meal_count(conn):
    """Returns total number of meals in database."""
    cur = conn.execute("SELECT COUNT(*) FROM meals")
    return cur.fetchone()[0]


def fetch_meals():
    """Main entry point. Fetches one batch of meals and returns count added."""
    conn = get_connection()
    added = fetch_meals_batch(conn)
    total = get_meal_count(conn)
    conn.close()
    print(f"Meals: Added {added} new meals. Total: {total}")
    return added, total


if __name__ == "__main__":
    fetch_meals()
