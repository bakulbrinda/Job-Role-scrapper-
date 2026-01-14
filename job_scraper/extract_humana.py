"""
Extract ALL jobs from Humana careers
Target: 2,204+ jobs (previously 1,170)
Pagination: 10 jobs per page = ~221 pages
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_humana_jobs():
    """Extract all Humana jobs using pagination"""

    print('='*70)
    print('HUMANA CAREERS - COMPLETE EXTRACTION')
    print('Target: 2,204+ jobs (previously extracted 1,170)')
    print('='*70)

    base_url = 'https://careers.humana.com/us/en/search-results'
    all_jobs = []
    seen_ids = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        # Navigate to search results
        print(f'\nNavigating to: {base_url}')
        page.goto(base_url, wait_until='networkidle', timeout=60000)
        time.sleep(8)

        page_num = 1
        max_pages = 250  # Safety limit (should be ~221 pages)
        consecutive_no_new = 0

        while page_num <= max_pages:
            print(f'\n{"="*70}')
            print(f'PAGE {page_num}')
            print(f'{"="*70}')

            # Wait for jobs to load
            time.sleep(random.uniform(3, 5))

            # Extract job links from current page
            job_links = page.query_selector_all('a[href*="/job/"]')
            print(f'Found {len(job_links)} job links on page')

            new_jobs_this_page = 0

            for link in job_links:
                try:
                    href = link.get_attribute('href')
                    title = link.inner_text().strip()

                    if not href or not title or len(title) < 5:
                        continue

                    # Extract job ID from URL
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
                        href = 'https://careers.humana.com' + href

                    # Try to extract location from parent element
                    location = ''
                    department = ''
                    try:
                        parent = link.evaluate_handle('el => el.closest("li") || el.closest("article") || el.closest("div.job-item")')
                        if parent:
                            parent_text = parent.as_element().inner_text()
                            lines = parent_text.split('\n')

                            # Location is typically on second line
                            for line in lines:
                                line = line.strip()
                                if line == title:
                                    continue
                                # Location pattern: City, State or City, State, Country
                                if ',' in line and len(line) < 100:
                                    if not location:
                                        location = line
                                # Department/category might also be present
                                elif len(line) > 3 and len(line) < 50 and not location:
                                    if not any(char.isdigit() for char in line[:5]):  # Not a date
                                        department = line
                    except:
                        pass

                    all_jobs.append({
                        'title': title,
                        'category': 'General',
                        'apply_link': href,
                        'location': location,
                        'department': department,
                        'job_type': '',
                        'company_url': base_url
                    })

                except Exception as e:
                    print(f'  Error: {e}')
                    continue

            print(f'Extracted {new_jobs_this_page} new jobs | Total: {len(all_jobs)}')

            # Check for no new jobs
            if new_jobs_this_page == 0:
                consecutive_no_new += 1
                print(f'Warning: No new jobs ({consecutive_no_new} consecutive)')

                if consecutive_no_new >= 5:
                    print('Too many pages with no new jobs - stopping')
                    break
            else:
                consecutive_no_new = 0

            # Save checkpoint every 20 pages
            if page_num % 20 == 0:
                save_jobs(all_jobs)
                print(f'✓ Checkpoint saved at page {page_num}')

            # Try to click Next button
            next_clicked = False

            try:
                # Method 1: Look for Next button/link
                next_selectors = [
                    'a:has-text("Next")',
                    'button:has-text("Next")',
                    'a[aria-label*="Next"]',
                    'a.next-page',
                    'button.next-page',
                ]

                for selector in next_selectors:
                    next_btn = page.query_selector(selector)
                    if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                        next_btn.scroll_into_view_if_needed()
                        time.sleep(1)
                        next_btn.click()
                        next_clicked = True
                        print('✓ Clicked Next button')
                        time.sleep(4)
                        break

            except Exception as e:
                print(f'Next button failed: {e}')

            # Method 2: Try pagination numbers
            if not next_clicked:
                try:
                    next_page_num = page_num + 1
                    page_link = page.query_selector(f'a:has-text("{next_page_num}"), button:has-text("{next_page_num}")')
                    if page_link and page_link.is_visible():
                        page_link.click()
                        next_clicked = True
                        print(f'✓ Clicked page {next_page_num}')
                        time.sleep(4)
                except:
                    pass

            # Method 3: Scroll to load more (if infinite scroll)
            if not next_clicked:
                try:
                    # Try scrolling to bottom to trigger lazy loading
                    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                    time.sleep(3)

                    # Check if more jobs loaded
                    new_links = page.query_selector_all('a[href*="/job/"]')
                    if len(new_links) > len(job_links):
                        print('✓ More jobs loaded via scroll')
                        next_clicked = True
                except:
                    pass

            if not next_clicked:
                print('No more pages - extraction complete')
                break

            page_num += 1

            # Safety check
            if len(all_jobs) >= 2300:
                print('Reached safety limit of 2,300 jobs')
                break

        browser.close()

    return all_jobs

def enrich_humana_jobs(jobs):
    """Enrich Humana jobs with detailed information"""

    print(f'\n{"="*70}')
    print('ENRICHING HUMANA JOBS')
    print(f'{"="*70}')

    # Count jobs needing enrichment
    needs_enrichment = [j for j in jobs if not j.get('location', '').strip() or not j.get('department', '').strip() or not j.get('job_type', '').strip()]

    print(f'Total jobs: {len(jobs)}')
    print(f'Jobs needing enrichment: {len(needs_enrichment)}')

    if len(needs_enrichment) == 0:
        print('✓ All jobs already complete!')
        return jobs

    print(f'Visiting {len(needs_enrichment)} job pages for details...')
    print(f'Estimated time: {len(needs_enrichment) * 3 / 60:.0f}-{len(needs_enrichment) * 5 / 60:.0f} minutes\n')

    enriched = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i, job in enumerate(jobs):
            if (job.get('location', '').strip() and
                job.get('department', '').strip() and
                job.get('job_type', '').strip()):
                continue  # Already complete

            print(f'[{enriched+1}/{len(needs_enrichment)}] {job["title"][:45]}...', end=' ')

            try:
                page.goto(job['apply_link'], wait_until='domcontentloaded', timeout=30000)
                time.sleep(random.uniform(1.5, 2.5))

                content = page.content()

                # Extract location
                if not job.get('location', '').strip():
                    location_match = re.search(r'<span[^>]*class="[^"]*location[^"]*"[^>]*>([^<]+)</span>', content, re.IGNORECASE)
                    if location_match:
                        job['location'] = location_match.group(1).strip()

                # Extract department
                if not job.get('department', '').strip():
                    dept_patterns = [
                        r'"jobFamilyGroup"\s*:\s*"([^"]+)"',
                        r'<span[^>]*>Category\s*</span>\s*<span[^>]*>([^<]+)</span>',
                    ]
                    for pattern in dept_patterns:
                        match = re.search(pattern, content, re.IGNORECASE)
                        if match:
                            job['department'] = match.group(1).strip()
                            break

                # Extract job type
                if not job.get('job_type', '').strip():
                    job_type_parts = []

                    if re.search(r'full[- ]?time', content, re.IGNORECASE):
                        job_type_parts.append('Full-time')
                    elif re.search(r'part[- ]?time', content, re.IGNORECASE):
                        job_type_parts.append('Part-time')

                    if re.search(r'\bremote\b', content, re.IGNORECASE):
                        job_type_parts.append('Remote')
                    elif re.search(r'\bhybrid\b', content, re.IGNORECASE):
                        job_type_parts.append('Hybrid')

                    if job_type_parts:
                        job['job_type'] = ' / '.join(job_type_parts)

                print('✓')
                enriched += 1

            except Exception as e:
                print(f'✗ ({str(e)[:30]})')

            time.sleep(random.uniform(2, 4))

            # Checkpoint every 50 jobs
            if (enriched) % 50 == 0:
                save_jobs(jobs)
                print(f'  → Checkpoint saved ({enriched} enriched)')

        browser.close()

    return jobs

def save_jobs(jobs):
    """Save jobs to CSV and JSON"""

    # CSV
    csv_file = 'output/humana_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    # JSON
    json_file = 'output/humana_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

if __name__ == '__main__':
    print('\nStarting Humana extraction...\n')

    # Extract all jobs
    jobs = extract_humana_jobs()

    print(f'\n{"="*70}')
    print('EXTRACTION COMPLETE')
    print(f'{"="*70}')
    print(f'Total jobs extracted: {len(jobs)}')
    print(f'Previous extraction: 1,170 jobs')
    print(f'Target: 2,204 jobs')

    if len(jobs) > 0:
        completion = (len(jobs) / 2204) * 100
        print(f'Completion rate: {completion:.1f}%')

        # Save initial results
        save_jobs(jobs)
        print(f'\n✓ Initial results saved')

        # Enrich with detailed info
        jobs = enrich_humana_jobs(jobs)

        # Save final enriched results
        save_jobs(jobs)

        print(f'\n{"="*70}')
        print('FINAL RESULTS')
        print(f'{"="*70}')
        print(f'✓ Saved to: output/humana_jobs.csv')
        print(f'✓ Saved to: output/humana_jobs.json')
        print(f'✓ Total jobs: {len(jobs)}')

        # Show sample
        print(f'\nSample jobs:')
        for job in jobs[:3]:
            print(f'  • {job["title"]}')
            print(f'    Location: {job["location"]}')
            print(f'    Department: {job["department"]}')
            print()

    print('='*70)
