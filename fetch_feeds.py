#!/usr/bin/env python
"""
Script to trigger RSS feed fetching for all feeds (synchronous version for development).
Run this script from the Scope directory: python fetch_feeds.py
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scope_config.settings')
django.setup()

from feeds.models import Feed
from feeds.tasks import fetch_feed  # Import the actual function, not the task

def fetch_all_feeds():
    """Trigger fetch for all RSS feeds synchronously."""

    feeds = Feed.objects.all()
    if not feeds:
        print("❌ No feeds found. Run inject_feeds.py first.")
        return

    print(f"🚀 Starting fetch for {feeds.count()} feeds...")

    for feed in feeds:
        print(f"📡 Fetching: {feed.title}")
        try:
            # Call the function directly (synchronous)
            fetch_feed(feed.id)
            print(f"✅ Done: {feed.title}")
        except Exception as e:
            print(f"❌ Error fetching {feed.title}: {e}")

    print("✅ All feeds fetched! Check admin for new items.")

if __name__ == '__main__':
    fetch_all_feeds()