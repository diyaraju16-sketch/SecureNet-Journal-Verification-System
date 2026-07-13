#!/usr/bin/env python
import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'securenet.settings')
django.setup()

from user.models import BlacklistURL

# Sample blacklist URLs
sample_urls = [
    {
        'url': 'https://fake-journal-example.com',
        'threat_type': 'predatory_journal',
        'description': 'Fake academic journal that charges publication fees without proper peer review process. Known for spamming researchers.',
        'source': 'Academic Watchdog',
        'confidence_score': 0.95,
    },
    {
        'url': 'https://phishing-site.net',
        'threat_type': 'phishing',
        'description': 'Phishing website impersonating legitimate academic institutions to steal credentials.',
        'source': 'Security Research Team',
        'confidence_score': 0.98,
    },
    {
        'url': 'https://malware-download.org',
        'threat_type': 'malware',
        'description': 'Site distributing malware disguised as academic software and research tools.',
        'source': 'Cybersecurity Alert',
        'confidence_score': 0.92,
    },
    {
        'url': 'https://scam-university.edu',
        'threat_type': 'scam',
        'description': 'Fake diploma mill selling counterfeit academic degrees and certificates.',
        'source': 'Education Verification Service',
        'confidence_score': 0.88,
    },
    {
        'url': 'https://fake-news-research.com',
        'threat_type': 'fake_news',
        'description': 'Website publishing fabricated research studies and misleading academic content.',
        'source': 'Media Fact Check',
        'confidence_score': 0.85,
    },
    {
        'url': 'https://suspicious-domain.xyz',
        'threat_type': 'suspicious',
        'description': 'Domain with suspicious activity patterns and potential security risks.',
        'source': 'Threat Intelligence',
        'confidence_score': 0.75,
    },
]

print("Adding sample blacklist URLs...")
for url_data in sample_urls:
    try:
        BlacklistURL.objects.get_or_create(
            url=url_data['url'],
            defaults=url_data
        )
        print(f"Added: {url_data['url']}")
    except Exception as e:
        print(f"Error adding {url_data['url']}: {e}")

print(f"Total blacklist URLs: {BlacklistURL.objects.count()}")
