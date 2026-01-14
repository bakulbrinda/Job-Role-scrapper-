"""
Investigate Anthem/Elevance Health careers site for filters and categories
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import time

def investigate_anthem():
    """Investigate Anthem site for filters"""

    base_url = 'https://careers.elevancehealth.com/'

    print('='*70)
    print('ANTHEM/ELEVANCE HEALTH - SITE INVESTIGATION')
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

        print(f'Current URL: {page.url}')
        print('Page title:', page.title())

        # Look for filters
        print('\n' + '='*70)
        print('CHECKING FOR FILTERS/CATEGORIES')
        print('='*70)

        # Check for filter containers
        filter_containers = page.query_selector_all('[class*="filter"], [class*="facet"], [id*="filter"], [id*="facet"]')
        print(f'Filter containers found: {len(filter_containers)}')

        # Check for category/department filters
        category_elements = page.query_selector_all('button, label, a')
        relevant_categories = []

        for elem in category_elements:
            try:
                text = elem.inner_text().strip()
                # Look for filter-like text
                if any(keyword in text.lower() for keyword in ['category', 'department', 'location', 'type', 'level']):
                    if len(text) < 100:
                        relevant_categories.append(text)
            except:
                pass

        if relevant_categories:
            print(f'\nRelevant filter elements: {len(relevant_categories)}')
            print('Sample:', relevant_categories[:10])

        # Check for expandable sections
        print('\n' + '='*70)
        print('CHECKING FOR EXPANDABLE SECTIONS')
        print('='*70)

        show_more = page.query_selector_all('button:has-text("Show More"), button:has-text("Show All"), button:has-text("View All")')
        print(f'Show More buttons: {len(show_more)}')

        # Check page structure
        print('\n' + '='*70)
        print('PAGE STRUCTURE ANALYSIS')
        print('='*70)

        # Get all links
        all_links = page.query_selector_all('a')
        job_related_links = []

        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.inner_text().strip()
                if href and ('/job' in href.lower() or 'search' in href.lower() or 'browse' in href.lower()):
                    if text and len(text) < 100:
                        job_related_links.append((text, href))
            except:
                pass

        print(f'Job-related links found: {len(job_related_links)}')
        if job_related_links:
            print('\nSample links:')
            for text, href in job_related_links[:10]:
                print(f'  - {text}: {href[:80]}...')

        # Check for search functionality
        print('\n' + '='*70)
        print('SEARCH FUNCTIONALITY')
        print('='*70)

        search_inputs = page.query_selector_all('input[type="search"], input[placeholder*="search" i], input[id*="search"]')
        print(f'Search inputs found: {len(search_inputs)}')

        input('\n\nPress Enter to close browser...')
        browser.close()

if __name__ == '__main__':
    investigate_anthem()
