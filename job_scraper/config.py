"""
Configuration for aggressive job scraper
"""

import re

# Company URLs to scrape - MARSH ONLY (1,721 jobs)
COMPANY_URLS = [
    "https://careers.marsh.com/global/en/search-results",
]

# Scraping settings
SETTINGS = {
    # Compliance mode: 'strict' | 'soft' | 'aggressive'
    'compliance_mode': 'soft',  # Ignore robots.txt but use delays

    # Delays (seconds)
    'min_delay': 2.0,
    'max_delay': 5.0,
    'blocked_site_delay': 8.0,  # Extra delay for blocked sites

    # Limits
    'max_pages_per_company': 10,
    'max_retries': 3,
    'timeout': 30,

    # Parallel processing
    'max_workers': 3,  # Scrape 3 companies simultaneously

    # Output
    'output_format': ['csv', 'json'],
    'output_dir': 'output/',

    # Browser settings (for Tier 3/4)
    'headless': True,
    'browser_type': 'chromium',  # chromium | firefox | webkit

    # Cache
    'use_cache': True,
    'cache_duration_hours': 24,
}

# Tier escalation thresholds
TIER_ESCALATION = {
    'tier1_to_tier2': ['403', '429', 'cloudflare'],
    'tier2_to_tier3': ['javascript_detected', 'still_blocked'],
    'tier3_to_tier4': ['captcha_detected', 'bot_detected'],
}

# Data extraction patterns
JOB_PATTERNS = {
    'css_classes': [
        r'job[-_]?(card|item|listing|post|result)',
        r'career[-_]?(card|item|listing)',
        r'position[-_]?(card|item|listing)',
        r'opening[-_]?(card|item)',
        r'phw[-_]job',  # Phenom widgets
        r'search[-_]result[-_]item',
    ],
    'data_attributes': [
        'data-job',
        'data-job-id',
        'data-jobid',
        'data-position',
        'data-req-id',
        'data-job-req-id',
    ],
    'semantic_html': [
        ('article', {}),
        ('div', {'role': 'listitem'}),
        ('li', {'class': re.compile(r'job|position|opening', re.I)}),
    ],
    # Exclude these from link extraction (navigation, not jobs)
    'link_exclusions': [
        r'/benefits',
        r'/diversity',
        r'/inclusion',
        r'/culture',
        r'/search-results$',  # Don't treat search page itself as job
        r'/about',
        r'/life-at',
        r'/why-',
    ],
}

# Pagination patterns
PAGINATION_PATTERNS = {
    'button_text': [
        r'next',
        r'more',
        r'load\s*more',
        r'view\s*more',
        r'see\s*all',
        r'show\s*more',
    ],
    'url_patterns': [
        r'page=\d+',
        r'offset=\d+',
        r'start=\d+',
        r'p=\d+',
    ],
}

# User agents (rotate these)
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
]
