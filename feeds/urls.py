from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FeedViewSet, ItemViewSet, SearchView, SSELogsView, DashboardView, TriggerFetchView, ToggleBookmarkView, SummarizeView

router = DefaultRouter()
router.register(r'feeds', FeedViewSet, basename='feed')
router.register(r'items', ItemViewSet, basename='item')

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('api/', include(router.urls)),
    path('search/', SearchView.as_view(), name='search'),
    path('toggle_bookmark/<int:item_id>/', ToggleBookmarkView.as_view(), name='toggle_bookmark'),
    path('summarize/<int:item_id>/', SummarizeView.as_view(), name='summarize'),
    path('sse/logs', SSELogsView.as_view(), name='sse-logs'),
    path('trigger_fetch/', TriggerFetchView.as_view(), name='trigger-fetch'),
]
