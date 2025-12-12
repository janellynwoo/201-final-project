"""
Fetch cocktails data from TheCocktailDB API.
Stores cocktail information including glass type and alcoholic status.
"""

import sqlite3
import requests

DB_PATH = "data/food_drinks.db"
API_BASE = "https://www.thecocktaildb.com/api/json/v1/1"
BATCH_SIZE = 25


def get_connection():
    """Returns a database connection and creates tables if needed."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cocktails (
            id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            glass TEXT,
            is_alcoholic INTEGER,
            instructions TEXT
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


def get_current_letter(conn):
    """Returns the current letter being fetched, or 'a' if starting fresh."""
    cur = conn.execute("SELECT current_letter FROM fetch_progress WHERE api = 'cocktails'")
    row = cur.fetchone()
    return row[0] if row else 'a'


def save_progress(conn, letter):
    """Saves the current letter progress."""
    conn.execute(
        "INSERT OR REPLACE INTO fetch_progress (api, current_letter) VALUES ('cocktails', ?)",
        (letter,)
    )
    conn.commit()


def fetch_cocktails_batch(conn):
    """
    Fetches up to 25 cocktails from TheCocktailDB.
    Iterates through letters a-z, storing cocktail details.
    Returns the number of new cocktails added.
    """
    letter = get_current_letter(conn)
    added = 0

    while letter <= 'z' and added < BATCH_SIZE:
        resp = requests.get(f"{API_BASE}/search.php?f={letter}")
        data = resp.json()
        drinks = data.get("drinks") or []

        for drink in drinks:
            if added >= BATCH_SIZE:
                break

            drink_id = int(drink["idDrink"])
            cur = conn.execute("SELECT 1 FROM cocktails WHERE id = ?", (drink_id,))
            if cur.fetchone():
                continue

            is_alcoholic = 1 if drink.get("strAlcoholic") == "Alcoholic" else 0
            instructions = drink.get("strInstructions") or ""

            conn.execute(
                "INSERT INTO cocktails (id, name, category, glass, is_alcoholic, instructions) VALUES (?, ?, ?, ?, ?, ?)",
                (drink_id, drink["strDrink"], drink.get("strCategory"), drink.get("strGlass"), is_alcoholic, instructions[:500])
            )
            added += 1

        letter = chr(ord(letter) + 1)
        save_progress(conn, letter)

    conn.commit()
    return added


def get_cocktail_count(conn):
    """Returns total number of cocktails in database."""
    cur = conn.execute("SELECT COUNT(*) FROM cocktails")
    return cur.fetchone()[0]


def fetch_cocktails():
    """Main entry point. Fetches one batch of cocktails and returns count added."""
    conn = get_connection()
    added = fetch_cocktails_batch(conn)
    total = get_cocktail_count(conn)
    conn.close()
    print(f"Cocktails: Added {added} new cocktails. Total: {total}")
    return added, total


if __name__ == "__main__":
    fetch_cocktails()
