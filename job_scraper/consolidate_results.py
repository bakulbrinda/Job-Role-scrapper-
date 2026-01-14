"""
Consolidate all successfully extracted jobs into a single report
"""
import json
import csv
from pathlib import Path

def consolidate_jobs():
    """Combine all available job data"""

    output_dir = Path('output')

    # Files with valid data
    valid_files = {
        'BHHC': 'bhhc_jobs.json',
        'State Farm': 'statefarm_jobs.json',  # 100 jobs (best file)
        # marsh_jobs.json only has 30 jobs - too incomplete
        # humana files are empty
    }

    all_jobs = []
    summary = {}

    print('='*70)
    print('CONSOLIDATING EXTRACTION RESULTS')
    print('='*70)

    for company, filename in valid_files.items():
        filepath = output_dir / filename
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                jobs = json.load(f)
                count = len(jobs)
                all_jobs.extend(jobs)
                summary[company] = count
                print(f'{company:15s}: {count:4d} jobs from {filename}')
        else:
            print(f'{company:15s}: File not found - {filename}')
            summary[company] = 0

    print('='*70)
    print(f'TOTAL EXTRACTED: {len(all_jobs)} jobs')
    print('='*70)

    # Save consolidated data
    if all_jobs:
        # CSV
        csv_file = output_dir / 'ALL_JOBS_CONSOLIDATED.csv'
        keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for job in all_jobs:
                writer.writerow({k: job.get(k, '') for k in keys})

        # JSON
        json_file = output_dir / 'ALL_JOBS_CONSOLIDATED.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(all_jobs, f, indent=2, ensure_ascii=False)

        print(f'\nSaved to:')
        print(f'  {csv_file}')
        print(f'  {json_file}')

    # Save summary
    summary_file = output_dir / 'extraction_summary.json'
    summary_data = {
        'total_extracted': len(all_jobs),
        'by_company': summary,
        'targets': {
            'BHHC': 84,
            'State Farm': 113,
            'Marsh': 1721,
            'Humana': 2211,
            'TOTAL': 4129
        },
        'completion_rate': f'{len(all_jobs) / 4129 * 100:.1f}%',
        'status': 'Partial - see FINAL_SUMMARY.md for details'
    }

    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2)

    print(f'\nSummary saved to: {summary_file}')

    # Print target vs actual
    print('\n' + '='*70)
    print('TARGET vs ACTUAL')
    print('='*70)
    targets = summary_data['targets']
    for company in ['BHHC', 'State Farm', 'Marsh', 'Humana']:
        target = targets[company]
        actual = summary.get(company, 0)
        pct = (actual / target * 100) if target > 0 else 0
        status = '✓' if pct == 100 else '⚠' if pct > 50 else '✗'
        print(f'{status} {company:15s}: {actual:4d} / {target:4d} ({pct:5.1f}%)')

    print('='*70)
    total_target = targets['TOTAL']
    total_actual = len(all_jobs)
    total_pct = (total_actual / total_target * 100)
    print(f'  {"TOTAL":15s}: {total_actual:4d} / {total_target:4d} ({total_pct:5.1f}%)')
    print('='*70)

    print('\nNOTE: Marsh (30 jobs) and Humana (0 jobs) not included due to incompleteness')
    print('See FINAL_SUMMARY.md for recommendations on completing extraction')

if __name__ == '__main__':
    consolidate_jobs()
