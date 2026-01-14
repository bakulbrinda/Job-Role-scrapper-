"""
Investigate BCBS careers page structure
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import time

def investigate_bcbs():
    """Investigate BCBS site structure"""

    base_url = 'https://www.bcbs.com/about-us/jobs-careers'

    print('='*70)
    print('BCBS SITE INVESTIGATION')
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
        print(f'Page title: {page.title()}')

        print('\n' + '='*70)
        print('LOOKING FOR JOB PORTAL LINKS')
        print('='*70)

        # Get all links on the page
        all_links = page.query_selector_all('a')
        print(f'Total links on page: {len(all_links)}')

        # Look for external job portal links
        job_portal_keywords = ['career', 'job', 'apply', 'workday', 'taleo', 'icims', 'recruit']
        relevant_links = []

        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.inner_text().strip()

                if href and any(keyword in href.lower() or keyword in text.lower() for keyword in job_portal_keywords):
                    relevant_links.append((text, href))
            except:
                continue

        print(f'\nRelevant links found: {len(relevant_links)}')
        for i, (text, href) in enumerate(relevant_links[:20], 1):
            print(f'{i}. Text: "{text[:60]}"')
            print(f'   URL: {href[:100]}')
            print()

        # Check for embedded job widgets or iframes
        print('=' * 70)
        print('CHECKING FOR IFRAMES')
        print('=' * 70)
        iframes = page.query_selector_all('iframe')
        print(f'iframes found: {len(iframes)}')
        for i, iframe in enumerate(iframes, 1):
            try:
                src = iframe.get_attribute('src')
                print(f'{i}. iframe src: {src}')
            except:
                pass

        # Check page text for clues
        print('\n' + '=' * 70)
        print('PAGE TEXT ANALYSIS')
        print('=' * 70)
        page_text = page.inner_text('body')

        # Look for mentions of job boards
        if 'workday' in page_text.lower():
            print('✓ Mentions "Workday"')
        if 'taleo' in page_text.lower():
            print('✓ Mentions "Taleo"')
        if 'icims' in page_text.lower():
            print('✓ Mentions "iCIMS"')

        # Look for company names
        if 'blue cross' in page_text.lower():
            print('✓ Mentions "Blue Cross"')
        if 'blue shield' in page_text.lower():
            print('✓ Mentions "Blue Shield"')

        input('\n\nPress Enter to close browser and exit...')
        browser.close()

if __name__ == '__main__':
    investigate_bcbs()
