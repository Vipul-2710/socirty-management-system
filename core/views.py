from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from .forms import RoleLoginForm, ComplaintForm, PaymentForm, NoticeForm, VisitorForm, MemberForm, RegistrationForm, BookingForm, ForgotPasswordForm, VerifyCodeForm, SetNewPasswordForm
from .models import Resident, Complaint, Payment, Notice, Visitor, Member, Staff, Facility, Booking, PasswordResetCode
from .models import Resident, Complaint, Payment, Notice, Visitor, Member, Staff, Facility, Booking, PasswordResetCode, MaintenancePayment, Transaction, VisitorLog, Event, FacilityBooking, Announcement
try:
    import stripe
except Exception:
    stripe = None
from django.contrib.auth import get_user_model
User = get_user_model()
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
import random
from zoneinfo import ZoneInfo


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. Please log in.')
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})
from .decorators import role_required
from django.contrib.auth.models import Group


@login_required
def home(request):
    context = {'system_name': 'Smart Society Management System', 'society': 'Mohan Suburbia'}
    return render(request, 'home.html', context)


def login_view(request):
    # if already authenticated, send to home with an informative message
    if request.user.is_authenticated:
        from django.contrib import messages
        messages.info(request, 'You are already signed in.')
        return redirect('home')

    if request.method == 'POST':
        form = RoleLoginForm(request.POST, request=request)
        if form.is_valid():
            user = form.cleaned_data.get('user')
            role = form.cleaned_data.get('role')
            login(request, user)
            # role-based redirect
            if user.is_superuser or user.groups.filter(name__iexact='admin').exists():
                return redirect('admin_panel')
            if user.groups.filter(name__iexact='security').exists():
                return redirect('security_dashboard')
            return redirect('resident_dashboard')
    else:
        form = RoleLoginForm()
    return render(request, 'login.html', {'form': form})


def forgot_password(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users_qs = User.objects.filter(email__iexact=email)
            if not users_qs.exists():
                messages.error(request, 'No account found with that email address.')
                return render(request, 'forgot_password.html', {'form': form})
            if users_qs.count() > 1:
                messages.error(request, 'Multiple accounts found with that email address. Please contact administrator for assistance.')
                return render(request, 'forgot_password.html', {'form': form})
            user = users_qs.first()

            # generate 6-digit code
            code = f"{random.randint(100000, 999999)}"
            prc = PasswordResetCode.objects.create(user=user, code=code)

            # send email
            subject = 'Password reset code'
            msg = f"Your password reset code is: {code}\n\nThis code will expire in 15 minutes."
            try:
                send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [user.email])
            except Exception:
                messages.warning(request, 'Failed to send email; check server logs.')

            # help local dev: when DEBUG or console backend, show code in UI and server log
            backend = getattr(settings, 'EMAIL_BACKEND', '')
            if settings.DEBUG or 'console' in backend or not getattr(settings, 'EMAIL_HOST', ''):
                messages.info(request, f"Verification code (dev): {code}")
                try:
                    print(f"[DEV] Password reset code for {user.email}: {code}")
                except Exception:
                    pass

            request.session['pwd_reset_code_id'] = prc.id
            request.session['pwd_reset_user_id'] = user.id
            return redirect('verify_code')
    else:
        form = ForgotPasswordForm()
    return render(request, 'forgot_password.html', {'form': form})


def verify_code(request):
    code_id = request.session.get('pwd_reset_code_id')
    user_id = request.session.get('pwd_reset_user_id')
    if not code_id or not user_id:
        messages.error(request, 'No password reset in progress.')
        return redirect('login')

    prc = get_object_or_404(PasswordResetCode, pk=code_id, user_id=user_id)

    # expiry 15 minutes
    if timezone.now() > prc.created_at + timedelta(minutes=15):
        messages.error(request, 'The verification code has expired. Request a new one.')
        return redirect('forgot_password')

    if request.method == 'POST':
        form = VerifyCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code'].strip()
            if prc.used:
                messages.error(request, 'This code has already been used.')
                return redirect('forgot_password')
            if code != prc.code:
                messages.error(request, 'Invalid verification code.')
            else:
                prc.used = True
                prc.save()
                request.session['pwd_verified'] = True
                return redirect('reset_password')
    else:
        form = VerifyCodeForm()
    return render(request, 'verify_code.html', {'form': form})


