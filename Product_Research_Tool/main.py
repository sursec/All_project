
import csv
import sqlite3
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
DATABASE_NAME = "products.db"
MAX_PAGES = 3
REQUEST_DELAY = 1 


def connect_database():
   
    return sqlite3.connect(DATABASE_NAME)


def create_table():
   
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            availability TEXT,
            product_url TEXT UNIQUE NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def insert_product(name, price, availability, product_url):
   
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO products
        (name, price, availability, product_url)
        VALUES (?, ?, ?, ?)
    """, (name, price, availability, product_url))

    was_inserted = cursor.rowcount == 1
    connection.commit()
    connection.close()
    return was_inserted


def get_all_products():
   
    connection = connect_database()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT id, name, price, availability, product_url
        FROM products
        ORDER BY id
    """)
    products = cursor.fetchall()
    connection.close()
    return products


def update_product_price(product_id, new_price):
   
    connection = connect_database()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE products SET price = ? WHERE id = ?",
        (new_price, product_id)
    )
    connection.commit()
    updated = cursor.rowcount
    connection.close()
    return updated


def delete_product(product_id):
    
    connection = connect_database()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    connection.commit()
    deleted = cursor.rowcount
    connection.close()
    return deleted




def scrape_products():
   
    print("\nStarting scraper...")
    total_inserted = 0

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; StudentProductResearchTool/1.0)"
    }

    for page_number in range(1, MAX_PAGES + 1):
        if page_number == 1:
            page_url = BASE_URL
        else:
            page_url = urljoin(BASE_URL, f"catalogue/page-{page_number}.html")

        print(f"\nReading page {page_number}: {page_url}")

        try:
            response = requests.get(page_url, headers=headers, timeout=15)
            response.raise_for_status()
        except requests.RequestException as error:
            print(f"Could not download page {page_number}: {error}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        book_cards = soup.select("article.product_pod")

        if not book_cards:
            print("No products found on this page.")
            continue

        for book in book_cards:
            try:
                title_tag = book.select_one("h3 a")
                price_tag = book.select_one(".price_color")
                availability_tag = book.select_one(".availability")

                if not title_tag or not price_tag or not availability_tag:
                    print("Skipped one product because some information was missing.")
                    continue

                name = title_tag.get("title", title_tag.get_text(strip=True))
                price_text = price_tag.get_text(strip=True)
                price = float(price_text.replace("£", "").replace("Â", "").strip())
                availability = " ".join(availability_tag.get_text(" ", strip=True).split())

                relative_url = title_tag.get("href")
                product_url = urljoin(page_url, relative_url)

                if insert_product(name, price, availability, product_url):
                    total_inserted += 1

            except (ValueError, TypeError, AttributeError) as error:
                print(f"Skipped a product due to a data error: {error}")

        # Wait before requesting the next page.
        if page_number < MAX_PAGES:
            time.sleep(REQUEST_DELAY)

    print(f"\nScraping finished. New products saved: {total_inserted}")
    print("Already-saved duplicate products were ignored.")




def search_by_name():
    keyword = input("Enter product name to search: ").strip()

    connection = connect_database()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT id, name, price, availability
        FROM products
        WHERE name LIKE ?
        ORDER BY name
    """, (f"%{keyword}%",))
    results = cursor.fetchall()
    connection.close()

    print_products(results)


def filter_by_price():
    try:
        minimum = float(input("Minimum price (£): "))
        maximum = float(input("Maximum price (£): "))
        if minimum > maximum:
            print("Minimum price cannot be greater than maximum price.")
            return
    except ValueError:
        print("Please enter valid numbers.")
        return

    connection = connect_database()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT id, name, price, availability
        FROM products
        WHERE price BETWEEN ? AND ?
        ORDER BY price
    """, (minimum, maximum))
    results = cursor.fetchall()
    connection.close()

    print_products(results)


def show_price_statistics():
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, price
        FROM products
        ORDER BY price ASC
        LIMIT 1
    """)
    cheapest = cursor.fetchone()

    cursor.execute("""
        SELECT name, price
        FROM products
        ORDER BY price DESC
        LIMIT 1
    """)
    expensive = cursor.fetchone()

    cursor.execute("SELECT AVG(price), COUNT(*) FROM products")
    average, total = cursor.fetchone()

    connection.close()

    print("\n--- PRICE REPORT ---")
    if total == 0:
        print("No products in database. Scrape products first.")
        return

    print(f"Total products: {total}")
    print(f"Cheapest: {cheapest[0]} - £{cheapest[1]:.2f}")
    print(f"Most expensive: {expensive[0]} - £{expensive[1]:.2f}")
    print(f"Average price: £{average:.2f}")



def print_products(products):
    if not products:
        print("\nNo products found.")
        return

    print("\n" + "-" * 75)
    for product in products:
        # Search/filter results contain four columns.
        if len(product) == 4:
            product_id, name, price, availability = product
            print(f"ID: {product_id} | {name}")
            print(f"Price: £{price:.2f} | Availability: {availability}")
            print("-" * 75)
        else:
            product_id, name, price, availability, product_url = product
            print(f"ID: {product_id} | {name}")
            print(f"Price: £{price:.2f} | Availability: {availability}")
            print(f"URL: {product_url}")
            print("-" * 75)


def export_to_csv():
    products = get_all_products()

    if not products:
        print("No products to export. Scrape products first.")
        return

    file_name = "products_export.csv"
    with open(file_name, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["ID", "Name", "Price", "Availability", "Product URL"])
        writer.writerows(products)

    print(f"CSV file created: {file_name}")



def main():
    create_table()

    while True:
        print("\n========== PRODUCT RESEARCH TOOL ==========")
        print("1. Scrape products from website")
        print("2. Show all products")
        print("3. Search product by name")
        print("4. Filter products by price")
        print("5. Update product price")
        print("6. Delete a product")
        print("7. Show cheapest, most expensive and average price")
        print("8. Export products to CSV")
        print("9. Exit")

        choice = input("Enter your choice (1-9): ").strip()

        if choice == "1":
            scrape_products()

        elif choice == "2":
            print_products(get_all_products())

        elif choice == "3":
            search_by_name()

        elif choice == "4":
            filter_by_price()

        elif choice == "5":
            try:
                product_id = int(input("Enter product ID: "))
                new_price = float(input("Enter new price (£): "))
                if new_price < 0:
                    print("Price cannot be negative.")
                    continue
                if update_product_price(product_id, new_price):
                    print("Product price updated successfully.")
                else:
                    print("Product ID not found.")
            except ValueError:
                print("Please enter a valid ID and price.")

        elif choice == "6":
            try:
                product_id = int(input("Enter product ID to delete: "))
                if delete_product(product_id):
                    print("Product deleted successfully.")
                else:
                    print("Product ID not found.")
            except ValueError:
                print("Please enter a valid product ID.")

        elif choice == "7":
            show_price_statistics()

        elif choice == "8":
            export_to_csv()

        elif choice == "9":
            print("Thank you for using Product Research Tool!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
