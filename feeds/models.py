from django.db import models
from django.utils import timezone


class Feed(models.Model):
    url = models.URLField(unique=True)
    title = models.CharField(max_length=255, blank=True)
    etag = models.CharField(max_length=255, blank=True, null=True)
    last_modified = models.CharField(max_length=255, blank=True, null=True)
    fetch_interval = models.IntegerField(default=3600)  # seconds
    status = models.CharField(max_length=32, default='idle')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title or self.url


class Item(models.Model):
    feed = models.ForeignKey(Feed, on_delete=models.CASCADE, related_name='items')
    guid = models.CharField(max_length=512, blank=True, null=True)
    url = models.URLField()
    title = models.CharField(max_length=1024)
    content = models.TextField(blank=True)
    published_at = models.DateTimeField(blank=True, null=True)
    fetched_at = models.DateTimeField(default=timezone.now)
    parsed_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=32, default='new')
    relevance_score = models.FloatField(default=0.0)

    class Meta:
        indexes = [models.Index(fields=['published_at']),]

    def __str__(self):
        return self.title


class Summary(models.Model):
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='summary')
    model = models.CharField(max_length=128, blank=True)
    provider = models.CharField(max_length=32, default='primary')
    prompt_hash = models.CharField(max_length=128, blank=True)
    summary_text = models.TextField()
    score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Summary for {self.item_id} ({self.score})"


class SSEEvent(models.Model):
    source = models.CharField(max_length=32)
    level = models.CharField(max_length=16, default='info')
    event_type = models.CharField(max_length=64)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']


class IARequest(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='ia_requests', null=True)
    model_used = models.CharField(max_length=128, blank=True)
    provider = models.CharField(max_length=32, blank=True)
    latency_ms = models.IntegerField(null=True)
    success = models.BooleanField(default=False)
    response_size = models.IntegerField(null=True)
    created_at = models.DateTimeField(default=timezone.now)


class ItemEmbedding(models.Model):
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='embedding')
    embedding = models.JSONField()  # list of floats
    model = models.CharField(max_length=128, default='generic')
    created_at = models.DateTimeField(default=timezone.now)


class Bookmark(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='bookmarks')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'item')

    def __str__(self):
        return f"{self.user.username} bookmarked {self.item.title}"
