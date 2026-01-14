"""
Complete GEICO extraction with infinite scroll strategy
Workday sites load jobs dynamically, need scroll-based approach
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_geico_complete():
    """Extract all GEICO jobs using infinite scroll"""

    base_url = 'https://geico.wd1.myworkdayjobs.com/External'

    print('='*70)
    print('GEICO CAREERS - COMPLETE EXTRACTION')
    print('Strategy: Infinite scroll to load all jobs')
    print(f'URL: {base_url}')
    print('='*70)

    jobs = []
    seen_ids = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        print(f'\nNavigating to: {base_url}')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(8)

        # Get total count
        try:
            count_elements = page.query_selector_all('*')
            for elem in count_elements:
                try:
                    text = elem.inner_text()
                    if 'jobs' in text.lower():
                        match = re.search(r'(\d+)\s*jobs', text, re.IGNORECASE)
                        if match:
                            total_count = int(match.group(1))
                            print(f'Target: {total_count} jobs\n')
                            break
                except:
                    continue
        except:
            print('Could not determine total count\n')

        # Strategy: Scroll to bottom repeatedly to load all jobs
        print('Loading all jobs via infinite scroll...\n')

        scroll_attempts = 0
        max_scroll_attempts = 100
        previous_count = 0
        no_change_count = 0

        while scroll_attempts < max_scroll_attempts:
            # Scroll down
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(random.uniform(2, 3))

            # Count current job links
            current_links = page.query_selector_all('a[data-automation-id="jobTitle"]')
            current_count = len(current_links)

            if current_count > previous_count:
                print(f'Scroll {scroll_attempts + 1}: Loaded {current_count} job listings')
                previous_count = current_count
                no_change_count = 0
            else:
                no_change_count += 1
                if no_change_count >= 5:
                    print(f'No new jobs loaded after 5 scrolls. Total listings: {current_count}')
                    break

            scroll_attempts += 1

            # Safety check
            if current_count >= 500:
                print(f'Reached {current_count} listings, stopping scroll')
                break

        print(f'\n✓ Finished loading. Total job listings on page: {current_count}')
        print('Extracting job details...\n')

        # Now extract all jobs
        job_links = page.query_selector_all('a[data-automation-id="jobTitle"]')
        print(f'Found {len(job_links)} job links to process\n')

        for idx, link in enumerate(job_links, 1):
            try:
                href = link.get_attribute('href')
                title = link.inner_text().strip()

                if not href or not title or len(title) < 3:
                    continue

                # Extract job ID
                match = re.search(r'/job/([^/?]+)', href)
                if not match:
                    # Try alternative ID extraction
                    match = re.search(r'_([A-Z0-9]+)$', href)
                    if not match:
                        continue

                job_id = match.group(1)

                if job_id in seen_ids:
                    continue

                seen_ids.add(job_id)

                if not href.startswith('http'):
                    href = 'https://geico.wd1.myworkdayjobs.com' + href

                # Extract location from parent element
                location = ''
                try:
                    parent = link.evaluate_handle('el => el.closest("li")')
                    if parent:
                        parent_text = parent.as_element().inner_text()
                        lines = [l.strip() for l in parent_text.split('\n') if l.strip()]
                        # Location is typically second line in Workday listings
                        if len(lines) >= 2:
                            # First line is title, check remaining lines for location
                            for line in lines[1:]:
                                # Location usually has comma or contains state/city
                                if ',' in line or any(x in line.lower() for x in ['remote', 'hybrid', 'fl', 'va', 'tx', 'ca', 'ny']):
                                    location = line
                                    break
                except:
                    pass

                jobs.append({
                    'title': title,
                    'category': '',
                    'apply_link': href,
                    'location': location,
                    'department': '',
                    'job_type': '',
                    'company_url': base_url
                })

                if idx % 50 == 0:
                    print(f'Processed {idx}/{len(job_links)} | Unique jobs: {len(jobs)}')

            except Exception as e:
                continue

        print(f'\n✓ Extraction complete: {len(jobs)} unique jobs extracted')

        browser.close()

    return jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""
    csv_file = 'output/geico_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    json_file = 'output/geico_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    print('\nStarting GEICO complete extraction...\n')

    jobs = extract_geico_complete()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total unique jobs extracted: {len(jobs)}')
    print(f'Previous attempt: 77 jobs')
    print(f'Improvement: {len(jobs) - 77} additional jobs')

    if len(jobs) > 0:
        save_jobs(jobs)
        print(f'\n✓ Results saved to:')
        print(f'  - output/geico_jobs.csv')
        print(f'  - output/geico_jobs.json')

    print('='*70)
