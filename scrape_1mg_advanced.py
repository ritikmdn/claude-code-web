#!/usr/bin/env python3
"""
Advanced scraper for 1mg.com with better anti-detection
Uses cloudscraper to bypass cloudflare and other protections
"""

import json
import time
import re

def scrape_with_cloudscraper(url):
    """
    Try using cloudscraper for better success rate
    """
    try:
        import cloudscraper

        print("Using cloudscraper to bypass protections...")
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'mobile': False
            }
        )

        response = scraper.get(url, timeout=30)
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup
        else:
            print(f"Failed with status: {response.status_code}")
            return None

    except ImportError:
        print("cloudscraper not installed. Install with: pip install cloudscraper")
        return None
    except Exception as e:
        print(f"Error with cloudscraper: {e}")
        return None

def scrape_with_session(url):
    """
    Try using requests with session and better headers
    """
    import requests
    from bs4 import BeautifulSoup

    session = requests.Session()

    # More comprehensive headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'max-age=0',
        'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"'
    }

    session.headers.update(headers)

    try:
        print("Trying with session and enhanced headers...")
        response = session.get(url, timeout=30, allow_redirects=True)
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup
        else:
            print(f"Failed with status: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def extract_products_from_soup(soup):
    """
    Extract products from BeautifulSoup object
    """
    products = []

    if not soup:
        return products

    # Save HTML for debugging
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(str(soup.prettify()))
    print("Saved page HTML to debug_page.html for inspection")

    # Try multiple selector patterns
    selectors = [
        {'name': 'div with product-card class', 'selector': 'div', 'class_pattern': r'product.?card'},
        {'name': 'div with style__product', 'selector': 'div', 'class_pattern': r'style__product'},
        {'name': 'li with product class', 'selector': 'li', 'class_pattern': r'product'},
        {'name': 'article tags', 'selector': 'article', 'class_pattern': None},
    ]

    for selector_info in selectors:
        tag = selector_info['selector']
        class_pattern = selector_info['class_pattern']

        if class_pattern:
            containers = soup.find_all(tag, class_=lambda x: x and re.search(class_pattern, str(x), re.IGNORECASE))
        else:
            containers = soup.find_all(tag)

        if containers:
            print(f"Found {len(containers)} containers using: {selector_info['name']}")

            for container in containers:
                try:
                    # Extract name
                    name = None
                    for heading in ['h1', 'h2', 'h3', 'h4', 'h5']:
                        elem = container.find(heading)
                        if elem:
                            name = elem.get_text(strip=True)
                            break

                    if not name:
                        # Try finding by class
                        name_elem = container.find(class_=lambda x: x and ('name' in str(x).lower() or 'title' in str(x).lower()))
                        if name_elem:
                            name = name_elem.get_text(strip=True)

                    # Extract URL
                    url_link = None
                    link = container.find('a', href=True)
                    if link:
                        href = link.get('href', '')
                        if href.startswith('/'):
                            url_link = f"https://www.1mg.com{href}"
                        elif href.startswith('http'):
                            url_link = href

                    # Extract availability
                    availability = "In Stock"
                    text_content = container.get_text().lower()
                    if 'out of stock' in text_content or 'not available' in text_content or 'unavailable' in text_content:
                        availability = "Out of Stock"

                    if name and url_link and len(name) > 3:
                        products.append({
                            'product_name': name,
                            'url': url_link,
                            'availability': availability
                        })
                except Exception as e:
                    continue

            if products:
                break

    # If still no products, try finding all links
    if not products:
        print("\nFallback: Extracting all links...")
        all_links = soup.find_all('a', href=True)
        print(f"Found {len(all_links)} total links")

        for link in all_links:
            try:
                href = link.get('href', '')
                text = link.get_text(strip=True)

                # Filter for product links
                if text and len(text) > 10 and any(pattern in href for pattern in ['/drugs/', '/otc/', 'product', 'nutrition']):
                    if href.startswith('/'):
                        url_link = f"https://www.1mg.com{href}"
                    else:
                        url_link = href

                    # Avoid duplicates and navigation links
                    if url_link not in [p['url'] for p in products]:
                        products.append({
                            'product_name': text,
                            'url': url_link,
                            'availability': 'In Stock'
                        })
            except:
                continue

    # Remove duplicates
    seen = set()
    unique_products = []
    for p in products:
        if p['url'] not in seen:
            seen.add(p['url'])
            unique_products.append(p)

    return unique_products

def main():
    url = "https://www.1mg.com/categories/protein-supplement/optimum-nutrition-449"

    print("=" * 80)
    print("1mg.com Advanced Product Scraper - Optimum Nutrition")
    print("=" * 80)
    print()

    # Try cloudscraper first
    soup = scrape_with_cloudscraper(url)

    # Fallback to session-based approach
    if not soup:
        print("\nTrying alternative method...")
        soup = scrape_with_session(url)

    if soup:
        products = extract_products_from_soup(soup)

        if products:
            print(f"\n{'=' * 80}")
            print(f"Successfully scraped {len(products)} products:")
            print(f"{'=' * 80}\n")

            for idx, product in enumerate(products, 1):
                print(f"{idx}. Product Name: {product['product_name']}")
                print(f"   URL: {product['url']}")
                print(f"   Availability: {product['availability']}")
                print()

            # Save to JSON
            output_file = 'optimum_nutrition_products.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(products, f, indent=2, ensure_ascii=False)
            print(f"\nData saved to: {output_file}")

            # Save to CSV
            try:
                import csv
                csv_file = 'optimum_nutrition_products.csv'
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=['product_name', 'url', 'availability'])
                    writer.writeheader()
                    writer.writerows(products)
                print(f"Data saved to: {csv_file}")
            except Exception as e:
                print(f"Could not save CSV: {e}")
        else:
            print("\nNo products extracted. Check debug_page.html for the page structure.")
    else:
        print("\nCould not fetch the page. Options:")
        print("1. Try using a VPN or different network")
        print("2. Use a browser automation tool like Playwright or Puppeteer")
        print("3. Check if the URL is accessible in your browser")
        print("4. The website may require JavaScript - use Selenium version")

if __name__ == "__main__":
    main()
