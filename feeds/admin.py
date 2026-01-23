from django.contrib import admin
from .models import Feed, Item, Summary, SSEEvent, IARequest, ItemEmbedding


@admin.register(Feed)
class FeedAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'url', 'status', 'fetch_interval')
    search_fields = ('title', 'url')


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'feed', 'published_at', 'status')
    search_fields = ('title', 'url')


@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'score', 'provider', 'created_at')


@admin.register(SSEEvent)
class SSEEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'event_type', 'source', 'level', 'created_at')


@admin.register(IARequest)
class IARequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'provider', 'success', 'latency_ms', 'created_at')


@admin.register(ItemEmbedding)
class ItemEmbeddingAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'model', 'created_at')
