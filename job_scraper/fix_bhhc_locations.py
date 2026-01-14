"""
Quick fix: Parse BHHC locations from embedded titles
BHHC titles have format: "Job TitleWork Arrangement—Employment TypeLocation"
Example: "Claims AdjusterHybrid —Non-ExemptSacramento, California"
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

import csv
import re

def parse_location_from_title(title):
    """Extract location from BHHC job title"""

    # Pattern: Location is typically after "Exempt" or at the end
    # Examples:
    # "Claims AdjusterHybrid —Non-ExemptSacramento, California"
    # "Premium AuditorRemote —ExemptAlpharetta, Georgia"

    # Look for city, state pattern at the end of title
    location_pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)$'
    match = re.search(location_pattern, title)

    if match:
        return match.group(1)

    # Alternative pattern: after "Exempt" keyword
    if 'Exempt' in title:
        parts = title.split('Exempt')
        if len(parts) > 1:
            remainder = parts[-1]
            # Clean and extract location
            location_match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+)', remainder)
            if location_match:
                return location_match.group(1)

    return None

def fix_bhhc_locations():
    """Fix missing BHHC locations by parsing from titles"""

    print('='*70)
    print('BHHC LOCATION FIX - Parse from Titles')
    print('='*70)

    csv_file = 'output/bhhc_jobs.csv'

    # Read jobs
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        jobs = list(reader)

    print(f'\nTotal BHHC jobs: {len(jobs)}')

    # Find jobs with missing location
    missing_location = [job for job in jobs if not job.get('location', '').strip()]
    print(f'Jobs missing location: {len(missing_location)}')

    if len(missing_location) == 0:
        print('✓ All jobs already have location!')
        return

    print(f'\nParsing locations from titles...\n')

    fixed_count = 0

    for i, job in enumerate(jobs):
        if job.get('location', '').strip():
            continue  # Already has location

        # Try to parse location from title
        title = job.get('title', '')
        location = parse_location_from_title(title)

        if location:
            job['location'] = location
            print(f'✓ [{fixed_count+1}] {title[:50]}... -> {location}')
            fixed_count += 1
        else:
            print(f'✗ [{fixed_count+1}] {title[:50]}... -> Could not parse')

    # Save updated CSV
    keys = jobs[0].keys()
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(jobs)

    print(f'\n{"="*70}')
    print('BHHC LOCATION FIX COMPLETE')
    print(f'{"="*70}')
    print(f'✓ Fixed: {fixed_count} locations')
    print(f'File updated: {csv_file}')

    # Show final stats
    final_missing = len([j for j in jobs if not j.get('location', '').strip()])
    print(f'\nFinal: {len(jobs) - final_missing}/{len(jobs)} jobs have location ({(len(jobs)-final_missing)/len(jobs)*100:.1f}%)')

if __name__ == '__main__':
    fix_bhhc_locations()
