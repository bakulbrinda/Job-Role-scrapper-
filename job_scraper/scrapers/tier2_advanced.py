"""
Tier 2: Advanced HTTP with anti-detection
Success rate: ~50-60%
Speed: Fast (3-8 sec per page)
"""

import cloudscraper
from curl_cffi import requests as curl_requests
import tls_client
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
import time
import random
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SETTINGS


class AdvancedScraper:
    def __init__(self, url):
        self.url = url
        self.jobs = []
        self.ua = UserAgent()

    def scrape(self):
        """Try multiple advanced techniques"""
        print(f"[Tier 2] Advanced scraping {self.url}")

        # Method 1: CloudScraper (bypasses Cloudflare)
        try:
            return self.scrape_with_cloudscraper()
        except Exception as e:
            print(f"  CloudScraper failed: {e}")

        # Method 2: curl-cffi (impersonates Chrome)
        try:
            return self.scrape_with_curl_cffi()
        except Exception as e:
            print(f"  curl-cffi failed: {e}")

        # Method 3: tls-client (custom TLS fingerprint)
        try:
            return self.scrape_with_tls_client()
        except Exception as e:
            print(f"  tls-client failed: {e}")

        raise ScraperError("All Tier 2 methods failed")

    def scrape_with_cloudscraper(self):
        """Use cloudscraper to bypass Cloudflare"""
        print("  Trying CloudScraper...")
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'mobile': False
            }
        )

        response = scraper.get(self.url, timeout=30)
        soup = BeautifulSoup(response.content, 'lxml')

        from extractors.job_extractor import JobExtractor
        extractor = JobExtractor()
        jobs = extractor.extract(soup, self.url)

        # Check if we got navigation links instead of real jobs
        if jobs and self.are_navigation_links(jobs):
            print("  [WARN] Only navigation links found, not actual jobs - needs Tier 3")
            raise ScraperError("JavaScript rendering required for actual jobs")

        if jobs:
            print(f"  [OK] CloudScraper succeeded! Found {len(jobs)} jobs")
        return jobs

    def are_navigation_links(self, jobs):
        """Check if extracted 'jobs' are actually navigation links"""
        navigation_keywords = ['benefits', 'diversity', 'culture', 'about', 'why-', 'life-at']
        # If all jobs have navigation keywords in their links, they're not real jobs
        nav_count = sum(1 for job in jobs if any(kw in job.get('apply_link', '').lower() for kw in navigation_keywords))
        return nav_count >= len(jobs) * 0.8  # 80% or more are navigation

    def scrape_with_curl_cffi(self):
        """Use curl-cffi to impersonate Chrome"""
        print("  Trying curl-cffi...")
        response = curl_requests.get(
            self.url,
            impersonate="chrome110",
            timeout=30
        )

        soup = BeautifulSoup(response.content, 'lxml')

        from extractors.job_extractor import JobExtractor
        extractor = JobExtractor()
        jobs = extractor.extract(soup, self.url)

        if jobs:
            print(f"  [OK] curl-cffi succeeded! Found {len(jobs)} jobs")
        return jobs

    def scrape_with_tls_client(self):
        """Use tls-client with custom fingerprint"""
        print("  Trying tls-client...")
        session = tls_client.Session(
            client_identifier="chrome_107",
            random_tls_extension_order=True
        )

        response = session.get(self.url, timeout=30)
        soup = BeautifulSoup(response.content, 'lxml')

        from extractors.job_extractor import JobExtractor
        extractor = JobExtractor()
        jobs = extractor.extract(soup, self.url)

        if jobs:
            print(f"  [OK] tls-client succeeded! Found {len(jobs)} jobs")
        return jobs


class ScraperError(Exception):
    pass
