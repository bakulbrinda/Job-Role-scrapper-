"""
Extract Blue Cross Blue Shield (BCBS) jobs
URL: https://www.bcbs.com/about-us/jobs-careers
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_bcbs_jobs():
    """Extract all BCBS jobs"""

    base_url = 'https://www.bcbs.com/about-us/jobs-careers'

    print('='*70)
    print('BCBS CAREERS - JOB EXTRACTION')
    print(f'URL: {base_url}')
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
        time.sleep(10)

        print('Analyzing page structure...\n')

        # Check if page redirects to a job portal
        current_url = page.url
        print(f'Current URL: {current_url}')

        # Look for job listings or links to job portals
        time.sleep(3)

        # Try different selectors for job links
        job_selectors = [
            'a[href*="/job"]',
            'a[href*="/jobs"]',
            'a[href*="/career"]',
            'a[href*="/careers"]',
            'a[href*="workday"]',
            'a[href*="taleo"]',
            'a[href*="icims"]',
            '[data-automation-id="jobTitle"]',
            '.job-title',
            '.job-link',
        ]

        job_links = []
        for selector in job_selectors:
            try:
                links = page.query_selector_all(selector)
                if links and len(links) > 0:
                    job_links = links
                    print(f'Found {len(job_links)} job links using: {selector}')
                    break
            except:
                continue

        if not job_links:
            # Check if there's a redirect link or button to job portal
            print('No job listings found on main page.')
            print('Looking for links to external job portals...')

            portal_selectors = [
                'a:has-text("Apply")',
                'a:has-text("View Jobs")',
                'a:has-text("Search Jobs")',
                'a:has-text("Career")',
                'a:has-text("Join")',
                'a[href*="workday"]',
                'a[href*="taleo"]',
                'a[href*="icims"]',
                'a[href*="myworkdayjobs"]',
            ]

            for selector in portal_selectors:
                try:
                    portal_link = page.query_selector(selector)
                    if portal_link:
                        href = portal_link.get_attribute('href')
                        if href:
                            print(f'\nFound external job portal: {href}')
                            print('Navigating to job portal...')

                            if not href.startswith('http'):
                                href = 'https://www.bcbs.com' + href

                            page.goto(href, wait_until='networkidle', timeout=60000)
                            time.sleep(8)
                            current_url = page.url
                            print(f'Now at: {current_url}')
                            break
                except:
                    continue

        # Now try to extract jobs from current page
        time.sleep(3)

        # Check total job count
        try:
            count_patterns = [
                r'(\d+)\s*jobs?',
                r'(\d+)\s*positions?',
                r'(\d+)\s*openings?',
            ]

            page_text = page.inner_text('body')
            for pattern in count_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    total_count = int(match.group(1))
                    print(f'\nTarget: {total_count} jobs\n')
                    break
        except:
            pass

        # Extract jobs with pagination
        page_num = 1
        max_pages = 100
        consecutive_no_new = 0

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            time.sleep(random.uniform(3, 5))

            # Try multiple selectors for job links
            job_link_selectors = [
                'a[data-automation-id="jobTitle"]',
                'a[href*="/job/"]',
                'a.job-link',
                'a.job-title',
                '.job-listing a',
                '[data-automation-id="compositeContainer"] a',
            ]

            job_links = []
            for selector in job_link_selectors:
                try:
                    links = page.query_selector_all(selector)
                    if links:
                        job_links = links
                        print(f'Found {len(job_links)} job links using: {selector}')
                        break
                except:
                    continue

            if not job_links:
                print('No job links found')
                break

            new_jobs = 0

            for link in job_links:
                try:
                    href = link.get_attribute('href')
                    title = link.inner_text().strip()

                    if not href or not title or len(title) < 3:
                        continue

                    # Make full URL
                    if not href.startswith('http'):
                        if current_url.startswith('https://www.bcbs.com'):
                            href = 'https://www.bcbs.com' + href
                        else:
                            # Use current domain
                            from urllib.parse import urlparse
                            parsed = urlparse(current_url)
                            href = f'{parsed.scheme}://{parsed.netloc}{href}'

                    # Use URL as unique identifier
                    if href in seen_urls:
                        continue

                    seen_urls.add(href)
                    new_jobs += 1

                    # Extract location from parent
                    location = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li, article, div.job-item")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            lines = [l.strip() for l in parent_text.split('\n') if l.strip()]
                            for line in lines:
                                if line != title and (',' in line or 'remote' in line.lower()):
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

                except:
                    continue

            print(f'New jobs: {new_jobs} | Total: {len(jobs)}')

            if new_jobs == 0:
                consecutive_no_new += 1
                print(f'⚠ No new jobs ({consecutive_no_new}/5 consecutive)')
            else:
                consecutive_no_new = 0

            if consecutive_no_new >= 5:
                print('Stopping - no new jobs found')
                break

            # Save checkpoint
            if page_num % 10 == 0:
                save_jobs(jobs)
                print(f'✓ Checkpoint: {len(jobs)} jobs saved')

            # Try to click Next button
            next_clicked = False

            next_selectors = [
                'button:has-text("Next")',
                'a:has-text("Next")',
                'button[aria-label*="next" i]',
                '[data-automation-id="nextButton"]',
                'button[data-uxi-widget-type="nextButton"]',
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
                print(f'Reached safety limit: {len(jobs)} jobs')
                break

        browser.close()

    return jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""
    csv_file = 'output/bcbs_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    json_file = 'output/bcbs_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    print('\nStarting BCBS job extraction...\n')

    jobs = extract_bcbs_jobs()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total jobs extracted: {len(jobs)}')

    if len(jobs) > 0:
        save_jobs(jobs)
        print(f'\n✓ Results saved to:')
        print(f'  - output/bcbs_jobs.csv')
        print(f'  - output/bcbs_jobs.json')

    print('='*70)
