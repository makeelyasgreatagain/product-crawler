import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect("prices.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS prices (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              product_name TEXT,
              url TEXT,
              price TEXT,
              timestamp TEXT
              )
              """)
    conn.commit()
    return conn

def fetch_page(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.text
    else:
        print("Error fetching:", url)
        return None
    
def parse_product(html, url):
    soup = BeautifulSoup(html, "html.parser")

    name_tag = soup.find(attrs={"data-testid": "pdp-title"})
    name = name_tag.get_text(strip=True) if name_tag else "Unknown"


    price_tag = soup.find(attrs={"data-testid": "price-final"})
    price = price_tag.get_text(strip=True) if price_tag else "N/A"

    return {"name": name, "url": url, "price": price}

def save_to_db(conn, product):
    c = conn.cursor()
    c.execute("""
        INSERT INTO prices (product_name, url, price, timestamp)
        VALUES (?, ?, ?, ?)
        """, (product["name"], product["url"], product["price"], datetime.now().isoformat()))
    conn.commit()

def check_price_change(conn, product):
    c = conn.cursor()
    c.execute("""
        SELECT price FROM prices
        WHERE url = ?
        ORDER BY id DESC LIMIT 2
              """, (product["url"],))
    rows = c.fetchall()

    if len(rows) == 2:
        latest, previous = rows[0][0], rows[1][0]
        if latest != previous:
            print(f"💡 Price changed for {product['name']}: {previous} -> {latest}")
        else:
            print(f"No change for {product['name']}")
    else:
        print(f"First entry for {product['name']}")

def main():
    conn = init_db()

    product_urls = [
        "https://www.digikala.com/product/dkp-18498521/گوشی-موبایل-آنر-مدل-200-دو-سیم-کارت-ظرفیت-512-گیگابایت-و-رم-12-گیگابایت/",
        "https://www.digikala.com/product/dkp-19211543/%D9%87%D8%AF%D9%81%D9%88%D9%86-%D8%A8%D9%84%D9%88%D8%AA%D9%88%D8%AB%DB%8C-%DA%AF%D8%B1%D8%AF%D9%86%DB%8C-%D8%A7%D9%88%DB%8C-%D9%85%D8%AF%D9%84-a897bl/"
    ]

    for url in product_urls:
        html = fetch_page(url)
        if not html:
            continue

        product = parse_product(html, url)
        save_to_db(conn, product)
        check_price_change(conn, product)

    conn.close()

if __name__ == "__main__":
    main()
