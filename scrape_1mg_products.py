#!/usr/bin/env python3
"""
Scrape Optimum Nutrition protein supplements from 1mg.com
Extracts: Product Name, URL, and Availability
"""

import requests
from bs4 import BeautifulSoup
import json
import time

def scrape_1mg_products(url):
    """
    Scrape products from 1mg.com category page
    """
    # Headers to mimic a real browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

    try:
        print(f"Fetching: {url}")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        print(f"Status Code: {response.status_code}")
        print(f"Content Length: {len(response.content)} bytes")

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        products = []

        # Try different selectors that 1mg.com might use
        # Common patterns for product listings
        product_containers = (
            soup.find_all('div', class_=lambda x: x and 'product' in x.lower()) or
            soup.find_all('div', class_=lambda x: x and 'item' in x.lower()) or
            soup.find_all('li', class_=lambda x: x and 'product' in x.lower()) or
            soup.find_all('article') or
            soup.find_all('div', {'data-testid': lambda x: x and 'product' in str(x).lower()})
        )

        print(f"\nFound {len(product_containers)} potential product containers")

        for container in product_containers:
            try:
                # Extract product name
                name = None
                name_selectors = [
                    container.find('h2'),
                    container.find('h3'),
                    container.find('div', class_=lambda x: x and 'name' in str(x).lower()),
                    container.find('a', class_=lambda x: x and 'name' in str(x).lower()),
                    container.find(class_=lambda x: x and 'title' in str(x).lower())
                ]

                for selector in name_selectors:
                    if selector:
                        name = selector.get_text(strip=True)
                        if name:
                            break

                # Extract URL
                url_link = None
                link = container.find('a', href=True)
                if link and link.get('href'):
                    href = link['href']
                    if href.startswith('/'):
                        url_link = f"https://www.1mg.com{href}"
                    elif href.startswith('http'):
                        url_link = href

                # Extract availability
                availability = "In Stock"  # Default
                availability_indicators = [
                    container.find(text=lambda x: x and 'out of stock' in str(x).lower()),
                    container.find(text=lambda x: x and 'not available' in str(x).lower()),
                    container.find(class_=lambda x: x and 'out-of-stock' in str(x).lower()),
                    container.find(class_=lambda x: x and 'unavailable' in str(x).lower())
                ]

                for indicator in availability_indicators:
                    if indicator:
                        availability = "Out of Stock"
                        break

                if name and url_link:
                    products.append({
                        'product_name': name,
                        'url': url_link,
                        'availability': availability
                    })
            except Exception as e:
                print(f"Error parsing product container: {e}")
                continue

        # If no products found with above method, try to find all links with product patterns
        if not products:
            print("\nTrying alternative extraction method...")
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link.get('href', '')
                if '/drugs/' in href or '/otc/' in href or 'product' in href:
                    name = link.get_text(strip=True)
                    if name and len(name) > 5:  # Filter out short/empty names
                        url_link = f"https://www.1mg.com{href}" if href.startswith('/') else href
                        products.append({
                            'product_name': name,
                            'url': url_link,
                            'availability': 'In Stock'
                        })

        # Remove duplicates based on URL
        seen_urls = set()
        unique_products = []
        for product in products:
            if product['url'] not in seen_urls:
                seen_urls.add(product['url'])
                unique_products.append(product)

        return unique_products

    except requests.RequestException as e:
        print(f"Error fetching page: {e}")
        return []

def main():
    url = "https://www.1mg.com/categories/protein-supplement/optimum-nutrition-449"

    print("=" * 80)
    print("1mg.com Product Scraper - Optimum Nutrition Protein Supplements")
    print("=" * 80)

    products = scrape_1mg_products(url)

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

        # Save to JSON file
        output_file = 'optimum_nutrition_products.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        print(f"\nData saved to: {output_file}")

        # Save to CSV
        try:
            import csv
            csv_file = 'optimum_nutrition_products.csv'
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                if products:
                    writer = csv.DictWriter(f, fieldnames=['product_name', 'url', 'availability'])
                    writer.writeheader()
                    writer.writerows(products)
            print(f"Data saved to: {csv_file}")
        except Exception as e:
            print(f"Could not save CSV: {e}")
    else:
        print("\nNo products found. The website structure might have changed or requires JavaScript rendering.")
        print("\nConsider using Selenium with a browser driver for JavaScript-heavy sites:")
        print("pip install selenium webdriver-manager")

if __name__ == "__main__":
    main()
