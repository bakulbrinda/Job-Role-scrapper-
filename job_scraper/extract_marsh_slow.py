"""
Extract remaining Marsh jobs using slower, stealthier approach
Continues from existing extraction with longer delays
"""
import sys
sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')
sys.stderr.reconfigure(line_buffering=True, encoding='utf-8')

from playwright.sync_api import sync_playwright
import json
import csv
import re
import time
import random

def load_existing_jobs():
    """Load already extracted jobs to avoid duplicates"""
    try:
        with open('output/marsh_jobs.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            jobs = list(reader)
            seen_ids = set()
            for job in jobs:
                match = re.search(r'/job/([^/?]+)', job['apply_link'])
                if match:
                    seen_ids.add(match.group(1))
            print(f'Loaded {len(jobs)} existing jobs with {len(seen_ids)} unique IDs', flush=True)
            return jobs, seen_ids
    except:
        return [], set()

def extract_marsh_remaining():
    """Extract remaining Marsh jobs with stealth mode"""

    print('='*70, flush=True)
    print('MARSH CAREERS - STEALTH MODE EXTRACTION', flush=True)
    print('Target: Continue to 1,721 total jobs', flush=True)
    print('='*70, flush=True)

    existing_jobs, seen_ids = load_existing_jobs()
    url = 'https://careers.marsh.com/global/en/search-results'

    all_jobs = existing_jobs.copy()
    page_num = 1
    max_pages = 200
    consecutive_empty = 0

    with sync_playwright() as p:
        # Launch with more realistic browser settings
        browser = p.chromium.launch(
            headless=False,  # Run visible to appear more human-like
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage'
            ]
        )

        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        page = context.new_page()

        # Navigate slowly
        print(f'\nNavigating to: {url}', flush=True)
        page.goto(url, wait_until='networkidle', timeout=90000)
        print('Page loaded, waiting...', flush=True)

        # Random human-like delay
        time.sleep(random.uniform(8, 12))

        # Simulate human behavior - scroll a bit
        page.evaluate('window.scrollTo(0, 300)')
        time.sleep(random.uniform(1, 2))

        while page_num <= max_pages:
            print(f'\n{"="*70}', flush=True)
            print(f'PAGE {page_num}', flush=True)
            print(f'{"="*70}', flush=True)

            # Random delay between pages (7-12 seconds)
            delay = random.uniform(7, 12)
            print(f'Waiting {delay:.1f}s before extracting...', flush=True)
            time.sleep(delay)

            # Simulate human scrolling
            page.evaluate('window.scrollTo(0, document.body.scrollHeight / 2)')
            time.sleep(random.uniform(0.5, 1.5))

            # Find job links
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Found {len(job_links)} job link elements', flush=True)

            if len(job_links) == 0:
                consecutive_empty += 1
                print(f'No jobs found ({consecutive_empty} consecutive empty pages)', flush=True)

                if consecutive_empty >= 3:
                    print('Too many empty pages - stopping', flush=True)
                    break
            else:
                consecutive_empty = 0

            # Extract jobs
            new_jobs = 0
            for link in job_links:
                try:
                    title = link.inner_text().strip()
                    href = link.get_attribute('href')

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
                        href = 'https://careers.marsh.com' + href

                    all_jobs.append({
                        'title': title,
                        'category': 'General',
                        'apply_link': href,
                        'location': '',
                        'department': '',
                        'job_type': '',
                        'company_url': url
                    })

                except:
                    continue

            print(f'Extracted {new_jobs} new jobs | Total: {len(all_jobs)}', flush=True)

            # Save checkpoint every 10 pages
            if page_num % 10 == 0:
                save_jobs(all_jobs)
                print(f'Checkpoint saved at page {page_num}', flush=True)

            # Try to find Next button
            next_clicked = False

            # Simulate reading the page
            time.sleep(random.uniform(1, 2))

            try:
                # Try link first
                next_btn = page.query_selector('a:has-text("Next")')
                if next_btn and next_btn.is_visible():
                    # Scroll button into view (human-like)
                    next_btn.scroll_into_view_if_needed()
                    time.sleep(random.uniform(0.5, 1))

                    print('Clicking Next...', flush=True)
                    next_btn.click()
                    next_clicked = True
                else:
                    # Try button
                    next_btn = page.query_selector('button:has-text("Next")')
                    if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                        next_btn.scroll_into_view_if_needed()
                        time.sleep(random.uniform(0.5, 1))
                        next_btn.click()
                        next_clicked = True

            except Exception as e:
                print(f'Next button click failed: {e}', flush=True)

            if not next_clicked:
                print('No more pages available', flush=True)
                break

            page_num += 1

            # Safety check
            if new_jobs == 0 and consecutive_empty >= 2:
                print('No progress being made - stopping', flush=True)
                break

        browser.close()

    return all_jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""

    # CSV
    csv_file = 'output/marsh_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    # JSON
    json_file = 'output/marsh_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f'Saved {len(jobs)} jobs to files', flush=True)

if __name__ == '__main__':
    print('\nStarting Marsh slow extraction...', flush=True)

    jobs = extract_marsh_remaining()

    print(f'\n{"="*70}', flush=True)
    print('EXTRACTION COMPLETE', flush=True)
    print(f'{"="*70}', flush=True)
    print(f'Total jobs: {len(jobs)}', flush=True)
    print(f'Target: 1,721 jobs', flush=True)

    if len(jobs) > 0:
        completion = (len(jobs) / 1721) * 100
        print(f'Completion: {completion:.1f}%', flush=True)
        save_jobs(jobs)

    print('='*70, flush=True)
