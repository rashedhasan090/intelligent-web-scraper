import os
from dotenv import load_dotenv
from typing import Dict, Any
from pydantic import BaseSettings

class Settings(BaseSettings):
    # Request Configuration
    default_delay: int = 1
    max_retries: int = 3
    timeout: int = 30
    concurrent_requests: int = 5
    
    # Output Settings
    output_format: str = "json"
    output_dir: str = "./data"
    log_level: str = "INFO"
    
    # Browser Settings
    headless: bool = True
    browser_timeout: int = 30
    
    # Rate Limiting
    requests_per_minute: int = 60
    burst_size: int = 10
    
    # User Agent Rotation
    rotate_user_agents: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False

def load_config() -> Settings:
    load_dotenv()
    return Settings()

def get_headers() -> Dict[str, str]:
    from fake_useragent import UserAgent
    ua = UserAgent()
    return {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
