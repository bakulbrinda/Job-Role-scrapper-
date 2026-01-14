"""
Tier 3: Browser automation with Playwright
Success rate: ~80-90%
Speed: Medium (10-20 sec per page)
"""

from playwright.sync_api import sync_playwright, TimeoutError
from bs4 import BeautifulSoup
import time
import random
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SETTINGS


class BrowserScraper:
    def __init__(self, url):
        self.url = url
        self.jobs = []

    def scrape(self):
        """Scrape using Playwright"""
        print(f"[Tier 3] Browser automation for {self.url}")

        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(
                headless=SETTINGS['headless'],
                args=['--disable-blink-features=AutomationControlled']
            )

            # Create context with realistic settings
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York',
            )

            page = context.new_page()

            # Apply stealth techniques
            self.apply_stealth(page)

            # Navigate
            print("  Navigating to URL...")
            page.goto(self.url, wait_until='networkidle', timeout=60000)

            # Wait for jobs to load
            self.wait_for_jobs(page)

            # Extract jobs
            html = page.content()
            soup = BeautifulSoup(html, 'lxml')

            from extractors.job_extractor import JobExtractor
            extractor = JobExtractor()
            self.jobs = extractor.extract(soup, self.url)

            print(f"  Found {len(self.jobs)} jobs on first page")

            # Handle pagination
            self.handle_pagination(page)

            browser.close()

        print(f"  [OK] Browser automation succeeded! Total jobs: {len(self.jobs)}")
        return self.jobs

    def apply_stealth(self, page):
        """Apply anti-detection scripts"""
        page.add_init_script("""
            // Override webdriver detection
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false
            });

            // Override Chrome detection
            window.navigator.chrome = {
                runtime: {}
            };

            // Override plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });

            // Override languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
        """)

    def wait_for_jobs(self, page):
        """Wait for job listings to appear"""
        try:
            # Try multiple wait strategies
            print("  Waiting for jobs to load...")
            page.wait_for_selector('.job-card, [data-job], article', timeout=30000)
            print("  [OK] Jobs loaded")
        except TimeoutError:
            # Try scrolling to trigger lazy loading
            print("  Initial wait timed out, trying scroll...")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(2)

    def handle_pagination(self, page):
        """Handle pagination in browser"""
        page_count = 1

        while page_count < SETTINGS['max_pages_per_company']:
            # Look for "Load More" button
            try:
                load_more = page.query_selector('button:has-text("Load More"), button:has-text("Next"), a:has-text("Next")')
                if load_more and load_more.is_visible():
                    print(f"  Loading page {page_count + 1}...")
                    load_more.click()
                    time.sleep(random.uniform(2, 4))

                    # Extract new jobs
                    html = page.content()
                    soup = BeautifulSoup(html, 'lxml')

                    from extractors.job_extractor import JobExtractor
                    extractor = JobExtractor()
                    new_jobs = extractor.extract(soup, self.url)

                    # Avoid duplicates by checking if we already have these jobs
                    existing_links = {job.get('apply_link') for job in self.jobs}
                    unique_new_jobs = [job for job in new_jobs if job.get('apply_link') not in existing_links]

                    self.jobs.extend(unique_new_jobs)
                    print(f"  Found {len(unique_new_jobs)} new jobs (page {page_count + 1})")

                    page_count += 1
                else:
                    print("  No more pages found")
                    break
            except Exception as e:
                print(f"  Pagination ended: {e}")
                break
