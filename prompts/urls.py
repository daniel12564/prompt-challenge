from django.urls import path, include
from rest_framework.routers import DefaultRouter

from prompts.views import PromptViewSet


router = DefaultRouter()
router.register(r'', PromptViewSet, basename='prompt')

urlpatterns = [
    path('', include(router.urls)),
]
