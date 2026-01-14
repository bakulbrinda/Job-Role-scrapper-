"""
Tier 1: Basic HTTP scraping with requests + BeautifulSoup
Success rate: ~30-40%
Speed: Very fast (2-5 sec per page)
"""

import requests
from bs4 import BeautifulSoup
import time
import random
import re
from urllib.parse import urljoin
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SETTINGS, USER_AGENTS


class BasicScraper:
    def __init__(self, url):
        self.url = url
        self.session = requests.Session()
        self.jobs = []

    def get_headers(self):
        """Generate realistic headers"""
        return {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }

    def fetch_page(self, url):
        """Fetch a single page"""
        try:
            response = self.session.get(
                url,
                headers=self.get_headers(),
                timeout=SETTINGS['timeout']
            )

            # Check for blocks
            if response.status_code == 403:
                raise BlockedError("403 Forbidden")
            elif response.status_code == 429:
                raise BlockedError("429 Too Many Requests")
            elif 'cloudflare' in response.text.lower():
                raise BlockedError("Cloudflare detected")

            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')

        except requests.RequestException as e:
            raise ScraperError(f"Request failed: {e}")

    def scrape(self):
        """Main scraping logic"""
        print(f"[Tier 1] Scraping {self.url}")

        soup = self.fetch_page(self.url)

        # Check if page needs JavaScript rendering
        if self.needs_javascript(soup):
            print(f"[Tier 1] JavaScript rendering detected - needs higher tier")
            raise ScraperError("JavaScript rendering required")

        self.jobs = self.extract_jobs(soup)

        # If no jobs found with basic methods, might need JavaScript
        if not self.jobs:
            print(f"[Tier 1] No jobs found - page may need JavaScript rendering")
            raise ScraperError("No jobs found - JavaScript may be required")

        # Handle pagination
        page_count = 1
        while page_count < SETTINGS['max_pages_per_company']:
            next_url = self.find_next_page(soup)
            if not next_url:
                break

            time.sleep(random.uniform(SETTINGS['min_delay'], SETTINGS['max_delay']))

            soup = self.fetch_page(next_url)
            new_jobs = self.extract_jobs(soup)
            self.jobs.extend(new_jobs)
            page_count += 1

        return self.jobs

    def needs_javascript(self, soup):
        """Check if page requires JavaScript to load jobs"""
        indicators = [
            # Phenom widgets (common in career sites)
            soup.find(attrs={'data-ph-at-id': True}),
            soup.find(class_=re.compile(r'phw-', re.I)),

            # React/Vue/Angular apps
            soup.find(id=re.compile(r'root|app', re.I)),

            # Check for job widget configurations without actual jobs
            ('phw-job' in str(soup) or 'phenom' in str(soup).lower()) and not soup.find(class_=re.compile(r'job[-_]?(card|item)', re.I)),
        ]

        return any(indicators)

    def extract_jobs(self, soup):
        """Extract jobs from page - IMPLEMENT IN job_extractor.py"""
        from extractors.job_extractor import JobExtractor
        extractor = JobExtractor()
        return extractor.extract(soup, self.url)

    def find_next_page(self, soup):
        """Find next page URL - IMPLEMENT IN pagination.py"""
        from extractors.pagination import PaginationHandler
        handler = PaginationHandler()
        return handler.find_next(soup, self.url)


class BlockedError(Exception):
    pass


class ScraperError(Exception):
    pass
