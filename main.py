#!/usr/bin/env python3
"""
Intelligent Web Scraper - Main Entry Point
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from cli import cli
from config import load_config
from utils import create_data_directory, setup_logging

def main():
    """Main entry point for the Intelligent Web Scraper."""
    
    # Create necessary directories
    create_data_directory()
    
    # Setup logging
    config = load_config()
    setup_logging(config.log_level)
    
    # Run CLI
    cli()

if __name__ == "__main__":
    main()
