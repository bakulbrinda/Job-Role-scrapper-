# Job Scraper - Interactive Terminal UI

## Overview
An interactive terminal interface for scraping job listings from career pages. Supports both single URL and bulk Excel file input.

## Features
- ✅ Single URL scraping
- ✅ Bulk scraping from Excel file (50-100+ URLs)
- ✅ Automatic category extraction
- ✅ Per-company output files
- ✅ Combined output for multiple companies
- ✅ Progress tracking
- ✅ Detailed scraping reports

## How to Use

### Starting the UI

```bash
python scraper_ui.py
```

### Option 1: Single URL

1. Select option `[1]` from the main menu
2. Enter the career page URL
3. The scraper will extract all jobs from that URL
4. Output files will be generated in the `output/` folder

### Option 2: Excel File (Bulk Scraping)

1. Prepare an Excel file (.xlsx or .xls) with company URLs
2. Select option `[2]` from the main menu
3. Enter the path to your Excel file
4. Select which column contains the URLs
5. Confirm and start scraping
6. Individual output files will be generated for each company

## Excel File Format

Your Excel file should have at least one column containing career page URLs.

**Example:**

| Company Name | Career Page URL |
|--------------|-----------------|
| Humana | https://careers.humana.com/us/en/search-results |
| PacifiCorp | https://careers.pacificorp.com/go/All-Careers/2975200/ |
| Microsoft | https://careers.microsoft.com/ |

**Sample template:** `sample_urls_template.xlsx`

## Output Files

### For Single URL:
- `{company}_jobs_{timestamp}.csv` - Job listings in CSV format
- `{company}_jobs_{timestamp}.json` - Job listings in JSON format
- `scraping_report_{timestamp}.json` - Scraping statistics

### For Multiple URLs:
- `{company}_jobs_{timestamp}.csv` - Individual company files
- `{company}_jobs_{timestamp}.json` - Individual company files
- `all_jobs_{timestamp}.csv` - All jobs combined
- `all_jobs_{timestamp}.json` - All jobs combined
- `scraping_report_{timestamp}.json` - Detailed report

## Output Data Structure

Each job entry contains:
- **title** - Job title
- **category** - Category/department where the job was found
- **apply_link** - Direct link to apply
- **location** - Job location
- **department** - Department/category information
- **job_type** - Full-time, Part-time, etc.
- **company_url** - Source URL

## Configuration

Edit `config.py` to adjust scraping settings:
- `max_pages_per_company` - Pages to scrape per URL (default: 10)
- `max_workers` - Parallel scraping workers (default: 3)
- `compliance_mode` - 'strict', 'soft', or 'aggressive'
- `min_delay`, `max_delay` - Delay between requests

## Examples

### Example 1: Scrape Humana Careers

```
Choose option: 1
Enter URL: https://careers.humana.com/us/en/search-results
```

**Output:**
- `humana_jobs_20260109_123456.csv` (101 jobs)
- `humana_jobs_20260109_123456.json`

### Example 2: Scrape Multiple Companies

```
Choose option: 2
Enter Excel file: C:\path\to\companies.xlsx
Select column: Career Page URL
```

**Output:**
- `humana_jobs_20260109_123456.csv`
- `pacificorp_jobs_20260109_123456.csv`
- `microsoft_jobs_20260109_123456.csv`
- `all_jobs_20260109_123456.csv` (combined)

## Troubleshooting

### "pandas library not installed"
```bash
pip install pandas openpyxl
```

### "File not found"
- Make sure to provide the full path to your Excel file
- Use double backslashes (\\) or forward slashes (/) in Windows paths
- Remove any surrounding quotes from the path

### "No valid URLs found"
- Ensure URLs start with `http://` or `https://`
- Check that the correct column is selected
- Verify the Excel file is not corrupted

## Tips

1. **Large Excel Files**: The scraper can handle 50-100+ URLs, but will take longer
2. **Failed URLs**: Check the scraping report for details on any failed URLs
3. **Duplicates**: The scraper automatically removes duplicate job listings
4. **Categories**: Category names are extracted from the URL structure

## Requirements

- Python 3.8+
- All dependencies in `requirements.txt`
- Internet connection for scraping

## Notes

- The scraper respects robots.txt (in 'strict' mode)
- Uses delays between requests to avoid overwhelming servers
- Multi-tier scraping (basic HTTP → advanced → browser automation)
- Automatic handling of JavaScript-rendered pages
