"""
Process data from the database: perform calculations using JOINs and create visualizations.
This file is separate from data gathering as required.
"""

import sqlite3
import matplotlib.pyplot as plt

DB_PATH = "data/food_drinks.db"
OUTPUT_DIR = "output"


def get_connection():
    """Returns a database connection."""
    return sqlite3.connect(DB_PATH)


def calculate_meals_by_category(conn):
    """
    Calculates the count of meals per category using a JOIN.
    Returns list of (category_name, count) tuples.
    """
    query = """
        SELECT mc.name, COUNT(m.id) as meal_count
        FROM meals m
        JOIN meal_categories mc ON m.category_id = mc.id
        GROUP BY mc.name
        ORDER BY meal_count DESC
    """
    cur = conn.execute(query)
    return cur.fetchall()


def calculate_cocktails_by_alcohol(conn):
    """
    Calculates the count of alcoholic vs non-alcoholic cocktails.
    Returns dict with counts.
    """
    query = """
        SELECT
            SUM(CASE WHEN is_alcoholic = 1 THEN 1 ELSE 0 END) as alcoholic,
            SUM(CASE WHEN is_alcoholic = 0 THEN 1 ELSE 0 END) as non_alcoholic
        FROM cocktails
    """
    cur = conn.execute(query)
    row = cur.fetchone()
    return {"Alcoholic": row[0] or 0, "Non-Alcoholic": row[1] or 0}


def calculate_products_by_grade(conn):
    """
    Calculates the count of products per nutrition grade (A-E).
    Returns list of (grade, count) tuples.
    """
    query = """
        SELECT nutrition_grade, COUNT(*) as count
        FROM products
        WHERE nutrition_grade IN ('a', 'b', 'c', 'd', 'e')
        GROUP BY nutrition_grade
        ORDER BY nutrition_grade
    """
    cur = conn.execute(query)
    return cur.fetchall()


def calculate_avg_calories_by_grade(conn):
    """
    Calculates average calories per nutrition grade.
    Returns list of (grade, avg_kcal) tuples.
    """
    query = """
        SELECT nutrition_grade, AVG(energy_kcal) as avg_kcal
        FROM products
        WHERE nutrition_grade IN ('a', 'b', 'c', 'd', 'e')
          AND energy_kcal IS NOT NULL
        GROUP BY nutrition_grade
        ORDER BY nutrition_grade
    """
    cur = conn.execute(query)
    return cur.fetchall()


def calculate_breweries_by_type(conn):
    """
    Calculates count of breweries per type using JOIN.
    Returns list of (type_name, count) tuples.
    """
    query = """
        SELECT bt.name, COUNT(b.id) as brewery_count
        FROM breweries b
        JOIN brewery_types bt ON b.type_id = bt.id
        GROUP BY bt.name
        ORDER BY brewery_count DESC
    """
    cur = conn.execute(query)
    return cur.fetchall()


def calculate_breweries_by_state(conn):
    """
    Calculates count of breweries per state (top 15).
    Returns list of (state, count) tuples.
    """
    query = """
        SELECT state, COUNT(*) as count
        FROM breweries
        WHERE state IS NOT NULL AND state != ''
        GROUP BY state
        ORDER BY count DESC
        LIMIT 15
    """
    cur = conn.execute(query)
    return cur.fetchall()


def calculate_breweries_with_websites(conn):
    """
    Calculates count of breweries with vs without websites by type.
    Returns list of (type_name, with_website, without_website) tuples.
    """
    query = """
        SELECT bt.name,
               SUM(CASE WHEN b.website_url IS NOT NULL AND b.website_url != '' THEN 1 ELSE 0 END) as with_website,
               SUM(CASE WHEN b.website_url IS NULL OR b.website_url = '' THEN 1 ELSE 0 END) as without_website
        FROM breweries b
        JOIN brewery_types bt ON b.type_id = bt.id
        GROUP BY bt.name
        ORDER BY (with_website + without_website) DESC
    """
    cur = conn.execute(query)
    return cur.fetchall()


