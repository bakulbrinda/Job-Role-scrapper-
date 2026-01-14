"""
Data validation and cleaning
"""


def validate_job(job):
    """Validate job data"""
    if not job.get('title') or not job.get('apply_link'):
        return False

    if len(job['title']) < 3 or len(job['title']) > 200:
        return False

    if not job['apply_link'].startswith('http'):
        return False

    return True


def clean_jobs(jobs):
    """Clean job data"""
    cleaned = []

    for job in jobs:
        if not validate_job(job):
            continue

        # Clean title
        job['title'] = job['title'].strip()

        # Clean description
        if job.get('description'):
            job['description'] = job['description'].strip()[:500]

        # Clean location
        if job.get('location'):
            job['location'] = job['location'].strip()

        # Clean department
        if job.get('department'):
            job['department'] = job['department'].strip()

        # Clean job type
        if job.get('job_type'):
            job['job_type'] = job['job_type'].strip()

        # Clean apply link
        if job.get('apply_link'):
            job['apply_link'] = job['apply_link'].strip()

        # Clean company URL
        if job.get('company_url'):
            job['company_url'] = job['company_url'].strip()

        cleaned.append(job)

    return cleaned


def remove_duplicates(jobs):
    """Remove duplicate jobs"""
    seen = set()
    unique = []

    for job in jobs:
        link = job.get('apply_link', '')
        if link and link not in seen:
            seen.add(link)
            unique.append(job)

    return unique


def validate_jobs(jobs):
    """Validate multiple jobs (wrapper function)"""
    return [job for job in jobs if validate_job(job)]
