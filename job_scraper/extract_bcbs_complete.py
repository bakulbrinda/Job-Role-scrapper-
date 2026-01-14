"""
Extract ALL BCBS jobs from Workday portal with infinite scroll
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_bcbs_complete():
    """Extract ALL BCBS jobs using infinite scroll strategy"""

    base_url = 'https://bcbsa.wd1.myworkdayjobs.com/Careers'
    original_url = 'https://www.bcbs.com/about-us/jobs-careers'

    print('='*70)
    print('BCBS CAREERS - COMPLETE EXTRACTION')
    print('Strategy: Infinite scroll to load all jobs')
    print(f'Job Portal: {base_url}')
    print('='*70)

    jobs = []
    seen_urls = set()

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

        # Get total count if available
        try:
            page_text = page.inner_text('body')
            match = re.search(r'(\d+)\s*(?:jobs?|positions?)', page_text, re.IGNORECASE)
            if match:
                total_count = int(match.group(1))
                print(f'Target: {total_count} jobs\n')
        except:
            pass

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

                # Make full URL
                if not href.startswith('http'):
                    href = 'https://bcbsa.wd1.myworkdayjobs.com' + href

                # Use URL as unique identifier
                if href in seen_urls:
                    continue

                seen_urls.add(href)

                # Extract location from URL
                location = ''
                url_match = re.search(r'/job/([^/]+)/', href)
                if url_match:
                    loc_part = url_match.group(1)
                    # Convert "City-or-Washington-DC" to "City or Washington, DC"
                    # Convert "Chicago-IL" to "Chicago, IL"
                    loc_parts = loc_part.split('-')
                    if len(loc_parts) >= 2:
                        # Check if last part is a state code
                        last = loc_parts[-1]
                        if len(last) == 2 and last.isupper():
                            state = last
                            city = ' '.join(loc_parts[:-1])
                            location = f"{city}, {state}"
                        else:
                            # Join with spaces
                            location = ' '.join(loc_parts)
                    else:
                        location = loc_part.replace('-', ' ')

                jobs.append({
                    'title': title,
                    'apply_link': href,
                    'location': location,
                    'job_type': '',
                    'company_url': original_url
                })

                if idx % 50 == 0:
                    print(f'Processed {idx}/{len(job_links)} | Unique jobs: {len(jobs)}')

            except:
                continue

        print(f'\n✓ Extraction complete: {len(jobs)} unique jobs extracted')

        browser.close()

    return jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""
    csv_file = 'output/bcbs_jobs.csv'
    keys = ['title', 'apply_link', 'location', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    json_file = 'output/bcbs_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    print('\nStarting BCBS complete extraction...\n')

    jobs = extract_bcbs_complete()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total unique jobs extracted: {len(jobs)}')
    print(f'Previous attempt: 12 jobs')
    print(f'Improvement: {len(jobs) - 12} additional jobs')

    if len(jobs) > 0:
        save_jobs(jobs)
        print(f'\n✓ Results saved to:')
        print(f'  - output/bcbs_jobs.csv')
        print(f'  - output/bcbs_jobs.json')

    print('='*70)
