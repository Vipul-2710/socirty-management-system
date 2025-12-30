from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Flat, MaintenancePayment, Event, FacilityBooking, VisitorLog, Resident, Facility
from django.forms.models import model_to_dict
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.contrib.auth.decorators import user_passes_test
import csv


def is_admin(user):
    return user.is_superuser or user.groups.filter(name__iexact='admin').exists()


def to_json(obj):
    return model_to_dict(obj)


@require_http_methods(["GET"]) 
def api_events(request):
    from django.db.models import Q
    events = Event.objects.filter(Q(published=True) | Q(created_by__is_superuser=True) | Q(created_by__groups__name__iexact='admin')).order_by('start_time').distinct()
    data = [to_json(e) for e in events]
    return JsonResponse({'events': data})


@require_http_methods(["GET"]) 
@login_required
def api_calendar_bookings(request):
    # Return facility bookings as FullCalendar events (admin/resident role-checked by caller)
    from .models import FacilityBooking
    qs = FacilityBooking.objects.order_by('start_time')
    events = []
    for b in qs:
        title = f"{b.facility.name} — {b.resident.user.get_full_name()} ({b.status})"
        events.append({
            'id': b.pk,
            'title': title,
            'start': b.start_time.isoformat(),
            'end': b.end_time.isoformat(),
            'extendedProps': {
                'status': b.status,
                'reason': b.reason or '',
                'attendees': b.attendees,
            },
        })
    return JsonResponse(events, safe=False)


@require_http_methods(["GET"])
@login_required
def api_maintenance_by_resident(request):
    try:
        resident = request.user.resident
    except Exception:
        return JsonResponse({'error':'Resident profile not found'}, status=404)
    payments = MaintenancePayment.objects.filter(resident=resident).order_by('-paid_on')
    data = [to_json(p) for p in payments]
    return JsonResponse({'payments': data})


@require_http_methods(["POST"])
@login_required
def api_create_complaint(request):
    body = json.loads(request.body.decode('utf-8'))
    subject = body.get('subject')
    description = body.get('description')
    try:
        resident = request.user.resident
    except Exception:
        return JsonResponse({'error':'Resident profile not found'}, status=404)
    from .models import Complaint
    c = Complaint.objects.create(resident=resident, subject=subject or 'No subject', description=description or '')
    return JsonResponse({'complaint': to_json(c)}, status=201)


@require_http_methods(["GET"])
@login_required
def api_facility_bookings(request):
    try:
        resident = request.user.resident
    except Exception:
        return JsonResponse({'error':'Resident profile not found'}, status=404)
    bookings = FacilityBooking.objects.filter(resident=resident).order_by('-created_at')
    data = [to_json(b) for b in bookings]
    return JsonResponse({'bookings': data})


@csrf_exempt
@require_http_methods(["POST"])
@user_passes_test(is_admin)
def api_approve_booking(request, pk):
    b = get_object_or_404(FacilityBooking, pk=pk)
    body = json.loads(request.body.decode('utf-8')) if request.body else {}
    action = body.get('action')
    if action == 'approve':
        # check overlap
        overlapping = FacilityBooking.objects.filter(facility=b.facility, status='Approved')
        overlapping = overlapping.filter(start_time__lt=b.end_time, end_time__gt=b.start_time)
        if overlapping.exists():
            return JsonResponse({'error':'Overlapping approved booking exists'}, status=400)
        b.status = 'Approved'
    elif action == 'reject':
        b.status = 'Rejected'
    else:
        return JsonResponse({'error':'Unknown action'}, status=400)
    b.save()
    return JsonResponse({'booking': model_to_dict(b)})


@csrf_exempt
@require_http_methods(["POST"])
@user_passes_test(is_admin)
def api_update_complaint(request, pk):
    from .models import Complaint
    c = get_object_or_404(Complaint, pk=pk)
    body = json.loads(request.body.decode('utf-8')) if request.body else {}
    new_status = body.get('status')
    comment = body.get('comment')
    if new_status in dict(Complaint.STATUS_CHOICES):
        c.status = new_status
        c.save()
    return JsonResponse({'complaint': model_to_dict(c)})


@csrf_exempt
@require_http_methods(["POST"])
@user_passes_test(is_admin)
def api_approve_visitor(request, pk):
    v = get_object_or_404(VisitorLog, pk=pk)
    body = json.loads(request.body.decode('utf-8')) if request.body else {}
    action = body.get('action')
    if action == 'approve':
        v.status = 'Approved'
    elif action == 'reject':
        v.status = 'Rejected'
    else:
        return JsonResponse({'error':'Unknown action'}, status=400)
    v.save()
    return JsonResponse({'visitor': model_to_dict(v)})


@csrf_exempt
@require_http_methods(["POST"])
@user_passes_test(is_admin)
def api_mark_visitor_exit(request, pk):
    v = get_object_or_404(VisitorLog, pk=pk)
    from django.utils import timezone
    v.out_time = timezone.now()
    v.status = 'Approved' if v.status != 'Rejected' else v.status
    v.save()
    return JsonResponse({'visitor': model_to_dict(v)})


@require_http_methods(["GET"])
@user_passes_test(is_admin)
def api_export_payments_csv(request):
    payments = MaintenancePayment.objects.all().order_by('-paid_on')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="payments.csv"'
    writer = csv.writer(response)
    writer.writerow(['Resident','Amount','Month','Status','Paid On','Reference'])
    for p in payments:
        writer.writerow([str(p.resident), str(p.amount), p.month_for, p.status, p.paid_on, p.reference])
    return response


@require_http_methods(["GET"])
@login_required
def api_visitor_logs(request):
    try:
        resident = request.user.resident
        flats = [resident.flat_number]
    except Exception:
        flats = []
    logs = VisitorLog.objects.order_by('-in_time')[:20]
    data = [to_json(l) for l in logs]
    return JsonResponse({'visitor_logs': data})
