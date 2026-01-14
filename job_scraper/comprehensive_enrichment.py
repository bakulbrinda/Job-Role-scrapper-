"""
Comprehensive Data Enrichment - Extract ALL missing fields
Extracts: department, job_type, and remaining locations
Goal: 100% accuracy and completeness
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

from playwright.sync_api import sync_playwright
import csv
import json
import time
import random
import re

def extract_all_details(page, url, company_type):
    """Extract all available details from a job page"""
    try:
        page.goto(url, wait_until='domcontentloaded', timeout=45000)
        time.sleep(random.uniform(1.5, 2.5))

        details = {
            'location': '',
            'department': '',
            'job_type': ''
        }

        content = page.content()

        if company_type == 'marsh':
            # Marsh extraction
            try:
                # Location
                location_patterns = [
                    r'<span[^>]*class="[^"]*location[^"]*"[^>]*>([^<]+)</span>',
                    r'"jobLocation"[^}]+?"addressLocality"\s*:\s*"([^"]+)"[^}]+?"addressRegion"\s*:\s*"([^"]+)"',
                ]
                for pattern in location_patterns:
                    match = re.search(pattern, content, re.IGNORECASE)
                    if match:
                        if match.lastindex == 2:
                            details['location'] = f"{match.group(1)}, {match.group(2)}"
                        else:
                            details['location'] = match.group(1).strip()
                        break

                # Department/Category
                dept_patterns = [
                    r'"jobFamilyGroup"\s*:\s*"([^"]+)"',
                    r'<span[^>]*>Category\s*</span>\s*<span[^>]*>([^<]+)</span>',
                    r'"internalCategoryId"\s*:\s*"[^_]+_([^"]+)"',
                ]
                for pattern in dept_patterns:
                    match = re.search(pattern, content, re.IGNORECASE)
                    if match:
                        dept = match.group(1).strip()
                        # Clean up
                        dept = dept.replace('_', ' ').replace('&amp;', '&')
                        details['department'] = dept
                        break

                # Job Type
                type_patterns = [
                    r'"timeType"\s*:\s*"([^"]+)"',
                    r'"workFromHome"\s*:\s*"([^"]+)"',
                    r'<span[^>]*>(?:Time Type|Work Arrangement)\s*</span>\s*<span[^>]*>([^<]+)</span>',
                ]
                job_type_parts = []
                for pattern in type_patterns:
                    match = re.search(pattern, content, re.IGNORECASE)
                    if match:
                        val = match.group(1).strip()
                        if val and val not in job_type_parts:
                            job_type_parts.append(val)

                if job_type_parts:
                    details['job_type'] = ' / '.join(job_type_parts)

            except Exception as e:
                pass

        elif company_type == 'bhhc':
            # BHHC extraction
            try:
                # Location (from structured divs)
                loc_match = re.search(r'<div[^>]*class="[^"]*location[^"]*"[^>]*>([^<]+)</div>', content, re.IGNORECASE)
                if loc_match:
                    details['location'] = loc_match.group(1).strip()

                # Department
                dept_match = re.search(r'<div[^>]*class="[^"]*(?:department|team)[^"]*"[^>]*>([^<]+)</div>', content, re.IGNORECASE)
                if dept_match:
                    details['department'] = dept_match.group(1).strip()

                # Job Type (commitment/workplaceType)
                type_patterns = [
                    r'<div[^>]*class="[^"]*(?:commitment|workplace)[^"]*"[^>]*>([^<]+)</div>',
                    r'(?:Full-time|Part-time|Hybrid|Remote|On-site|Exempt|Non-Exempt)',
                ]
                job_type_parts = []
                for pattern in type_patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    for match in matches:
                        val = match.strip() if isinstance(match, str) else match
                        if val and val not in job_type_parts and len(val) < 30:
                            job_type_parts.append(val)
                            if len(job_type_parts) >= 2:  # Limit to 2 types
                                break
                    if job_type_parts:
                        break

                if job_type_parts:
                    details['job_type'] = ' / '.join(job_type_parts[:2])

            except Exception as e:
                pass

        elif company_type == 'statefarm':
            # State Farm extraction
            try:
                # Department (Career Area)
                dept_patterns = [
                    r'Career Area[:\s]*<[^>]+>([^<]+)</[^>]+>',
                    r'"careerArea"\s*:\s*"([^"]+)"',
                    r'<dt[^>]*>Career Area</dt>\s*<dd[^>]*>([^<]+)</dd>',
                ]
                for pattern in dept_patterns:
                    match = re.search(pattern, content, re.IGNORECASE)
                    if match:
                        details['department'] = match.group(1).strip()
                        break

                # Job Type
                type_patterns = [
                    r'(?:Full-time|Part-time)',
                    r'(?:Regular|Temporary|Contract)',
                    r'(?:Hybrid|Remote|On-site)',
                ]
                job_type_parts = []
                for pattern in type_patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    for match in matches:
                        if match and match not in job_type_parts:
                            job_type_parts.append(match)
                            break

                if job_type_parts:
                    details['job_type'] = ' / '.join(job_type_parts)

            except Exception as e:
                pass

        return details

    except Exception as e:
        return None

def comprehensive_enrichment():
    """Enrich all CSV files with department and job_type"""

    print('='*70)
    print('COMPREHENSIVE DATA ENRICHMENT')
    print('Extracting: location (remaining), department, job_type')
    print('Goal: 100% Accuracy')
    print('='*70)

    companies = [
        ('output/marsh_jobs.csv', 'Marsh Careers', 'marsh'),
        ('output/bhhc_jobs.csv', 'BHHC', 'bhhc'),
        ('output/statefarm_jobs.csv', 'State Farm', 'statefarm'),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()

        for csv_file, company_name, company_type in companies:
            print(f'\n{"="*70}')
            print(f'ENRICHING: {company_name}')
            print(f'{"="*70}')

            # Read jobs
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                jobs = list(reader)

            print(f'Total jobs: {len(jobs)}')

            # Count what needs enrichment
            needs_enrichment = []
            for job in jobs:
                if (not job.get('location', '').strip() or
                    not job.get('department', '').strip() or
                    not job.get('job_type', '').strip()):
                    needs_enrichment.append(job)

            print(f'Jobs needing enrichment: {len(needs_enrichment)}')

            if len(needs_enrichment) == 0:
                print('✓ All fields complete!')
                continue

            print(f'Estimated time: {len(needs_enrichment) * 3 / 60:.0f}-{len(needs_enrichment) * 5 / 60:.0f} minutes\n')

            enriched = 0
            failed = 0

            for i, job in enumerate(jobs):
                # Check if needs enrichment
                needs_update = (
                    not job.get('location', '').strip() or
                    not job.get('department', '').strip() or
                    not job.get('job_type', '').strip()
                )

                if not needs_update:
                    continue

                print(f'[{enriched + failed + 1}/{len(needs_enrichment)}] {job["title"][:45]}...', end=' ')

                # Extract all details
                details = extract_all_details(page, job['apply_link'], company_type)

                if details:
                    updated_fields = []

                    if details['location'] and not job.get('location', '').strip():
                        job['location'] = details['location']
                        updated_fields.append(f'Loc:{details["location"][:20]}')

                    if details['department'] and not job.get('department', '').strip():
                        job['department'] = details['department']
                        updated_fields.append(f'Dept:{details["department"][:15]}')

                    if details['job_type'] and not job.get('job_type', '').strip():
                        job['job_type'] = details['job_type']
                        updated_fields.append(f'Type:{details["job_type"][:15]}')

                    if updated_fields:
                        print(f'✓ {" | ".join(updated_fields)}')
                        enriched += 1
                    else:
                        print('○ No new data')
                        failed += 1
                else:
                    print('✗ Failed')
                    failed += 1

                # Delay
                time.sleep(random.uniform(2, 4))

                # Checkpoint every 50 jobs
                if (enriched + failed) % 50 == 0:
                    save_csv(csv_file, jobs)
                    print(f'  → Checkpoint saved ({enriched} enriched, {failed} failed)')

            # Save final
            save_csv(csv_file, jobs)

            print(f'\n{"="*70}')
            print(f'{company_name} COMPLETE')
            print(f'{"="*70}')
            print(f'✓ Enriched: {enriched}')
            print(f'✗ Failed: {failed}')
            print(f'File updated: {csv_file}')

        browser.close()

    print(f'\n{"="*70}')
    print('ALL ENRICHMENT COMPLETE!')
    print(f'{"="*70}')

def save_csv(csv_file, jobs):
    """Save jobs to CSV"""
    if not jobs:
        return

    keys = jobs[0].keys()

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(jobs)

if __name__ == '__main__':
    comprehensive_enrichment()
