"""
Intelligent job extraction with multiple fallback patterns
"""

from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import JOB_PATTERNS


class JobExtractor:
    def extract(self, soup, base_url):
        """Extract jobs using multiple methods"""

        jobs = []

        # Method 1: CSS classes
        jobs = self.extract_by_class(soup, base_url)
        if jobs:
            return jobs

        # Method 2: Data attributes
        jobs = self.extract_by_data_attrs(soup, base_url)
        if jobs:
            return jobs

        # Method 3: Semantic HTML
        jobs = self.extract_by_semantic(soup, base_url)
        if jobs:
            return jobs

        # Method 4: Link analysis
        jobs = self.extract_by_links(soup, base_url)
        if jobs:
            return jobs

        # Method 5: JSON-LD
        jobs = self.extract_jsonld(soup)
        if jobs:
            return jobs

        return jobs

    def extract_by_class(self, soup, base_url):
        """Extract using CSS class patterns"""
        jobs = []

        for pattern in JOB_PATTERNS['css_classes']:
            elements = soup.find_all(
                ['div', 'article', 'li'],
                class_=re.compile(pattern, re.I)
            )

            if elements:
                for elem in elements:
                    job = self.extract_job_data(elem, base_url)
                    if job:
                        jobs.append(job)

                if jobs:
                    return jobs

        return jobs

    def extract_by_data_attrs(self, soup, base_url):
        """Extract using data attributes"""
        jobs = []

        for attr in JOB_PATTERNS['data_attributes']:
            elements = soup.find_all(attrs={attr: True})

            if elements:
                for elem in elements:
                    job = self.extract_job_data(elem, base_url)
                    if job:
                        jobs.append(job)

                if jobs:
                    return jobs

        return jobs

    def extract_by_semantic(self, soup, base_url):
        """Extract using semantic HTML"""
        jobs = []

        for tag, attrs in JOB_PATTERNS['semantic_html']:
            elements = soup.find_all(tag, attrs)

            if elements:
                for elem in elements:
                    job = self.extract_job_data(elem, base_url)
                    if job:
                        jobs.append(job)

                if jobs:
                    return jobs

        return jobs

    def extract_by_links(self, soup, base_url):
        """Extract by finding job-related links (excluding navigation)"""
        jobs = []

        links = soup.find_all('a', href=True)

        # Get exclusion patterns
        exclusions = JOB_PATTERNS.get('link_exclusions', [])

        job_links = []
        for link in links:
            href = link.get('href', '').lower()

            # Check if link contains job-related keywords
            if any(keyword in href for keyword in ['job', 'career', 'position', 'vacancy', 'req-id', 'jobid']):
                # Exclude navigation/informational links
                if not any(re.search(pattern, href, re.I) for pattern in exclusions):
                    # Only include if it has meaningful text (likely a job title)
                    text = link.get_text(strip=True)
                    if text and len(text) > 10:  # Job titles are usually longer than 10 chars
                        job_links.append(link)

        for link in job_links:
            job = {
                'title': link.get_text(strip=True),
                'apply_link': urljoin(base_url, link['href']),
                'description': '',
                'location': '',
                'department': '',
                'job_type': ''
            }

            if job['title']:
                jobs.append(job)

        return jobs

    def extract_job_data(self, element, base_url):
        """Extract individual job data"""
        job = {
            'title': '',
            'description': '',
            'apply_link': '',
            'location': '',
            'department': '',
            'job_type': ''
        }

        # Extract title
        title_elem = (
            element.find(['h2', 'h3', 'h4'], class_=re.compile(r'title|name', re.I)) or
            element.find('a', class_=re.compile(r'title|name', re.I)) or
            element.find(['h2', 'h3', 'h4']) or
            element.find('a', href=True)
        )

        if title_elem:
            job['title'] = title_elem.get_text(strip=True)

        # Extract description
        desc_elem = (
            element.find(['p', 'div'], class_=re.compile(r'desc|summary', re.I)) or
            element.find('p')
        )

        if desc_elem:
            job['description'] = desc_elem.get_text(strip=True)[:500]

        # Extract link
        link_elem = element.find('a', href=True)
        if link_elem:
            job['apply_link'] = urljoin(base_url, link_elem['href'])
        elif element.name == 'a' and element.get('href'):
            job['apply_link'] = urljoin(base_url, element['href'])

        # Extract location
        loc_elem = element.find(class_=re.compile(r'location|city', re.I))
        if loc_elem:
            job['location'] = loc_elem.get_text(strip=True)

        # Extract department
        dept_elem = element.find(class_=re.compile(r'department|category', re.I))
        if dept_elem:
            job['department'] = dept_elem.get_text(strip=True)

        # Extract job type
        type_elem = element.find(class_=re.compile(r'type|employment', re.I))
        if type_elem:
            job['job_type'] = type_elem.get_text(strip=True)

        return job if job['title'] else None

    def extract_jsonld(self, soup):
        """Extract from JSON-LD structured data"""
        import json

        jobs = []
        scripts = soup.find_all('script', type='application/ld+json')

        for script in scripts:
            try:
                data = json.loads(script.string)

                # Handle single JobPosting
                if isinstance(data, dict) and data.get('@type') == 'JobPosting':
                    job = self.parse_jsonld_job(data)
                    if job:
                        jobs.append(job)

                # Handle array of JobPostings
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and item.get('@type') == 'JobPosting':
                            job = self.parse_jsonld_job(item)
                            if job:
                                jobs.append(job)

                # Handle nested JobPosting in @graph
                elif isinstance(data, dict) and '@graph' in data:
                    for item in data['@graph']:
                        if isinstance(item, dict) and item.get('@type') == 'JobPosting':
                            job = self.parse_jsonld_job(item)
                            if job:
                                jobs.append(job)

            except Exception as e:
                # JSON parsing failed, continue to next script
                continue

        return jobs

    def parse_jsonld_job(self, data):
        """Parse a single JobPosting from JSON-LD"""
        try:
            # Extract location
            location = ''
            if 'jobLocation' in data:
                loc = data['jobLocation']
                if isinstance(loc, dict):
                    address = loc.get('address', {})
                    if isinstance(address, dict):
                        city = address.get('addressLocality', '')
                        state = address.get('addressRegion', '')
                        location = f"{city}, {state}" if city and state else city or state
                    else:
                        location = str(loc)
                else:
                    location = str(loc)

            # Extract organization
            department = ''
            if 'hiringOrganization' in data:
                org = data['hiringOrganization']
                if isinstance(org, dict):
                    department = org.get('name', '')
                else:
                    department = str(org)

            job = {
                'title': data.get('title', ''),
                'description': data.get('description', '')[:500],
                'apply_link': data.get('url', '') or data.get('directApply', ''),
                'location': location,
                'department': department,
                'job_type': data.get('employmentType', '')
            }

            return job if job['title'] else None
        except Exception as e:
            return None
