"""
Extract all jobs from Aflac careers page
Target: 33 jobs across 2 pages
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_aflac_jobs():
    """Extract all Aflac jobs"""

    print('='*70)
    print('AFLAC CAREERS - COMPLETE EXTRACTION')
    print('Target: 33 jobs')
    print('='*70)

    base_url = 'https://careers.aflac.com/go/View-All-Jobs/8697400/'
    all_jobs = []
    seen_urls = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Navigate to jobs page
        print(f'\nNavigating to: {base_url}')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(5)

        page_num = 1
        max_pages = 10  # Safety limit

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            # Wait for job table to load
            time.sleep(3)

            # Extract jobs from current page
            job_rows = page.query_selector_all('table.data-table tbody tr, tr.data-row')

            if not job_rows:
                # Try alternative selector
                job_rows = page.query_selector_all('tr[data-job-id], tr.job-listing')

            print(f'Found {len(job_rows)} job rows on page')

            if len(job_rows) == 0:
                print('No jobs found - checking page structure...')
                # Try to find any job links
                job_links = page.query_selector_all('a[href*="/job/"]')
                print(f'Found {len(job_links)} job links')

            new_jobs = 0

            # Method 1: Extract from table rows
            for row in job_rows:
                try:
                    # Extract title link
                    title_link = row.query_selector('a[href*="/job/"], a.jobTitle-link, td.colTitle a')

                    if not title_link:
                        continue

                    title = title_link.inner_text().strip()
                    href = title_link.get_attribute('href')

                    if not href or not title:
                        continue

                    # Build full URL
                    if not href.startswith('http'):
                        if href.startswith('/'):
                            href = 'https://careers.aflac.com' + href
                        else:
                            href = 'https://careers.aflac.com/' + href

                    # Skip duplicates
                    if href in seen_urls:
                        continue

                    seen_urls.add(href)
                    new_jobs += 1

                    # Extract location
                    location = ''
                    location_elem = row.query_selector('td.colLocation, span.jobLocation, td:nth-child(2)')
                    if location_elem:
                        location = location_elem.inner_text().strip()

                    # Extract division/department
                    department = ''
                    dept_elem = row.query_selector('td.colDivision, span.jobDivision, td:nth-child(3)')
                    if dept_elem:
                        department = dept_elem.inner_text().strip()

                    # Extract date
                    date_posted = ''
                    date_elem = row.query_selector('td.colDate, span.jobDate, td:nth-child(4)')
                    if date_elem:
                        date_posted = date_elem.inner_text().strip()

                    all_jobs.append({
                        'title': title,
                        'category': 'General',
                        'apply_link': href,
                        'location': location,
                        'department': department,
                        'job_type': '',
                        'date_posted': date_posted,
                        'company_url': base_url
                    })

                    print(f'  ✓ {title[:50]}')

                except Exception as e:
                    print(f'  Error extracting job: {e}')
                    continue

            # Method 2: If no rows found, try extracting from links
            if new_jobs == 0:
                job_links = page.query_selector_all('a[href*="/job/"]')
                print(f'Trying alternative method with {len(job_links)} links...')

                for link in job_links:
                    try:
                        title = link.inner_text().strip()
                        href = link.get_attribute('href')

                        if not href or not title or len(title) < 5:
                            continue

                        # Build full URL
                        if not href.startswith('http'):
                            if href.startswith('/'):
                                href = 'https://careers.aflac.com' + href
                            else:
                                href = 'https://careers.aflac.com/' + href

                        # Skip duplicates
                        if href in seen_urls:
                            continue

                        seen_urls.add(href)
                        new_jobs += 1

                        # Try to get location from nearby text
                        location = ''
                        department = ''
                        try:
                            parent = link.evaluate_handle('el => el.closest("tr") || el.closest("div.job-item")')
                            if parent:
                                parent_text = parent.as_element().inner_text()
                                lines = parent_text.split('\n')
                                if len(lines) > 1:
                                    location = lines[1].strip() if len(lines) > 1 else ''
                                    department = lines[2].strip() if len(lines) > 2 else ''
                        except:
                            pass

                        all_jobs.append({
                            'title': title,
                            'category': 'General',
                            'apply_link': href,
                            'location': location,
                            'department': department,
                            'job_type': '',
                            'date_posted': '',
                            'company_url': base_url
                        })

                        print(f'  ✓ {title[:50]}')

                    except:
                        continue

            print(f'\nExtracted {new_jobs} jobs from this page | Total: {len(all_jobs)}')

            # Try to find Next button
            next_clicked = False

            try:
                # Method 1: Look for "Next" button or link
                next_selectors = [
                    'a:has-text("Next")',
                    'button:has-text("Next")',
                    'a.next',
                    'a[aria-label*="Next"]',
                    'a.paginationNext',
                ]

                for selector in next_selectors:
                    next_btn = page.query_selector(selector)
                    if next_btn and next_btn.is_visible():
                        print('Clicking Next button...')
                        next_btn.click()
                        time.sleep(4)
                        next_clicked = True
                        break

            except Exception as e:
                print(f'Next button click failed: {e}')

            # Method 2: Try clicking page number
            if not next_clicked:
                try:
                    next_page_num = page_num + 1
                    page_link = page.query_selector(f'a:has-text("{next_page_num}")')
                    if page_link and page_link.is_visible():
                        print(f'Clicking page {next_page_num}...')
                        page_link.click()
                        time.sleep(4)
                        next_clicked = True
                except:
                    pass

            if not next_clicked:
                print('No more pages - extraction complete')
                break

            page_num += 1

        browser.close()

    return all_jobs

def extract_detailed_info(page, job_url):
    """Visit job page to extract additional details"""
    try:
        page.goto(job_url, wait_until='domcontentloaded', timeout=30000)
        time.sleep(2)

        details = {}

        # Extract job type
        content = page.content()

        # Look for Full-time/Part-time
        if re.search(r'full[- ]?time', content, re.IGNORECASE):
            details['job_type'] = 'Full-time'
        elif re.search(r'part[- ]?time', content, re.IGNORECASE):
            details['job_type'] = 'Part-time'

        # Add work arrangement if mentioned
        if re.search(r'remote', content, re.IGNORECASE):
            details['job_type'] = (details.get('job_type', '') + ' / Remote').strip(' / ')
        elif re.search(r'hybrid', content, re.IGNORECASE):
            details['job_type'] = (details.get('job_type', '') + ' / Hybrid').strip(' / ')

        return details

    except:
        return {}

def enrich_aflac_jobs(jobs):
    """Enrich Aflac jobs with detailed information from job pages"""

    print(f'\n{"="*70}')
    print('ENRICHING AFLAC JOBS')
    print(f'{"="*70}')
    print(f'Visiting {len(jobs)} job pages for details...\n')

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i, job in enumerate(jobs):
            if not job.get('job_type', '').strip():
                print(f'[{i+1}/{len(jobs)}] {job["title"][:45]}...', end=' ')

                details = extract_detailed_info(page, job['apply_link'])

                if details.get('job_type'):
                    job['job_type'] = details['job_type']
                    print(f'✓ {details["job_type"]}')
                else:
                    print('○')

                time.sleep(random.uniform(2, 3))

        browser.close()

    return jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""

    print(f'\n{"="*70}')
    print('SAVING RESULTS')
    print(f'{"="*70}')

    # CSV
    csv_file = 'output/aflac_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'date_posted', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    # JSON
    json_file = 'output/aflac_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f'Saved {len(jobs)} jobs to:')
    print(f'  {csv_file}')
    print(f'  {json_file}')

if __name__ == '__main__':
    print('\nStarting Aflac extraction...\n')

    # Extract jobs
    jobs = extract_aflac_jobs()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total jobs extracted: {len(jobs)}')
    print(f'Target: 33 jobs')

    if len(jobs) > 0:
        # Enrich with detailed info
        jobs = enrich_aflac_jobs(jobs)

        # Save results
        save_jobs(jobs)

        # Show sample
        print(f'\nSample jobs:')
        for job in jobs[:3]:
            print(f'  • {job["title"]}')
            print(f'    Location: {job["location"]}')
            print(f'    Department: {job["department"]}')
            print(f'    Type: {job["job_type"]}')
            print()

    print('='*70)
