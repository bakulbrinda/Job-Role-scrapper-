"""
Pagination handling for job listings
"""

from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import PAGINATION_PATTERNS


class PaginationHandler:
    def __init__(self):
        self.visited_urls = set()

    def find_next(self, soup, base_url):
        """Find next page URL using multiple methods"""

        # Method 1: Find "Next" button/link by text
        next_url = self.find_next_by_text(soup, base_url)
        if next_url and next_url not in self.visited_urls:
            self.visited_urls.add(next_url)
            return next_url

        # Method 2: Find by rel="next" attribute
        next_url = self.find_next_by_rel(soup, base_url)
        if next_url and next_url not in self.visited_urls:
            self.visited_urls.add(next_url)
            return next_url

        # Method 3: Find by aria-label
        next_url = self.find_next_by_aria(soup, base_url)
        if next_url and next_url not in self.visited_urls:
            self.visited_urls.add(next_url)
            return next_url

        # Method 4: Find numbered pagination (current page + 1)
        next_url = self.find_next_numbered(soup, base_url)
        if next_url and next_url not in self.visited_urls:
            self.visited_urls.add(next_url)
            return next_url

        # Method 5: Increment URL parameter
        next_url = self.increment_url_param(base_url)
        if next_url and next_url not in self.visited_urls:
            self.visited_urls.add(next_url)
            return next_url

        return None

    def find_next_by_text(self, soup, base_url):
        """Find next link by button/link text"""
        for pattern in PAGINATION_PATTERNS['button_text']:
            # Try links first
            links = soup.find_all('a', href=True, string=re.compile(pattern, re.I))
            if links:
                return urljoin(base_url, links[0]['href'])

            # Try buttons (might have onclick or data attributes)
            buttons = soup.find_all('button', string=re.compile(pattern, re.I))
            for button in buttons:
                # Check if button has data-url or similar
                for attr in ['data-url', 'data-href', 'data-link']:
                    if button.get(attr):
                        return urljoin(base_url, button[attr])

            # Try any element with the text
            elements = soup.find_all(string=re.compile(pattern, re.I))
            for elem in elements:
                parent = elem.parent
                if parent.name == 'a' and parent.get('href'):
                    return urljoin(base_url, parent['href'])

        return None

    def find_next_by_rel(self, soup, base_url):
        """Find link with rel='next' attribute"""
        next_link = soup.find('a', rel='next', href=True)
        if next_link:
            return urljoin(base_url, next_link['href'])

        # Also try link tags in head
        next_link = soup.find('link', rel='next', href=True)
        if next_link:
            return urljoin(base_url, next_link['href'])

        return None

    def find_next_by_aria(self, soup, base_url):
        """Find next link by aria-label"""
        next_link = soup.find('a', {'aria-label': re.compile(r'next', re.I)}, href=True)
        if next_link:
            return urljoin(base_url, next_link['href'])

        next_button = soup.find('button', {'aria-label': re.compile(r'next', re.I)})
        if next_button:
            for attr in ['data-url', 'data-href', 'data-link']:
                if next_button.get(attr):
                    return urljoin(base_url, next_button[attr])

        return None

    def find_next_numbered(self, soup, base_url):
        """Find next page in numbered pagination"""
        # Look for pagination with numbered links
        pagination_container = soup.find(['ul', 'div', 'nav'], class_=re.compile(r'paginat', re.I))

        if pagination_container:
            # Find current page
            current_page = pagination_container.find(
                ['a', 'span', 'button'],
                class_=re.compile(r'active|current|selected', re.I)
            )

            if current_page:
                # Try to find the next sibling
                next_elem = current_page.find_next_sibling(['a', 'li'])
                if next_elem:
                    link = next_elem.find('a', href=True) if next_elem.name != 'a' else next_elem
                    if link and link.get('href'):
                        return urljoin(base_url, link['href'])

        return None

    def increment_url_param(self, base_url):
        """Increment page parameter in URL"""
        parsed = urlparse(base_url)
        params = parse_qs(parsed.query)

        # Try to find and increment page parameter
        for pattern in PAGINATION_PATTERNS['url_patterns']:
            for key in params.keys():
                if re.search(pattern, f"{key}={params[key][0]}"):
                    # Found a pagination parameter
                    try:
                        current_value = int(params[key][0])
                        params[key] = [str(current_value + 1)]

                        # Rebuild URL
                        new_query = urlencode(params, doseq=True)
                        new_parsed = parsed._replace(query=new_query)
                        return urlunparse(new_parsed)
                    except ValueError:
                        continue

        # Try common parameter names even if not in current URL
        if 'page' not in params:
            # Try adding page=2 (assuming current is page 1)
            params['page'] = ['2']
            new_query = urlencode(params, doseq=True)
            new_parsed = parsed._replace(query=new_query)
            return urlunparse(new_parsed)

        return None

    def reset(self):
        """Reset visited URLs (useful for new company)"""
        self.visited_urls = set()