def write_calculations_to_file(meals_by_cat, cocktails_by_alcohol, products_by_grade, avg_calories,
                               breweries_by_type=None, breweries_by_state=None):
    """Writes all calculations to a text file."""
    with open(f"{OUTPUT_DIR}/calculations.txt", "w") as f:
        f.write("=" * 60 + "\n")
        f.write("FOOD & DRINKS ANALYSIS - CALCULATION RESULTS\n")
        f.write("=" * 60 + "\n\n")

        f.write("1. MEALS BY CATEGORY (using JOIN with meal_categories)\n")
        f.write("-" * 40 + "\n")
        for category, count in meals_by_cat:
            f.write(f"   {category}: {count} meals\n")
        f.write(f"\n   Total categories: {len(meals_by_cat)}\n")
        f.write(f"   Total meals: {sum(c for _, c in meals_by_cat)}\n\n")

        f.write("2. COCKTAILS BY ALCOHOLIC STATUS\n")
        f.write("-" * 40 + "\n")
        for status, count in cocktails_by_alcohol.items():
            f.write(f"   {status}: {count} cocktails\n")
        total_cocktails = sum(cocktails_by_alcohol.values())
        if total_cocktails > 0:
            pct = cocktails_by_alcohol["Alcoholic"] / total_cocktails * 100
            f.write(f"\n   Percentage alcoholic: {pct:.1f}%\n\n")

        f.write("3. PRODUCTS BY NUTRITION GRADE\n")
        f.write("-" * 40 + "\n")
        for grade, count in products_by_grade:
            f.write(f"   Grade {grade.upper()}: {count} products\n")
        f.write(f"\n   Total graded products: {sum(c for _, c in products_by_grade)}\n\n")

        f.write("4. AVERAGE CALORIES BY NUTRITION GRADE\n")
        f.write("-" * 40 + "\n")
        for grade, avg in avg_calories:
            f.write(f"   Grade {grade.upper()}: {avg:.1f} kcal/100g\n")

        if breweries_by_type:
            f.write("\n\n5. BREWERIES BY TYPE (using JOIN with brewery_types)\n")
            f.write("-" * 40 + "\n")
            for btype, count in breweries_by_type:
                f.write(f"   {btype.title()}: {count} breweries\n")
            f.write(f"\n   Total types: {len(breweries_by_type)}\n")
            f.write(f"   Total breweries: {sum(c for _, c in breweries_by_type)}\n")

        if breweries_by_state:
            f.write("\n\n6. TOP 15 STATES BY BREWERY COUNT\n")
            f.write("-" * 40 + "\n")
            for state, count in breweries_by_state:
                f.write(f"   {state}: {count} breweries\n")

        f.write("\n" + "=" * 60 + "\n")

    print(f"Calculations written to {OUTPUT_DIR}/calculations.txt")


def create_meals_visualization(meals_by_cat):
    """Creates a horizontal bar chart of meals by category with custom colors."""
    if not meals_by_cat:
        print("No meal data to visualize")
        return

    categories = [cat for cat, _ in meals_by_cat]
    counts = [count for _, count in meals_by_cat]

    colors = plt.cm.Oranges([0.3 + 0.5 * i / len(categories) for i in range(len(categories))])

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(categories, counts, color=colors, edgecolor='darkgray')

    ax.set_xlabel("Number of Meals", fontsize=12)
    ax.set_ylabel("Category", fontsize=12)
    ax.set_title("Meals by Category (TheMealDB)", fontsize=14, fontweight='bold')
    ax.invert_yaxis()

    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                str(count), va='center', fontsize=9)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/meals_by_category.png", dpi=150)
    plt.close()
    print(f"Saved: {OUTPUT_DIR}/meals_by_category.png")


