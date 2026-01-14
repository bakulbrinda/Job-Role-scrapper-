"""
Investigate GEICO Workday site structure to understand the 422 vs 77 discrepancy
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import time

def investigate_geico():
    """Investigate GEICO site structure"""

    base_url = 'https://geico.wd1.myworkdayjobs.com/External'

    print('='*70)
    print('GEICO SITE INVESTIGATION')
    print('='*70)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        print(f'\nNavigating to: {base_url}')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(10)

        # Check for filters
        print('\n' + '='*70)
        print('CHECKING FOR FILTERS/CATEGORIES')
        print('='*70)

        filter_containers = page.query_selector_all('[data-automation-id*="filter"], [data-automation-id*="facet"]')
        print(f'Found {len(filter_containers)} filter containers')

        # Check for location filters
        location_filters = page.query_selector_all('[data-automation-id="locationsFacet"] button, [data-automation-id="locationsFacet"] label')
        print(f'Location filters: {len(location_filters)}')
        if location_filters:
            print('Sample locations:')
            for i, loc in enumerate(location_filters[:10]):
                try:
                    print(f'  - {loc.inner_text()}')
                except:
                    pass

        # Check for job type filters
        job_type_filters = page.query_selector_all('[data-automation-id*="jobType"], [data-automation-id*="workerType"]')
        print(f'\nJob type filters: {len(job_type_filters)}')

        # Check pagination info
        print('\n' + '='*70)
        print('PAGINATION INFO')
        print('='*70)

        # Look for page info
        pagination_elements = page.query_selector_all('[data-automation-id*="page"], [aria-label*="page"]')
        print(f'Pagination elements: {len(pagination_elements)}')

        # Check if there's a "Show more" or "Load more" button
        show_more = page.query_selector_all('button:has-text("Show More"), button:has-text("Load More"), button:has-text("See More")')
        print(f'Show More buttons: {len(show_more)}')

        # Count current jobs
        job_links = page.query_selector_all('a[data-automation-id="jobTitle"]')
        print(f'\nCurrent job listings visible: {len(job_links)}')

        # Try to get total count from various locations
        print('\n' + '='*70)
        print('TOTAL COUNT SOURCES')
        print('='*70)

        # Method 1: Look for count text
        all_text = page.inner_text('body')
        import re
        matches = re.findall(r'(\d+)\s*(?:jobs?|positions?|openings?)', all_text, re.IGNORECASE)
        print(f'Text mentions of job counts: {matches}')

        # Method 2: Check specific elements
        count_selectors = [
            '[data-automation-id="totalJobsCount"]',
            '.css-9z7lqy',
            '[class*="count"]',
        ]
        for selector in count_selectors:
            try:
                elem = page.query_selector(selector)
                if elem:
                    print(f'{selector}: {elem.inner_text()}')
            except:
                pass

        # Check if jobs are duplicate across locations
        print('\n' + '='*70)
        print('ANALYZING JOB TITLES FOR DUPLICATES')
        print('='*70)

        titles = []
        for link in job_links:
            try:
                title = link.inner_text().strip()
                titles.append(title)
            except:
                pass

        unique_titles = set(titles)
        print(f'Total job listings: {len(titles)}')
        print(f'Unique job titles: {len(unique_titles)}')
        print(f'Duplicates: {len(titles) - len(unique_titles)}')

        if len(titles) > len(unique_titles):
            print('\nDuplicate titles found (sample):')
            from collections import Counter
            title_counts = Counter(titles)
            for title, count in title_counts.most_common(5):
                if count > 1:
                    print(f'  "{title}" appears {count} times')

        input('\nPress Enter to close browser...')

        browser.close()

if __name__ == '__main__':
    investigate_geico()
