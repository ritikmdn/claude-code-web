# 1mg.com Product Scraper

This repository contains multiple Python scrapers for extracting product information from 1mg.com, specifically for Optimum Nutrition protein supplements.

## Target URL
```
https://www.1mg.com/categories/protein-supplement/optimum-nutrition-449
```

## Data Extracted

For each product, the scrapers extract:
- **Product Name**: The full name of the product
- **URL**: The direct link to the product page
- **Availability**: Stock status (In Stock / Out of Stock)

## Available Scrapers

### 1. Basic Scraper (`scrape_1mg_products.py`)
- Uses `requests` and `BeautifulSoup`
- Fastest but may be blocked by anti-bot measures
- Best for simple websites without strong protections

### 2. Advanced Scraper (`scrape_1mg_advanced.py`)
- Uses `cloudscraper` to bypass Cloudflare and other protections
- Better success rate than basic scraper
- Falls back to session-based requests if needed
- Saves debug HTML for troubleshooting

### 3. Selenium Scraper (`scrape_1mg_selenium.py`)
- Uses Selenium WebDriver for JavaScript-rendered content
- Simulates real browser behavior
- Requires Chrome/ChromeDriver installation
- Good for dynamic websites

### 4. Playwright Scraper (`scrape_1mg_playwright.py`) ⭐ **RECOMMENDED**
- Modern browser automation tool
- Best success rate against anti-bot measures
- Handles JavaScript-heavy sites
- Saves screenshots and HTML for debugging
- Most reliable option

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# For Playwright, also install browser
playwright install chromium
```

## Usage

### Method 1: Playwright (Recommended)

```bash
python3 scrape_1mg_playwright.py
```

**Advantages:**
- Highest success rate
- Handles JavaScript
- Bypasses most anti-bot measures
- Creates debugging artifacts (screenshots, HTML)

### Method 2: Advanced Scraper

```bash
python3 scrape_1mg_advanced.py
```

**Advantages:**
- Faster than browser automation
- Good success rate with cloudscraper
- Lighter resource usage

### Method 3: Selenium

```bash
python3 scrape_1mg_selenium.py
```

**Requirements:**
- ChromeDriver must be installed and in PATH
- Or use webdriver-manager (included in requirements.txt)

### Method 4: Basic Scraper

```bash
python3 scrape_1mg_products.py
```

**Note:** May be blocked by website protections

## Output Files

All scrapers generate the following output files:

- **optimum_nutrition_products.json**: JSON format with all product data
- **optimum_nutrition_products.csv**: CSV format for Excel/spreadsheet software
- **debug_page.html** (Advanced scraper): HTML source for debugging
- **page_source.html** (Playwright): Full page HTML
- **page_screenshot.png** (Playwright): Visual screenshot of the page

## Output Format

### JSON Example
```json
[
  {
    "product_name": "Optimum Nutrition Gold Standard 100% Whey Protein Powder",
    "url": "https://www.1mg.com/otc/optimum-nutrition-gold-standard-100-whey-protein-powder-double-rich-chocolate-otc123456",
    "availability": "In Stock"
  }
]
```

### CSV Example
```csv
product_name,url,availability
"Optimum Nutrition Gold Standard 100% Whey Protein Powder","https://www.1mg.com/otc/...",In Stock
```

## Troubleshooting

### Error: 403 Forbidden

The website is blocking automated requests. Try these solutions:

1. **Use Playwright scraper** (best option)
2. Use a VPN or different network
3. Add delays between requests
4. Use residential proxies

### Error: Module not found

Install missing dependencies:
```bash
pip install -r requirements.txt
```

### Error: Chromium not found (Playwright)

Install the browser:
```bash
playwright install chromium
```

### Error: ChromeDriver not found (Selenium)

The `webdriver-manager` package should handle this automatically. If not, download ChromeDriver manually from:
https://chromedriver.chromium.org/

### No Products Found

1. Check if the URL is accessible in your browser
2. Review debug files (HTML, screenshot) to see what was actually loaded
3. The website structure may have changed - update selectors in the script
4. Try using a different scraper method

## Website Changes

If 1mg.com updates their website structure, you may need to update the CSS selectors in the scripts. Look for:

- Product container classes
- Product name elements
- Link elements
- Availability indicators

Check the debug HTML files to identify the new structure.

## Legal and Ethical Considerations

- **Respect robots.txt**: Check the website's robots.txt file
- **Rate limiting**: Don't overload the server with requests
- **Terms of Service**: Ensure compliance with 1mg.com's terms
- **Personal use**: This is for educational/personal use only
- **No resale**: Don't use scraped data for commercial purposes without permission

## Performance Tips

1. **Start with Playwright**: It has the best success rate
2. **Use delays**: Add `time.sleep()` between requests to avoid detection
3. **Rotate User-Agents**: Use different browser identifiers
4. **Use proxies**: For large-scale scraping
5. **Cache results**: Don't re-scrape unnecessarily

## Dependencies

See `requirements.txt` for full list. Main dependencies:

- **requests**: HTTP library
- **beautifulsoup4**: HTML parsing
- **lxml**: Fast XML/HTML parser
- **cloudscraper**: Bypass Cloudflare
- **selenium**: Browser automation
- **playwright**: Modern browser automation
- **webdriver-manager**: Automatic driver management

## Support

If you encounter issues:

1. Check the debug files (HTML, screenshots)
2. Verify the URL is still valid
3. Try different scraper methods
4. Update dependencies: `pip install --upgrade -r requirements.txt`

## License

This project is for educational purposes only. Use responsibly and ethically.
