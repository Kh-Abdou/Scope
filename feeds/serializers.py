from rest_framework import serializers
from .models import Feed, Item, Summary, SSEEvent


class FeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feed
        fields = ['id', 'url', 'title', 'fetch_interval', 'status']


class SummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Summary
        fields = ['id', 'summary_text', 'score', 'provider', 'created_at']


class ItemSerializer(serializers.ModelSerializer):
    summary = SummarySerializer(read_only=True)

    class Meta:
        model = Item
        fields = ['id', 'feed', 'guid', 'url', 'title', 'content', 'published_at', 'fetched_at', 'status', 'summary']


class SSEEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SSEEvent
        fields = ['id', 'source', 'level', 'event_type', 'payload', 'created_at']
