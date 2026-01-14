"""
Extract ALL GEICO jobs including same roles in different locations
Do NOT deduplicate - each location-specific posting is a separate entry
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_geico_all():
    """Extract ALL GEICO job postings without deduplication"""

    base_url = 'https://geico.wd1.myworkdayjobs.com/External'

    print('='*70)
    print('GEICO CAREERS - EXTRACT ALL POSTINGS')
    print('Strategy: Extract every posting (no deduplication)')
    print(f'URL: {base_url}')
    print('='*70)

    jobs = []
    seen_urls = set()  # Use URL as unique identifier, not job ID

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
            count_selectors = [
                'text=/\\d+ jobs/i',
                '[data-automation-id="totalJobsCount"]',
            ]

            for selector in count_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text()
                        match = re.search(r'(\d+)', text)
                        if match:
                            total_count = int(match.group(1))
                            print(f'Target: {total_count} total postings\n')
                            break
                except:
                    continue
        except:
            pass

        page_num = 1
        max_pages = 100
        consecutive_no_new = 0

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            time.sleep(random.uniform(3, 5))

            # Wait for job listings
            try:
                page.wait_for_selector('[data-automation-id="compositeContainer"]', timeout=10000)
            except:
                pass

            # Scroll to ensure all jobs on page are loaded
            for i in range(3):
                page.evaluate('window.scrollBy(0, window.innerHeight)')
                time.sleep(1)

            # Extract job links
            job_links = page.query_selector_all('a[data-automation-id="jobTitle"]')
            print(f'Found {len(job_links)} job listings on page')

            new_jobs = 0

            for link in job_links:
                try:
                    href = link.get_attribute('href')
                    title = link.inner_text().strip()

                    if not href or not title or len(title) < 3:
                        continue

                    # Make full URL
                    if not href.startswith('http'):
                        href = 'https://geico.wd1.myworkdayjobs.com' + href

                    # Use FULL URL as unique identifier (not job ID)
                    # This way same role in different locations = different entries
                    if href in seen_urls:
                        continue

                    seen_urls.add(href)
                    new_jobs += 1

                    # Extract location from parent element
                    location = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            lines = [l.strip() for l in parent_text.split('\n') if l.strip()]

                            # Find location line (typically after title)
                            for i, line in enumerate(lines):
                                if line == title and i + 1 < len(lines):
                                    # Next line might be location
                                    next_line = lines[i + 1]
                                    if ',' in next_line or any(x in next_line.lower() for x in ['remote', 'fl', 'va', 'tx', 'ca', 'ny', 'md']):
                                        location = next_line
                                        break
                    except:
                        pass

                    # Try to extract job type from parent text
                    job_type = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            if 'full time' in parent_text.lower():
                                job_type = 'Full-time'
                            elif 'part time' in parent_text.lower():
                                job_type = 'Part-time'
                    except:
                        pass

                    jobs.append({
                        'title': title,
                        'category': '',
                        'apply_link': href,
                        'location': location,
                        'department': '',
                        'job_type': job_type,
                        'company_url': base_url
                    })

                except Exception as e:
                    continue

            print(f'New postings: {new_jobs} | Total: {len(jobs)}')

            if new_jobs == 0:
                consecutive_no_new += 1
                print(f'⚠ No new postings ({consecutive_no_new}/5 consecutive)')
            else:
                consecutive_no_new = 0

            if consecutive_no_new >= 5:
                print('Stopping - no new postings found')
                break

            # Save checkpoint
            if page_num % 10 == 0:
                save_jobs(jobs)
                print(f'✓ Checkpoint: {len(jobs)} postings saved')

            # Try to click Next button
            next_clicked = False

            next_selectors = [
                'button[data-uxi-widget-type="nextButton"]',
                'button[aria-label*="next" i]',
                'button:has-text("Next")',
                '[data-automation-id="nextButton"]',
            ]

            for selector in next_selectors:
                try:
                    next_btn = page.query_selector(selector)
                    if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                        next_btn.scroll_into_view_if_needed()
                        time.sleep(1)
                        next_btn.click(timeout=5000)
                        print('✓ Clicked Next')
                        time.sleep(5)
                        next_clicked = True
                        break
                except:
                    continue

            if not next_clicked:
                print('No more pages')
                break

            page_num += 1

            # Safety limit
            if len(jobs) >= 500:
                print(f'Reached {len(jobs)} postings - safety limit')
                break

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
    print('\nStarting GEICO ALL postings extraction...\n')

    jobs = extract_geico_all()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total postings extracted: {len(jobs)}')
    print(f'Target was: 422 postings')

    if len(jobs) >= 400:
        print(f'✓ SUCCESS: Extracted {len(jobs)/422*100:.1f}% of target')

    if len(jobs) > 0:
        save_jobs(jobs)
        print(f'\n✓ Results saved to:')
        print(f'  - output/geico_jobs.csv')
        print(f'  - output/geico_jobs.json')

    print('='*70)
