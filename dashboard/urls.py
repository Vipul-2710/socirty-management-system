from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('resident/', views.resident_dashboard, name='resident'),
    path('admin-panel/', views.admin_dashboard, name='admin_panel'),
    path('security/', views.security_dashboard, name='security'),
]
