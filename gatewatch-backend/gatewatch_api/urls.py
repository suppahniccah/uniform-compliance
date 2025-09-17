from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SecurityStatsView, RecentAlertsView, CameraDetectionsView, DashboardStatsView, RecentLogsView, ComplianceLogListView, UserViewSet, CameraSettingsView

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('dashboard/recent-logs/', RecentLogsView.as_view(), name='recent-logs'),
    path('security/stats/', SecurityStatsView.as_view(), name='security-stats'),
    path('security/alerts/', RecentAlertsView.as_view(), name='recent-alerts'),
    path('security/camera-detections/', CameraDetectionsView.as_view(), name='camera-detections'),
    path('security/camera-settings/<str:name>/', CameraSettingsView.as_view(), name='camera-settings'),
    path('compliance-logs/', ComplianceLogListView.as_view(), name='compliance-logs'),
    path('management/', include(router.urls)),  # All user management endpoints will be here
]