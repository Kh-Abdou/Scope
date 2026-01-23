#!/usr/bin/env python
"""
Script to inject initial RSS feeds into the Scope RSS Aggregator.
Run this script from the Scope directory: python inject_feeds.py
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scope_config.settings')
django.setup()

from feeds.models import Feed

def inject_feeds():
    """Add high-quality RSS feeds to the database."""

    feeds_data = [
        {
            'url': 'https://www.technologyreview.com/topnews.rss',
            'title': 'MIT Technology Review - Top News'
        },
        {
            'url': 'https://techcrunch.com/feed/',
            'title': 'TechCrunch'
        },
        {
            'url': 'https://www.wired.com/feed/rss',
            'title': 'WIRED'
        }
    ]

    created_count = 0
    for feed_data in feeds_data:
        feed, created = Feed.objects.get_or_create(
            url=feed_data['url'],
            defaults={'title': feed_data['title']}
        )
        if created:
            print(f"✓ Created feed: {feed.title} ({feed.url})")
            created_count += 1
        else:
            print(f"⚠ Feed already exists: {feed.title}")

    print(f"\n✅ Injection complete! {created_count} new feeds added.")

if __name__ == '__main__':
    inject_feeds()