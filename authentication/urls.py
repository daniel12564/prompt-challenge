from django.urls import path, include
from rest_framework.routers import DefaultRouter
from authentication.views import UserViewSet

router = DefaultRouter()
router.register(r'', UserViewSet, basename='auth')

urlpatterns = [
    path('', include(router.urls)),
]
