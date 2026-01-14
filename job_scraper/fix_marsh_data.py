"""
Fix Marsh CSV data:
1. Remove newlines from location field (e.g., "Location\n20 Wight Ave..." -> "20 Wight Ave...")
2. Remove newlines from department field (e.g., "Category\nClient Management & Sales" -> "Client Management & Sales")
3. Sync JSON with cleaned CSV data
4. DO NOT remove any columns - all have good data completeness
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

import csv
import json
import re

def fix_marsh_data():
    """Fix Marsh CSV - clean newlines and sync with JSON"""

    print('='*70)
    print('FIXING MARSH CSV DATA')
    print('='*70)

    # Load CSV data
    with open('output/marsh_jobs.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        jobs = list(reader)

    print(f'Total jobs: {len(jobs)}')
    print('\nColumn Analysis:')

    # Check completeness
    title_filled = sum(1 for j in jobs if j.get('title', '').strip())
    category_filled = sum(1 for j in jobs if j.get('category', '').strip())
    apply_link_filled = sum(1 for j in jobs if j.get('apply_link', '').strip())
    location_filled = sum(1 for j in jobs if j.get('location', '').strip())
    department_filled = sum(1 for j in jobs if j.get('department', '').strip())
    job_type_filled = sum(1 for j in jobs if j.get('job_type', '').strip())

    print(f'  title: {title_filled}/{len(jobs)} ({title_filled/len(jobs)*100:.1f}%)')
    print(f'  category: {category_filled}/{len(jobs)} ({category_filled/len(jobs)*100:.1f}%)')
    print(f'  apply_link: {apply_link_filled}/{len(jobs)} ({apply_link_filled/len(jobs)*100:.1f}%)')
    print(f'  location: {location_filled}/{len(jobs)} ({location_filled/len(jobs)*100:.1f}%)')
    print(f'  department: {department_filled}/{len(jobs)} ({department_filled/len(jobs)*100:.1f}%)')
    print(f'  job_type: {job_type_filled}/{len(jobs)} ({job_type_filled/len(jobs)*100:.1f}%)')

    # Check for data quality issues
    depts_with_newlines = sum(1 for j in jobs if '\n' in j.get('department', ''))
    locs_with_newlines = sum(1 for j in jobs if '\n' in j.get('location', ''))

    print(f'\nIssues found:')
    print(f'  1. Departments with newlines: {depts_with_newlines}')
    print(f'  2. Locations with newlines: {locs_with_newlines}')

    print('\nFixing...')

    fixed_depts = 0
    fixed_locs = 0

    for job in jobs:
        # Fix department field - remove "Category\n" prefix
        if '\n' in job.get('department', ''):
            dept = job['department']
            # Remove "Category\n" or "Category " prefix
            dept = re.sub(r'^Category\s*\n\s*', '', dept)
            dept = re.sub(r'\n+', ' ', dept).strip()  # Replace remaining newlines with space
            job['department'] = dept
            fixed_depts += 1

        # Fix location field - remove "Location\n" prefix
        if '\n' in job.get('location', ''):
            loc = job['location']
            # Remove "Location\n" or "Location " prefix
            loc = re.sub(r'^Location\s*\n\s*', '', loc)
            loc = re.sub(r'\n+', ' ', loc).strip()  # Replace remaining newlines with space
            job['location'] = loc
            fixed_locs += 1

    print(f'  Fixed {fixed_depts} departments')
    print(f'  Fixed {fixed_locs} locations')

    # Check unique categories
    unique_categories = set(j.get('category', '') for j in jobs)
    print(f'\nUnique categories: {len(unique_categories)}')
    print(f'Categories: {sorted(unique_categories)[:5]}...')

    print(f'\nAll columns have good data - keeping all columns')

    # Save fixed CSV
    csv_file = 'output/marsh_jobs.csv'
    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in keys})

    # Save to JSON (sync with CSV)
    json_file = 'output/marsh_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f'\n✓ Fixed and saved:')
    print(f'  - {csv_file}')
    print(f'  - {json_file}')
    print(f'  - Total jobs: {len(jobs)}')
    print(f'  - Fixed {fixed_depts} departments with newlines')
    print(f'  - Fixed {fixed_locs} locations with newlines')
    print(f'  - Synced JSON with CSV data')

    # Show samples
    print(f'\nSample of fixed data:')
    for i, job in enumerate(jobs[:3], 1):
        print(f'\n{i}. {job["title"]}')
        print(f'   Category: {job["category"]}')
        print(f'   Location: {job["location"][:60]}...')
        print(f'   Department: {job["department"][:60]}...')
        print(f'   Job Type: {job["job_type"]}')

    print('\n' + '='*70)

if __name__ == '__main__':
    fix_marsh_data()
