"""
Enrich CSV files by extracting missing data from job pages
Visits each job URL and extracts location, department, and job_type
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_marsh_job_details(page, url):
    """Extract details from a Marsh job page"""
    try:
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(random.uniform(2, 4))

        details = {
            'location': '',
            'department': '',
            'job_type': ''
        }

        # Extract location
        try:
            # Look for location information
            location_selectors = [
                'span[class*="location"]',
                'div[class*="location"]',
                '[data-automation-id="locations"]',
                'span:has-text("Location")',
            ]

            for selector in location_selectors:
                elements = page.query_selector_all(selector)
                for elem in elements:
                    text = elem.inner_text().strip()
                    if text and len(text) < 200 and ',' in text:
                        # Looks like a location
                        details['location'] = text
                        break
                if details['location']:
                    break

            # Alternative: Look in text content
            if not details['location']:
                content = page.content()
                # Look for patterns like "City, State" or "City, Country"
                location_match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', content)
                if location_match:
                    details['location'] = location_match.group(1)

        except Exception as e:
            print(f'  Error extracting location: {e}')

        # Extract department/category
        try:
            dept_selectors = [
                'span[class*="department"]',
                'span[class*="category"]',
                '[data-automation-id="jobPostingCategory"]',
            ]

            for selector in dept_selectors:
                elem = page.query_selector(selector)
                if elem:
                    text = elem.inner_text().strip()
                    if text:
                        details['department'] = text
                        break

        except Exception as e:
            print(f'  Error extracting department: {e}')

        # Extract job type
        try:
            type_selectors = [
                'span[class*="time"]',
                'span[class*="type"]',
                '[data-automation-id="time-type"]',
            ]

            for selector in type_selectors:
                elem = page.query_selector(selector)
                if elem:
                    text = elem.inner_text().strip()
                    if 'full' in text.lower() or 'part' in text.lower() or 'regular' in text.lower():
                        details['job_type'] = text
                        break

            # Look for "Hybrid", "Remote", "Onsite"
            content = page.content().lower()
            if 'hybrid' in content:
                details['job_type'] += ' / Hybrid' if details['job_type'] else 'Hybrid'
            elif 'remote' in content and 'onsite' not in content:
                details['job_type'] += ' / Remote' if details['job_type'] else 'Remote'

        except Exception as e:
            print(f'  Error extracting job type: {e}')

        return details

    except Exception as e:
        print(f'  Failed to load page: {e}')
        return None

def extract_bhhc_job_details(page, url):
    """Extract details from a BHHC job page"""
    try:
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(random.uniform(2, 4))

        details = {
            'location': '',
            'department': '',
            'job_type': ''
        }

        # Get page content
        content = page.content()

        # Extract location
        try:
            # Look for "Location" heading
            location_elem = page.query_selector('div.posting-categories div.location')
            if location_elem:
                details['location'] = location_elem.inner_text().strip()
            else:
                # Try alternative selectors
                location_match = re.search(r'<div class="location">([^<]+)</div>', content)
                if location_match:
                    details['location'] = location_match.group(1).strip()

        except Exception as e:
            print(f'  Error extracting location: {e}')

        # Extract department
        try:
            dept_elem = page.query_selector('div.posting-categories div.department, div.posting-categories div.team')
            if dept_elem:
                details['department'] = dept_elem.inner_text().strip()
            else:
                # Look for department in content
                dept_match = re.search(r'<div class="(?:department|team)">([^<]+)</div>', content)
                if dept_match:
                    details['department'] = dept_match.group(1).strip()

        except Exception as e:
            print(f'  Error extracting department: {e}')

        # Extract job type (employment type)
        try:
            type_elem = page.query_selector('div.posting-categories div.commitment, div.posting-categories div.workplaceType')
            if type_elem:
                details['job_type'] = type_elem.inner_text().strip()
            else:
                # Look in content for "Exempt", "Non-Exempt", "Hybrid", etc.
                type_match = re.search(r'(Exempt|Non-Exempt|Full[- ]?time|Part[- ]?time|Hybrid|Remote)', content, re.IGNORECASE)
                if type_match:
                    details['job_type'] = type_match.group(1)

        except Exception as e:
            print(f'  Error extracting job type: {e}')

        return details

    except Exception as e:
        print(f'  Failed to load page: {e}')
        return None

def extract_statefarm_job_details(page, url):
    """Extract details from a State Farm job page"""
    try:
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(random.uniform(2, 4))

        details = {
            'location': '',  # Already has location
            'department': '',
            'job_type': ''
        }

        # Extract department/career area
        try:
            dept_selectors = [
                'span[class*="career"]',
                'span[class*="department"]',
                'dd[class*="career"]',
            ]

            for selector in dept_selectors:
                elem = page.query_selector(selector)
                if elem:
                    text = elem.inner_text().strip()
                    if text:
                        details['department'] = text
                        break

            # Alternative: look for "Career Area" in text
            if not details['department']:
                content = page.content()
                career_match = re.search(r'Career Area[:\s]+([A-Za-z\s&]+)', content)
                if career_match:
                    details['department'] = career_match.group(1).strip()

        except Exception as e:
            print(f'  Error extracting department: {e}')

        # Extract job type
        try:
            type_selectors = [
                'span:has-text("Full-time")',
                'span:has-text("Part-time")',
                'span:has-text("Regular")',
            ]

            for selector in type_selectors:
                elem = page.query_selector(selector)
                if elem:
                    text = elem.inner_text().strip()
                    details['job_type'] = text
                    break

            # Look for employment type in content
            if not details['job_type']:
                content = page.content().lower()
                if 'full-time' in content or 'full time' in content:
                    details['job_type'] = 'Full-time'
                elif 'part-time' in content or 'part time' in content:
                    details['job_type'] = 'Part-time'

                # Add work arrangement
                if 'hybrid' in content:
                    details['job_type'] += ' / Hybrid' if details['job_type'] else 'Hybrid'
                elif 'remote' in content:
                    details['job_type'] += ' / Remote' if details['job_type'] else 'Remote'

        except Exception as e:
            print(f'  Error extracting job type: {e}')

        return details

    except Exception as e:
        print(f'  Failed to load page: {e}')
        return None

def enrich_csv(csv_file, company_name, extractor_func):
    """Enrich a CSV file by extracting missing data"""

    print(f'\n{"="*70}')
    print(f'ENRICHING: {company_name}')
    print(f'{"="*70}')

    # Read existing data
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        jobs = list(reader)

    print(f'Total jobs: {len(jobs)}')

    # Count jobs needing enrichment
    needs_enrichment = [
        job for job in jobs
        if not job.get('location', '').strip() or
           not job.get('department', '').strip() or
           not job.get('job_type', '').strip()
    ]

    print(f'Jobs needing enrichment: {len(needs_enrichment)}')

    if len(needs_enrichment) == 0:
        print('✓ All jobs already complete!')
        return

    # Ask user confirmation
    print(f'\nThis will visit {len(needs_enrichment)} job pages to extract missing data.')
    print(f'Estimated time: {len(needs_enrichment) * 5 / 60:.0f}-{len(needs_enrichment) * 10 / 60:.0f} minutes')

    enriched_count = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i, job in enumerate(jobs):
            # Check if needs enrichment
            needs_update = (
                not job.get('location', '').strip() or
                not job.get('department', '').strip() or
                not job.get('job_type', '').strip()
            )

            if not needs_update:
                continue

            print(f'\n[{i+1}/{len(jobs)}] {job["title"][:50]}...')
            print(f'  URL: {job["apply_link"]}')

            # Extract details
            details = extractor_func(page, job['apply_link'])

            if details:
                # Update job with extracted details
                if details['location'] and not job.get('location', '').strip():
                    job['location'] = details['location']
                    print(f'  ✓ Location: {details["location"]}')

                if details['department'] and not job.get('department', '').strip():
                    job['department'] = details['department']
                    print(f'  ✓ Department: {details["department"]}')

                if details['job_type'] and not job.get('job_type', '').strip():
                    job['job_type'] = details['job_type']
                    print(f'  ✓ Job Type: {details["job_type"]}')

                enriched_count += 1

            # Delay between requests
            time.sleep(random.uniform(3, 6))

            # Save checkpoint every 50 jobs
            if (i + 1) % 50 == 0:
                save_csv(csv_file, jobs)
                print(f'\n  Checkpoint saved ({i+1}/{len(jobs)})')

        browser.close()

    # Save final results
    save_csv(csv_file, jobs)

    print(f'\n{"="*70}')
    print(f'ENRICHMENT COMPLETE')
    print(f'{"="*70}')
    print(f'Jobs enriched: {enriched_count}')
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
    print('DATA ENRICHMENT - EXTRACT MISSING FIELDS')
    print('='*70)

    # Enrich Marsh jobs (largest dataset - do first)
    enrich_csv('output/marsh_jobs.csv', 'Marsh Careers', extract_marsh_job_details)

    # Enrich BHHC jobs
    enrich_csv('output/bhhc_jobs.csv', 'BHHC', extract_bhhc_job_details)

    # Enrich State Farm jobs
    enrich_csv('output/statefarm_jobs.csv', 'State Farm', extract_statefarm_job_details)

    print(f'\n{"="*70}')
    print('ALL ENRICHMENT COMPLETE!')
    print(f'{"="*70}')

if __name__ == '__main__':
    main()