def reset_password(request):
    if not request.session.get('pwd_verified') or not request.session.get('pwd_reset_user_id'):
        messages.error(request, 'Password reset not authorized.')
        return redirect('login')

    user = get_object_or_404(User, pk=request.session.get('pwd_reset_user_id'))

    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            new_pass = form.cleaned_data['password1']
            user.set_password(new_pass)
            user.save()
            # clear session flags
            request.session.pop('pwd_verified', None)
            request.session.pop('pwd_reset_user_id', None)
            request.session.pop('pwd_reset_code_id', None)
            messages.success(request, 'Password updated. You are now signed in.')
            login(request, user)
            return redirect('home')
    else:
        form = SetNewPasswordForm()
    return render(request, 'reset_password.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
@role_required('resident')
def resident_dashboard(request):
    # Ensure Resident exists
    try:
        resident = request.user.resident
    except Resident.DoesNotExist:
        messages.error(request, 'Resident profile not found. Please contact admin.')
        return redirect('home')
    complaints = Complaint.objects.filter(resident=resident) if resident else []
    payments = Payment.objects.filter(resident=resident) if resident else []
    from django.db.models import Q
    # show published notices, legacy event-notices, and notices created by admin users
    try:
        notices_qs = Notice.objects.filter(Q(published=True) | Q(is_event=True) | Q(created_by__is_superuser=True) | Q(created_by__groups__name__iexact='admin')).order_by('-created_at').distinct()
        notices = list(notices_qs[:5])
    except Exception:
        notices = []
    # Announcements: show active announcements created by admin
    try:
        announcements = list(Announcement.objects.filter(is_active=True).order_by('-created_at')[:6])
    except Exception:
        announcements = []
    # upcoming / today / past events (IST)
    from django.utils import timezone
    from zoneinfo import ZoneInfo
    tz = ZoneInfo('Asia/Kolkata')
    now = timezone.now().astimezone(tz)
    from .models import Event
    # show published events and events created by admin users
    try:
        events_qs = Event.objects.filter(Q(published=True) | Q(created_by__is_superuser=True) | Q(created_by__groups__name__iexact='admin')).order_by('start_time').distinct()
    except Exception:
        events_qs = Event.objects.none()
    upcoming_events = []
    today_events = []
    past_events = []
    for e in events_qs:
        estart = e.start_time.astimezone(tz)
        eend = e.end_time.astimezone(tz)
        if estart <= now <= eend:
            today_events.append(e)
        elif estart > now:
            upcoming_events.append(e)
        else:
            past_events.append(e)
    # resident bookings
    bookings = FacilityBooking.objects.filter(resident=resident).order_by('-start_time')
    upcoming_bookings = bookings.filter(start_time__gte=now)
    past_bookings = bookings.filter(start_time__lt=now)
    # pending maintenance (if any)
    try:
        pending_bill = MaintenancePayment.objects.filter(resident=resident, status='Pending').order_by('month_for').first()
    except Exception:
        pending_bill = None
    # recent visitor logs for resident's flat
    try:
        visitors = VisitorLog.objects.filter(flat__number=resident.flat_number).order_by('-in_time')[:8]
    except Exception:
        visitors = []
    # facilities for booking form
    try:
        facilities = Facility.objects.order_by('name')
    except Exception:
        facilities = []

    return render(request, 'resident/dashboard_premium_dark.html', {
        'resident': resident,
        'complaints': complaints,
        'payments': payments,
        'notices': notices,
        'announcements': announcements,
        'events_upcoming': upcoming_events[:5],
        'events_today': today_events[:5],
        'events_past': past_events[:5],
        'upcoming_bookings': upcoming_bookings,
        'past_bookings': past_bookings,
        'pending_bill': pending_bill,
        'visitors': visitors,
        'facilities': facilities,
    })



@login_required
@role_required('admin')
def admin_panel(request):
    members = Member.objects.all()
    complaints = Complaint.objects.order_by('-created_at')
    payments = Payment.objects.order_by('-paid_on')
    staff = Staff.objects.all()
    notices = Notice.objects.order_by('-created_at')
    bookings = Booking.objects.order_by('-created_at')
    facilities = Facility.objects.order_by('name')
    # Summary counts
    total_residents = Resident.objects.count()
    total_flats = members.count()
    pending_complaints = Complaint.objects.filter(status='Pending').count()
    pending_payments = MaintenancePayment.objects.filter(status='Pending').count() if 'MaintenancePayment' in globals() or True else 0
    from django.db.models import Q
    events = Event.objects.filter(Q(published=True) | Q(created_by__is_superuser=True) | Q(created_by__groups__name__iexact='admin')).order_by('start_time').distinct()[:6]
    return render(request, 'admin/panel_dark.html', {'members': members, 'complaints': complaints, 'payments': payments, 'staff': staff, 'notices': notices, 'bookings': bookings, 'facilities': facilities, 'total_residents': total_residents, 'total_flats': total_flats, 'pending_complaints': pending_complaints, 'pending_payments': pending_payments, 'events': events})


@login_required
@role_required('resident')
def maintenance_overview(request):
    # show pending bills and history
    try:
        resident = request.user.resident
    except Exception:
        messages.error(request, 'Resident profile not found')
        return redirect('home')
    pending = MaintenancePayment.objects.filter(resident=resident, status='Pending').order_by('month_for')
    history = MaintenancePayment.objects.filter(resident=resident).order_by('-paid_on')
    return render(request, 'resident/maintenance_overview.html', {'pending_bills': pending, 'history': history})


@login_required
@role_required('resident')
def send_otp_to_email(request):
    """Send a small OTP code to the resident's registered email for verification."""
    from .models import PasswordResetCode
    import random
    user = request.user
    try:
        email = user.email
        if not email:
            messages.error(request, 'No email configured for your account.')
            return redirect('resident_dashboard')
        code = f"{random.randint(100000,999999)}"
        prc = PasswordResetCode.objects.create(user=user, code=code)
        # send email
        subject = 'Resident OTP Verification'
        msg = f"Your OTP for resident verification is: {code}\nThis code is valid for 15 minutes."
        try:
            send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [email])
        except Exception:
            messages.warning(request, 'Failed to send OTP email (check configuration).')
        messages.success(request, 'OTP sent to your registered email (dev: visible in server logs).')
        try:
            print(f"[DEV] Resident OTP for {user.email}: {code}")
        except Exception:
            pass
    except Exception:
        messages.error(request, 'Failed to generate OTP.')
    return redirect('resident_dashboard')


