"""
Extract Marsh jobs by category
Strategy: Extract each job category separately to bypass pagination issues
Total: 1,718 jobs across 12 categories
"""
import sys
sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')

from playwright.sync_api import sync_playwright
import json
import csv
import re
import time
import random

# All job categories with their expected counts
CATEGORIES = [
    ('Customer Services', 590),
    ('Consulting', 387),
    ('Client Management & Sales', 206),
    ('Operations', 135),
    ('Technology', 105),
    ('Actuarial & Underwriting', 63),
    ('Human Resources', 49),
    ('Facilities & Business Services', 46),
    ('Finance', 45),
    ('Marketing & Communications', 44),
    ('Legal, Compliance & Risk', 35),
    ('Strategy & Development', 13),
]

def extract_category_jobs(page, category_name, expected_count):
    """Extract all jobs from a specific category"""

    print(f'\n{"="*70}')
    print(f'CATEGORY: {category_name}')
    print(f'Expected: {expected_count} jobs')
    print(f'{"="*70}')

    jobs = []
    seen_ids = set()

    # Navigate to search results
    base_url = 'https://careers.marsh.com/global/en/search-results'
    print(f'Navigating to {base_url}...')
    page.goto(base_url, wait_until='networkidle', timeout=60000)
    time.sleep(random.uniform(5, 8))

    # Wait for filters to load
    print('Waiting for category filters...')
    time.sleep(3)

    # Try to click on the category filter
    print(f'Looking for "{category_name}" filter...')

    # Try multiple selector strategies
    clicked = False

    # Strategy 1: Look for label or span with exact text
    try:
        category_element = page.query_selector(f'label:has-text("{category_name}"), span:has-text("{category_name}")')
        if category_element and category_element.is_visible():
            print(f'Found category filter (method 1)')
            category_element.scroll_into_view_if_needed()
            time.sleep(1)
            category_element.click()
            clicked = True
            print(f'✓ Clicked "{category_name}" filter')
            time.sleep(random.uniform(4, 6))
    except Exception as e:
        print(f'Method 1 failed: {e}')

    # Strategy 2: Look for input/checkbox associated with the category
    if not clicked:
        try:
            # Try to find checkbox or input near the category text
            checkboxes = page.query_selector_all('input[type="checkbox"]')
            for checkbox in checkboxes:
                # Get the label or nearby text
                parent = checkbox.evaluate_handle('el => el.closest("label") || el.closest("div")')
                if parent:
                    text = parent.as_element().inner_text()
                    if category_name in text:
                        print(f'Found category filter (method 2)')
                        checkbox.scroll_into_view_if_needed()
                        time.sleep(1)
                        checkbox.click()
                        clicked = True
                        print(f'✓ Clicked "{category_name}" filter')
                        time.sleep(random.uniform(4, 6))
                        break
        except Exception as e:
            print(f'Method 2 failed: {e}')

    # Strategy 3: Click "Show More" if categories are collapsed
    if not clicked:
        try:
            show_more_btns = page.query_selector_all('button:has-text("Show More"), button:has-text("Show more"), a:has-text("Show More")')
            for btn in show_more_btns:
                if btn.is_visible():
                    print('Clicking "Show More" to reveal all categories...')
                    btn.click()
                    time.sleep(2)

            # Try method 1 again
            category_element = page.query_selector(f'label:has-text("{category_name}"), span:has-text("{category_name}")')
            if category_element and category_element.is_visible():
                print(f'Found category filter after expanding (method 3)')
                category_element.scroll_into_view_if_needed()
                time.sleep(1)
                category_element.click()
                clicked = True
                print(f'✓ Clicked "{category_name}" filter')
                time.sleep(random.uniform(4, 6))
        except Exception as e:
            print(f'Method 3 failed: {e}')

    if not clicked:
        print(f'⚠ Could not click category filter, extracting from current page')

    # Now extract all jobs from this filtered view
    page_num = 1
    max_pages = 100  # Safety limit
    consecutive_no_new = 0

    while page_num <= max_pages:
        print(f'\nPage {page_num}:')

        # Wait for content
        time.sleep(random.uniform(3, 5))

        # Extract job links
        job_links = page.query_selector_all('a[href*="/job/"]')
        print(f'  Found {len(job_links)} job links')

        new_jobs_this_page = 0

        for link in job_links:
            try:
                href = link.get_attribute('href')
                title = link.inner_text().strip()

                if not href or not title or len(title) < 5:
                    continue

                # Extract job ID
                match = re.search(r'/job/([^/?]+)', href)
                if not match:
                    continue

                job_id = match.group(1)

                # Skip duplicates
                if job_id in seen_ids:
                    continue

                seen_ids.add(job_id)
                new_jobs_this_page += 1

                # Build full URL
                if not href.startswith('http'):
                    href = 'https://careers.marsh.com' + href

                # Try to extract location
                location = ''
                try:
                    parent = link.evaluate_handle('el => el.closest("li, div, article")')
                    if parent:
                        parent_text = parent.as_element().inner_text()
                        lines = parent_text.split('\n')
                        for line in lines:
                            line = line.strip()
                            if line == title:
                                continue
                            if len(line) > 3 and len(line) < 100 and ',' in line:
                                location = line
                                break
                except:
                    pass

                jobs.append({
                    'title': title,
                    'category': category_name,
                    'apply_link': href,
                    'location': location,
                    'department': '',
                    'job_type': '',
                    'company_url': base_url
                })

            except:
                continue

        print(f'  Extracted {new_jobs_this_page} new jobs | Total for category: {len(jobs)}')

        # Check if we've reached the expected count
        if len(jobs) >= expected_count:
            print(f'✓ Reached expected count ({expected_count})')
            break

        # Track consecutive pages with no new jobs
        if new_jobs_this_page == 0:
            consecutive_no_new += 1
            print(f'  Warning: No new jobs ({consecutive_no_new} consecutive)')

            if consecutive_no_new >= 3:
                print('  Stopping - too many pages with no new jobs')
                break
        else:
            consecutive_no_new = 0

        # Try to click Next button
        next_clicked = False
        try:
            next_btn = page.query_selector('a:has-text("Next"), button:has-text("Next")')
            if next_btn and next_btn.is_visible():
                next_btn.scroll_into_view_if_needed()
                time.sleep(1)
                next_btn.click()
                next_clicked = True
                print('  Clicked Next →')
        except Exception as e:
            print(f'  Next button failed: {e}')

        if not next_clicked:
            print('  No more pages')
            break

        page_num += 1

    print(f'\n✓ Category complete: {len(jobs)} jobs extracted')
    return jobs

