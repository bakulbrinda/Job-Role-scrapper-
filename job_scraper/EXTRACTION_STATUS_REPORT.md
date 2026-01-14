# Job Extraction Status Report
**Date**: January 11, 2026
**Goal**: Extract exact number of job roles from all company URLs

## Target vs Actual Results

| Company | Target Jobs | Extracted | File | Status |
|---------|------------|-----------|------|--------|
| BHHC | 84 | 84 | `bhhc_jobs.csv` | ✓ COMPLETE |
| State Farm | 113 | 100 | `statefarm_jobs.csv` | ⚠ 88% Complete (missing 13) |
| Marsh | 1,721 | 30 | `marsh_jobs.csv` | ✗ Only 2% (missing 1,691) |
| Humana | 2,211 | 0 | N/A | ✗ Data LOST (was 1,179) |
| **TOTAL** | **4,129** | **214** | | **5% Complete** |

## What Happened

### ✓ Successful: BHHC (84 jobs)
- Fully extracted from both Lever and Workday job boards
- File: `output/bhhc_jobs.csv`
- Status: VERIFIED COMPLETE

### ⚠ Partial: State Farm (100 of 113 jobs)
- Best file: `output/statefarm_jobs.csv` with 100 jobs
- A comprehensive extraction successfully extracted all 113 jobs but failed to save due to network error
- Missing: 13 jobs
- Issue: Pagination and network errors

### ✗ Critical Failure: Humana (0 jobs, lost 1,179)
- Previously had: 1,179 jobs across 20 categories
- Current: 0 jobs (file overwritten by failed extraction)
- Missing: ALL 2,211 target jobs
- Issue: Failed comprehensive extraction overwrote working data

### ✗ Critical Failure: Marsh (30 of 1,721 jobs)
- Extracted: 30 jobs (stopped at page 4)
- Missing: 1,691 jobs
- Issue: Next button not being found/clicked, stopping after just a few pages

## Technical Challenges Encountered

1. **Pagination Issues**
   - Next buttons not being detected reliably
   - Different selectors needed for different sites
   - Pages stopping after 3-4 iterations despite hundreds of pages remaining

2. **Network Errors**
   - Multiple "ERR_NETWORK_CHANGED" and "ERR_NETWORK_IO_SUSPENDED" errors
   - Interrupting long-running extractions mid-process
   - Causing data loss when files are overwritten before completion

3. **Output Buffering**
   - Python output not flushing to logs
   - Difficult to monitor extraction progress
   - Hard to debug issues in real-time

4. **Anti-Bot Protection**
   - Sites may be detecting automated access
   - Inconsistent results across multiple runs
   - Same selectors working in tests but failing in full extraction

## Current Data Files

**Available:**
- `output/bhhc_jobs.csv` - 84 jobs ✓
- `output/statefarm_jobs.csv` - 100 jobs (partial)
- `output/marsh_jobs.csv` - 30 jobs (minimal)

**Lost:**
- Humana jobs (previously 1,179, now 0)

## Next Steps Recommendations

### Option 1: Manual Approach (Most Reliable)
Use browser DevTools to extract job data directly from the page's JavaScript/API calls:
1. Open browser DevTools Network tab
2. Load each careers page
3. Find API endpoints returning job data
4. Extract JSON responses directly
5. Parse and save to CSV

**Pros**: Bypasses all automation detection, gets exact counts
**Cons**: Manual process, time-intensive

### Option 2: API-Based Extraction
Investigate if companies use Phenom People, Workday, or other platforms with APIs:
1. Check if sites expose GraphQL/REST APIs
2. Use authenticated requests to get job listings
3. Page through results programmatically

**Pros**: Faster, more reliable than browser automation
**Cons**: Requires API discovery and authentication

### Option 3: Improved Automation
Fix pagination issues with better selectors and wait strategies:
1. Increase wait times between pages
2. Add JavaScript-based Next button detection
3. Implement scroll-based infinite loading detection
4. Add checkpoint saving (save after each page)

**Pros**: Can be automated once working
**Cons**: May still hit anti-bot measures, unreliable

### Option 4: Use Existing Data + Manual Completion
Keep BHHC and State Farm data, manually extract missing portions:
1. Keep 184 jobs we have (BHHC + State Farm)
2. Manually export Marsh jobs using site's own export feature
3. Manually export Humana jobs
4. Combine all data

**Pros**: Pragmatic, uses what works
**Cons**: Manual effort required for Marsh and Humana

## Recommendation

**Immediate**: Use Option 4 (hybrid approach)
- Keep the 184 jobs successfully extracted
- For Marsh and Humana, check if the sites offer CSV export features
- If not, use browser DevTools Network tab to find API endpoints
- This balances automation with reliability

**Long-term**: Implement Option 2 (API-based)
- More sustainable for repeat extractions
- Avoids anti-bot issues
- Faster and more reliable

## Files to Review

1. `output/bhhc_jobs.csv` - Complete, ready to use
2. `output/statefarm_jobs.csv` - Usable, missing ~13 jobs
3. Marsh and Humana - Need re-extraction with different method
