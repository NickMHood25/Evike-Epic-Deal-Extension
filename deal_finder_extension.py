from flask import Flask, jsonify
import requests
from bs4 import BeautifulSoup
import time

app = Flask(__name__)

# Base URL for Evike Epic Deals
BASE_URL = "https://www.evike.com/specials_00.php?page={}"

# Set a User-Agent to mimic a browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
}

# Function to scrape all deals
def scrape_evike_deals():
    session = requests.Session()
    session.headers.update(HEADERS)

    all_deals = []
    seen_links = set()  # To prevent duplicates
    page = 1

    while True:
        url = BASE_URL.format(page)
        print(f"Scraping page {page}...")

        try:
            response = session.get(url, timeout=10)
            response.raise_for_status()

            # Check if the response is empty or contains no more products
            if "No products found" in response.text or response.status_code != 200:
                print("No more pages to scrape. Stopping.")
                break

            soup = BeautifulSoup(response.content, "html.parser")
            deal_items = soup.find_all("div", class_="dealitem")

            # Stop if no more items found
            if not deal_items:
                print(f"No items found on page {page}. Stopping.")
                break

            new_items_found = False
            for item in deal_items:
                deal_data = parse_deal(item)
                if deal_data and deal_data["link"] not in seen_links:
                    seen_links.add(deal_data["link"])
                    all_deals.append(deal_data)
                    new_items_found = True

            # Stop scraping if no new items were found (indicates end of results)
            if not new_items_found:
                print(f"No new items found on page {page}. Stopping.")
                break

            # Add a delay to prevent being rate-limited
            time.sleep(0.1)
            page += 1

        except requests.exceptions.RequestException as e:
            print(f"Error while scraping page {page}: {e}")
            break

    print(f"Scraping complete. Total deals found: {len(all_deals)}")
    return all_deals

# Function to parse each deal
def parse_deal(item):
    try:
        name = item.find("h3").text.strip()
        link = item.find("a")["href"]
        sale_price = item.find("h4").text.strip()
        original_price = item.find("s").text.strip()
        discount = item.find("p", class_="discount").text.strip()
        img_url = item.find('img', class_='pthumb')['src']

        return {
            "name": name,
            "link": f"{link}",
            "sale_price": sale_price,
            "original_price": original_price,
            "discount": discount,
            "picture": img_url
        }
    except AttributeError:
        return None

# Flask API route to get deals
@app.route("/get_deals", methods=["GET"])
def get_deals():
    deals = scrape_evike_deals()
    return jsonify(deals)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
