from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from prompts.web_views import register_view, login_view, logout_view, prompts_view, similar_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('authentication.urls')),
    path('prompts/', include('prompts.urls')),

    path('challenge/register/', register_view, name='register_view'),
    path('challenge/login/', login_view, name='login_view'),
    path('challenge/logout/', logout_view, name='logout_view'),
    path('challenge/prompts/', prompts_view, name='prompts_view'),
    path('challenge/similar/', similar_view, name='similar_view'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
