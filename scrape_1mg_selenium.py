#!/usr/bin/env python3
"""
Scrape Optimum Nutrition protein supplements from 1mg.com using Selenium
For JavaScript-rendered content
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import json
import time

def scrape_with_selenium(url):
    """
    Scrape products using Selenium for JavaScript-rendered content
    """
    # Set up Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    try:
        print("Initializing Chrome WebDriver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)

        print(f"Loading page: {url}")
        driver.get(url)

        # Wait for page to load
        time.sleep(3)

        # Wait for product elements to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except TimeoutException:
            print("Timeout waiting for page to load")

        # Scroll to load all products
        print("Scrolling to load all products...")
        last_height = driver.execute_script("return document.body.scrollHeight")
        for _ in range(3):  # Scroll a few times
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        products = []

        # Try multiple selector strategies
        selectors = [
            "//div[contains(@class, 'style__product-card')]",
            "//div[contains(@class, 'ProductCard')]",
            "//div[contains(@class, 'product-card')]",
            "//div[contains(@data-testid, 'product')]",
            "//li[contains(@class, 'product')]",
            "//article"
        ]

        product_elements = []
        for selector in selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                if elements:
                    print(f"Found {len(elements)} products using selector: {selector}")
                    product_elements = elements
                    break
            except NoSuchElementException:
                continue

        if not product_elements:
            # Fallback: find all links
            print("Using fallback method: finding all product links...")
            all_links = driver.find_elements(By.TAG_NAME, "a")
            for link in all_links:
                try:
                    href = link.get_attribute('href')
                    text = link.text.strip()
                    if href and text and ('/drugs/' in href or '/otc/' in href):
                        products.append({
                            'product_name': text,
                            'url': href,
                            'availability': 'In Stock'
                        })
                except:
                    continue
        else:
            # Extract data from product elements
            for element in product_elements:
                try:
                    # Extract product name
                    name = None
                    name_selectors = [
                        ".//h2", ".//h3", ".//h4",
                        ".//*[contains(@class, 'name')]",
                        ".//*[contains(@class, 'title')]",
                        ".//a"
                    ]

                    for sel in name_selectors:
                        try:
                            name_elem = element.find_element(By.XPATH, sel)
                            name = name_elem.text.strip()
                            if name:
                                break
                        except NoSuchElementException:
                            continue

                    # Extract URL
                    url_link = None
                    try:
                        link_elem = element.find_element(By.TAG_NAME, "a")
                        url_link = link_elem.get_attribute('href')
                    except NoSuchElementException:
                        pass

                    # Extract availability
                    availability = "In Stock"
                    try:
                        # Look for out of stock indicators
                        element_html = element.get_attribute('innerHTML').lower()
                        if 'out of stock' in element_html or 'not available' in element_html:
                            availability = "Out of Stock"
                    except:
                        pass

                    if name and url_link:
                        products.append({
                            'product_name': name,
                            'url': url_link,
                            'availability': availability
                        })
                except Exception as e:
                    print(f"Error extracting product data: {e}")
                    continue

        driver.quit()

        # Remove duplicates
        seen_urls = set()
        unique_products = []
        for product in products:
            if product['url'] not in seen_urls:
                seen_urls.add(product['url'])
                unique_products.append(product)

        return unique_products

    except Exception as e:
        print(f"Error during scraping: {e}")
        try:
            driver.quit()
        except:
            pass
        return []

def main():
    url = "https://www.1mg.com/categories/protein-supplement/optimum-nutrition-449"

    print("=" * 80)
    print("1mg.com Product Scraper (Selenium) - Optimum Nutrition")
    print("=" * 80)

    products = scrape_with_selenium(url)

    if products:
        print(f"\n{'=' * 80}")
        print(f"Successfully scraped {len(products)} products:")
        print(f"{'=' * 80}\n")

        # Display products
        for idx, product in enumerate(products, 1):
            print(f"{idx}. Product Name: {product['product_name']}")
            print(f"   URL: {product['url']}")
            print(f"   Availability: {product['availability']}")
            print()

        # Save to JSON
        output_file = 'optimum_nutrition_products_selenium.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        print(f"\nData saved to: {output_file}")

        # Save to CSV
        try:
            import csv
            csv_file = 'optimum_nutrition_products_selenium.csv'
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                if products:
                    writer = csv.DictWriter(f, fieldnames=['product_name', 'url', 'availability'])
                    writer.writeheader()
                    writer.writerows(products)
            print(f"Data saved to: {csv_file}")
        except Exception as e:
            print(f"Could not save CSV: {e}")
    else:
        print("\nNo products found.")

if __name__ == "__main__":
    main()
