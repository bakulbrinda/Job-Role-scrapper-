import json
import os

companies = ['marsh', 'bhhc', 'statefarm', 'aflac', 'humana']

print('='*70)
print('JOB SCRAPING PROJECT - COMPLETE STATUS')
print('='*70)

total = 0
for company in companies:
    file = f'output/{company}_jobs.json'
    if os.path.exists(file):
        data = json.load(open(file, 'r', encoding='utf-8'))
        count = len(data)
        total += count
        loc = sum(1 for j in data if j.get('location', '').strip())
        dept = sum(1 for j in data if j.get('department', '').strip())
        jtype = sum(1 for j in data if j.get('job_type', '').strip())

        print(f'\n{company.upper()}:')
        print(f'  Total Jobs: {count}')
        print(f'  Location:   {loc:4}/{count} ({loc/count*100:5.1f}%)')
        print(f'  Department: {dept:4}/{count} ({dept/count*100:5.1f}%)')
        print(f'  Job Type:   {jtype:4}/{count} ({jtype/count*100:5.1f}%)')

print('\n' + '='*70)
print(f'TOTAL: {total} jobs across all companies')
print('='*70)
