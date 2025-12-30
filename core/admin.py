from django.contrib import admin
from .models import Resident, Member, Staff, Notice, Complaint, Payment, Visitor
from .models import Announcement


@admin.register(Resident)
class ResidentAdmin(admin.ModelAdmin):
    list_display = ('user', 'flat_number', 'phone', 'is_owner')


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'joined_on')


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('user', 'position', 'phone')


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'created_at')


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('subject', 'resident', 'status', 'created_at')
    list_filter = ('status',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('resident', 'amount', 'month_for', 'paid_on')


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ('name', 'visiting_for', 'status', 'in_time', 'out_time')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'announcement_type', 'event_date', 'is_active', 'created_at')
    list_filter = ('announcement_type', 'is_active')
    search_fields = ('title', 'description')
