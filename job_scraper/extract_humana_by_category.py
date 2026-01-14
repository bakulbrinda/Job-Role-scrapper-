"""
Extract Humana jobs by category (like Marsh strategy)
Strategy: Extract each of 17 categories separately
Total: 2,209 jobs across 17 categories
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import re
import time
import random

# All Humana job categories with expected counts
CATEGORIES = [
    ('Nursing', 665),
    ('Physical Therapy', 350),
    ('Physician', 154),
    ('Sales', 153),
    ('Medical Assistant', 146),
    ('Speech Language Pathology', 140),
    ('Occupational Therapy', 133),
    ('Corporate', 105),
    ('Clinical Support', 71),
    ('Administrative and Support Services', 71),
    ('Advanced Practice Provider', 51),
    ('Social Worker', 50),
    ('Technology and Digital Analytics', 47),
    ('Nurse Aide', 37),
    ('Pharmacy', 24),
    ('Human Resources', 10),
    ('Internship', 2),
]

def extract_category_jobs(page, category_name, expected_count):
    """Extract all jobs from a specific category"""

    print(f'\n{"="*70}')
    print(f'CATEGORY: {category_name}')
    print(f'Expected: {expected_count} jobs')
    print(f'{"="*70}')

    jobs = []
    seen_ids = set()
    base_url = 'https://careers.humana.com/us/en/search-results'

    # Navigate to search results
    print(f'Navigating to {base_url}...')
    page.goto(base_url, wait_until='networkidle', timeout=60000)
    time.sleep(random.uniform(5, 8))

    # Wait for filters to load
    print(f'Looking for "{category_name}" filter...')
    time.sleep(3)

    # Try to click on the category filter
    clicked = False

    # Method 1: Direct text match
    try:
        category_elem = page.query_selector(f'label:has-text("{category_name}"), span:has-text("{category_name}"), button:has-text("{category_name}")')
        if category_elem and category_elem.is_visible():
            category_elem.scroll_into_view_if_needed()
            time.sleep(1)
            category_elem.click()
            clicked = True
            print(f'✓ Clicked "{category_name}" filter (method 1)')
            time.sleep(random.uniform(4, 6))
    except Exception as e:
        print(f'Method 1 failed: {e}')

    # Method 2: Look for checkbox with category
    if not clicked:
        try:
            checkboxes = page.query_selector_all('input[type="checkbox"]')
            for checkbox in checkboxes:
                parent = checkbox.evaluate_handle('el => el.closest("label") || el.closest("div")')
                if parent:
                    text = parent.as_element().inner_text()
                    if category_name in text:
                        checkbox.scroll_into_view_if_needed()
                        time.sleep(1)
                        checkbox.click()
                        clicked = True
                        print(f'✓ Clicked "{category_name}" filter (method 2)')
                        time.sleep(random.uniform(4, 6))
                        break
        except Exception as e:
            print(f'Method 2 failed: {e}')

    # Method 3: Expand category section first
    if not clicked:
        try:
            # Look for "Show More" or expand buttons
            show_more = page.query_selector('button:has-text("Show More"), button:has-text("Show more"), a:has-text("Show More")')
            if show_more and show_more.is_visible():
                print('Expanding categories...')
                show_more.click()
                time.sleep(2)

            # Try method 1 again
            category_elem = page.query_selector(f'label:has-text("{category_name}"), span:has-text("{category_name}")')
            if category_elem and category_elem.is_visible():
                category_elem.scroll_into_view_if_needed()
                time.sleep(1)
                category_elem.click()
                clicked = True
                print(f'✓ Clicked "{category_name}" filter (method 3)')
                time.sleep(random.uniform(4, 6))
        except Exception as e:
            print(f'Method 3 failed: {e}')

    if not clicked:
        print(f'⚠ Could not click category filter, extracting from current page')

    # Extract all jobs from this filtered view
    page_num = 1
    max_pages = 100
    consecutive_no_new = 0

    while page_num <= max_pages:
        print(f'\nPage {page_num}:')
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

                match = re.search(r'/job/([^/?]+)', href)
                if not match:
                    continue

                job_id = match.group(1)

                if job_id in seen_ids:
                    continue

                seen_ids.add(job_id)
                new_jobs_this_page += 1

                if not href.startswith('http'):
                    href = 'https://careers.humana.com' + href

                # Extract location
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

        # Check if reached expected count
        if len(jobs) >= expected_count:
            print(f'✓ Reached expected count ({expected_count})')
            break

        # Track consecutive pages with no new jobs
        if new_jobs_this_page == 0:
            consecutive_no_new += 1
            print(f'  Warning: No new jobs ({consecutive_no_new} consecutive)')

            if consecutive_no_new >= 5:
                print('  Stopping - too many pages with no new jobs')
                break
        else:
            consecutive_no_new = 0

        # Try to click Next
        next_clicked = False
        try:
            next_btn = page.query_selector('button:has-text("Next"):visible, a:has-text("Next"):visible')
            if next_btn:
                next_btn.scroll_into_view_if_needed()
                time.sleep(1)
                next_btn.click()
                next_clicked = True
                print('  Clicked Next →')
                time.sleep(4)
        except:
            pass

        if not next_clicked:
            print('  No more pages')
            break

        page_num += 1

    print(f'\n✓ Category complete: {len(jobs)} jobs extracted')
    return jobs

def extract_all_categories():
    """Extract jobs from all categories"""

    print('='*70)
    print('HUMANA CAREERS - CATEGORY-BASED EXTRACTION')
    print(f'Total categories: {len(CATEGORIES)}')
    print(f'Expected total jobs: {sum(count for _, count in CATEGORIES)}')
    print('='*70)

    all_jobs = []
    seen_ids = set()

    # Load existing jobs
    try:
        with open('output/humana_jobs.json', 'r', encoding='utf-8') as f:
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
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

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
    print('\nStarting Humana category-based extraction...\n')

    jobs = extract_all_categories()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total unique jobs extracted: {len(jobs)}')
    print(f'Target: 2,209 jobs')
    print(f'Previous: 380 jobs')

    if len(jobs) > 0:
        completion = (len(jobs) / 2209) * 100
        print(f'Completion rate: {completion:.1f}%')

        if len(jobs) >= 1170:
            print(f'✓ SUCCESS: Exceeded original target (1,170 jobs)')

        save_jobs(jobs)
        print(f'\n✓ Final results saved to:')
        print(f'  - output/humana_jobs.csv')
        print(f'  - output/humana_jobs.json')

    print('='*70)
