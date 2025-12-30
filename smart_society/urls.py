from django.contrib import admin
from django.urls import path, include
from core import views as core_views

urlpatterns = [
    # Core app URLs (including custom admin panel) should be checked before the Django admin site
    path('', core_views.home, name='home'),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('admin/', admin.site.urls),
]
