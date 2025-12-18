import asyncio
import aiohttp
import time
import random
import logging
from typing import List, Dict, Any, Optional, Union
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import pandas as pd
import json
from datetime import datetime
from ratelimit import limits, sleep_and_retry
from retrying import retry
import re

from config import Settings, get_headers

class IntelligentScraper:
    def __init__(self, config: Settings):
        self.config = config
        self.session = None
        self.driver = None
        self.request_count = 0
        self.last_request_time = 0
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=getattr(logging, self.config.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
            headers=get_headers()
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
        if self.driver:
            self.driver.quit()
    
    def setup_driver(self) -> webdriver.Chrome:
        options = Options()
        if self.config.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.driver.set_page_load_timeout(self.config.browser_timeout)
            return self.driver
        except WebDriverException as e:
            self.logger.error(f"Failed to setup Chrome driver: {e}")
            raise
    
    @sleep_and_retry
    @limits(calls=60, period=60)
    async def rate_limited_request(self, url: str) -> Optional[str]:
        if not self.session:
            raise RuntimeError("Session not initialized. Use async context manager.")
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    content = await response.text()
                    self.logger.info(f"Successfully fetched: {url}")
                    return content
                else:
                    self.logger.warning(f"HTTP {response.status} for: {url}")
                    return None
        except Exception as e:
            self.logger.error(f"Request failed for {url}: {e}")
            return None
    
    @retry(stop_max_attempt_number=3, wait_exponential_multiplier=1000, wait_exponential_max=10000)
    async def fetch_page(self, url: str, use_selenium: bool = False) -> Optional[str]:
        if use_selenium:
            return await self.fetch_with_selenium(url)
        else:
            return await self.rate_limited_request(url)
    
    async def fetch_with_selenium(self, url: str) -> Optional[str]:
        if not self.driver:
            self.setup_driver()
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, self.config.browser_timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            return self.driver.page_source
        except TimeoutException:
            self.logger.warning(f"Timeout loading page: {url}")
            return self.driver.page_source
        except Exception as e:
            self.logger.error(f"Selenium error for {url}: {e}")
            return None
    
    def extract_links(self, html: str, base_url: str) -> List[str]:
        soup = BeautifulSoup(html, 'lxml')
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            if self.is_valid_url(full_url):
                links.append(full_url)
        
        return list(set(links))
    
    def is_valid_url(self, url: str) -> bool:
        try:
            parsed = urlparse(url)
            return bool(parsed.netloc) and bool(parsed.scheme)
        except:
            return False
    
    def extract_content(self, html: str, selectors: Dict[str, str]) -> Dict[str, Any]:
        soup = BeautifulSoup(html, 'lxml')
        data = {}
        
        for field, selector in selectors.items():
            elements = soup.select(selector)
            if elements:
                if len(elements) == 1:
                    data[field] = elements[0].get_text(strip=True)
                else:
                    data[field] = [elem.get_text(strip=True) for elem in elements]
            else:
                data[field] = None
        
        return data
    
    def extract_structured_data(self, html: str) -> Dict[str, Any]:
        soup = BeautifulSoup(html, 'lxml')
        
        # Extract JSON-LD structured data
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        structured_data = []
        
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                structured_data.append(data)
            except json.JSONDecodeError:
                continue
        
        # Extract Open Graph meta tags
        og_data = {}
        for meta in soup.find_all('meta', property=lambda x: x and x.startswith('og:')):
            if meta.get('content'):
                og_data[meta['property']] = meta['content']
        
        # Extract basic metadata
        title = soup.find('title')
        description = soup.find('meta', attrs={'name': 'description'})
        
        return {
            'title': title.get_text(strip=True) if title else None,
            'description': description.get('content', None) if description else None,
            'structured_data': structured_data,
            'open_graph': og_data,
            'url': None,  # Will be set by the caller
            'scraped_at': datetime.now().isoformat()
        }
    
    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\-\:\;]', '', text)
        
        return text.strip()
    
    async def scrape_urls(self, urls: List[str], selectors: Optional[Dict[str, str]] = None, 
                         use_selenium: bool = False) -> List[Dict[str, Any]]:
        results = []
        
        for url in urls:
            self.logger.info(f"Scraping: {url}")
            
            html = await self.fetch_page(url, use_selenium)
            if not html:
                continue
            
            if selectors:
                data = self.extract_content(html, selectors)
            else:
                data = self.extract_structured_data(html)
            
            data['url'] = url
            results.append(data)
            
            # Add delay between requests
            await asyncio.sleep(self.config.default_delay)
        
        return results
    
    async def crawl_site(self, start_url: str, max_pages: int = 10, 
                        selectors: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        visited_urls = set()
        urls_to_visit = [start_url]
        results = []
        
        while urls_to_visit and len(visited_urls) < max_pages:
            current_url = urls_to_visit.pop(0)
            
            if current_url in visited_urls:
                continue
            
            visited_urls.add(current_url)
            
            html = await self.fetch_page(current_url)
            if not html:
                continue
            
            # Extract data
            if selectors:
                data = self.extract_content(html, selectors)
            else:
                data = self.extract_structured_data(html)
            
            data['url'] = current_url
            results.append(data)
            
            # Extract links for crawling
            links = self.extract_links(html, current_url)
            for link in links:
                if link not in visited_urls and len(urls_to_visit) < max_pages:
                    urls_to_visit.append(link)
            
            await asyncio.sleep(self.config.default_delay)
        
        return results
    
    def save_data(self, data: List[Dict[str, Any]], filename: str, format: str = "json"):
        os.makedirs(self.config.output_dir, exist_ok=True)
        filepath = os.path.join(self.config.output_dir, filename)
        
        if format.lower() == "json":
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        
        elif format.lower() == "csv":
            if data:
                df = pd.DataFrame(data)
                df.to_csv(filepath, index=False, encoding='utf-8')
        
        elif format.lower() == "excel":
            if data:
                df = pd.DataFrame(data)
                df.to_excel(filepath, index=False)
        
        self.logger.info(f"Data saved to: {filepath}")
        return filepath