def create_cocktails_visualization(cocktails_by_alcohol):
    """Creates a donut chart of cocktails by alcoholic status."""
    labels = list(cocktails_by_alcohol.keys())
    sizes = list(cocktails_by_alcohol.values())

    if sum(sizes) == 0:
        print("No cocktail data to visualize")
        return

    colors = ['#e74c3c', '#3498db']

    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct='%1.1f%%',
        colors=colors, startangle=90,
        wedgeprops={'width': 0.6, 'edgecolor': 'white'},
        textprops={'fontsize': 12}
    )

    centre_circle = plt.Circle((0, 0), 0.35, fc='white')
    ax.add_patch(centre_circle)

    ax.set_title("Cocktails: Alcoholic vs Non-Alcoholic (TheCocktailDB)",
                 fontsize=14, fontweight='bold')

    total = sum(sizes)
    ax.text(0, 0, f'Total\n{total}', ha='center', va='center', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/cocktails_by_alcohol.png", dpi=150)
    plt.close()
    print(f"Saved: {OUTPUT_DIR}/cocktails_by_alcohol.png")


def create_products_visualization(products_by_grade, avg_calories):
    """Creates a grouped bar chart showing product count and avg calories by grade."""
    if not products_by_grade:
        print("No product data to visualize")
        return

    grades = [g.upper() for g, _ in products_by_grade]
    counts = [c for _, c in products_by_grade]

    cal_dict = {g: cal for g, cal in avg_calories}
    calories = [cal_dict.get(g.lower(), 0) for g in grades]

    fig, ax1 = plt.subplots(figsize=(10, 6))

    x = range(len(grades))
    width = 0.35

    bars1 = ax1.bar([i - width/2 for i in x], counts, width,
                    label='Product Count', color='#2ecc71', edgecolor='darkgray')
    ax1.set_xlabel("Nutrition Grade", fontsize=12)
    ax1.set_ylabel("Number of Products", fontsize=12, color='#2ecc71')
    ax1.tick_params(axis='y', labelcolor='#2ecc71')

    ax2 = ax1.twinx()
    bars2 = ax2.bar([i + width/2 for i in x], calories, width,
                    label='Avg Calories', color='#e67e22', edgecolor='darkgray')
    ax2.set_ylabel("Average Calories (kcal/100g)", fontsize=12, color='#e67e22')
    ax2.tick_params(axis='y', labelcolor='#e67e22')

    ax1.set_xticks(x)
    ax1.set_xticklabels(grades)
    ax1.set_title("Products by Nutrition Grade (Open Food Facts)",
                  fontsize=14, fontweight='bold')

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/products_by_grade.png", dpi=150)
    plt.close()
    print(f"Saved: {OUTPUT_DIR}/products_by_grade.png")


def create_breweries_by_type_visualization(breweries_by_type):
    """Creates a horizontal bar chart of breweries by type with custom colors."""
    if not breweries_by_type:
        print("No brewery type data to visualize")
        return

    types = [t.title() for t, _ in breweries_by_type]
    counts = [c for _, c in breweries_by_type]

    colors = plt.cm.Blues([0.3 + 0.6 * i / len(types) for i in range(len(types))])

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(types, counts, color=colors, edgecolor='darkgray')

    ax.set_xlabel("Number of Breweries", fontsize=12)
    ax.set_ylabel("Brewery Type", fontsize=12)
    ax.set_title("Breweries by Type (Open Brewery DB)", fontsize=14, fontweight='bold')
    ax.invert_yaxis()

    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                str(count), va='center', fontsize=9)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/breweries_by_type.png", dpi=150)
    plt.close()
    print(f"Saved: {OUTPUT_DIR}/breweries_by_type.png")


def create_breweries_by_state_visualization(breweries_by_state):
    """Creates a bar chart of top 15 states by brewery count."""
    if not breweries_by_state:
        print("No brewery state data to visualize")
        return

    states = [s for s, _ in breweries_by_state]
    counts = [c for _, c in breweries_by_state]

    colors = plt.cm.Greens([0.3 + 0.5 * i / len(states) for i in range(len(states))])

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(states, counts, color=colors, edgecolor='darkgray')

    ax.set_xlabel("State", fontsize=12)
    ax.set_ylabel("Number of Breweries", fontsize=12)
    ax.set_title("Top 15 States by Brewery Count (Open Brewery DB)",
                 fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')

    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                str(count), ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/breweries_by_state.png", dpi=150)
    plt.close()
    print(f"Saved: {OUTPUT_DIR}/breweries_by_state.png")


def process_data():
    """Main entry point. Runs all calculations and creates visualizations."""
    conn = get_connection()

    print("\nCalculating statistics...")
    meals_by_cat = calculate_meals_by_category(conn)
    cocktails_by_alcohol = calculate_cocktails_by_alcohol(conn)
    products_by_grade = calculate_products_by_grade(conn)
    avg_calories = calculate_avg_calories_by_grade(conn)

    breweries_by_type = calculate_breweries_by_type(conn)
    breweries_by_state = calculate_breweries_by_state(conn)

    print("\nWriting calculations to file...")
    write_calculations_to_file(meals_by_cat, cocktails_by_alcohol, products_by_grade, avg_calories,
                               breweries_by_type, breweries_by_state)

    print("\nCreating visualizations...")
    create_meals_visualization(meals_by_cat)
    create_cocktails_visualization(cocktails_by_alcohol)
    create_products_visualization(products_by_grade, avg_calories)

    create_breweries_by_type_visualization(breweries_by_type)
    create_breweries_by_state_visualization(breweries_by_state)

    conn.close()
    print("\nProcessing complete!")


if __name__ == "__main__":
    process_data()
