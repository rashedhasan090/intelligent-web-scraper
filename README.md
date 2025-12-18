# Intelligent Web Scraper

A powerful, feature-rich web scraping tool built with Python that combines intelligent content extraction, rate limiting, and multiple scraping strategies.

## Features

- **Intelligent Content Extraction**: Automatically extracts structured data, Open Graph tags, and JSON-LD
- **Multiple Scraping Methods**: Support for both requests-based and Selenium-based scraping
- **Rate Limiting**: Built-in rate limiting to respect website policies
- **Custom CSS Selectors**: Extract specific data using CSS selectors
- **Website Crawling**: Crawl entire websites with configurable depth
- **Data Export**: Export data in JSON, CSV, or Excel formats
- **Error Handling**: Robust error handling with retry mechanisms
- **User Agent Rotation**: Automatic user agent rotation to avoid detection
- **Logging**: Comprehensive logging for debugging and monitoring
- **Async Support**: Asynchronous operations for better performance

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/intelligent-web-scraper.git
cd intelligent-web-scraper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy the example configuration file:
```bash
cp .env.example .env
```

4. Install ChromeDriver for Selenium support:
```bash
# On macOS with Homebrew
brew install chromedriver

# Or download from: https://chromedriver.chromium.org/
```

## Configuration

The scraper can be configured using environment variables or the `.env` file:

```env
# Request Configuration
DEFAULT_DELAY=1
MAX_RETRIES=3
TIMEOUT=30
CONCURRENT_REQUESTS=5

# Output Settings
OUTPUT_FORMAT=json
OUTPUT_DIR=./data
LOG_LEVEL=INFO

# Browser Settings
HEADLESS=True
BROWSER_TIMEOUT=30

# Rate Limiting
REQUESTS_PER_MINUTE=60
BURST_SIZE=10
```

## Usage

### Command Line Interface

The scraper provides a comprehensive CLI for different scraping tasks:

#### Basic Scraping
```bash
python main.py scrape https://example.com https://httpbin.org/html
```

#### Scraping with Custom Selectors
```bash
python main.py scrape https://quotes.toscrape.com \
  --selectors '{"quotes": "div.quote", "text": "span.text", "author": "small.author"}' \
  --output quotes_data \
  --format json
```

#### Using Selenium for JavaScript-heavy Pages
```bash
python main.py scrape https://example.com --selenium
```

#### Website Crawling
```bash
python main.py crawl https://quotes.toscrape.com --max-pages 10
```

#### Page Analysis
```bash
python main.py analyze https://example.com --output analysis_report
```

#### View Current Configuration
```bash
python main.py config
```

### Python API

You can also use the scraper programmatically:

```python
import asyncio
from scraper import IntelligentScraper
from config import load_config

async def main():
    config = load_config()
    
    async with IntelligentScraper(config) as scraper:
        # Scrape multiple URLs
        urls = ["https://example.com", "https://httpbin.org/html"]
        results = await scraper.scrape_urls(urls)
        
        # Save results
        scraper.save_data(results, "scraped_data", "json")
        
        # Crawl a website
        crawl_results = await scraper.crawl_site("https://example.com", max_pages=5)
        scraper.save_data(crawl_results, "crawled_data", "json")

if __name__ == "__main__":
    asyncio.run(main())
```

## Examples

The `examples.py` file contains comprehensive examples of all scraper features:

```bash
python examples.py
```

Examples include:
- Basic scraping
- Custom selector extraction
- Selenium-based scraping
- Website crawling
- Data analysis
- Custom extraction patterns

## Advanced Features

### Custom CSS Selectors

Extract specific data using CSS selectors:

```python
selectors = {
    "titles": "h1, h2, h3",
    "paragraphs": "p",
    "links": "a[href]",
    "images": "img[src]",
    "prices": ".price, .cost",
    "descriptions": ".description, .summary"
}

results = await scraper.scrape_urls(urls, selectors)
```

### Data Processing

The scraper includes utilities for data processing:

```python
from utils import extract_emails, extract_phone_numbers, calculate_text_stats

# Extract contact information
emails = extract_emails(html_content)
phones = extract_phone_numbers(html_content)

# Calculate text statistics
stats = calculate_text_stats(text_content)
```

### Error Handling

Built-in retry mechanisms and error handling:

```python
# Automatic retries with exponential backoff
@retry(stop_max_attempt_number=3, wait_exponential_multiplier=1000)
async def fetch_with_retry(url):
    return await scraper.fetch_page(url)
```

## Output Formats

The scraper supports multiple output formats:

### JSON
```json
[
  {
    "url": "https://example.com",
    "title": "Example Domain",
    "description": "This domain is for use in illustrative examples",
    "structured_data": [],
    "open_graph": {},
    "scraped_at": "2023-12-18T10:30:00"
  }
]
```

### CSV
```csv
url,title,description,scraped_at
https://example.com,Example Domain,This domain is for use in illustrative examples,2023-12-18T10:30:00
```

### Excel
Data is exported to `.xlsx` format with proper column headers.

## Rate Limiting

The scraper includes intelligent rate limiting:

- **Requests per minute**: Configurable limit on requests
- **Burst handling**: Handles burst requests gracefully
- **Automatic delays**: Adds delays between requests
- **Respect robots.txt**: Can be configured to respect robots.txt rules

## Browser Support

When using Selenium, the scraper supports:

- Chrome/Chromium
- Headless mode for server environments
- Custom browser options
- Page load timeouts
- JavaScript execution

## Logging

Comprehensive logging for monitoring and debugging:

```python
# Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
# Logs include timestamps, request details, and error information
```

## Best Practices

1. **Respect robots.txt**: Always check and respect website robots.txt files
2. **Rate limiting**: Use appropriate delays to avoid overwhelming servers
3. **User agents**: Rotate user agents to avoid detection
4. **Error handling**: Implement proper error handling for network issues
5. **Data validation**: Validate scraped data before processing
6. **Legal compliance**: Ensure compliance with website terms of service

## Troubleshooting

### Common Issues

1. **ChromeDriver not found**: Install ChromeDriver and ensure it's in your PATH
2. **Timeout errors**: Increase timeout values in configuration
3. **Memory issues**: Reduce concurrent requests or process data in batches
4. **Blocked requests**: Use different user agents or proxies

### Debug Mode

Enable debug logging for troubleshooting:

```env
LOG_LEVEL=DEBUG
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is for educational and legitimate use only. Users are responsible for ensuring compliance with website terms of service and applicable laws. The authors are not responsible for misuse of this software.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the examples in `examples.py`
- Review the configuration options in `.env.example`
