"""
Extract Marsh jobs by intercepting network requests
Monitors API calls to capture job data directly
"""
import sys
sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')

from playwright.sync_api import sync_playwright
import json
import csv
import time
import re

def extract_marsh_via_intercept():
    """Extract jobs by monitoring network API calls"""

    print('='*70)
    print('MARSH CAREERS - NETWORK INTERCEPT METHOD')
    print('Target: 1,718 jobs')
    print('='*70)

    # Load existing jobs
    existing_jobs = []
    seen_ids = set()
    try:
        with open('output/marsh_jobs.json', 'r', encoding='utf-8') as f:
            existing_jobs = json.load(f)
            for job in existing_jobs:
                if 'apply_link' in job:
                    match = re.search(r'/job/([^/?]+)', job['apply_link'])
                    if match:
                        seen_ids.add(match.group(1))
        print(f'Loaded {len(existing_jobs)} existing jobs with {len(seen_ids)} unique IDs\n')
    except:
        print('No existing jobs found, starting fresh\n')

    all_jobs = existing_jobs.copy()
    captured_api_data = []

    url = 'https://careers.marsh.com/global/en/search-results'

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Set up request/response interception
        def handle_response(response):
            """Capture API responses containing job data"""
            try:
                url = response.url
                # Look for API endpoints that might contain job data
                if any(keyword in url.lower() for keyword in ['widget', 'api', 'job', 'search', 'results']):
                    if response.status == 200:
                        try:
                            data = response.json()
                            # Check if response contains job data
                            if isinstance(data, dict):
                                # Look for common job data patterns
                                if 'jobs' in data or 'results' in data or 'hits' in data:
                                    print(f'\n✓ Captured API response from: {url}')
                                    print(f'  Response data keys: {list(data.keys())[:10]}')
                                    captured_api_data.append({
                                        'url': url,
                                        'data': data
                                    })
                        except:
                            pass
            except:
                pass

        # Attach response handler
        page.on('response', handle_response)

        # Navigate to page
        print(f'Navigating to {url}...\n')
        page.goto(url, wait_until='networkidle', timeout=60000)
        print('Page loaded, waiting for API calls...\n')
        time.sleep(8)

        # Try clicking through pages to trigger more API calls
        for page_num in range(1, 11):  # Try first 10 pages to analyze pattern
            print(f'{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            time.sleep(4)

            # Extract visible jobs
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Visible job links: {len(job_links)}')

            # Try to click Next
            try:
                next_btn = page.query_selector('a:has-text("Next"), button:has-text("Next")')
                if next_btn and next_btn.is_visible():
                    print('Clicking Next...')
                    next_btn.click()
                    time.sleep(5)  # Wait for API call
                else:
                    print('No Next button found')
                    break
            except Exception as e:
                print(f'Next click failed: {e}')
                break

        browser.close()

    # Analyze captured data
    print(f'\n{"="*70}')
    print('CAPTURED API DATA ANALYSIS')
    print(f'{"="*70}')
    print(f'Total API responses captured: {len(captured_api_data)}\n')

    # Save captured data for analysis
    if captured_api_data:
        analysis_file = 'output/marsh_api_captured.json'
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(captured_api_data, f, indent=2, ensure_ascii=False)
        print(f'✓ Saved API data to {analysis_file}')

        # Try to extract jobs from captured data
        for item in captured_api_data:
            data = item['data']
            print(f'\nAnalyzing API response from: {item["url"]}')

            # Try different data structures
            jobs_data = None
            if 'eagerLoadRefineSearch' in data:
                jobs_data = data['eagerLoadRefineSearch']
            elif 'refineSearch' in data:
                jobs_data = data['refineSearch']
            elif 'jobs' in data:
                jobs_data = data['jobs']
            elif 'results' in data:
                jobs_data = data['results']
            elif 'hits' in data:
                jobs_data = data['hits']

            if jobs_data:
                print(f'  Found job data structure: {type(jobs_data)}')
                if isinstance(jobs_data, list):
                    print(f'  Contains {len(jobs_data)} items')
                elif isinstance(jobs_data, dict):
                    print(f'  Data keys: {list(jobs_data.keys())[:10]}')

    else:
        print('⚠ No API responses captured')
        print('\nThis means either:')
        print('1. The site loads data server-side (not via API)')
        print('2. The API calls are happening too fast to capture')
        print('3. The site uses a non-standard data loading method')

    return all_jobs

if __name__ == '__main__':
    print('\nStarting Marsh network intercept extraction...\n')
    jobs = extract_marsh_via_intercept()
    print(f'\nExtraction complete: {len(jobs)} total jobs')