@login_required
@role_required('resident')
def pay_maintenance_bill(request, pk):
    bill = get_object_or_404(MaintenancePayment, pk=pk, resident__user=request.user)
    from .forms import MaintenancePaymentProcessForm
    if request.method == 'POST':
        form = MaintenancePaymentProcessForm(request.POST)
    else:
        form = MaintenancePaymentProcessForm()
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        method = data.get('method')
        reference = data.get('reference')
        # Simulate transaction id
        import uuid
        txn_id = str(uuid.uuid4())
        # create Transaction
        Transaction.objects.create(payment=bill, transaction_id=txn_id, method=method, amount=bill.amount, reference=reference or '')
        # mark bill paid
        from django.utils import timezone
        bill.status = 'Paid'
        bill.paid_on = timezone.now()
        bill.reference = reference or txn_id
        bill.save()
        messages.success(request, 'Payment recorded')
        return redirect('maintenance_overview')
    return render(request, 'resident/pay_maintenance.html', {'bill': bill, 'form': form})


@login_required
@role_required('resident')
def create_stripe_checkout(request, pk):
    bill = get_object_or_404(MaintenancePayment, pk=pk, resident__user=request.user)
    # require STRIPE_SECRET_KEY in settings
    stripe_key = getattr(settings, 'STRIPE_SECRET_KEY', None)
    if not stripe or not stripe_key:
        messages.error(request, 'Stripe not configured on server. Please contact admin.')
        return redirect('pay_maintenance_bill', pk=pk)
    stripe.api_key = stripe_key
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': f'Maintenance {bill.month_for}'},
                    'unit_amount': int(bill.amount * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('stripe_success')) + f'?session_id={{CHECKOUT_SESSION_ID}}&bill_id={bill.pk}',
            cancel_url=request.build_absolute_uri(reverse('pay_maintenance_bill', args=[bill.pk])),
            client_reference_id=str(bill.pk),
        )
        return redirect(session.url, code=303)
    except Exception as e:
        messages.error(request, f'Failed to create Stripe session: {e}')
        return redirect('pay_maintenance_bill', pk=pk)


