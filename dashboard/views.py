from django.shortcuts import render
from accounts.decorators import resident_required, admin_required, security_required


def home(request):
    return render(request, 'dashboard/home.html')


@resident_required
def resident_dashboard(request):
    return render(request, 'dashboard/resident.html')


@admin_required
def admin_dashboard(request):
    return render(request, 'dashboard/admin.html')


@security_required
def security_dashboard(request):
    return render(request, 'dashboard/security.html')