def extract_all_categories():
    """Extract jobs from all categories"""

    print('='*70)
    print('MARSH CAREERS - CATEGORY-BASED EXTRACTION')
    print(f'Total categories: {len(CATEGORIES)}')
    print(f'Expected total jobs: {sum(count for _, count in CATEGORIES)}')
    print('='*70)

    all_jobs = []
    seen_ids = set()

    # Load existing jobs to continue from where we left off
    try:
        with open('output/marsh_jobs.json', 'r', encoding='utf-8') as f:
            existing_jobs = json.load(f)
            all_jobs = existing_jobs.copy()
            for job in existing_jobs:
                match = re.search(r'/job/([^/?]+)', job['apply_link'])
                if match:
                    seen_ids.add(match.group(1))
        print(f'\nLoaded {len(all_jobs)} existing jobs\n')
    except:
        print('\nNo existing jobs found, starting fresh\n')

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Visible for debugging
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Process each category
        for i, (category_name, expected_count) in enumerate(CATEGORIES, 1):
            print(f'\n{"#"*70}')
            print(f'PROCESSING CATEGORY {i}/{len(CATEGORIES)}')
            print(f'{"#"*70}')

            try:
                category_jobs = extract_category_jobs(page, category_name, expected_count)

                # Add only new jobs
                new_jobs_count = 0
                for job in category_jobs:
                    match = re.search(r'/job/([^/?]+)', job['apply_link'])
                    if match:
                        job_id = match.group(1)
                        if job_id not in seen_ids:
                            seen_ids.add(job_id)
                            all_jobs.append(job)
                            new_jobs_count += 1

                print(f'\n✓ Added {new_jobs_count} new unique jobs')
                print(f'  Total unique jobs so far: {len(all_jobs)}')

                # Save checkpoint after each category
                save_jobs(all_jobs)
                print(f'  Checkpoint saved\n')

                # Rest between categories
                if i < len(CATEGORIES):
                    delay = random.uniform(5, 8)
                    print(f'Resting {delay:.1f}s before next category...\n')
                    time.sleep(delay)

            except Exception as e:
                print(f'\n✗ Error processing category {category_name}: {e}\n')
                continue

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

if __name__ == '__main__':
    print('\nStarting Marsh category-based extraction...\n')

    jobs = extract_all_categories()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total unique jobs extracted: {len(jobs)}')
    print(f'Target: 1,718 jobs')

    if len(jobs) > 0:
        completion = (len(jobs) / 1718) * 100
        print(f'Completion rate: {completion:.1f}%')
        save_jobs(jobs)
        print(f'\n✓ Final results saved to:')
        print(f'  - output/marsh_jobs.csv')
        print(f'  - output/marsh_jobs.json')

    print('='*70)