@login_required
@role_required('resident')
def stripe_success(request):
    session_id = request.GET.get('session_id')
    bill_id = request.GET.get('bill_id')
    if not session_id or not bill_id:
        messages.error(request, 'Invalid payment confirmation.')
        return redirect('maintenance_overview')
    stripe_key = getattr(settings, 'STRIPE_SECRET_KEY', None)
    if not stripe or not stripe_key:
        messages.error(request, 'Stripe not configured on server.')
        return redirect('maintenance_overview')
    stripe.api_key = stripe_key
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        payment_intent = stripe.PaymentIntent.retrieve(session.payment_intent)
        bill = get_object_or_404(MaintenancePayment, pk=bill_id, resident__user=request.user)
        # record transaction
        Transaction.objects.create(payment=bill, transaction_id=payment_intent.id, method='credit_card', amount=bill.amount, reference=payment_intent.id)
        from django.utils import timezone
        bill.status = 'Paid'
        bill.paid_on = timezone.now()
        bill.reference = payment_intent.id
        bill.save()
        messages.success(request, 'Payment successful via Stripe.')
    except Exception as e:
        messages.error(request, f'Payment verification failed: {e}')
    return redirect('maintenance_overview')


@login_required
@role_required('resident')
def download_receipt(request, pk):
    bill = get_object_or_404(MaintenancePayment, pk=pk, resident__user=request.user)
    # Find latest transaction
    txn = bill.transactions.order_by('-created_at').first()
    # Render simple receipt as downloadable HTML
    content = render(request, 'resident/receipt.html', {'bill': bill, 'txn': txn}).content
    resp = render(request, 'resident/receipt.html', {'bill': bill, 'txn': txn})
    resp['Content-Disposition'] = f'attachment; filename="receipt_{bill.pk}.html"'
    return resp


@login_required
@role_required('admin')
def admin_generate_bills(request):
    from .forms import MaintenanceBillForm
    if request.method == 'POST':
        form = MaintenanceBillForm(request.POST)
        if form.is_valid():
            month_for = form.cleaned_data['month_for']
            amount = form.cleaned_data['amount']
            # create bill for all residents
            created = 0
            for r in Resident.objects.all():
                # avoid duplicate for same month
                if not MaintenancePayment.objects.filter(resident=r, month_for=month_for).exists():
                    MaintenancePayment.objects.create(resident=r, amount=amount, month_for=month_for)
                    created += 1
            messages.success(request, f'Created {created} bills for {month_for}')
            return redirect('admin_payments')
    else:
        form = MaintenanceBillForm()
    return render(request, 'admin/generate_bills.html', {'form': form})


@login_required
@role_required('admin')
def admin_payments(request):
    bills = MaintenancePayment.objects.order_by('-month_for', '-paid_on')
    return render(request, 'admin/payments_list.html', {'bills': bills})


@login_required
@role_required('admin')
def admin_bookings_calendar(request):
    # Renders FullCalendar view for admin to see bookings
    return render(request, 'admin/bookings_calendar.html')


@login_required
@role_required('admin')
def add_facility(request):
    if request.method == 'POST':
        form = FacilityForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facility added')
            return redirect('admin_panel')
    else:
        form = FacilityForm()
    return render(request, 'admin/facility_form.html', {'form': form})


@login_required
@role_required('security')
def security_dashboard(request):
    visitors = VisitorLog.objects.order_by('-in_time')
    active = VisitorLog.objects.filter(status='Approved', out_time__isnull=True).order_by('-in_time')
    visitor_logs = VisitorLog.objects.order_by('-in_time')[:50]
    stats = {
        'approved': VisitorLog.objects.filter(status='Approved').count(),
        'pending': VisitorLog.objects.filter(status='Pending').count(),
        'rejected': VisitorLog.objects.filter(status='Rejected').count(),
    }
    # include a small events snippet
    from .models import Event
    from zoneinfo import ZoneInfo
    tz = ZoneInfo('Asia/Kolkata')
    now = timezone.now().astimezone(tz)
    upcoming = []
    present = []
    from django.db.models import Q
    events_qs = Event.objects.filter(Q(published=True) | Q(created_by__is_superuser=True) | Q(created_by__groups__name__iexact='admin')).order_by('start_time').distinct()[:10]
    for e in events_qs:
        estart = e.start_time.astimezone(tz)
        eend = e.end_time.astimezone(tz)
        if estart <= now <= eend:
            present.append(e)
        elif estart > now:
            upcoming.append(e)

    return render(request, 'security/dashboard_dark.html', {'visitors_active': active, 'visitor_logs': visitor_logs, 'active_visitors_count': active.count(), 'stats': stats, 'events_present': present, 'events_upcoming': upcoming})


