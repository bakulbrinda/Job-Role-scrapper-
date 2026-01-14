"""
Export utilities
"""
import csv
import json


def export_to_csv(jobs, filename):
    """Export to CSV"""
    if not jobs:
        print(f"[WARN] No jobs to export to {filename}")
        return

    keys = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        writer.writeheader()

        # Ensure all jobs have all keys
        for job in jobs:
            row = {key: job.get(key, '') for key in keys}
            writer.writerow(row)

    print(f"[OK] Saved {len(jobs)} jobs to {filename}")


def export_to_json(jobs, filename):
    """Export to JSON"""
    if not jobs:
        print(f"[WARN] No jobs to export to {filename}")
        return

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f"[OK] Saved {len(jobs)} jobs to {filename}")


def export_to_excel(jobs, filename):
    """Export to Excel (optional - requires openpyxl)"""
    try:
        import pandas as pd

        if not jobs:
            print(f"[WARN] No jobs to export to {filename}")
            return

        df = pd.DataFrame(jobs)

        # Reorder columns
        columns = ['title', 'category', 'apply_link', 'location', 'department', 'job_type', 'company_url']
        existing_columns = [col for col in columns if col in df.columns]
        df = df[existing_columns]

        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"[OK] Saved {len(jobs)} jobs to {filename}")

    except ImportError:
        print("[WARN] pandas or openpyxl not installed. Cannot export to Excel.")
    except Exception as e:
        print(f"[FAIL] Failed to export to Excel: {e}")
