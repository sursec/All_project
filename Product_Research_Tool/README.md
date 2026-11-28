# Product Research Tool


## 1. Project features

- Scrapes book name, price, availability, and product URL.
- Uses Books to Scrape, a practice website made for scraping.
- Visits up to 3 catalogue pages (normally up to 60 products).
- Saves products in SQLite (`products.db`).
- Prevents duplicates using a unique product URL.
- Supports viewing, searching, price filtering, updating, and deleting.
- Shows the cheapest, most expensive, and average price using SQL.
- Exports saved records to CSV.

## 2. Project files

- `main.py` - main program, scraper, menu, and database operations.
- `requirements.txt` - Python packages required by the project.
- `schema.sql` - SQL table creation script.
- `products.db` - created automatically when the program runs.
- `products_export.csv` - created when you choose CSV export.

## 3. Requirements

- Python 3.10 or newer
- Visual Studio Code
- Internet connection for scraping

## 4. Run in VS Code (Windows)

1. Extract the project ZIP file.
2. Open VS Code.
3. Select **File > Open Folder** and open `Product_Research_Tool`.
4. Open **Terminal > New Terminal**.
5. Install the required packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Run the project:

   ```bash
   python main.py
   ```

If `python` does not work on Windows, try:

```bash
py main.py
```

## 5. How to use

1. Choose `1` to scrape products. The program visits up to three pages.
2. Choose `2` to see saved products.
3. Choose `3` to search by product name.
4. Choose `4` to filter products between two prices.
5. Choose `5` to update a product price using its ID.
6. Choose `6` to delete a product using its ID.
7. Choose `7` to see cheapest, most expensive, and average prices.
8. Choose `8` to export the database records to `products_export.csv`.
9. Choose `9` to exit.

Run option 1 before using the search and report options.

## 6. Database table

The `products` table contains:

| Column | Meaning |
|---|---|
| id | Unique product ID (primary key) |
| name | Product name |
| price | Product price |
| availability | Availability text |
| product_url | Product page URL (unique) |

The database is created automatically. You can also create the table manually by running `schema.sql` with SQLite.

## 7. SQL examples

```sql
-- Read all products
SELECT * FROM products;

-- Search by name
SELECT * FROM products WHERE name LIKE '%Python%';

-- Filter by price
SELECT * FROM products WHERE price BETWEEN 10 AND 30;

-- Cheapest product
SELECT * FROM products ORDER BY price ASC LIMIT 1;

-- Most expensive product
SELECT * FROM products ORDER BY price DESC LIMIT 1;

-- Average price
SELECT AVG(price) FROM products;

-- Update a price
UPDATE products SET price = 25.00 WHERE id = 1;

-- Delete a product
DELETE FROM products WHERE id = 1;
```

## 8. Responsible scraping

- The target is Books to Scrape, a practice website.
- The program makes a small number of requests.
- It waits one second between page requests.
- It uses a request timeout and handles request failures.
- Do not use this code to bypass login, CAPTCHA, rate limits, or access restrictions.
