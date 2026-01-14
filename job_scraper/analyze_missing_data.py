"""
Analyze all CSV files to identify missing fields
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import json

def analyze_csv(csv_file, company_name):
    """Analyze a CSV file for missing data"""

    print(f'\n{"="*70}')
    print(f'ANALYZING: {company_name}')
    print(f'File: {csv_file}')
    print(f'{"="*70}')

    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            jobs = list(reader)

        total_jobs = len(jobs)
        print(f'Total jobs: {total_jobs}')

        # Fields to check
        fields = ['title', 'category', 'apply_link', 'location', 'department', 'job_type']

        # Count missing data
        missing_counts = {}
        for field in fields:
            missing_counts[field] = sum(1 for job in jobs if not job.get(field, '').strip())

        print(f'\nMissing Data Summary:')
        print(f'{"-"*70}')
        for field, count in missing_counts.items():
            percentage = (count / total_jobs * 100) if total_jobs > 0 else 0
            status = '✓' if count == 0 else '✗'
            print(f'{status} {field:20s}: {count:4d} missing ({percentage:5.1f}%)')

        # Show sample jobs with missing data
        print(f'\nSample Jobs with Missing Location:')
        print(f'{"-"*70}')
        count = 0
        for i, job in enumerate(jobs):
            if not job.get('location', '').strip() and count < 3:
                print(f'\nJob {i+1}:')
                print(f'  Title: {job.get("title", "N/A")}')
                print(f'  URL: {job.get("apply_link", "N/A")}')
                print(f'  Location: [EMPTY]')
                print(f'  Department: {job.get("department", "[EMPTY]")}')
                print(f'  Job Type: {job.get("job_type", "[EMPTY]")}')
                count += 1

        # Return statistics
        return {
            'company': company_name,
            'file': csv_file,
            'total_jobs': total_jobs,
            'missing_counts': missing_counts,
            'sample_urls': [job.get('apply_link') for job in jobs[:5] if not job.get('location', '').strip()][:3]
        }

    except Exception as e:
        print(f'Error analyzing {csv_file}: {e}')
        return None

def main():
    print('='*70)
    print('CSV DATA COMPLETENESS ANALYSIS')
    print('='*70)

    # All CSV files to analyze
    csv_files = [
        ('output/marsh_jobs.csv', 'Marsh Careers'),
        ('output/bhhc_jobs.csv', 'BHHC'),
        ('output/statefarm_jobs.csv', 'State Farm'),
    ]

    all_stats = []

    for csv_file, company_name in csv_files:
        stats = analyze_csv(csv_file, company_name)
        if stats:
            all_stats.append(stats)

    # Overall summary
    print(f'\n{"="*70}')
    print('OVERALL SUMMARY')
    print(f'{"="*70}')

    for stats in all_stats:
        print(f'\n{stats["company"]}:')
        print(f'  Total Jobs: {stats["total_jobs"]}')

        total_missing = sum(stats["missing_counts"].values())
        total_fields = stats["total_jobs"] * len(stats["missing_counts"])
        completeness = ((total_fields - total_missing) / total_fields * 100) if total_fields > 0 else 0

        print(f'  Overall Completeness: {completeness:.1f}%')

        # Most problematic fields
        problematic = sorted(stats["missing_counts"].items(), key=lambda x: x[1], reverse=True)
        print(f'  Most Missing Fields:')
        for field, count in problematic[:3]:
            if count > 0:
                percentage = (count / stats["total_jobs"] * 100)
                print(f'    - {field}: {count} ({percentage:.1f}%)')

if __name__ == '__main__':
    main()
