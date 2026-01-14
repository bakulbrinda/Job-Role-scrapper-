# Job Scraper Output Files

## Summary
**Total Jobs Extracted**: 184 jobs from 2 companies (4.5% of 4,129 target)

---

## Files in This Directory

### Main Output Files (Use These)

#### `ALL_JOBS_CONSOLIDATED.csv` / `ALL_JOBS_CONSOLIDATED.json`
- **Content**: Combined dataset of all successfully extracted jobs
- **Count**: 184 jobs (84 BHHC + 100 State Farm)
- **Status**: Ready to use
- **Format**: CSV with columns: title, category, apply_link, location, department, job_type, company_url

#### `extraction_summary.json`
- **Content**: Summary statistics and completion rates
- **Details**: Shows target vs actual counts for each company

---

### Individual Company Files

#### `bhhc_jobs.csv` / `bhhc_jobs.json`
- **Company**: Berkshire Hathaway Homestate Companies (BHHC)
- **Count**: 84 jobs
- **Status**: ✓ 100% Complete (all jobs extracted)
- **Sources**: Lever job board (60 jobs) + Workday board (24 jobs)

#### `statefarm_jobs.csv` / `statefarm_jobs.json`
- **Company**: State Farm
- **Count**: 100 jobs
- **Status**: ⚠ 88.5% Complete (missing ~13 jobs)
- **Note**: Site has 113 total jobs; extraction stopped at page 12

---

## Missing Data

### Marsh McLennan
- **Target**: 1,721 jobs
- **Extracted**: 0 jobs (file deleted - only had 30 jobs, 1.7% complete)
- **Status**: Needs re-extraction

### Humana
- **Target**: 2,211 jobs
- **Extracted**: 0 jobs (file deleted - data was lost)
- **Status**: Needs re-extraction

---

## Next Steps

See `../FINAL_SUMMARY.md` for detailed recommendations on how to extract the remaining 3,945 jobs from Marsh and Humana.

**Recommended approach**: Use browser DevTools to capture API responses (1-2 hours of manual work, guaranteed success)

---

## File Usage

**For analysis/reporting**: Use `ALL_JOBS_CONSOLIDATED.csv` (184 jobs)

**For individual company data**: Use `bhhc_jobs.csv` or `statefarm_jobs.csv`

**For statistics**: Use `extraction_summary.json`
