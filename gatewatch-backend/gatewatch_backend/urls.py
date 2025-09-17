from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from gatewatch_api.views import GetUserProfileView

urlpatterns = [
    path('admin/', admin.site.urls),

    # JWT Authentication Endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Your Custom API Endpoints
    path('api/user/profile/', GetUserProfileView.as_view(), name='user-profile'),

    # Include your other API endpoints
    path('api/', include('gatewatch_api.urls')),
]
