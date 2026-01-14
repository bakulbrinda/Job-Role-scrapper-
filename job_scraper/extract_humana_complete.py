"""
Complete Humana extraction with robust pagination
Target: ALL 2,204+ jobs (10 per page = 221 pages)
Previous attempt: Only got 380 jobs (stopped too early)
Strategy: Continue from existing jobs + use multiple pagination methods
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_humana_complete():
    """Extract ALL Humana jobs with robust pagination"""

    print('='*70)
    print('HUMANA CAREERS - COMPLETE RE-EXTRACTION')
    print('Target: 2,204+ jobs')
    print('Previous: 380 jobs (17%)')
    print('Strategy: Load existing + continue extraction')
    print('='*70)

    # Load existing jobs
    existing_jobs = []
    seen_ids = set()
    try:
        with open('output/humana_jobs.json', 'r', encoding='utf-8') as f:
            existing_jobs = json.load(f)
            for job in existing_jobs:
                match = re.search(r'/job/([^/?]+)', job['apply_link'])
                if match:
                    seen_ids.add(match.group(1))
        print(f'Loaded {len(existing_jobs)} existing jobs\n')
    except:
        print('No existing jobs found\n')

    all_jobs = existing_jobs.copy()
    base_url = 'https://careers.humana.com/us/en/search-results'

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Navigate to search results
        print(f'Navigating to: {base_url}')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(8)

        # Get initial page state
        print('Analyzing page structure...')
        time.sleep(3)

        page_num = 1
        max_pages = 250
        consecutive_no_new = 0
        max_consecutive = 10  # Increased tolerance

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            time.sleep(random.uniform(3, 5))

            # Extract jobs from current page
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Found {len(job_links)} job links')

            new_jobs = 0

            for link in job_links:
                try:
                    href = link.get_attribute('href')
                    title = link.inner_text().strip()

                    if not href or not title or len(title) < 5:
                        continue

                    match = re.search(r'/job/([^/?]+)', href)
                    if not match:
                        continue

                    job_id = match.group(1)

                    if job_id in seen_ids:
                        continue

                    seen_ids.add(job_id)
                    new_jobs += 1

                    if not href.startswith('http'):
                        href = 'https://careers.humana.com' + href

                    # Extract location from parent
                    location = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li, article, div.job-item")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            lines = [l.strip() for l in parent_text.split('\n') if l.strip()]
                            for line in lines:
                                if line != title and ',' in line and len(line) < 100:
                                    location = line
                                    break
                    except:
                        pass

                    all_jobs.append({
                        'title': title,
                        'category': 'General',
                        'apply_link': href,
                        'location': location,
                        'department': '',
                        'job_type': '',
                        'company_url': base_url
                    })

                except:
                    continue

            print(f'New jobs: {new_jobs} | Total: {len(all_jobs)}')

            if new_jobs == 0:
                consecutive_no_new += 1
                print(f'⚠ No new jobs ({consecutive_no_new}/{max_consecutive} consecutive)')
            else:
                consecutive_no_new = 0

            # Stop if too many consecutive pages with no new jobs
            if consecutive_no_new >= max_consecutive:
                print(f'\n⚠ Stopped after {max_consecutive} consecutive pages with no new jobs')
                print('Possible reasons:')
                print('  1. Reached end of available jobs')
                print('  2. Pagination stopped working')
                print('  3. All remaining jobs already extracted')
                break

            # Save checkpoint
            if page_num % 20 == 0:
                save_jobs(all_jobs)
                print(f'✓ Checkpoint: {len(all_jobs)} jobs saved')

            # Try multiple pagination methods
            next_clicked = False

            # Method 1: Click Next button
            try:
                next_selectors = [
                    'button:has-text("Next"):visible',
                    'a:has-text("Next"):visible',
                    'button[aria-label*="Next"]:visible',
                    'a[aria-label*="Next"]:visible',
                ]

                for selector in next_selectors:
                    try:
                        next_btn = page.query_selector(selector)
                        if next_btn:
                            next_btn.scroll_into_view_if_needed()
                            time.sleep(1)
                            next_btn.click(timeout=5000)
                            print('✓ Clicked Next (method 1)')
                            time.sleep(5)
                            next_clicked = True
                            break
                    except:
                        continue
            except:
                pass

            # Method 2: Click page number
            if not next_clicked:
                try:
                    next_page = page_num + 1
                    page_link = page.query_selector(f'button:has-text("{next_page}"):visible, a:has-text("{next_page}"):visible')
                    if page_link:
                        page_link.click(timeout=5000)
                        print(f'✓ Clicked page {next_page} (method 2)')
                        time.sleep(5)
                        next_clicked = True
                except:
                    pass

            # Method 3: Scroll to load more
            if not next_clicked:
                try:
                    old_height = page.evaluate('document.body.scrollHeight')
                    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                    time.sleep(4)
                    new_height = page.evaluate('document.body.scrollHeight')

                    if new_height > old_height:
                        print('✓ Loaded more via scroll (method 3)')
                        next_clicked = True
                except:
                    pass

            # Method 4: Try URL parameter modification
            if not next_clicked and page_num <= 5:  # Only try first few pages
                try:
                    # Try navigating with offset parameter
                    offset = page_num * 10
                    url_with_offset = f'{base_url}?from={offset}'
                    page.goto(url_with_offset, wait_until='networkidle', timeout=30000)
                    print(f'✓ Navigated with offset={offset} (method 4)')
                    time.sleep(5)
                    next_clicked = True
                except:
                    pass

            if not next_clicked:
                print('✗ Could not advance to next page')

                # If we've extracted a significant number of jobs, this might be normal
                if len(all_jobs) >= 2000:
                    print(f'✓ Extracted {len(all_jobs)} jobs - likely near complete')
                    break

            page_num += 1

            # Safety limit
            if len(all_jobs) >= 2500:
                print(f'✓ Reached safety limit: {len(all_jobs)} jobs')
                break

        browser.close()

    return all_jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""
    csv_file = 'output/humana_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    json_file = 'output/humana_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    jobs = extract_humana_complete()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total jobs: {len(jobs)}')
    print(f'Target: 2,204 jobs')
    print(f'Previous: 380 jobs')
    print(f'Completion: {len(jobs)/2204*100:.1f}%')

    if len(jobs) >= 1170:
        print(f'✓ SUCCESS: Exceeded minimum target (1,170 jobs)')
    elif len(jobs) > 380:
        print(f'✓ IMPROVEMENT: Got {len(jobs) - 380} more jobs than previous attempt')
    else:
        print(f'⚠ Need more jobs to reach target')

    save_jobs(jobs)
    print(f'\n✓ Saved to: output/humana_jobs.csv')
    print(f'✓ Saved to: output/humana_jobs.json')
    print('='*70)
