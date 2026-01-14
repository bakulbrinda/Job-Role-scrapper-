"""
Smart Enrichment - Extract ONLY missing location data (high priority)
Skips department and job_type fields to complete enrichment faster
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_location_from_page(page, url, company_type):
    """Extract only location from a job page"""
    try:
        page.goto(url, wait_until='domcontentloaded', timeout=45000)
        time.sleep(random.uniform(1, 2))  # Shorter wait

        location = ''

        if company_type == 'marsh':
            # Marsh-specific location extraction
            try:
                # Method 1: Look for location in job details section
                location_elem = page.query_selector('span.jobGeoLocation, div.jobGeoLocation')
                if location_elem:
                    location = location_elem.inner_text().strip()

                # Method 2: Look for location text patterns
                if not location:
                    content = page.content()
                    # Look for city, state patterns
                    location_patterns = [
                        r'<span[^>]*>([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)</span>',
                        r'Location[:\s]+([A-Z][a-z]+[^<]+)',
                    ]

                    for pattern in location_patterns:
                        match = re.search(pattern, content)
                        if match:
                            location = match.group(1).strip()
                            # Clean up
                            location = re.sub(r'\s+', ' ', location)
                            location = location.split('\n')[0].strip()
                            if len(location) < 100 and ',' in location:
                                break

                # Method 3: Get from structured data
                if not location:
                    scripts = page.query_selector_all('script[type="application/ld+json"]')
                    for script in scripts:
                        try:
                            data = json.loads(script.inner_text())
                            if isinstance(data, dict) and 'jobLocation' in data:
                                loc_data = data['jobLocation']
                                if isinstance(loc_data, dict):
                                    city = loc_data.get('address', {}).get('addressLocality', '')
                                    state = loc_data.get('address', {}).get('addressRegion', '')
                                    if city and state:
                                        location = f"{city}, {state}"
                                        break
                        except:
                            continue

            except Exception as e:
                print(f'    Error: {e}')

        elif company_type == 'bhhc':
            # BHHC-specific location extraction
            try:
                # The location is embedded in the title, need to extract from page
                location_elem = page.query_selector('div.posting-categories div.location')
                if location_elem:
                    location = location_elem.inner_text().strip()
                else:
                    # Look in the job description
                    content = page.content()
                    location_match = re.search(r'<div class="location">([^<]+)</div>', content)
                    if location_match:
                        location = location_match.group(1).strip()

                    # Alternative: parse from the posting header
                    if not location:
                        header = page.query_selector('div.posting-headline')
                        if header:
                            text = header.inner_text()
                            # Look for City, State pattern
                            loc_match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+)', text)
                            if loc_match:
                                location = loc_match.group(1)

            except Exception as e:
                print(f'    Error: {e}')

        elif company_type == 'statefarm':
            # State Farm already has location, but double-check
            try:
                location_elem = page.query_selector('span[class*="location"], dd[class*="location"]')
                if location_elem:
                    location = location_elem.inner_text().strip()
            except Exception as e:
                print(f'    Error: {e}')

        return location

    except Exception as e:
        print(f'    Failed to load: {str(e)[:100]}')
        return ''

def enrich_location_only(csv_file, company_name, company_type):
    """Enrich CSV with location data only"""

    print(f'\n{"="*70}')
    print(f'ENRICHING LOCATION: {company_name}')
    print(f'{"="*70}')

    # Read existing data
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        jobs = list(reader)

    print(f'Total jobs: {len(jobs)}')

    # Count jobs needing location
    needs_location = [job for job in jobs if not job.get('location', '').strip()]

    print(f'Jobs missing location: {len(needs_location)}')

    if len(needs_location) == 0:
        print('✓ All jobs already have location!')
        return

    print(f'\nExtracting location for {len(needs_location)} jobs...')
    print(f'Estimated time: {len(needs_location) * 3 / 60:.0f}-{len(needs_location) * 5 / 60:.0f} minutes\n')

    enriched_count = 0
    failed_count = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        for i, job in enumerate(jobs):
            # Skip if already has location
            if job.get('location', '').strip():
                continue

            print(f'[{enriched_count + failed_count + 1}/{len(needs_location)}] {job["title"][:50]}...', end=' ')

            # Extract location
            location = extract_location_from_page(page, job['apply_link'], company_type)

            if location:
                job['location'] = location
                print(f'✓ {location}')
                enriched_count += 1
            else:
                print('✗ Not found')
                failed_count += 1

            # Short delay between requests
            time.sleep(random.uniform(2, 4))

            # Save checkpoint every 50 jobs
            if (enriched_count + failed_count) % 50 == 0:
                save_csv(csv_file, jobs)
                print(f'  → Checkpoint saved ({enriched_count} enriched, {failed_count} failed)')

        browser.close()

    # Save final results
    save_csv(csv_file, jobs)

    print(f'\n{"="*70}')
    print(f'LOCATION ENRICHMENT COMPLETE')
    print(f'{"="*70}')
    print(f'✓ Successfully enriched: {enriched_count}')
    print(f'✗ Not found: {failed_count}')
    print(f'File updated: {csv_file}')

def save_csv(csv_file, jobs):
    """Save jobs to CSV file"""
    if not jobs:
        return

    keys = jobs[0].keys()

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(jobs)

def main():
    print('='*70)
    print('SMART ENRICHMENT - LOCATION ONLY')
    print('Priority: Extract missing location data')
    print('Skipping: department, job_type (lower priority)')
    print('='*70)

    # Enrich Marsh jobs (470 missing locations)
    enrich_location_only('output/marsh_jobs.csv', 'Marsh Careers', 'marsh')

    # Enrich BHHC jobs (83 missing locations)
    enrich_location_only('output/bhhc_jobs.csv', 'BHHC', 'bhhc')

    # State Farm already has all locations, but verify
    enrich_location_only('output/statefarm_jobs.csv', 'State Farm', 'statefarm')

    print(f'\n{"="*70}')
    print('ALL LOCATION ENRICHMENT COMPLETE!')
    print(f'{"="*70}')
    print('\nNext steps:')
    print('- Review enriched CSV files')
    print('- Run full enrichment later if needed for department/job_type')

if __name__ == '__main__':
    main()
