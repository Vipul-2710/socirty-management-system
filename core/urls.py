from django.urls import path
from . import views
from . import api

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-code/', views.verify_code, name='verify_code'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('resident/dashboard/', views.resident_dashboard, name='resident_dashboard'),
    path('admin/panel/', views.admin_panel, name='admin_panel'),
    path('security/dashboard/', views.security_dashboard, name='security_dashboard'),

    path('resident/complaint/new/', views.raise_complaint, name='raise_complaint'),
    path('resident/payment/new/', views.pay_maintenance, name='pay_maintenance'),

    path('admin/complaint/<int:pk>/status/', views.update_complaint_status, name='update_complaint_status'),
    path('admin/notice/new/', views.create_notice, name='create_notice'),
    path('admin/notice/<int:pk>/publish/', views.toggle_notice_publish, name='toggle_notice_publish'),
    path('admin/facility/new/', views.add_facility, name='add_facility'),
    path('facilities/', views.facilities_list, name='facilities_list'),
    path('admin/member/new/', views.add_member, name='add_member'),
    path('admin/member/<int:pk>/toggle/', views.member_toggle_role, name='member_toggle_role'),
    path('admin/member/<int:pk>/delete/', views.member_delete, name='member_delete'),
    path('admin/staff/new/', views.admin_staff_add, name='admin_staff_add'),
    path('admin/staff/<int:pk>/edit/', views.admin_staff_edit, name='admin_staff_edit'),
    path('notice/<int:pk>/', views.notice_detail, name='notice_detail'),

    path('security/visitor/new/', views.add_visitor, name='add_visitor'),
    path('security/visitor/<int:pk>/exit/', views.mark_visitor_exit, name='mark_visitor_exit'),
    path('security/visitor/<int:pk>/<str:action>/', views.change_visitor_status, name='change_visitor_status'),
    # Admin visitor moderation
    path('admin/visitors/', views.admin_visitor_logs, name='admin_visitor_logs'),
    path('admin/visitor/<int:pk>/<str:action>/', views.change_visitor_status, name='admin_change_visitor_status'),
    # Resident visitor history
    path('resident/visitors/', views.my_visitors, name='my_visitors'),

    # Maintenance payments
    path('resident/maintenance/', views.maintenance_overview, name='maintenance_overview'),
    path('resident/maintenance/<int:pk>/pay/', views.pay_maintenance_bill, name='pay_maintenance_bill'),
    path('resident/maintenance/<int:pk>/stripe/', views.create_stripe_checkout, name='create_stripe_checkout'),
    path('resident/maintenance/stripe/success/', views.stripe_success, name='stripe_success'),
    path('resident/maintenance/<int:pk>/receipt/', views.download_receipt, name='download_receipt'),
    path('admin/maintenance/generate/', views.admin_generate_bills, name='admin_generate_bills'),
    path('admin/maintenance/', views.admin_payments, name='admin_payments'),
    path('admin/bookings/calendar/', views.admin_bookings_calendar, name='admin_bookings_calendar'),

    path('resident/otp/send/', views.send_otp_to_email, name='send_otp_to_email'),
    # Events
    path('events/', views.events_list, name='events_list'),
    path('event/<int:pk>/', views.event_detail, name='event_detail'),
    path('announcements/', views.announcements_list, name='announcements_list'),
    path('announcement/<int:pk>/', views.announcement_detail, name='announcement_detail'),
    # Admin events CRUD
    path('admin/events/', views.admin_events_list, name='admin_events'),
    path('admin/event/new/', views.admin_event_create, name='admin_event_create'),
    path('admin/event/<int:pk>/edit/', views.admin_event_edit, name='admin_event_edit'),
    path('admin/event/<int:pk>/delete/', views.admin_event_delete, name='admin_event_delete'),

    # Facility bookings for residents
    path('resident/facility/book/', views.book_facility, name='book_facility'),
    path('resident/bookings/', views.my_bookings, name='my_bookings'),
    path('resident/booking/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),

    # Admin booking moderation
    path('admin/booking/<int:pk>/<str:action>/', views.change_booking_status, name='change_booking_status'),
    # API endpoints
    path('api/events/', api.api_events, name='api_events'),
    path('api/maintenance/', api.api_maintenance_by_resident, name='api_maintenance'),
    path('api/complaints/create/', api.api_create_complaint, name='api_create_complaint'),
    path('api/bookings/', api.api_facility_bookings, name='api_bookings'),
    path('api/bookings/calendar/', api.api_calendar_bookings, name='api_calendar_bookings'),
    path('api/visitors/', api.api_visitor_logs, name='api_visitors'),
    path('api/booking/<int:pk>/action/', api.api_approve_booking, name='api_approve_booking'),
    path('api/complaint/<int:pk>/update/', api.api_update_complaint, name='api_update_complaint'),
    path('api/visitor/<int:pk>/action/', api.api_approve_visitor, name='api_approve_visitor'),
    path('api/visitor/<int:pk>/exit/', api.api_mark_visitor_exit, name='api_mark_visitor_exit'),
    path('api/payments/export/', api.api_export_payments_csv, name='api_export_payments_csv'),
    # dark dashboard preview
    path('resident/dashboard/dark/', views.resident_dashboard, name='resident_dashboard_dark'),
]
