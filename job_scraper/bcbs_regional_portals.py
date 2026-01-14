"""
Research major regional BCBS companies and their job portals
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

# Major Regional BCBS Companies
BCBS_COMPANIES = [
    {
        'name': 'Anthem BCBS',
        'states': '14 states (largest BCBS)',
        'career_url': 'https://careers.antheminc.com',
        'notes': 'One of the largest BCBS companies'
    },
    {
        'name': 'Florida Blue',
        'states': 'Florida',
        'career_url': 'https://www.floridablue.com/careers',
        'notes': 'Major Florida BCBS'
    },
    {
        'name': 'Highmark BCBS',
        'states': 'PA, WV, DE',
        'career_url': 'https://www.highmark.com/careers',
        'notes': 'Northeast region'
    },
    {
        'name': 'CareFirst BCBS',
        'states': 'MD, DC, VA',
        'career_url': 'https://www.carefirst.com/careers',
        'notes': 'Mid-Atlantic region'
    },
    {
        'name': 'Blue Cross Blue Shield of Michigan',
        'states': 'Michigan',
        'career_url': 'https://www.bcbsm.com/careers',
        'notes': 'Michigan BCBS'
    },
    {
        'name': 'Premera Blue Cross',
        'states': 'WA, AK',
        'career_url': 'https://www.premera.com/careers',
        'notes': 'Northwest region'
    },
    {
        'name': 'Horizon BCBS',
        'states': 'New Jersey',
        'career_url': 'https://www.horizonblue.com/careers',
        'notes': 'New Jersey BCBS'
    },
    {
        'name': 'Blue Shield of California',
        'states': 'California',
        'career_url': 'https://www.blueshieldca.com/bsc/about-blue-shield/careers',
        'notes': 'California BCBS'
    },
    {
        'name': 'Blue Cross Blue Shield of Illinois',
        'states': 'Illinois',
        'career_url': 'https://www.bcbsil.com/careers',
        'notes': 'Illinois BCBS'
    },
    {
        'name': 'Blue Cross Blue Shield of Massachusetts',
        'states': 'Massachusetts',
        'career_url': 'https://www.bluecrossma.org/careers',
        'notes': 'Massachusetts BCBS'
    },
]

def main():
    print('='*70)
    print('MAJOR REGIONAL BCBS COMPANIES - JOB PORTALS')
    print('='*70)

    print(f'\nTotal major BCBS companies identified: {len(BCBS_COMPANIES)}\n')

    for i, company in enumerate(BCBS_COMPANIES, 1):
        print(f'{i}. {company["name"]}')
        print(f'   States: {company["states"]}')
        print(f'   Career URL: {company["career_url"]}')
        print(f'   Notes: {company["notes"]}')
        print()

    print('='*70)
    print('EXTRACTION STRATEGY')
    print('='*70)
    print('\nWill extract jobs from these major regional BCBS companies.')
    print('Expected: 1,000+ total jobs across all regional companies')
    print('\nStarting with Anthem BCBS (largest company)...')

if __name__ == '__main__':
    main()
