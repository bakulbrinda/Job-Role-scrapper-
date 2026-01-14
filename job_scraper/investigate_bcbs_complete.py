"""
Thorough investigation of BCBS job portal to find more jobs
Check for filters, categories, and pagination
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import time
import re

def investigate_bcbs_complete():
    """Investigate BCBS Workday portal thoroughly"""

    base_url = 'https://bcbsa.wd1.myworkdayjobs.com/Careers'

    print('='*70)
    print('BCBS WORKDAY PORTAL - COMPLETE INVESTIGATION')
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

        # Get job count
        print('\n' + '='*70)
        print('JOB COUNT ANALYSIS')
        print('='*70)

        page_text = page.inner_text('body')

        # Look for job count patterns
        patterns = [
            r'(\d+)\s*jobs?',
            r'(\d+)\s*positions?',
            r'(\d+)\s*openings?',
            r'(\d+)\s*results?',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, page_text, re.IGNORECASE)
            if matches:
                print(f'Pattern "{pattern}" found: {matches}')

        # Check for filters
        print('\n' + '='*70)
        print('CHECKING FOR FILTERS/FACETS')
        print('='*70)

        # Location filters
        location_filters = page.query_selector_all('[data-automation-id="locationsFacet"] button, [data-automation-id="locationsFacet"] label')
        print(f'\nLocation filters: {len(location_filters)}')
        if location_filters:
            print('Locations available:')
            for i, loc in enumerate(location_filters[:20], 1):
                try:
                    text = loc.inner_text().strip()
                    if text:
                        print(f'  {i}. {text}')
                except:
                    pass

        # Job category filters
        category_filters = page.query_selector_all('[data-automation-id*="facet"] button, [data-automation-id*="facet"] label')
        print(f'\nTotal facet buttons/labels: {len(category_filters)}')

        # Try to find all facet containers
        facet_containers = page.query_selector_all('[data-automation-id*="facet"]')
        print(f'\nFacet containers found: {len(facet_containers)}')

        for i, container in enumerate(facet_containers, 1):
            try:
                automation_id = container.get_attribute('data-automation-id')
                print(f'\n{i}. Facet: {automation_id}')

                # Get all options in this facet
                options = container.query_selector_all('button, label')
                if options:
                    print(f'   Options: {len(options)}')
                    for j, opt in enumerate(options[:10], 1):
                        try:
                            text = opt.inner_text().strip()
                            if text:
                                print(f'     - {text}')
                        except:
                            pass
            except:
                pass

        # Check current job listings
        print('\n' + '='*70)
        print('CURRENT JOB LISTINGS')
        print('='*70)

        job_links = page.query_selector_all('a[data-automation-id="jobTitle"]')
        print(f'Job listings visible: {len(job_links)}')

        if job_links:
            print('\nFirst 5 job titles:')
            for i, link in enumerate(job_links[:5], 1):
                try:
                    title = link.inner_text().strip()
                    print(f'  {i}. {title}')
                except:
                    pass

        # Check pagination
        print('\n' + '='*70)
        print('PAGINATION CONTROLS')
        print('='*70)

        next_buttons = page.query_selector_all('button[aria-label*="next" i], button:has-text("Next"), [data-uxi-widget-type="nextButton"]')
        print(f'Next buttons found: {len(next_buttons)}')

        for i, btn in enumerate(next_buttons, 1):
            try:
                aria_label = btn.get_attribute('aria-label')
                is_visible = btn.is_visible()
                is_enabled = btn.is_enabled()
                print(f'{i}. aria-label: {aria_label}, visible: {is_visible}, enabled: {is_enabled}')
            except:
                pass

        # Check for "Show more" or "Load more" buttons
        load_more = page.query_selector_all('button:has-text("Show More"), button:has-text("Load More"), button:has-text("See More")')
        print(f'\nLoad more buttons: {len(load_more)}')

        # Try scrolling to see if more jobs load
        print('\n' + '='*70)
        print('TESTING INFINITE SCROLL')
        print('='*70)

        initial_count = len(page.query_selector_all('a[data-automation-id="jobTitle"]'))
        print(f'Initial job count: {initial_count}')

        for i in range(5):
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(2)
            current_count = len(page.query_selector_all('a[data-automation-id="jobTitle"]'))
            print(f'After scroll {i+1}: {current_count} jobs')
            if current_count > initial_count:
                print(f'  ✓ Loaded {current_count - initial_count} more jobs!')
                initial_count = current_count

        print('\n' + '='*70)
        print('ANALYSIS COMPLETE')
        print('='*70)
        print(f'\nFinal job count on page: {len(page.query_selector_all("a[data-automation-id=\"jobTitle\"]"))}')

        input('\n\nPress Enter to close browser...')
        browser.close()

if __name__ == '__main__':
    investigate_bcbs_complete()
