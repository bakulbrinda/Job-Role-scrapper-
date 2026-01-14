# Quick Start Guide - Job Scraper UI

## Installation

1. **Install dependencies** (if not already installed):
```bash
pip install -r requirements.txt
```

## Usage

### Method 1: Single URL Scraping

**Step-by-step:**

1. Run the UI:
```bash
python scraper_ui.py
```

2. You'll see this menu:
```
======================================================================
           JOB SCRAPER - INTERACTIVE TERMINAL UI
======================================================================

Choose an option:

  [1] Scrape a single URL
  [2] Scrape multiple URLs from Excel file
  [3] Exit

Enter your choice (1-3):
```

3. Type `1` and press Enter

4. Enter the career page URL:
```
Enter the career page URL: https://careers.humana.com/us/en/search-results
```

5. Wait for scraping to complete

6. Check the `output/` folder for results!

---

### Method 2: Excel File Bulk Scraping

**Step-by-step:**

1. **Prepare your Excel file** with company URLs:
   - Use the provided template: `sample_urls_template.xlsx`
   - Or create your own with URLs in any column

2. Run the UI:
```bash
python scraper_ui.py
```

3. Type `2` for Excel file option

4. Enter your Excel file path:
```
Enter the Excel file path: C:\path\to\your_companies.xlsx
```

5. The UI will show available columns:
```
Available columns:
  [1] Company Name
  [2] Career Page URL
  [3] Industry
  [4] Notes

Enter column number or name containing URLs:
```

6. Type `2` (or `Career Page URL`) to select the column with URLs

7. Review the preview and confirm:
```
Preview of URLs to scrape:
  1. https://careers.humana.com/us/en/search-results
  2. https://careers.pacificorp.com/go/All-Careers/2975200/
  ... and 3 more

Proceed with scraping? (y/n):
```

8. Type `y` to start scraping

9. Wait for completion (this may take several minutes for multiple URLs)

10. Check the `output/` folder for results!

---

## What Happens Next?

### During Scraping:
- You'll see real-time progress
- The scraper tries multiple methods (Tier 1-4) to extract jobs
- Each company is processed with delays to respect servers

### After Scraping:
- **Individual files** for each company: `{company}_jobs_{timestamp}.csv/json`
- **Combined file** (for multiple URLs): `all_jobs_{timestamp}.csv/json`
- **Report file**: `scraping_report_{timestamp}.json`

---

## Example Output

After scraping, you'll see:
```
======================================================================
SCRAPING COMPLETE
======================================================================

Total URLs: 2
Successful: 2
Failed: 0
Total jobs extracted: 1230

Success rate: 100.0%

Jobs by company:
  humana: 1179 jobs
  pacificorp: 51 jobs

Output directory: output/
```

---

## Tips

✅ **For Windows paths**, use one of these formats:
- `C:/Users/YourName/Desktop/companies.xlsx`
- `C:\\Users\\YourName\\Desktop\\companies.xlsx`
- Just drag & drop the file and copy the path!

✅ **URLs must start with** `http://` or `https://`

✅ **Processing time:**
- Single URL: 2-5 minutes
- 10 URLs: 10-20 minutes
- 50+ URLs: 30-60 minutes (or more)

✅ **Check the report file** for details on any failed URLs

---

## Need Help?

1. Read `UI_README.md` for detailed documentation
2. Check `config.py` to adjust scraping settings
3. Look at `sample_urls_template.xlsx` for Excel file format

---

## Exit the UI

Type `3` at the main menu to exit safely.
