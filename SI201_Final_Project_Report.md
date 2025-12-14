# SI 201 Final Project Report
## Food & Drinks Analysis

---

## Team Information

**Group Name:** [FILL IN]

**Team Members:**

| Name | Email |
|------|-------|
| [FILL IN] | [FILL IN]@umich.edu |
| [FILL IN] | [FILL IN]@umich.edu |
| [FILL IN] | [FILL IN]@umich.edu |

---

## 1. Project Goals

### Original Goals

Our team planned to create a data analysis project that would:

- **APIs to use:**
  - TheMealDB API (https://www.themealdb.com/api.php) - to gather meal/recipe data
  - TheCocktailDB API (https://www.thecocktaildb.com/api.php) - to gather cocktail/drink data
  - Open Food Facts API (https://world.openfoodfacts.org) - to gather nutritional product data
  - Open Brewery DB API (https://api.openbrewerydb.org) - to gather brewery data (BONUS API)

- **Data to collect:**
  - From TheMealDB: Meal names, categories, cuisine areas, and cooking instructions (100+ meals)
  - From TheCocktailDB: Cocktail names, categories, glass types, alcoholic status, and instructions (100+ cocktails)
  - From Open Food Facts: Product names, brands, nutrition grades (A-E), and calorie information (100+ products)
  - From Open Brewery DB: Brewery names, types, locations, and contact information (100+ breweries)

- **Analysis goals:**
  - Calculate the distribution of meals across different food categories
  - Analyze the ratio of alcoholic vs non-alcoholic cocktails
  - Examine the distribution of products by nutrition grade and correlate with calorie content
  - Analyze brewery distribution by type and geographic location

### Achieved Goals

All original goals were successfully achieved, plus bonus API and visualizations:

- **APIs accessed:** All four APIs were successfully integrated
  - TheMealDB: Retrieved meal data with category relationships
  - TheCocktailDB: Retrieved cocktail data with alcohol classification
  - Open Food Facts: Retrieved product data with nutrition grades
  - Open Brewery DB (BONUS): Retrieved brewery data with type classifications

- **Data collected:**
  - Meals: 200 items across 14 categories
  - Cocktails: 200 items (172 alcoholic, 28 non-alcoholic)
  - Products: 175 items with nutrition grades A through E
  - Breweries (BONUS): 125 items across 9 brewery types

- **Database structure:**
  - Created normalized tables with foreign key relationships:
    - `meals` → `meal_categories` (category_id)
    - `breweries` → `brewery_types` (type_id)
  - Implemented progress tracking to resume data collection across multiple runs

- **Visualizations created (3 required + 2 bonus):**
  - Horizontal bar chart showing meals by category
  - Donut chart showing alcoholic vs non-alcoholic cocktail distribution
  - Grouped bar chart comparing product counts and average calories by nutrition grade
  - (BONUS) Horizontal bar chart showing breweries by type
  - (BONUS) Bar chart showing top 15 states by brewery count

---

## 2. Problems Faced

During the development of this project, our team encountered several challenges:

### API-Related Issues

1. **Rate Limiting and Response Times:** The Open Food Facts API occasionally had slow response times, requiring us to implement timeout handling (30 seconds) to prevent the program from hanging indefinitely.

2. **Inconsistent Data Quality:** Some API responses contained missing or null fields. For example, not all products from Open Food Facts had nutrition grades or calorie information, requiring null checks and data validation before inserting into the database.

3. **API Search Limitations:** TheMealDB and TheCocktailDB only allow searching by first letter, not pagination. This required implementing a letter-by-letter iteration strategy (a-z) to collect sufficient data.

### Database Challenges

4. **Avoiding Duplicate Data:** Ensuring no duplicate entries when running the data collection script multiple times required implementing checks using `SELECT` queries before `INSERT` and using `INSERT OR IGNORE` statements.

5. **Foreign Key Design:** Designing the relationship between meals and categories required fetching category data first, then mapping category names to integer IDs for proper normalization.

### Visualization Challenges

6. **Dual-Axis Chart Complexity:** Creating the products visualization with two different Y-axes (product count and average calories) required learning matplotlib's `twinx()` function and coordinating colors/legends between the two axes.

7. **Chart Readability:** Initial visualizations had overlapping labels and unclear formatting. We had to adjust figure sizes, add value labels, and customize colors to make the charts more readable.

---

## 3. Calculations from Database

The following calculations were performed by selecting data from the database:

```
============================================================
FOOD & DRINKS ANALYSIS - CALCULATION RESULTS
============================================================

1. MEALS BY CATEGORY (using JOIN with meal_categories)
----------------------------------------
   Dessert: 43 meals
   Vegetarian: 28 meals
   Chicken: 23 meals
   Beef: 22 meals
   Side: 18 meals
   Seafood: 18 meals
   Lamb: 16 meals
   Pork: 11 meals
   Miscellaneous: 5 meals
   Breakfast: 5 meals
   Vegan: 4 meals
   Pasta: 3 meals
   Starter: 2 meals
   Goat: 2 meals

   Total categories: 14
   Total meals: 200

2. COCKTAILS BY ALCOHOLIC STATUS
----------------------------------------
   Alcoholic: 172 cocktails
   Non-Alcoholic: 28 cocktails

   Percentage alcoholic: 86.0%

3. PRODUCTS BY NUTRITION GRADE
----------------------------------------
   Grade A: 55 products
   Grade B: 32 products
   Grade C: 31 products
   Grade D: 31 products
   Grade E: 12 products

   Total graded products: 161

4. AVERAGE CALORIES BY NUTRITION GRADE
----------------------------------------
   Grade A: 276.1 kcal/100g
   Grade B: 278.5 kcal/100g
   Grade C: 308.4 kcal/100g
   Grade D: 372.5 kcal/100g
   Grade E: 340.1 kcal/100g

5. BREWERIES BY TYPE (using JOIN with brewery_types)
----------------------------------------
   Micro: 71 breweries
   Brewpub: 30 breweries
   Large: 8 breweries
   Planning: 4 breweries
   Closed: 4 breweries
   Contract: 3 breweries
   Regional: 2 breweries
   Proprietor: 2 breweries
   Taproom: 1 breweries

   Total types: 9
   Total breweries: 125

6. TOP 15 STATES BY BREWERY COUNT
----------------------------------------
   California: 12 breweries
   Washington: 8 breweries
   Colorado: 8 breweries
   Oregon: 7 breweries
   North Carolina: 6 breweries
   New York: 6 breweries
   Missouri: 6 breweries
   Pennsylvania: 5 breweries
   Florida: 5 breweries
   Texas: 4 breweries

============================================================
```

---

## 4. Visualizations

### Visualization 1: Meals by Category
![Meals by Category](output/meals_by_category.png)

A horizontal bar chart showing the distribution of 200 meals across 14 food categories. Dessert is the most common category (43 meals), followed by Vegetarian (28) and Chicken (23).

### Visualization 2: Cocktails by Alcoholic Status
![Cocktails by Alcohol Status](output/cocktails_by_alcohol.png)

A donut chart displaying the ratio of alcoholic to non-alcoholic cocktails. 86% of the collected cocktails are alcoholic, while 14% are non-alcoholic.

### Visualization 3: Products by Nutrition Grade
![Products by Nutrition Grade](output/products_by_grade.png)

A grouped bar chart with dual Y-axes showing both the count of products and average calories per nutrition grade (A-E). The chart reveals that products with better nutrition grades (A, B) tend to have lower average calories than those with worse grades (C, D).

### Visualization 4 (BONUS): Breweries by Type
![Breweries by Type](output/breweries_by_type.png)

A horizontal bar chart showing the distribution of 125 breweries across 9 brewery types. Micro breweries are the most common (71), followed by Brewpubs (30) and Large breweries (8).

### Visualization 5 (BONUS): Top States by Brewery Count
![Breweries by State](output/breweries_by_state.png)

A bar chart showing the top 15 states by brewery count. California leads with 12 breweries, followed by Washington and Colorado (8 each).

---

## 5. Instructions for Running the Code

### Prerequisites

- Python 3.9 or higher
- Internet connection (for API access)

### Setup

1. **Clone or download the project files**

2. **Install dependencies using uv (recommended):**
   ```bash
   uv sync
   ```

   Or using pip:
   ```bash
   pip install requests matplotlib
   ```

### Running the Program

1. **Run the main script:**
   ```bash
   uv run python main.py
   ```

   Or without uv:
   ```bash
   python main.py
   ```

2. **What happens:**
   - The program creates `data/` and `output/` directories if they don't exist
   - Fetches data from all 4 APIs (25 items per batch) until 100+ items are collected from each
   - Progress is saved, so you can stop and resume without losing data
   - After data collection, calculations are performed and visualizations are generated

3. **Output files:**
   - `data/food_drinks.db` - SQLite database with all collected data
   - `output/calculations.txt` - Text file with all calculation results
   - `output/meals_by_category.png` - Meals visualization
   - `output/cocktails_by_alcohol.png` - Cocktails visualization
   - `output/products_by_grade.png` - Products visualization
   - `output/breweries_by_type.png` - Breweries by type visualization (BONUS)
   - `output/breweries_by_state.png` - Breweries by state visualization (BONUS)

### Running Individual Components

To fetch data from a specific API only:
```bash
uv run python src/fetch_meals.py
uv run python src/fetch_cocktails.py
uv run python src/fetch_products.py
uv run python src/fetch_breweries.py
```

To run only the data processing and visualization:
```bash
uv run python src/process_data.py
```

---

## 6. Function Diagram

### File: main.py

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `ensure_directories()` | None | Creates `data/` and `output/` directories | [FILL IN] |
| `fetch_all_data()` | None | Coordinates fetching from all 4 APIs until 100+ items each | [FILL IN] |
| `main()` | None | Entry point - runs entire pipeline | [FILL IN] |

### File: src/fetch_meals.py

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `get_connection()` | None | SQLite connection, creates tables if needed | [FILL IN] |
| `fetch_categories(conn)` | Database connection | Fetches and stores meal categories | [FILL IN] |
| `get_category_id(conn, category_name)` | Connection, category name | Integer category ID | [FILL IN] |
| `get_current_letter(conn)` | Database connection | Current letter for iteration (a-z) | [FILL IN] |
| `save_progress(conn, letter)` | Connection, letter | Saves progress to database | [FILL IN] |
| `fetch_meals_batch(conn)` | Database connection | Number of new meals added (max 25) | [FILL IN] |
| `get_meal_count(conn)` | Database connection | Total meal count in database | [FILL IN] |
| `fetch_meals()` | None | Tuple: (items added, total count) | [FILL IN] |

### File: src/fetch_cocktails.py

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `get_connection()` | None | SQLite connection, creates tables if needed | [FILL IN] |
| `get_current_letter(conn)` | Database connection | Current letter for iteration (a-z) | [FILL IN] |
| `save_progress(conn, letter)` | Connection, letter | Saves progress to database | [FILL IN] |
| `fetch_cocktails_batch(conn)` | Database connection | Number of new cocktails added (max 25) | [FILL IN] |
| `get_cocktail_count(conn)` | Database connection | Total cocktail count in database | [FILL IN] |
| `fetch_cocktails()` | None | Tuple: (items added, total count) | [FILL IN] |

### File: src/fetch_products.py

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `get_connection()` | None | SQLite connection, creates tables if needed | [FILL IN] |
| `get_current_page(conn)` | Database connection | Current page number for pagination | [FILL IN] |
| `save_progress(conn, page)` | Connection, page number | Saves progress to database | [FILL IN] |
| `fetch_products_batch(conn)` | Database connection | Number of new products added (max 25) | [FILL IN] |
| `get_product_count(conn)` | Database connection | Total product count in database | [FILL IN] |
| `fetch_products()` | None | Tuple: (items added, total count) | [FILL IN] |

### File: src/fetch_breweries.py (BONUS API)

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `get_connection()` | None | SQLite connection, creates tables if needed | [FILL IN] |
| `get_or_create_type(conn, type_name)` | Connection, type name | Integer type ID | [FILL IN] |
| `get_current_page(conn)` | Database connection | Current page number for pagination | [FILL IN] |
| `save_progress(conn, page)` | Connection, page number | Saves progress to database | [FILL IN] |
| `fetch_breweries_batch(conn)` | Database connection | Number of new breweries added (max 25) | [FILL IN] |
| `get_brewery_count(conn)` | Database connection | Total brewery count in database | [FILL IN] |
| `fetch_breweries()` | None | Tuple: (items added, total count) | [FILL IN] |

### File: src/process_data.py

| Function | Input | Output | Responsible |
|----------|-------|--------|-------------|
| `get_connection()` | None | SQLite connection | [FILL IN] |
| `calculate_meals_by_category(conn)` | Database connection | List of (category, count) tuples | [FILL IN] |
| `calculate_cocktails_by_alcohol(conn)` | Database connection | Dict with alcoholic/non-alcoholic counts | [FILL IN] |
| `calculate_products_by_grade(conn)` | Database connection | List of (grade, count) tuples | [FILL IN] |
| `calculate_avg_calories_by_grade(conn)` | Database connection | List of (grade, avg_kcal) tuples | [FILL IN] |
| `calculate_breweries_by_type(conn)` | Database connection | List of (type, count) tuples (BONUS) | [FILL IN] |
| `calculate_breweries_by_state(conn)` | Database connection | List of (state, count) tuples (BONUS) | [FILL IN] |
| `write_calculations_to_file(...)` | Calculation results | Writes to output/calculations.txt | [FILL IN] |
| `create_meals_visualization(...)` | Meals by category data | Saves meals_by_category.png | [FILL IN] |
| `create_cocktails_visualization(...)` | Cocktails by alcohol data | Saves cocktails_by_alcohol.png | [FILL IN] |
| `create_products_visualization(...)` | Products data | Saves products_by_grade.png | [FILL IN] |
| `create_breweries_by_type_visualization(...)` | Breweries by type data | Saves breweries_by_type.png (BONUS) | [FILL IN] |
| `create_breweries_by_state_visualization(...)` | Breweries by state data | Saves breweries_by_state.png (BONUS) | [FILL IN] |
| `process_data()` | None | Runs all calculations and visualizations | [FILL IN] |

---

## 7. Resource Documentation

| Date | Issue Description | Location of Resource | Result |
|------|-------------------|---------------------|--------|
| [FILL IN] | Understanding TheMealDB API endpoints and search methods | https://www.themealdb.com/api.php | Yes - learned to use search by first letter endpoint |
| [FILL IN] | Understanding TheCocktailDB API structure | https://www.thecocktaildb.com/api.php | Yes - found similar structure to MealDB |
| [FILL IN] | Learning Open Food Facts API search parameters | https://openfoodfacts.github.io/openfoodfacts-server/api/ | Yes - understood pagination and search parameters |
| [FILL IN] | Learning Open Brewery DB API structure | https://api.openbrewerydb.org | Yes - understood pagination with per_page and page params |
| [FILL IN] | How to create foreign key relationships in SQLite | https://www.google.com | Yes - used FOREIGN KEY constraint syntax |
| [FILL IN] | Python requests library timeout handling | https://www.google.com | Yes - added timeout=30 parameter |
| [FILL IN] | Creating horizontal bar charts in matplotlib | https://www.google.com | Yes - used barh() function |
| [FILL IN] | Creating donut charts in matplotlib | https://www.google.com | Yes - used pie() with wedgeprops width parameter |
| [FILL IN] | Creating dual Y-axis charts with twinx() | https://www.google.com | Yes - successfully created grouped bar chart |
| [FILL IN] | Debugging SQL JOIN queries | Claude AI | Yes - helped fix category_id mapping |
| [FILL IN] | Code structure and best practices | Claude AI | Yes - organized code into separate modules |
| [FILL IN] | Implementing progress tracking for API fetching | Claude AI | Yes - designed fetch_progress table |
| [FILL IN] | Finding free public APIs without authentication | https://mixedanalytics.com/blog/list-actually-free-open-no-auth-needed-apis/ | Yes - found Open Brewery DB as bonus API |

---

## 8. Database Schema

```sql
-- Meal categories (normalized table)
CREATE TABLE meal_categories (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE,
    description TEXT
);

-- Meals with foreign key to categories
CREATE TABLE meals (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category_id INTEGER,
    area TEXT,
    instructions TEXT,
    FOREIGN KEY (category_id) REFERENCES meal_categories(id)
);

-- Cocktails
CREATE TABLE cocktails (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    glass TEXT,
    is_alcoholic INTEGER,
    instructions TEXT
);

-- Food products
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    barcode TEXT UNIQUE,
    name TEXT,
    brand TEXT,
    categories TEXT,
    nutrition_grade TEXT,
    energy_kcal REAL
);

-- Brewery types (normalized table - BONUS)
CREATE TABLE brewery_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE
);

-- Breweries with foreign key to types (BONUS)
CREATE TABLE breweries (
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
);

-- Progress tracking tables
CREATE TABLE fetch_progress (
    api TEXT PRIMARY KEY,
    current_letter TEXT
);

CREATE TABLE products_progress (
    id INTEGER PRIMARY KEY,
    current_page INTEGER
);

CREATE TABLE brewery_progress (
    id INTEGER PRIMARY KEY,
    current_page INTEGER
);
```

---