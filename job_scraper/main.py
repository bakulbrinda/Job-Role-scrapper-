"""
Main entry point for job scraper
"""

from orchestrator import Orchestrator
from config import COMPANY_URLS, SETTINGS
from utils.validators import clean_jobs, remove_duplicates
from utils.exporters import export_to_csv, export_to_json
import json
from datetime import datetime
import os
from urllib.parse import urlparse
import re


def extract_company_name(url):
    """Extract company name from URL for filename"""
    parsed = urlparse(url)
    domain = parsed.netloc.replace('www.', '').replace('careers.', '')

    # Extract main domain name (e.g., 'humana' from 'humana.com')
    company_name = domain.split('.')[0]

    # Clean up the name
    company_name = re.sub(r'[^a-z0-9]', '', company_name.lower())

    return company_name if company_name else 'company'


def extract_category_from_url(url):
    """Extract category name from career URL"""
    if not url:
        return "General"

    # Check if it's the general search results page
    if "search-results" in url:
        return "General Search"

    # Extract category from URLs like /c/physician-jobs or /c/nursing-jobs
    match = re.search(r'/c/([^/]+)', url)
    if match:
        category_slug = match.group(1)
        # Convert slug to readable format
        # e.g., "physician-jobs" -> "Physician"
        # "advanced-practice-provider-jobs" -> "Advanced Practice Provider"
        category = category_slug.replace('-jobs', '').replace('-', ' ').title()
        return category

    # Extract category from /go/ URLs for other sites
    match = re.search(r'/go/([^/]+)', url)
    if match:
        category_slug = match.group(1)
        category = category_slug.replace('-', ' ').title()
        return category

    return "General"


def main():
    print("="*70)
    print("AGGRESSIVE JOB SCRAPER - MULTI-TIER IMPLEMENTATION")
    print("="*70)
    print(f"\nConfiguration:")
    print(f"  Companies: {len(COMPANY_URLS)}")
    print(f"  Max pages per company: {SETTINGS['max_pages_per_company']}")
    print(f"  Parallel workers: {SETTINGS['max_workers']}")
    print(f"  Compliance mode: {SETTINGS['compliance_mode']}")

    # Create output directory if it doesn't exist
    if not os.path.exists(SETTINGS['output_dir']):
        os.makedirs(SETTINGS['output_dir'])

    # Initialize orchestrator
    orchestrator = Orchestrator(COMPANY_URLS)

    # Start scraping
    print("\n" + "="*70)
    print("STARTING SCRAPING PROCESS")
    print("="*70)

    results = orchestrator.scrape_all()

    # Collect all jobs
    all_jobs = []
    for url, result in results.items():
        if result.get('success') and result.get('jobs'):
            # Add company URL and category to each job
            category = extract_category_from_url(url)
            for job in result['jobs']:
                job['company_url'] = url
                # Replace description with category
                job['category'] = category
                if 'description' in job:
                    del job['description']
            all_jobs.extend(result['jobs'])

    # Clean and deduplicate
    print("\n" + "="*70)
    print("CLEANING AND VALIDATING DATA")
    print("="*70)

    all_jobs = clean_jobs(all_jobs)
    all_jobs = remove_duplicates(all_jobs)

    print(f"Total unique jobs: {len(all_jobs)}")

    # Export results
    print("\n" + "="*70)
    print("EXPORTING RESULTS")
    print("="*70)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Extract company name from the first URL (or use 'all' for multiple companies)
    # Check if all URLs are from the same company domain
    company_names = [extract_company_name(url) for url in COMPANY_URLS]
    unique_companies = set(company_names)

    if len(unique_companies) == 1:
        # All URLs are from the same company
        file_prefix = f"{company_names[0]}_jobs"
    else:
        # Multiple different companies
        file_prefix = "all_jobs"

    if 'csv' in SETTINGS['output_format']:
        csv_path = os.path.join(SETTINGS['output_dir'], f"{file_prefix}_{timestamp}.csv")
        export_to_csv(all_jobs, csv_path)

    if 'json' in SETTINGS['output_format']:
        json_path = os.path.join(SETTINGS['output_dir'], f"{file_prefix}_{timestamp}.json")
        export_to_json(all_jobs, json_path)

    # Generate report
    report = {
        'timestamp': timestamp,
        'total_companies': len(COMPANY_URLS),
        'successful': sum(1 for r in results.values() if r.get('success')),
        'failed': sum(1 for r in results.values() if not r.get('success')),
        'total_jobs': len(all_jobs),
        'companies': []
    }

    for url, result in results.items():
        report['companies'].append({
            'url': url,
            'success': result.get('success', False),
            'jobs_count': len(result.get('jobs', [])),
            'tier_used': result.get('tier'),
            'error': result.get('error')
        })

    report_path = os.path.join(SETTINGS['output_dir'], f'{file_prefix.replace("_jobs", "")}_report_{timestamp}.json')
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    # Summary
    print("\n" + "="*70)
    print("SCRAPING COMPLETE")
    print("="*70)
    print(f"\nTotal companies: {report['total_companies']}")
    print(f"Successful: {report['successful']}")
    print(f"Failed: {report['failed']}")
    print(f"Total jobs extracted: {len(all_jobs)}")

    if report['total_companies'] > 0:
        print(f"\nSuccess rate: {report['successful']/report['total_companies']*100:.1f}%")

    print("\nTier usage:")
    tier_counts = {}
    for company in report['companies']:
        tier = company.get('tier_used')
        if tier:
            tier_counts[tier] = tier_counts.get(tier, 0) + 1

    for tier in sorted(tier_counts.keys()):
        print(f"  Tier {tier}: {tier_counts[tier]} companies")

    print(f"\nFiles saved:")
    if 'csv' in SETTINGS['output_format']:
        print(f"  - {csv_path}")
    if 'json' in SETTINGS['output_format']:
        print(f"  - {json_path}")
    print(f"  - {report_path}")

    # Show failed companies if any
    if report['failed'] > 0:
        print(f"\nFailed companies:")
        for company in report['companies']:
            if not company['success']:
                print(f"  [FAIL] {company['url']}")
                if company['error']:
                    print(f"    Error: {company['error']}")

    print("\n" + "="*70)
    print("DONE!")
    print("="*70)


if __name__ == "__main__":
    main()
