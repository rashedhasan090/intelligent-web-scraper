#!/usr/bin/env python3
"""
Example usage of the Intelligent Web Scraper
"""

import asyncio
import json
from scraper import IntelligentScraper
from config import load_config

async def example_basic_scraping():
    """Example: Basic scraping of multiple URLs"""
    print("=== Basic Scraping Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        urls = [
            "https://example.com",
            "https://httpbin.org/html",
        ]
        
        results = await scraper.scrape_urls(urls)
        
        for result in results:
            print(f"URL: {result['url']}")
            print(f"Title: {result.get('title', 'N/A')}")
            print(f"Description: {result.get('description', 'N/A')}")
            print("-" * 50)
        
        # Save results
        scraper.save_data(results, "basic_scraping_example", "json")

async def example_selectors_scraping():
    """Example: Scraping with custom CSS selectors"""
    print("\n=== Selectors Scraping Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        urls = ["https://quotes.toscrape.com"]
        
        # Define CSS selectors for data extraction
        selectors = {
            "quotes": "div.quote",
            "text": "span.text",
            "author": "small.author",
            "tags": "div.tags a.tag"
        }
        
        results = await scraper.scrape_urls(urls, selectors)
        
        for result in results:
            print(f"URL: {result['url']}")
            print(f"Quotes: {len(result.get('quotes', []))}")
            if result.get('quotes'):
                print(f"First quote: {result.get('text', ['N/A'])[0] if result.get('text') else 'N/A'}")
            print("-" * 50)
        
        # Save results
        scraper.save_data(results, "selectors_scraping_example", "json")

async def example_selenium_scraping():
    """Example: Scraping JavaScript-heavy pages with Selenium"""
    print("\n=== Selenium Scraping Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        urls = ["https://quotes.toscrape.com/js/"]
        
        results = await scraper.scrape_urls(urls, use_selenium=True)
        
        for result in results:
            print(f"URL: {result['url']}")
            print(f"Title: {result.get('title', 'N/A')}")
            print(f"Structured Data Found: {len(result.get('structured_data', []))}")
            print("-" * 50)
        
        # Save results
        scraper.save_data(results, "selenium_scraping_example", "json")

async def example_site_crawling():
    """Example: Crawling an entire website"""
    print("\n=== Site Crawling Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        start_url = "https://quotes.toscrape.com"
        max_pages = 5
        
        results = await scraper.crawl_site(start_url, max_pages)
        
        print(f"Crawled {len(results)} pages:")
        for result in results:
            print(f"  - {result['url']}")
        
        # Save results
        scraper.save_data(results, "site_crawling_example", "json")

async def example_data_analysis():
    """Example: Analyzing page structure and content"""
    print("\n=== Data Analysis Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        url = "https://example.com"
        
        html = await scraper.fetch_page(url)
        if html:
            # Extract structured data
            structured_data = scraper.extract_structured_data(html)
            structured_data['url'] = url
            
            # Extract links
            links = scraper.extract_links(html, url)
            
            print(f"Analysis for: {url}")
            print(f"Title: {structured_data.get('title', 'N/A')}")
            print(f"Description: {structured_data.get('description', 'N/A')}")
            print(f"Links found: {len(links)}")
            print(f"Structured Data: {len(structured_data.get('structured_data', []))} objects")
            print(f"Open Graph tags: {len(structured_data.get('open_graph', {}))}")
            
            # Save analysis
            scraper.save_data([structured_data], "page_analysis_example", "json")

async def example_custom_extraction():
    """Example: Custom data extraction with complex selectors"""
    print("\n=== Custom Extraction Example ===")
    
    config = load_config()
    async with IntelligentScraper(config) as scraper:
        urls = ["https://news.ycombinator.com"]
        
        # Complex selectors for Hacker News
        selectors = {
            "story_links": "span.titleline > a",
            "story_titles": "span.titleline > a",
            "story_scores": "span.score",
            "story_ages": "span.age",
            "story_comment_links": "a[href^='item?id=']",
        }
        
        results = await scraper.scrape_urls(urls, selectors)
        
        for result in results:
            titles = result.get('story_titles', [])
            scores = result.get('story_scores', [])
            
            print(f"URL: {result['url']}")
            print(f"Stories found: {len(titles)}")
            
            # Show first 5 stories
            for i, (title, score) in enumerate(zip(titles[:5], scores[:5])):
                print(f"  {i+1}. {title} ({score})")
            
            print("-" * 50)
        
        # Save results
        scraper.save_data(results, "custom_extraction_example", "json")

def main():
    """Run all examples"""
    print("Intelligent Web Scraper Examples")
    print("=" * 50)
    
    examples = [
        example_basic_scraping,
        example_selectors_scraping,
        example_selenium_scraping,
        example_site_crawling,
        example_data_analysis,
        example_custom_extraction,
    ]
    
    for example in examples:
        try:
            asyncio.run(example())
        except Exception as e:
            print(f"Error running {example.__name__}: {e}")
    
    print("\nAll examples completed!")

if __name__ == "__main__":
    main()
