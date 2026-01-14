"""
Extract Marsh jobs using direct API approach with pagination
Target: 1,718 jobs from https://careers.marsh.com
"""
import requests
import json
import csv
import time
import random

def extract_marsh_jobs_api():
    """Extract jobs directly via API pagination"""

    print('='*70)
    print('MARSH CAREERS - API EXTRACTION')
    print('Target: 1,718 jobs')
    print('='*70)

    # Load existing jobs to avoid duplicates
    existing_jobs = []
    seen_ids = set()
    try:
        with open('output/marsh_jobs.json', 'r', encoding='utf-8') as f:
            existing_jobs = json.load(f)
            for job in existing_jobs:
                # Extract job ID from URL
                if 'apply_link' in job:
                    parts = job['apply_link'].split('/')
                    if 'job' in parts:
                        idx = parts.index('job')
                        if idx + 1 < len(parts):
                            seen_ids.add(parts[idx + 1])
        print(f'Loaded {len(existing_jobs)} existing jobs')
    except:
        print('No existing jobs found, starting fresh')

    all_jobs = existing_jobs.copy()

    # Base URL for the career search API
    base_url = 'https://careers.marsh.com/global/en/search-results'

    # Use Playwright to access the page and extract via browser automation
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Navigate to search results
        print(f'\nNavigating to {base_url}...')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(5)

        # Extract total job count from page
        page_content = page.content()

        # Try to increase results per page to 100
        print('\nAttempting to show more results per page...')

        # Look for results per page selector
        try:
            # Some sites have a "Show 50" or "Show 100" option
            show_more = page.query_selector('select[name*="pagesize"], select[name*="results"], option:has-text("100")')
            if show_more:
                show_more.click()
                time.sleep(3)
                print('Increased results per page')
        except:
            print('Could not increase results per page, using default (10)')

        page_num = 1
        max_pages = 200
        consecutive_no_new = 0

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            # Wait for page load
            time.sleep(random.uniform(3, 6))

            # Extract all job links on current page
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Found {len(job_links)} job links on page')

            new_jobs_this_page = 0

            for link in job_links:
                try:
                    href = link.get_attribute('href')
                    title = link.inner_text().strip()

                    if not href or not title or len(title) < 5:
                        continue

                    # Extract job ID
                    parts = href.split('/')
                    if 'job' not in parts:
                        continue

                    idx = parts.index('job')
                    if idx + 1 >= len(parts):
                        continue

                    job_id = parts[idx + 1].split('?')[0]  # Remove query params

                    # Skip if already seen
                    if job_id in seen_ids:
                        continue

                    seen_ids.add(job_id)
                    new_jobs_this_page += 1

                    # Build full URL
                    if not href.startswith('http'):
                        href = 'https://careers.marsh.com' + href

                    # Try to extract location from parent element
                    location = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li, div, article")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            # Look for location patterns
                            lines = parent_text.split('\n')
                            for line in lines:
                                line = line.strip()
                                # Skip the title line
                                if line == title:
                                    continue
                                # Look for location indicators
                                if any(word in line.lower() for word in ['location', 'city', 'state', 'country']):
                                    location = line
                                    break
                                # If line looks like a location (not too long, has proper format)
                                if len(line) > 3 and len(line) < 100 and ',' in line:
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

                except Exception as e:
                    print(f'Error extracting job: {e}')
                    continue

            print(f'Extracted {new_jobs_this_page} new jobs | Total: {len(all_jobs)}')

            # Save checkpoint every 20 pages
            if page_num % 20 == 0:
                save_jobs(all_jobs)
                print(f'✓ Checkpoint saved at page {page_num}')

            # Track consecutive pages with no new jobs
            if new_jobs_this_page == 0:
                consecutive_no_new += 1
                print(f'Warning: No new jobs found ({consecutive_no_new} consecutive)')

                if consecutive_no_new >= 5:
                    print('Too many pages with no new jobs - stopping')
                    break
            else:
                consecutive_no_new = 0

            # Try to click Next button
            next_clicked = False

            try:
                # Method 1: Look for Next link
                next_link = page.query_selector('a.next, a[aria-label*="Next"], a:has-text("Next")')
                if next_link and next_link.is_visible():
                    next_link.scroll_into_view_if_needed()
                    time.sleep(1)
                    next_link.click()
                    next_clicked = True
                    print('✓ Clicked Next link')

                    # Wait for navigation
                    page.wait_for_load_state('networkidle', timeout=30000)
                    time.sleep(2)

            except Exception as e:
                print(f'Next link failed: {e}')

            if not next_clicked:
                try:
                    # Method 2: Look for Next button
                    next_btn = page.query_selector('button.next, button[aria-label*="Next"], button:has-text("Next")')
                    if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                        next_btn.scroll_into_view_if_needed()
                        time.sleep(1)
                        next_btn.click()
                        next_clicked = True
                        print('✓ Clicked Next button')

                        # Wait for content to load
                        time.sleep(3)

                except Exception as e:
                    print(f'Next button failed: {e}')

            if not next_clicked:
                # Method 3: Try pagination number
                try:
                    next_page_num = page_num + 1
                    next_page_link = page.query_selector(f'a:has-text("{next_page_num}"), button:has-text("{next_page_num}")')
                    if next_page_link and next_page_link.is_visible():
                        next_page_link.click()
                        next_clicked = True
                        print(f'✓ Clicked page {next_page_num}')
                        time.sleep(3)
                except Exception as e:
                    print(f'Page number click failed: {e}')

            if not next_clicked:
                print('Could not find Next button - extraction complete')
                break

            page_num += 1

            # Safety limit check
            if len(all_jobs) >= 1800:
                print('Reached safety limit of 1800 jobs')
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

    print(f'Saved {len(jobs)} jobs')

if __name__ == '__main__':
    print('\nStarting Marsh API extraction...\n')

    jobs = extract_marsh_jobs_api()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total jobs extracted: {len(jobs)}')
    print(f'Target: 1,718 jobs')

    if len(jobs) > 0:
        completion = (len(jobs) / 1718) * 100
        print(f'Completion: {completion:.1f}%')
        save_jobs(jobs)

    print('='*70)
