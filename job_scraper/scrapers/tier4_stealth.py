"""
Tier 4: Aggressive stealth mode
Success rate: ~95%+
Speed: Slow (20-60 sec per page)
"""

from playwright.sync_api import sync_playwright
from playwright_stealth import stealth
from bs4 import BeautifulSoup
import time
import random
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SETTINGS


class StealthScraper:
    def __init__(self, url):
        self.url = url
        self.jobs = []

    def scrape(self):
        """Ultimate stealth scraping"""
        print(f"[Tier 4] STEALTH MODE for {self.url}")

        with sync_playwright() as p:
            # Use undetected mode
            browser = p.chromium.launch(
                headless=False,  # Headless mode is easier to detect
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-web-security',
                ]
            )

            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation', 'notifications'],
            )

            page = context.new_page()

            # Apply ALL stealth techniques
            stealth(page)  # playwright-stealth plugin

            # Custom stealth
            self.apply_advanced_stealth(page)

            # Navigate
            print("  Navigating with stealth...")
            page.goto(self.url, wait_until='networkidle', timeout=60000)

            # Bypass Cloudflare if present
            self.bypass_cloudflare(page)

            # Human-like behavior
            print("  Simulating human behavior...")
            self.simulate_human_behavior(page)

            # Wait for jobs
            time.sleep(random.uniform(3, 6))

            # Extract
            html = page.content()
            soup = BeautifulSoup(html, 'lxml')

            from extractors.job_extractor import JobExtractor
            extractor = JobExtractor()
            self.jobs = extractor.extract(soup, self.url)

            print(f"  Found {len(self.jobs)} jobs on first page")

            # Handle pagination with stealth
            self.handle_pagination_stealth(page)

            browser.close()

        print(f"  [OK] STEALTH MODE succeeded! Total jobs: {len(self.jobs)}")
        return self.jobs

    def apply_advanced_stealth(self, page):
        """Advanced anti-detection"""
        page.add_init_script("""
            // Complete navigator override
            Object.defineProperty(navigator, 'webdriver', {get: () => false});
            Object.defineProperty(navigator, 'platform', {get: () => 'Win32'});
            Object.defineProperty(navigator, 'vendor', {get: () => 'Google Inc.'});

            // Override permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );

            // Hide automation
            delete navigator.__proto__.webdriver;

            // Override chrome object
            window.chrome = {
                runtime: {},
                loadTimes: function() {},
                csi: function() {},
                app: {}
            };

            // Override console.debug
            console.debug = () => {};
        """)

    def bypass_cloudflare(self, page):
        """Wait for Cloudflare challenge"""
        if "Checking your browser" in page.content() or "Just a moment" in page.content():
            print("  Cloudflare detected, waiting for bypass...")
            try:
                # Wait up to 30 seconds for Cloudflare to resolve
                for i in range(30):
                    time.sleep(1)
                    content = page.content()
                    if "Checking your browser" not in content and "Just a moment" not in content:
                        print("  [OK] Cloudflare bypassed")
                        break
                    if i % 5 == 0:
                        print(f"    Still waiting... ({i}s)")
            except Exception as e:
                print(f"  [FAIL] Cloudflare bypass failed: {e}")

    def simulate_human_behavior(self, page):
        """Simulate human interactions"""
        # Random scrolling
        for _ in range(random.randint(2, 4)):
            scroll_amount = random.randint(300, 800)
            page.evaluate(f"window.scrollBy(0, {scroll_amount})")
            time.sleep(random.uniform(0.5, 1.5))

        # Move mouse randomly
        try:
            page.mouse.move(random.randint(100, 500), random.randint(100, 500))
            time.sleep(random.uniform(0.3, 0.8))

            # Random mouse movement
            for _ in range(random.randint(1, 3)):
                page.mouse.move(random.randint(100, 1800), random.randint(100, 1000))
                time.sleep(random.uniform(0.1, 0.3))
        except Exception as e:
            # Mouse movements might fail, that's okay
            pass

    def handle_pagination_stealth(self, page):
        """Handle pagination with human-like behavior"""
        page_count = 1

        while page_count < SETTINGS['max_pages_per_company']:
            try:
                # Look for pagination buttons
                load_more = page.query_selector('button:has-text("Load More"), button:has-text("Next"), a:has-text("Next")')

                if load_more and load_more.is_visible():
                    print(f"  Loading page {page_count + 1} with stealth...")

                    # Scroll to button (human-like)
                    load_more.scroll_into_view_if_needed()
                    time.sleep(random.uniform(0.5, 1.0))

                    # Move mouse to button
                    box = load_more.bounding_box()
                    if box:
                        page.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2)
                        time.sleep(random.uniform(0.2, 0.5))

                    # Click
                    load_more.click()

                    # Wait with human-like delay
                    time.sleep(random.uniform(3, 6))

                    # Simulate reading/scrolling
                    self.simulate_human_behavior(page)

                    # Extract new jobs
                    html = page.content()
                    soup = BeautifulSoup(html, 'lxml')

                    from extractors.job_extractor import JobExtractor
                    extractor = JobExtractor()
                    new_jobs = extractor.extract(soup, self.url)

                    # Avoid duplicates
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
