import click
import asyncio
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

from config import load_config
from scraper import IntelligentScraper

@click.group()
def cli():
    """Intelligent Web Scraper - A powerful web scraping tool with smart features."""
    pass

@cli.command()
@click.argument('urls', nargs=-1, required=True)
@click.option('--selectors', '-s', help='JSON string of CSS selectors for data extraction')
@click.option('--output', '-o', default='scraped_data', help='Output filename (without extension)')
@click.option('--format', '-f', default='json', type=click.Choice(['json', 'csv', 'excel']), help='Output format')
@click.option('--selenium', is_flag=True, help='Use Selenium for JavaScript-heavy pages')
@click.option('--config', '-c', help='Path to config file')
async def scrape(urls: tuple, selectors: Optional[str], output: str, format: str, selenium: bool, config: Optional[str]):
    """Scrape data from specified URLs."""
    
    config_settings = load_config()
    scraper = IntelligentScraper(config_settings)
    
    # Parse selectors if provided
    selectors_dict = None
    if selectors:
        try:
            selectors_dict = json.loads(selectors)
        except json.JSONDecodeError:
            click.echo("Error: Invalid JSON format for selectors")
            return
    
    async with scraper:
        results = await scraper.scrape_urls(list(urls), selectors_dict, selenium)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{output}_{timestamp}.{format}"
        
        # Save data
        filepath = scraper.save_data(results, filename, format)
        click.echo(f"Scraped {len(results)} pages. Data saved to: {filepath}")

@cli.command()
@click.argument('url')
@click.option('--max-pages', default=10, help='Maximum number of pages to crawl')
@click.option('--selectors', '-s', help='JSON string of CSS selectors for data extraction')
@click.option('--output', '-o', default='crawled_data', help='Output filename (without extension)')
@click.option('--format', '-f', default='json', type=click.Choice(['json', 'csv', 'excel']), help='Output format')
@click.option('--config', '-c', help='Path to config file')
async def crawl(url: str, max_pages: int, selectors: Optional[str], output: str, format: str, config: Optional[str]):
    """Crawl a website starting from the given URL."""
    
    config_settings = load_config()
    scraper = IntelligentScraper(config_settings)
    
    # Parse selectors if provided
    selectors_dict = None
    if selectors:
        try:
            selectors_dict = json.loads(selectors)
        except json.JSONDecodeError:
            click.echo("Error: Invalid JSON format for selectors")
            return
    
    async with scraper:
        results = await scraper.crawl_site(url, max_pages, selectors_dict)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{output}_{timestamp}.{format}"
        
        # Save data
        filepath = scraper.save_data(results, filename, format)
        click.echo(f"Crawled {len(results)} pages. Data saved to: {filepath}")

@cli.command()
@click.argument('url')
@click.option('--output', '-o', default='page_analysis', help='Output filename (without extension)')
@click.option('--format', '-f', default='json', type=click.Choice(['json', 'csv', 'excel']), help='Output format')
@click.option('--selenium', is_flag=True, help='Use Selenium for JavaScript-heavy pages')
async def analyze(url: str, output: str, format: str, selenium: bool):
    """Analyze a single page and extract structured data."""
    
    config_settings = load_config()
    scraper = IntelligentScraper(config_settings)
    
    async with scraper:
        html = await scraper.fetch_page(url, selenium)
        if not html:
            click.echo(f"Failed to fetch: {url}")
            return
        
        # Extract structured data
        data = scraper.extract_structured_data(html)
        data['url'] = url
        
        # Extract all links
        links = scraper.extract_links(html, url)
        data['links_count'] = len(links)
        data['sample_links'] = links[:10]  # Show first 10 links
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{output}_{timestamp}.{format}"
        
        # Save data
        filepath = scraper.save_data([data], filename, format)
        click.echo(f"Analysis complete. Data saved to: {filepath}")

@cli.command()
def config():
    """Show current configuration."""
    config_settings = load_config()
    
    click.echo("Current Configuration:")
    click.echo(f"  Default Delay: {config_settings.default_delay}s")
    click.echo(f"  Max Retries: {config_settings.max_retries}")
    click.echo(f"  Timeout: {config_settings.timeout}s")
    click.echo(f"  Concurrent Requests: {config_settings.concurrent_requests}")
    click.echo(f"  Output Format: {config_settings.output_format}")
    click.echo(f"  Output Directory: {config_settings.output_dir}")
    click.echo(f"  Headless Mode: {config_settings.headless}")
    click.echo(f"  Requests per Minute: {config_settings.requests_per_minute}")

def main():
    """Main entry point for the CLI."""
    # Convert sync CLI commands to async
    import sys
    
    # Patch click commands to be async
    original_cli = cli
    
    def async_cli():
        # Get the command and arguments
        args = sys.argv[1:]
        if not args:
            original_cli()
            return
        
        # Find the command
        command_name = args[0]
        command = cli.get_command(None, command_name)
        
        if command and command.callback:
            # Run async command
            asyncio.run(command.callback(*args[1:]))
        else:
            original_cli()
    
    async_cli()

if __name__ == '__main__':
    main()