# CRUD: Complaints
@login_required
@role_required('resident')
def raise_complaint(request):
    resident = request.user.resident
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.resident = resident
            c.save()
            messages.success(request, 'Complaint submitted')
            return redirect('resident_dashboard')
    else:
        form = ComplaintForm()
    return render(request, 'resident/complaint_form.html', {'form': form})


@login_required
@role_required('admin')
def update_complaint_status(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        remarks = request.POST.get('remarks', '').strip()
        if new_status:
            complaint.status = new_status
        if remarks:
            # append new remark with timestamp
            from django.utils import timezone
            ts = timezone.now().strftime('%Y-%m-%d %H:%M')
            note = f"[{ts}] {remarks}"
            if complaint.remarks:
                complaint.remarks = complaint.remarks + "\n" + note
            else:
                complaint.remarks = note
        complaint.save()
        # Notify resident by email about the update (if email available)
        try:
            user_email = None
            if complaint.resident and complaint.resident.user and getattr(complaint.resident.user, 'email', None):
                user_email = complaint.resident.user.email
            if user_email:
                subject_mail = f"Complaint update: {complaint.subject}"
                body_lines = [f"Your complaint '{complaint.subject}' has been updated.", f"Status: {complaint.status}", '']
                if complaint.remarks:
                    body_lines.append('Remarks:')
                    body_lines.append(complaint.remarks)
                    body_lines.append('')
                # link to complaint detail (admin/resident view)
                try:
                    detail_url = request.build_absolute_uri(reverse('update_complaint_status', args=[complaint.pk]))
                except Exception:
                    detail_url = ''
                if detail_url:
                    body_lines.append(f'View details: {detail_url}')
                msg = '\n'.join(body_lines)
                try:
                    send_mail(subject_mail, msg, settings.DEFAULT_FROM_EMAIL, [user_email])
                except Exception:
                    pass
        except Exception:
            pass
        messages.success(request, 'Complaint updated')
        return redirect('admin_panel')
    # GET -> render detail/edit form for admin
    return render(request, 'admin/complaint_detail.html', {'complaint': complaint, 'status_choices': Complaint.STATUS_CHOICES})


# Payments
@login_required
@role_required('resident')
def pay_maintenance(request):
    resident = request.user.resident
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            p = form.save(commit=False)
            p.resident = resident
            p.save()
            messages.success(request, 'Payment recorded')
            return redirect('resident_dashboard')
    else:
        form = PaymentForm()
    return render(request, 'resident/payment_form.html', {'form': form})


# Notices (admin)
@login_required
@role_required('admin')
def create_notice(request):
    if request.method == 'POST':
        form = NoticeForm(request.POST)
        if form.is_valid():
            n = form.save(commit=False)
            n.created_by = request.user
            n.save()
            messages.success(request, 'Notice created')
            return redirect('admin_panel')
    else:
        form = NoticeForm()
    return render(request, 'admin/notice_form.html', {'form': form})


@login_required
@role_required('admin')
def toggle_notice_publish(request, pk):
    n = get_object_or_404(Notice, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'publish':
            n.published = True
        elif action == 'unpublish':
            n.published = False
        n.save()
    return redirect('admin_panel')


def notice_detail(request, pk):
    n = get_object_or_404(Notice, pk=pk)
    # published notices are visible to all; admins can see all.
    # Additionally, allow authenticated residents to view notices that are marked as events
    # (admin-created event notices should be visible to residents even if not published).
    user_is_admin = request.user.is_authenticated and (request.user.is_superuser or request.user.groups.filter(name__iexact='admin').exists())
    if not n.published and not user_is_admin:
        if not (n.is_event and request.user.is_authenticated):
            messages.error(request, 'Notice not available')
            return redirect('resident_dashboard')
    return render(request, 'notice_detail.html', {'notice': n})


# Events (resident/security views)
@login_required
def events_list(request):
    # Show upcoming, in-progress (today), and past events
    from .models import Event
    tz = ZoneInfo('Asia/Kolkata')
    now = timezone.now().astimezone(tz)
    events = Event.objects.order_by('start_time')
    upcoming = []
    present = []
    past = []
    for e in events:
        estart = e.start_time.astimezone(tz)
        eend = e.end_time.astimezone(tz)
        if estart <= now <= eend:
            present.append((e, 'present'))
        elif estart > now:
            upcoming.append((e, 'future'))
        else:
            past.append((e, 'past'))

    return render(request, 'events_list.html', {'upcoming': upcoming, 'present': present, 'past': past, 'now': now})


def announcements_list(request):
    """Public list of active announcements for residents."""
    try:
        anns = Announcement.objects.filter(is_active=True).order_by('-created_at')
    except Exception:
        anns = []
    return render(request, 'resident/announcements_list.html', {'announcements': anns})


def announcement_detail(request, pk):
    try:
        a = get_object_or_404(Announcement, pk=pk)
    except Exception:
        messages.error(request, 'Announcement not available')
        return redirect('resident_dashboard')
    # only active shown to residents unless admin
    user_is_admin = request.user.is_authenticated and (request.user.is_superuser or request.user.groups.filter(name__iexact='admin').exists())
    if not a.is_active and not user_is_admin:
        messages.error(request, 'Announcement not available')
        return redirect('resident_dashboard')
    return render(request, 'resident/announcement_detail.html', {'announcement': a})


@login_required
def event_detail(request, pk):
    from .models import Event
    tz = ZoneInfo('Asia/Kolkata')
    e = get_object_or_404(Event, pk=pk)
    estart = e.start_time.astimezone(tz)
    eend = e.end_time.astimezone(tz)
    now = timezone.now().astimezone(tz)
    if estart <= now <= eend:
        status = 'present'
    elif estart > now:
        status = 'future'
    else:
        status = 'past'
    return render(request, 'event_detail.html', {'event': e, 'status': status, 'estart': estart, 'eend': eend})


# Admin: CRUD for events
@login_required
@role_required('admin')
def admin_events_list(request):
    from .models import Event
    events = Event.objects.order_by('-start_time')
    return render(request, 'admin/events_list.html', {'events': events})


@login_required
@role_required('admin')
def admin_event_create(request):
    from .forms import EventForm
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            e = form.save()
            try:
                e.created_by = request.user
                e.save()
            except Exception:
                pass
            messages.success(request, 'Event created')
            return redirect('admin_events')
    else:
        form = EventForm()
    return render(request, 'admin/event_form.html', {'form': form})


@login_required
@role_required('admin')
def admin_event_edit(request, pk):
    from .forms import EventForm
    from .models import Event
    e = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST)
        form.instance = e
        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated')
            return redirect('admin_events')
    else:
        # build initial dict
        initial = {
            'title': e.title,
            'event_type': e.event_type,
            'description': e.description,
            'location': e.location,
            'start_time': e.start_time,
            'end_time': e.end_time,
            'published': e.published,
        }
        form = EventForm(initial=initial)
        form.instance = e
    return render(request, 'admin/event_form.html', {'form': form, 'event': e})


@login_required
@role_required('admin')
def admin_event_delete(request, pk):
    from .models import Event
    e = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        e.delete()
        messages.success(request, 'Event deleted')
        return redirect('admin_events')
    return render(request, 'admin/event_delete_confirm.html', {'event': e})


def facilities_list(request):
    facilities = Facility.objects.order_by('name')
    from django.utils import timezone
    now = timezone.now()
    upcoming_bookings = Booking.objects.filter(status='Approved', start_time__gte=now).order_by('start_time')
    # group upcoming bookings by facility id
    grouped = {}
    for b in upcoming_bookings:
        grouped.setdefault(b.facility_id, []).append(b)
    return render(request, 'facilities.html', {'facilities': facilities, 'upcoming_bookings_by_facility': grouped})


# Visitors (security)
@login_required
@role_required('security')
def add_visitor(request):
    from .forms import VisitorLogForm
    from .models import Flat
    flats = Flat.objects.order_by('number')
    if request.method == 'POST':
        form = VisitorLogForm(request.POST)
        if form.is_valid():
            v = form.save(commit=False)
            v.status = 'Pending'
            # allow admin to type a flat number manually via 'flat_number' override
            flat_number = request.POST.get('flat_number', '').strip()
            if flat_number:
                flat_obj, _ = Flat.objects.get_or_create(number=flat_number)
                v.flat = flat_obj
            v.save()
            messages.success(request, 'Visitor recorded')
            return redirect('security_dashboard')
    else:
        form = VisitorLogForm()
    return render(request, 'security/visitor_form.html', {'form': form, 'flats': flats})


@login_required
@role_required('admin')
def change_visitor_status(request, pk, action):
    # Admin approves or rejects a visitor log
    v = get_object_or_404(VisitorLog, pk=pk)
    if action == 'approve':
        v.status = 'Approved'
    elif action == 'reject':
        v.status = 'Rejected'
    v.save()
    return redirect('admin_visitor_logs')


@login_required
@role_required('security')
def mark_visitor_exit(request, pk):
    v = get_object_or_404(VisitorLog, pk=pk)
    from django.utils import timezone
    if request.method == 'POST':
        v.out_time = timezone.now()
        v.save()
        messages.success(request, 'Visitor marked as exited')
    return redirect('security_dashboard')


@login_required
@role_required('admin')
def admin_visitor_logs(request):
    logs = VisitorLog.objects.order_by('-in_time')
    return render(request, 'admin/visitor_logs.html', {'visitor_logs': logs})


@login_required
@role_required('resident')
def my_visitors(request):
    # Show visitor history for the resident's flat
    resident = request.user.resident
    flat = None
    try:
        from .models import Flat
        flat = Flat.objects.filter(number=resident.flat_number).first()
        if not flat:
            flat = Flat.objects.filter(owner=request.user).first()
    except Exception:
        flat = None
    logs = VisitorLog.objects.filter(flat=flat).order_by('-in_time') if flat else []
    return render(request, 'resident/visitors.html', {'visitor_logs': logs})


@login_required
@role_required('resident')
def book_facility(request):
    resident = request.user.resident
    facility_id = request.GET.get('facility')
    facility_obj = None
    if facility_id:
        try:
            facility_obj = Facility.objects.get(pk=facility_id)
        except Facility.DoesNotExist:
            facility_obj = None

    from .forms import FacilityBookingForm

    if request.method == 'POST':
        form = FacilityBookingForm(request.POST)
        if form.is_valid():
            b = form.save(commit=False)
            if facility_obj:
                b.facility = facility_obj
            b.resident = resident
            b.status = 'Pending'
            b.save()

            # send confirmation email to resident
            try:
                if resident.user.email:
                    subject = f"Booking request submitted: {b.facility.name}"
                    msg = f"Your booking request for {b.facility.name} on {b.start_time} - {b.end_time} has been received and is pending approval.\n\nReason: {b.reason}\n\nYou can view your bookings at: {request.build_absolute_uri(reverse('my_bookings'))}"
                    send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [resident.user.email])
            except Exception:
                pass

            # notify admins about new booking
            try:
                admin_emails = list(User.objects.filter(groups__name__iexact='admin', email__isnull=False).values_list('email', flat=True))
                if admin_emails:
                    subject = f"New facility booking request: {b.facility.name}"
                    admin_msg = f"A new booking has been requested by {resident.user.get_full_name()} ({resident.flat_number}).\n\nFacility: {b.facility.name}\nWhen: {b.start_time} - {b.end_time}\nReason: {b.reason}\n\nApprove/reject at: {request.build_absolute_uri(reverse('admin_panel'))}"
                    send_mail(subject, admin_msg, settings.DEFAULT_FROM_EMAIL, admin_emails)
            except Exception:
                pass

            messages.success(request, 'Booking request submitted')
            if facility_obj:
                return redirect('home')
            return redirect('my_bookings')
    else:
        if facility_obj:
            form = FacilityBookingForm(initial={'facility': facility_obj})
        else:
            form = FacilityBookingForm()
    return render(request, 'resident/booking_form.html', {'form': form, 'facility': facility_obj})


