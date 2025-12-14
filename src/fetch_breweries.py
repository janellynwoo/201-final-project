"""
Fetch brewery data from Open Brewery DB API.
Stores breweries and brewery types in the database with a shared integer key.
"""

import sqlite3
import requests

DB_PATH = "data/food_drinks.db"
API_BASE = "https://api.openbrewerydb.org/v1"
BATCH_SIZE = 25


def get_connection():
    """Returns a database connection and creates tables if needed."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS brewery_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS breweries (
            id TEXT PRIMARY KEY,
            name TEXT,
            type_id INTEGER,
            city TEXT,
            state TEXT,
            country TEXT,
            postal_code TEXT,
            latitude REAL,
            longitude REAL,
            phone TEXT,
            website_url TEXT,
            FOREIGN KEY (type_id) REFERENCES brewery_types(id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS brewery_progress (
            id INTEGER PRIMARY KEY,
            current_page INTEGER
        )
    """)
    conn.commit()
    return conn


def get_or_create_type(conn, type_name):
    """Returns the type_id for a given brewery type, creating it if needed."""
    if not type_name:
        type_name = "unknown"

    cur = conn.execute("SELECT id FROM brewery_types WHERE name = ?", (type_name,))
    row = cur.fetchone()
    if row:
        return row[0]

    cur = conn.execute(
        "INSERT INTO brewery_types (name) VALUES (?)",
        (type_name,)
    )
    conn.commit()
    return cur.lastrowid


def get_current_page(conn):
    """Returns the current page number, or 1 if starting fresh."""
    cur = conn.execute("SELECT current_page FROM brewery_progress WHERE id = 1")
    row = cur.fetchone()
    return row[0] if row else 1


def save_progress(conn, page):
    """Saves the current page progress."""
    conn.execute(
        "INSERT OR REPLACE INTO brewery_progress (id, current_page) VALUES (1, ?)",
        (page,)
    )
    conn.commit()


def fetch_breweries_batch(conn):
    """
    Fetches up to 25 breweries from Open Brewery DB.
    Uses pagination to iterate through results.
    Returns the number of new breweries added.
    """
    page = get_current_page(conn)
    added = 0

    while added < BATCH_SIZE:
        url = f"{API_BASE}/breweries"
        params = {
            "per_page": BATCH_SIZE,
            "page": page
        }

        resp = requests.get(url, params=params, timeout=30)
        breweries = resp.json()

        if not breweries:
            break

        for brewery in breweries:
            if added >= BATCH_SIZE:
                break

            brewery_id = brewery.get("id")
            if not brewery_id:
                continue

            cur = conn.execute("SELECT 1 FROM breweries WHERE id = ?", (brewery_id,))
            if cur.fetchone():
                continue

            type_id = get_or_create_type(conn, brewery.get("brewery_type"))

            conn.execute(
                """INSERT INTO breweries
                   (id, name, type_id, city, state, country, postal_code,
                    latitude, longitude, phone, website_url)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    brewery_id,
                    brewery.get("name", "Unknown"),
                    type_id,
                    brewery.get("city"),
                    brewery.get("state"),
                    brewery.get("country"),
                    brewery.get("postal_code"),
                    brewery.get("latitude"),
                    brewery.get("longitude"),
                    brewery.get("phone"),
                    brewery.get("website_url")
                )
            )
            added += 1

        page += 1
        save_progress(conn, page)

        if added >= BATCH_SIZE or len(breweries) < BATCH_SIZE:
            break

    conn.commit()
    return added


def get_brewery_count(conn):
    """Returns total number of breweries in database."""
    cur = conn.execute("SELECT COUNT(*) FROM breweries")
    return cur.fetchone()[0]


def fetch_breweries():
    """Main entry point. Fetches one batch of breweries and returns count added."""
    conn = get_connection()
    added = fetch_breweries_batch(conn)
    total = get_brewery_count(conn)
    conn.close()
    print(f"Breweries: Added {added} new breweries. Total: {total}")
    return added, total


if __name__ == "__main__":
    fetch_breweries()
