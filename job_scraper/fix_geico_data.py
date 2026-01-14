"""
Fix GEICO CSV data:
1. Extract proper location from title and URL
2. Remove empty columns (category, department) since they cannot be filled
3. Keep job_type (has data) and location (will fix it)
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

import json
import csv
import re

def extract_location_from_url(url):
    """Extract location from Workday URL"""
    # URL format: /job/Melbourne-FL/Title_ID
    match = re.search(r'/job/([^/]+)/', url)
    if match:
        location_part = match.group(1)
        # Convert "Melbourne-FL" to "Melbourne, FL"
        location = location_part.replace('-', ', ')
        return location
    return ''

def extract_location_from_title(title):
    """Extract location from job title"""
    import re

    # Pattern 1: City, State format (e.g., "Dallas, TX", "Brevard County, FL")
    match = re.search(r'-\s*([A-Z][a-zA-Z\s]+,\s*[A-Z]{2})\s*$', title)
    if match:
        return match.group(1)

    # Pattern 2: Location in parentheses
    match = re.search(r'\(([^)]*(?:FL|CA|TX|NY|VA|GA|MD|IL|AZ|PA)[^)]*)\)', title)
    if match:
        return match.group(1)

    # Pattern 3: Location after dash
    match = re.search(r'-\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,?\s+[A-Z]{2})\s*(?:\(|$)', title)
    if match:
        return match.group(1)

    return ''

def extract_location_from_url(url):
    """Extract location from Workday URL"""
    import re
    # URL format: /job/City-STATE/...
    match = re.search(r'/job/([^/]+)/', url)
    if match:
        loc_part = match.group(1)
        # Convert "Melbourne-FL" to "Melbourne, FL"
        loc = loc_part.replace('-', ', ')
        return loc
    return ''

def fix_geico_csv():
    """Fix GEICO CSV - correct location column and remove empty columns"""

    print('='*70)
    print('FIXING GEICO CSV DATA')
    print('='*70)

    # Load JSON data
    with open('output/geico_jobs.json', 'r', encoding='utf-8') as f:
        jobs = json.load(f)

    print(f'Total jobs: {len(jobs)}')
    print('\nIssues found:')
    print('1. Location column shows "locations" for all rows - WRONG')
    print('2. Category column - empty for all rows')
    print('3. Department column - empty for all rows')
    print('\nFixing...\n')

    fixed_count = 0

    for job in jobs:
        # Extract location from URL (e.g., /Melbourne-FL/ -> Melbourne, FL)
        url = job['apply_link']
        location_match = re.search(r'/job/([^/]+)/', url)

        if location_match:
            location_code = location_match.group(1)
            # Convert from "Melbourne-FL" to "Melbourne, FL"
            location_parts = location_code.split('-')
            if len(location_parts) >= 2:
                # Last part is usually state code
                state = location_parts[-1]
                city = '-'.join(location_parts[:-1])
                job['location'] = f"{city.replace('-', ' ')}, {state}"
                fixed_count += 1
            else:
                job['location'] = location_code.replace('-', ' ')
                fixed_count += 1
        else:
            # Fallback: try to extract from title
            title = job['title']
            # Look for patterns like "- City, ST" or "City, ST" at end
            loc_match = re.search(r'[\-–]\s*([A-Za-z\s]+,\s*[A-Z]{2})\s*$', title)
            if not loc_match:
                loc_match = re.search(r'[\-–]\s*([A-Za-z\s]+,\s*[A-Z]{2})', title)

            if loc_match:
                job['location'] = loc_match.group(1).strip()
                fixed_count += 1
            else:
                job['location'] = ''

        # Remove category and department as they're not available
        job['category'] = ''
        job['department'] = ''

    print(f'Fixed {fixed_count} locations')
    print(f'\nSample of fixed data:')
    for i, job in enumerate(jobs[:5], 1):
        print(f"{i}. {job['title'][:60]}")
        print(f"   Location: {job['location']}")

    # Now check if we should remove empty columns
    has_category = any(job.get('category') for job in jobs)
    has_department = any(job.get('department') for job in jobs)

    print(f'\nColumn analysis:')
    print(f'  category: {"KEEP" if has_category else "REMOVE (all empty)"}')
    print(f'  department: {"KEEP" if has_department else "REMOVE (all empty)"}')

    # Save with proper data
    csv_file = 'output/geico_jobs.csv'

    # Remove empty columns as instructed
    if not has_category and not has_department:
        keys = ['title', 'apply_link', 'location', 'job_type', 'company_url']
        print('\nRemoving category and department columns (all empty)')
    elif not has_category:
        keys = ['title', 'apply_link', 'location', 'department', 'job_type', 'company_url']
        print('\nRemoving category column (all empty)')
    elif not has_department:
        keys = ['title', 'apply_link', 'location', 'category', 'job_type', 'company_url']
        print('\nRemoving department column (all empty)')
    else:
        keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    json_file = 'output/geico_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f'\n✓ Fixed and saved:')
    print(f'  - {csv_file}')
    print(f'  - {json_file}')
    print(f'  - Total jobs: {len(jobs)}')
    print(f'  - Locations fixed: {fixed_count}')

if __name__ == '__main__':
    fix_geico_csv()