@login_required
@role_required('resident')
def my_bookings(request):
    resident = request.user.resident
    bookings = FacilityBooking.objects.filter(resident=resident).order_by('-start_time')
    now = timezone.now()
    upcoming = bookings.filter(start_time__gte=now)
    past = bookings.filter(start_time__lt=now)
    return render(request, 'resident/bookings.html', {'upcoming': upcoming, 'past': past})


@login_required
@role_required('resident')
def cancel_booking(request, pk):
    b = get_object_or_404(FacilityBooking, pk=pk, resident=request.user.resident)
    if request.method == 'POST':
        if b.status == 'Pending':
            b.status = 'Rejected'
            b.save()
            messages.success(request, 'Booking cancelled')
        else:
            messages.error(request, 'Only pending bookings can be canceled')
    return redirect('my_bookings')


@login_required
@role_required('admin')
def change_booking_status(request, pk, action):
    b = get_object_or_404(FacilityBooking, pk=pk)
    if action == 'approve':
        # Check overlapping before approving
        overlapping = FacilityBooking.objects.filter(facility=b.facility, status='Approved')
        overlapping = overlapping.filter(start_time__lt=b.end_time, end_time__gt=b.start_time).exclude(pk=b.pk)
        if overlapping.exists():
            messages.error(request, 'Cannot approve booking — overlapping approved booking exists')
            return redirect('admin_panel')
        b.status = 'Approved'
    elif action == 'reject':
        b.status = 'Rejected'
    b.save()

    # notify resident about status change
    try:
        if b.resident.user.email:
            subject = f"Your booking has been {b.status}: {b.facility.name}"
            reason_text = getattr(b, 'reason', '') or getattr(b, 'purpose', '')
            msg = f"Your booking for {b.facility.name} on {b.start_time} - {b.end_time} has been {b.status}.\n\nReason: {reason_text}\n\nCheck details at: {request.build_absolute_uri(reverse('my_bookings'))}"
            send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [b.resident.user.email])
    except Exception:
        pass

    return redirect('admin_panel')


