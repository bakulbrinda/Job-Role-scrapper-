"""
Interactive Terminal UI for Job Scraper
Supports single URL or bulk Excel file input
"""

import os
import sys
from datetime import datetime
from urllib.parse import urlparse
import re

# Import scraper components
from orchestrator import Orchestrator
from config import SETTINGS
from utils.validators import clean_jobs, remove_duplicates
from utils.exporters import export_to_csv, export_to_json
import json


def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print application header"""
    clear_screen()
    print("=" * 70)
    print("           JOB SCRAPER - INTERACTIVE TERMINAL UI")
    print("=" * 70)
    print()


def extract_company_name(url):
    """Extract company name from URL for filename"""
    parsed = urlparse(url)
    domain = parsed.netloc.replace('www.', '').replace('careers.', '')
    company_name = domain.split('.')[0]
    company_name = re.sub(r'[^a-z0-9]', '', company_name.lower())
    return company_name if company_name else 'company'


def extract_category_from_url(url):
    """Extract category name from career URL"""
    if not url:
        return "General"

    if "search-results" in url:
        return "General Search"

    # Extract category from URLs like /c/physician-jobs or /c/nursing-jobs
    match = re.search(r'/c/([^/]+)', url)
    if match:
        category_slug = match.group(1)
        category = category_slug.replace('-jobs', '').replace('-', ' ').title()
        return category

    # Extract category from /go/ URLs
    match = re.search(r'/go/([^/]+)', url)
    if match:
        category_slug = match.group(1)
        category = category_slug.replace('-', ' ').title()
        return category

    return "General"


def show_main_menu():
    """Display main menu and get user choice"""
    print_header()
    print("Choose an option:")
    print()
    print("  [1] Scrape a single URL")
    print("  [2] Scrape multiple URLs from Excel file")
    print("  [3] Exit")
    print()

    while True:
        choice = input("Enter your choice (1-3): ").strip()
        if choice in ['1', '2', '3']:
            return choice
        print("Invalid choice. Please enter 1, 2, or 3.")


def get_single_url():
    """Get single URL from user"""
    print_header()
    print("SINGLE URL SCRAPING")
    print("=" * 70)
    print()

    while True:
        url = input("Enter the career page URL: ").strip()
        if url:
            # Validate URL format
            if url.startswith('http://') or url.startswith('https://'):
                return [url]
            else:
                print("Error: URL must start with http:// or https://")
        else:
            print("Error: URL cannot be empty")


def get_urls_from_excel():
    """Get URLs from Excel file"""
    print_header()
    print("EXCEL FILE SCRAPING")
    print("=" * 70)
    print()

    # Get file path
    while True:
        file_path = input("Enter the Excel file path: ").strip()

        # Remove quotes if present
        file_path = file_path.strip('"').strip("'")

        if not file_path:
            print("Error: File path cannot be empty")
            continue

        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            retry = input("Try again? (y/n): ").strip().lower()
            if retry != 'y':
                return None
            continue

        if not (file_path.endswith('.xlsx') or file_path.endswith('.xls')):
            print("Error: File must be an Excel file (.xlsx or .xls)")
            retry = input("Try again? (y/n): ").strip().lower()
            if retry != 'y':
                return None
            continue

        break

    # Read Excel file
    try:
        import pandas as pd

        df = pd.read_excel(file_path)
        print(f"\n✓ File loaded successfully!")
        print(f"  Total rows: {len(df)}")
        print(f"  Columns: {', '.join(df.columns.tolist())}")
        print()

        # Show column options
        print("Available columns:")
        for i, col in enumerate(df.columns, 1):
            print(f"  [{i}] {col}")
        print()

        # Get column choice
        while True:
            col_choice = input("Enter column number or name containing URLs: ").strip()

            # Check if it's a number
            if col_choice.isdigit():
                col_idx = int(col_choice) - 1
                if 0 <= col_idx < len(df.columns):
                    col_name = df.columns[col_idx]
                    break
            # Check if it's a column name
            elif col_choice in df.columns:
                col_name = col_choice
                break

            print("Invalid column. Please try again.")

        # Extract URLs from column
        urls = df[col_name].dropna().astype(str).tolist()

        # Filter valid URLs
        valid_urls = []
        for url in urls:
            url = url.strip()
            if url and (url.startswith('http://') or url.startswith('https://')):
                valid_urls.append(url)

        print(f"\n✓ Found {len(valid_urls)} valid URLs")

        if len(valid_urls) == 0:
            print("Error: No valid URLs found in the selected column")
            return None

        # Show preview
        print("\nPreview of URLs to scrape:")
        for i, url in enumerate(valid_urls[:5], 1):
            print(f"  {i}. {url}")
        if len(valid_urls) > 5:
            print(f"  ... and {len(valid_urls) - 5} more")
        print()

        confirm = input("Proceed with scraping? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Scraping cancelled.")
            return None

        return valid_urls

    except ImportError:
        print("\nError: pandas library not installed.")
        print("Please install it with: pip install pandas openpyxl")
        return None
    except Exception as e:
        print(f"\nError reading Excel file: {e}")
        return None


def scrape_urls(urls):
    """Scrape job listings from provided URLs"""
    print_header()
    print("SCRAPING IN PROGRESS")
    print("=" * 70)
    print()
    print(f"URLs to scrape: {len(urls)}")
    print(f"Max pages per URL: {SETTINGS['max_pages_per_company']}")
    print(f"Parallel workers: {SETTINGS['max_workers']}")
    print()

    # Create output directory
    if not os.path.exists(SETTINGS['output_dir']):
        os.makedirs(SETTINGS['output_dir'])

    # Initialize orchestrator
    orchestrator = Orchestrator(urls)

    # Start scraping
    print("Starting scraping process...\n")
    results = orchestrator.scrape_all()

    # Collect all jobs
    all_jobs = []
    company_jobs = {}  # Separate jobs by company

    for url, result in results.items():
        if result.get('success') and result.get('jobs'):
            category = extract_category_from_url(url)
            company_name = extract_company_name(url)

            for job in result['jobs']:
                job['company_url'] = url
                job['category'] = category
                if 'description' in job:
                    del job['description']

            all_jobs.extend(result['jobs'])

            # Group by company
            if company_name not in company_jobs:
                company_jobs[company_name] = []
            company_jobs[company_name].extend(result['jobs'])

    # Clean and deduplicate
    print("\n" + "=" * 70)
    print("CLEANING AND VALIDATING DATA")
    print("=" * 70)

    all_jobs = clean_jobs(all_jobs)
    all_jobs = remove_duplicates(all_jobs)

    # Also clean company-specific jobs
    for company_name in company_jobs:
        company_jobs[company_name] = clean_jobs(company_jobs[company_name])
        company_jobs[company_name] = remove_duplicates(company_jobs[company_name])

    print(f"\nTotal unique jobs: {len(all_jobs)}")

    # Export results
    print("\n" + "=" * 70)
    print("EXPORTING RESULTS")
    print("=" * 70)
    print()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Export all jobs combined
    if len(urls) > 1:
        all_csv = os.path.join(SETTINGS['output_dir'], f"all_jobs_{timestamp}.csv")
        all_json = os.path.join(SETTINGS['output_dir'], f"all_jobs_{timestamp}.json")
        export_to_csv(all_jobs, all_csv)
        export_to_json(all_jobs, all_json)

    # Export per company
    for company_name, jobs in company_jobs.items():
        if jobs:
            company_csv = os.path.join(SETTINGS['output_dir'], f"{company_name}_jobs_{timestamp}.csv")
            company_json = os.path.join(SETTINGS['output_dir'], f"{company_name}_jobs_{timestamp}.json")
            export_to_csv(jobs, company_csv)
            export_to_json(jobs, company_json)

    # Generate report
    report = {
        'timestamp': timestamp,
        'total_urls': len(urls),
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

    report_path = os.path.join(SETTINGS['output_dir'], f'scraping_report_{timestamp}.json')
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    # Summary
    print("\n" + "=" * 70)
    print("SCRAPING COMPLETE")
    print("=" * 70)
    print(f"\nTotal URLs: {report['total_urls']}")
    print(f"Successful: {report['successful']}")
    print(f"Failed: {report['failed']}")
    print(f"Total jobs extracted: {len(all_jobs)}")

    if report['total_urls'] > 0:
        print(f"\nSuccess rate: {report['successful']/report['total_urls']*100:.1f}%")

    print("\nJobs by company:")
    for company_name, jobs in company_jobs.items():
        print(f"  {company_name}: {len(jobs)} jobs")

    # Show failed URLs if any
    if report['failed'] > 0:
        print(f"\nFailed URLs:")
        for company in report['companies']:
            if not company['success']:
                print(f"  ✗ {company['url']}")
                if company['error']:
                    print(f"    Error: {company['error']}")

    print(f"\nOutput directory: {SETTINGS['output_dir']}")
    print(f"Report file: {report_path}")
    print()


def main():
    """Main application loop"""
    while True:
        choice = show_main_menu()

        if choice == '1':
            # Single URL
            urls = get_single_url()
            if urls:
                scrape_urls(urls)
                input("\nPress Enter to continue...")

        elif choice == '2':
            # Excel file
            urls = get_urls_from_excel()
            if urls:
                scrape_urls(urls)
                input("\nPress Enter to continue...")

        elif choice == '3':
            # Exit
            print_header()
            print("Thank you for using Job Scraper!")
            print()
            sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
