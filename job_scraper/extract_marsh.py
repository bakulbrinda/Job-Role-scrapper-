"""
Extract ALL jobs from Marsh careers page
Target: 1,721 jobs
"""
import sys
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

from playwright.sync_api import sync_playwright
import json
import csv
import re
import time

def extract_marsh_jobs():
    """Extract all Marsh jobs with robust pagination"""

    print('='*70, flush=True)
    print('MARSH CAREERS - COMPREHENSIVE EXTRACTION', flush=True)
    print('Target: 1,721 jobs', flush=True)
    print('='*70, flush=True)

    url = 'https://careers.marsh.com/global/en/search-results'

    all_jobs = []
    seen_ids = set()
    page_num = 1
    max_pages = 200

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Navigate to jobs page
        print(f'\nNavigating to: {url}', flush=True)
        page.goto(url, wait_until='networkidle', timeout=90000)
        print('Page loaded, waiting for jobs to render...', flush=True)
        page.wait_for_timeout(10000)  # Wait 10 seconds for initial load

        while page_num <= max_pages:
            print(f'\n{"="*70}', flush=True)
            print(f'PAGE {page_num}', flush=True)
            print(f'{"="*70}', flush=True)

            # Wait for content to load
            page.wait_for_timeout(4000)

            # Try to find job links
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Found {len(job_links)} job link elements', flush=True)

            if len(job_links) == 0:
                # Try alternative selector
                job_links = page.query_selector_all('a[href*="/jobs/"]')
                print(f'Alternative selector found {len(job_links)} elements', flush=True)

            if len(job_links) == 0:
                print('No job links found on this page', flush=True)
                break

            # Extract jobs from current page
            new_jobs = 0
            for link in job_links:
                try:
                    title = link.inner_text().strip()
                    href = link.get_attribute('href')

                    if not href or not title or len(title) < 5:
                        continue

                    # Extract job ID from URL
                    match = re.search(r'/job/([^/?]+)', href)
                    if not match:
                        match = re.search(r'/jobs/([^/?]+)', href)

                    if not match:
                        continue

                    job_id = match.group(1)

                    # Skip duplicates
                    if job_id in seen_ids:
                        continue

                    seen_ids.add(job_id)
                    new_jobs += 1

                    # Build full URL
                    if not href.startswith('http'):
                        href = 'https://careers.marsh.com' + href

                    # Try to extract location
                    location = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li") || el.closest("div")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            # Look for location patterns
                            loc_match = re.search(r'(?:Location|City)[:\s]+([^\n]+)', parent_text, re.IGNORECASE)
                            if loc_match:
                                location = loc_match.group(1).strip()
                    except:
                        pass

                    all_jobs.append({
                        'title': title,
                        'category': 'General',
                        'apply_link': href,
                        'location': location,
                        'department': '',
                        'job_type': '',
                        'company_url': url
                    })

                except Exception as e:
                    continue

            print(f'Extracted {new_jobs} new jobs | Total: {len(all_jobs)}', flush=True)

            # Save checkpoint every 50 pages
            if page_num % 50 == 0:
                checkpoint_file = f'output/marsh_checkpoint_{len(all_jobs)}.json'
                with open(checkpoint_file, 'w', encoding='utf-8') as f:
                    json.dump(all_jobs, f, indent=2, ensure_ascii=False)
                print(f'Checkpoint saved: {checkpoint_file}', flush=True)

            # Try to find and click Next button
            next_clicked = False

            # Method 1: Button with text "Next"
            try:
                next_btn = page.query_selector('button:has-text("Next")')
                if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                    print('Clicking Next button (method 1)...', flush=True)
                    next_btn.click()
                    page.wait_for_timeout(5000)
                    next_clicked = True
            except Exception as e:
                print(f'Method 1 failed: {e}', flush=True)

            # Method 2: Link with text "Next"
            if not next_clicked:
                try:
                    next_btn = page.query_selector('a:has-text("Next")')
                    if next_btn and next_btn.is_visible():
                        print('Clicking Next link (method 2)...', flush=True)
                        next_btn.click()
                        page.wait_for_timeout(5000)
                        next_clicked = True
                except Exception as e:
                    print(f'Method 2 failed: {e}', flush=True)

            # Method 3: Aria label
            if not next_clicked:
                try:
                    next_btn = page.query_selector('[aria-label*="next" i]')
                    if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                        print('Clicking Next via aria-label (method 3)...', flush=True)
                        next_btn.click()
                        page.wait_for_timeout(5000)
                        next_clicked = True
                except Exception as e:
                    print(f'Method 3 failed: {e}', flush=True)

            # Method 4: Pagination number
            if not next_clicked:
                try:
                    next_page_num = page_num + 1
                    next_page_btn = page.query_selector(f'button:has-text("{next_page_num}")')
                    if not next_page_btn:
                        next_page_btn = page.query_selector(f'a:has-text("{next_page_num}")')

                    if next_page_btn and next_page_btn.is_visible():
                        print(f'Clicking page {next_page_num} (method 4)...', flush=True)
                        next_page_btn.click()
                        page.wait_for_timeout(5000)
                        next_clicked = True
                except Exception as e:
                    print(f'Method 4 failed: {e}', flush=True)

            # Method 5: JavaScript scroll to load more
            if not next_clicked:
                try:
                    print('Trying scroll method (method 5)...', flush=True)
                    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                    page.wait_for_timeout(3000)

                    # Check if new jobs appeared
                    new_links = page.query_selector_all('a[href*="/job/"]')
                    if len(new_links) > len(job_links):
                        print(f'Scroll loaded more jobs ({len(new_links)} vs {len(job_links)})', flush=True)
                        next_clicked = True
                except Exception as e:
                    print(f'Method 5 failed: {e}', flush=True)

            if not next_clicked:
                print('No more pages - extraction complete', flush=True)
                break

            page_num += 1

            # Safety check - if no new jobs in last 5 pages, stop
            if page_num > 5 and new_jobs == 0:
                print('No new jobs found in multiple pages - stopping', flush=True)
                break

        browser.close()

    return all_jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""

    print(f'\n{"="*70}', flush=True)
    print('SAVING RESULTS', flush=True)
    print(f'{"="*70}', flush=True)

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

    print(f'Saved {len(jobs)} jobs to:', flush=True)
    print(f'  {csv_file}', flush=True)
    print(f'  {json_file}', flush=True)

if __name__ == '__main__':
    print('\nStarting Marsh extraction...', flush=True)

    jobs = extract_marsh_jobs()

    print(f'\n{"="*70}', flush=True)
    print('EXTRACTION COMPLETE', flush=True)
    print(f'{"="*70}', flush=True)
    print(f'Total jobs extracted: {len(jobs)}', flush=True)
    print(f'Target: 1,721 jobs', flush=True)

    if len(jobs) > 0:
        completion = (len(jobs) / 1721) * 100
        print(f'Completion rate: {completion:.1f}%', flush=True)

        save_jobs(jobs)
    else:
        print('ERROR: No jobs extracted!', flush=True)

    print('='*70, flush=True)