# Simple member CRUD for admin
@login_required
@role_required('admin')
def add_member(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Member added')
            return redirect('admin_panel')
    else:
        form = MemberForm()
    return render(request, 'admin/member_form.html', {'form': form})


@login_required
@role_required('admin')
def admin_staff_add(request):
    from .forms import StaffForm
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            res = form.save()
            user = res.get('user')
            pwd = res.get('password')
            generated = res.get('generated', False)
            if generated:
                messages.success(request, f"Staff user '{user.get_full_name() or user.username}' created with temporary password: {pwd}")
            else:
                messages.success(request, f"Staff user '{user.get_full_name() or user.username}' created.")
            return redirect('admin_panel')
    else:
        form = StaffForm()
    return render(request, 'admin/staff_form.html', {'form': form, 'create': True})


@login_required
@role_required('admin')
def admin_staff_edit(request, pk):
    from .forms import StaffForm
    s = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            # update user
            u = s.user
            u.first_name = data.get('first_name') or u.first_name
            u.last_name = data.get('last_name') or u.last_name
            email = data.get('email')
            if email:
                u.email = email
            pwd = data.get('password1')
            if pwd:
                u.set_password(pwd)
            u.save()
            # update staff
            s.position = data.get('position') or s.position
            s.phone = data.get('phone') or s.phone
            s.save()
            messages.success(request, 'Staff updated')
            return redirect('admin_panel')
    else:
        initial = {'first_name': s.user.first_name, 'last_name': s.user.last_name, 'email': s.user.email, 'position': s.position, 'phone': s.phone}
        form = StaffForm(initial=initial)
    return render(request, 'admin/staff_form.html', {'form': form, 'staff': s, 'create': False})


@login_required
@role_required('admin')
def member_toggle_role(request, pk):
    """Toggle a member's role between Owner and Tenant (simple admin helper)."""
    m = get_object_or_404(Member, pk=pk)
    try:
        current = (m.role or '').strip().lower()
        if current == 'owner':
            m.role = 'Tenant'
        else:
            m.role = 'Owner'
        m.save()
        messages.success(request, f"Member '{m.user.get_full_name()}' role updated to {m.role}.")
    except Exception:
        messages.error(request, 'Failed to update member role.')
    return redirect('admin_panel')


@login_required
@role_required('admin')
def member_delete(request, pk):
    """Delete a member record (admin)."""
    m = get_object_or_404(Member, pk=pk)
    try:
        name = m.user.get_full_name()
        m.delete()
        messages.success(request, f"Member '{name}' deleted.")
    except Exception:
        messages.error(request, 'Failed to delete member.')
    return redirect('admin_panel')
