"""
Fix State Farm CSV data:
1. Remove department column (all empty)
2. Check if category should be removed (all "General")
3. Sync JSON with CSV
4. DO NOT change any other data
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

import csv
import json

def fix_statefarm_csv():
    """Fix State Farm CSV - remove empty columns"""

    print('='*70)
    print('FIXING STATE FARM CSV DATA')
    print('='*70)

    # Load CSV data
    with open('output/statefarm_jobs.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        jobs = list(reader)

    print(f'Total jobs: {len(jobs)}')
    print('\nColumn Analysis:')

    # Check each column
    title_filled = sum(1 for j in jobs if j.get('title', '').strip())
    category_filled = sum(1 for j in jobs if j.get('category', '').strip())
    apply_link_filled = sum(1 for j in jobs if j.get('apply_link', '').strip())
    location_filled = sum(1 for j in jobs if j.get('location', '').strip())
    department_filled = sum(1 for j in jobs if j.get('department', '').strip())
    job_type_filled = sum(1 for j in jobs if j.get('job_type', '').strip())
    company_url_filled = sum(1 for j in jobs if j.get('company_url', '').strip())

    print(f'  title: {title_filled}/{len(jobs)} ({title_filled/len(jobs)*100:.1f}%)')
    print(f'  category: {category_filled}/{len(jobs)} ({category_filled/len(jobs)*100:.1f}%)')
    print(f'  apply_link: {apply_link_filled}/{len(jobs)} ({apply_link_filled/len(jobs)*100:.1f}%)')
    print(f'  location: {location_filled}/{len(jobs)} ({location_filled/len(jobs)*100:.1f}%)')
    print(f'  department: {department_filled}/{len(jobs)} ({department_filled/len(jobs)*100:.1f}%)')
    print(f'  job_type: {job_type_filled}/{len(jobs)} ({job_type_filled/len(jobs)*100:.1f}%)')
    print(f'  company_url: {company_url_filled}/{len(jobs)} ({company_url_filled/len(jobs)*100:.1f}%)')

    # Check if category is all "General"
    unique_categories = set(j.get('category', '') for j in jobs)
    print(f'\nUnique categories: {unique_categories}')

    print('\nIssues found:')
    issues = []

    if department_filled == 0:
        print('  1. department column - EMPTY (0%) - WILL REMOVE')
        issues.append('department')

    if unique_categories == {'General'}:
        print('  2. category column - All "General" (not informative) - WILL REMOVE')
        issues.append('category')

    if not issues:
        print('  No issues found!')
        return

    print('\nFixing...')

    # Determine which columns to keep
    all_columns = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']
    columns_to_keep = [col for col in all_columns if col not in issues]

    print(f'Columns to keep: {columns_to_keep}')
    print(f'Columns to remove: {issues}')

    # Save fixed CSV
    csv_file = 'output/statefarm_jobs.csv'
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns_to_keep)
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: job.get(k, '') for k in columns_to_keep})

    # Update JSON to match (remove empty fields)
    for job in jobs:
        for issue_col in issues:
            if issue_col in job:
                del job[issue_col]

    json_file = 'output/statefarm_jobs.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f'\n✓ Fixed and saved:')
    print(f'  - {csv_file}')
    print(f'  - {json_file}')
    print(f'  - Total jobs: {len(jobs)}')
    print(f'  - Removed columns: {", ".join(issues)}')

    # Show sample
    print(f'\nSample of fixed data:')
    for i, job in enumerate(jobs[:3], 1):
        print(f'\n{i}. {job["title"]}')
        print(f'   Location: {job["location"]}')
        print(f'   Job Type: {job.get("job_type", "N/A")}')

    print('\n' + '='*70)

if __name__ == '__main__':
    fix_statefarm_csv()
