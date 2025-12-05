import requests
from bs4 import BeautifulSoup
import csv

# Base URL for Epic Deals with page parameter
base_url = "https://www.evike.com/specials_00.php?page="

# User-Agent header to mimic a browser
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
}

# Prepare to save data to CSV
with open("evike_epic_deals.csv", "w", newline="", encoding="utf-8") as csvfile:
    fieldnames = ["Name", "Link", "Sale Price", "Original Price", "Discount"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()

    page_num = 1
    seen_items = set()  # To track items and avoid duplicates

    while True:
        # Generate the page URL
        url = f"{base_url}{page_num}"
        print(f"Scraping page {page_num}...")

        # Send HTTP request and get page content
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")

            # Find all deal items on the current page
            deals = soup.find_all("div", class_="dealitem")

            # If no items are found or repeated items are detected, break the loop
            if not deals:
                print(f"No more items found. Stopping at page {page_num}.")
                break

            new_items_found = False

            # Loop through items on the current page
            for deal in deals:
                # Extract product name
                name_tag = deal.find("h3")
                name = name_tag.text.strip() if name_tag else "N/A"

                # Extract product link
                link_tag = deal.find("a", href=True)
                link = link_tag["href"] if link_tag else "#"
                full_link = f"https://www.evike.com{link}"

                # Extract sale price
                price_tag = deal.find("h4")
                sale_price = price_tag.text.strip() if price_tag else "N/A"

                # Extract original price
                original_price_tag = deal.find("s")
                original_price = original_price_tag.text.strip() if original_price_tag else "N/A"

                # Extract discount percentage
                discount_tag = deal.find("p", class_="discount")
                discount = discount_tag.text.strip() if discount_tag else "N/A"

                # Create a unique identifier for the item (e.g., name + link)
                item_identifier = f"{name}_{full_link}"

                # Check if this item was already seen
                if item_identifier in seen_items:
                    continue  # Skip duplicate items if found

                # Add new item to the set
                seen_items.add(item_identifier)
                new_items_found = True

                # Save the data
                writer.writerow({
                    "Name": name,
                    "Link": full_link,
                    "Sale Price": sale_price,
                    "Original Price": original_price,
                    "Discount": discount
                })

                # Print for visual feedback
                print(f"Name: {name}")
                print(f"Link: {full_link}")
                print(f"Sale Price: {sale_price}")
                print(f"Original Price: {original_price}")
                print(f"Discount: {discount}")
                print("-" * 50)

            # If no new items are found, stop scraping
            if not new_items_found:
                print(f"No new items found. Stopping after page {page_num}.")
                break

        else:
            print(f"Failed to retrieve page {page_num}. Status code: {response.status_code}")
            break

        # Go to the next page
        page_num += 1

print("Scraping complete! Data saved in evike_epic_deals.csv.")
