#!/usr/bin/env python3
"""
Scrape 1mg.com using Playwright
Most reliable method for JavaScript-heavy sites with anti-bot protection
"""

import json
import time
import asyncio

async def scrape_with_playwright(url):
    """
    Use Playwright to scrape the page
    """
    try:
        from playwright.async_api import async_playwright

        products = []

        async with async_playwright() as p:
            print("Launching browser...")
            # Launch browser with stealth settings
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox'
                ]
            )

            # Create context with realistic settings
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York'
            )

            # Add stealth scripts
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)

            page = await context.new_page()

            print(f"Navigating to: {url}")
            try:
                await page.goto(url, wait_until='networkidle', timeout=60000)
            except Exception as e:
                print(f"Navigation error: {e}")
                await page.goto(url, wait_until='domcontentloaded', timeout=60000)

            # Wait for content to load
            print("Waiting for page to load...")
            await asyncio.sleep(3)

            # Scroll to load lazy-loaded content
            print("Scrolling to load all products...")
            for i in range(5):
                await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                await asyncio.sleep(1)

            # Save screenshot for debugging
            await page.screenshot(path='page_screenshot.png')
            print("Saved screenshot to page_screenshot.png")

            # Save HTML for debugging
            content = await page.content()
            with open('page_source.html', 'w', encoding='utf-8') as f:
                f.write(content)
            print("Saved HTML to page_source.html")

            # Try multiple selectors for product cards
            selectors = [
                'div[class*="ProductCard"]',
                'div[class*="product-card"]',
                'div[class*="style__product"]',
                'li[class*="product"]',
                'article',
                'div[data-testid*="product"]'
            ]

            product_elements = []
            for selector in selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        print(f"Found {len(elements)} elements with selector: {selector}")
                        product_elements = elements
                        break
                except Exception as e:
                    continue

            if product_elements:
                print(f"Extracting data from {len(product_elements)} products...")
                for element in product_elements:
                    try:
                        # Extract product name
                        name = None
                        for heading in ['h1', 'h2', 'h3', 'h4']:
                            try:
                                name_elem = await element.query_selector(heading)
                                if name_elem:
                                    name = await name_elem.inner_text()
                                    name = name.strip()
                                    if name:
                                        break
                            except:
                                continue

                        if not name:
                            # Try getting any link text
                            try:
                                link_elem = await element.query_selector('a')
                                if link_elem:
                                    name = await link_elem.inner_text()
                                    name = name.strip()
                            except:
                                pass

                        # Extract URL
                        url_link = None
                        try:
                            link_elem = await element.query_selector('a[href]')
                            if link_elem:
                                href = await link_elem.get_attribute('href')
                                if href:
                                    if href.startswith('/'):
                                        url_link = f"https://www.1mg.com{href}"
                                    elif href.startswith('http'):
                                        url_link = href
                        except:
                            pass

                        # Extract availability
                        availability = "In Stock"
                        try:
                            element_text = await element.inner_text()
                            element_text_lower = element_text.lower()
                            if 'out of stock' in element_text_lower or 'not available' in element_text_lower:
                                availability = "Out of Stock"
                        except:
                            pass

                        if name and url_link and len(name) > 3:
                            products.append({
                                'product_name': name,
                                'url': url_link,
                                'availability': availability
                            })
                    except Exception as e:
                        print(f"Error extracting product: {e}")
                        continue
            else:
                # Fallback: get all links
                print("No product containers found. Trying to extract all links...")
                all_links = await page.query_selector_all('a[href]')
                print(f"Found {len(all_links)} total links")

                for link in all_links:
                    try:
                        href = await link.get_attribute('href')
                        text = await link.inner_text()
                        text = text.strip() if text else ""

                        if href and text and len(text) > 10:
                            # Filter for product-like links
                            if any(pattern in href for pattern in ['/drugs/', '/otc/', 'nutrition', 'product']):
                                if href.startswith('/'):
                                    url_link = f"https://www.1mg.com{href}"
                                else:
                                    url_link = href

                                products.append({
                                    'product_name': text,
                                    'url': url_link,
                                    'availability': 'In Stock'
                                })
                    except:
                        continue

            await browser.close()

        # Remove duplicates
        seen = set()
        unique_products = []
        for p in products:
            if p['url'] not in seen:
                seen.add(p['url'])
                unique_products.append(p)

        return unique_products

    except ImportError:
        print("Playwright not installed!")
        print("Install with: pip install playwright")
        print("Then run: playwright install chromium")
        return []
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    url = "https://www.1mg.com/categories/protein-supplement/optimum-nutrition-449"

    print("=" * 80)
    print("1mg.com Playwright Scraper - Optimum Nutrition")
    print("=" * 80)
    print()

    # Run async scraper
    products = asyncio.run(scrape_with_playwright(url))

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
        print(f"Data saved to: {output_file}")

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

        return True
    else:
        print("\nNo products found.")
        print("Check page_source.html and page_screenshot.png for debugging.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
