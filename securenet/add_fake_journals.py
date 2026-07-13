#!/usr/bin/env python
import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'securenet.settings')
django.setup()

from user.models import FakeJournal

# Sample fake journals
sample_fake_journals = [
    {
        'journal_name': 'International Journal of Advanced Computer Science',
        'url': 'https://fake-ijacs.com',
        'category': 'tech',
        'issn': '1234-5678',
        'description': 'Predatory journal that charges publication fees without proper peer review. Known for spamming researchers with unsolicited emails.',
        'source': 'Academic Watchdog',
        'confidence_score': 0.95,
    },
    {
        'journal_name': 'Journal of Modern Technology Research',
        'url': 'https://jmtr-fake.org',
        'category': 'tech',
        'issn': '9876-5432',
        'description': 'Fake technology journal with no editorial board. Publishes any paper for a fee without proper review.',
        'source': 'Research Integrity Team',
        'confidence_score': 0.92,
    },
    {
        'journal_name': 'Global Journal of Engineering Innovations',
        'url': 'https://gjei-scam.net',
        'category': 'tech',
        'description': 'Predatory journal claiming rapid publication but providing no actual peer review process.',
        'source': 'Academic Publishing Watch',
        'confidence_score': 0.88,
    },
]

print("Adding sample fake technology journals...")
for journal_data in sample_fake_journals:
    try:
        FakeJournal.objects.get_or_create(
            url=journal_data['url'],
            defaults=journal_data
        )
        print(f"Added: {journal_data['journal_name']}")
    except Exception as e:
        print(f"Error adding {journal_data['journal_name']}: {e}")

print(f"Total fake tech journals: {FakeJournal.objects.filter(category='tech').count()}")
