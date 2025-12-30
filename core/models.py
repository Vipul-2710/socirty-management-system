from django.db import models
from django.conf import settings


class Resident(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    flat_number = models.CharField(max_length=20)
    phone = models.CharField(max_length=20, blank=True)
    is_owner = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.flat_number})"


class Member(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, choices=(('Owner','Owner'), ('Tenant','Tenant')))
    joined_on = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.user.get_full_name()


class Staff(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    position = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.position}"


class Facility(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    capacity = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class Booking(models.Model):
    STATUS = (('Pending','Pending'), ('Approved','Approved'), ('Rejected','Rejected'))
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    purpose = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.facility.name} - {self.resident.user.get_full_name()} ({self.start_time})"


class Notice(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=False)
    is_event = models.BooleanField(default=False)
    event_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title


class Complaint(models.Model):
    STATUS_CHOICES = (('Pending','Pending'), ('In Progress','In Progress'), ('Resolved','Resolved'))
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} - {self.resident.flat_number}"


class Payment(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    month_for = models.CharField(max_length=50)
    paid_on = models.DateTimeField(auto_now_add=True)
    reference = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.resident} - {self.amount}"


class Visitor(models.Model):
    STATUS = (('Pending','Pending'), ('Approved','Approved'), ('Rejected','Rejected'))
    name = models.CharField(max_length=200)
    visiting_for = models.CharField(max_length=200)
    vehicle_number = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    in_time = models.DateTimeField(auto_now_add=True)
    out_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')

    def __str__(self):
        return f"{self.name} - {self.status}"


class PasswordResetCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    code = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"PasswordResetCode({self.user.email} - {self.code})"


class Flat(models.Model):
    number = models.CharField(max_length=20, unique=True)
    block = models.CharField(max_length=20, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_flats')

    def __str__(self):
        return f"{self.block or ''} {self.number}".strip()


class MaintenancePayment(models.Model):
    STATUS = (('Pending','Pending'), ('Paid','Paid'))
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    month_for = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    paid_on = models.DateTimeField(null=True, blank=True)
    reference = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.resident} - {self.amount} ({self.month_for})"


class Transaction(models.Model):
    METHOD_CHOICES = (('upi','UPI'), ('debit_card','Debit Card'), ('credit_card','Credit Card'))
    payment = models.ForeignKey(MaintenancePayment, on_delete=models.CASCADE, related_name='transactions')
    transaction_id = models.CharField(max_length=200, blank=True)
    method = models.CharField(max_length=50, choices=METHOD_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default='SUCCESS')
    reference = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Txn {self.transaction_id or self.pk} - {self.method} - {self.amount}"


class Event(models.Model):
    TYPE_CHOICES = (('meeting','Meeting'), ('event','Event'), ('notice','Notice'))
    title = models.CharField(max_length=200)
    event_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='event')
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Announcement(models.Model):
    ANNOUNCEMENT_TYPES = (('event', 'Event'), ('notice', 'Notice'))
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    announcement_type = models.CharField(max_length=20, choices=ANNOUNCEMENT_TYPES, default='notice')
    event_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_announcement_type_display()})"


class FacilityBooking(models.Model):
    STATUS = (('Pending','Pending'), ('Approved','Approved'), ('Rejected','Rejected'))
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE)
    reason = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    attendees = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.facility.name} - {self.resident.user.get_full_name()} ({self.start_time})"


class VisitorLog(models.Model):
    STATUS = (('Pending','Pending'), ('Approved','Approved'), ('Rejected','Rejected'))
    visitor_name = models.CharField(max_length=200)
    flat = models.ForeignKey(Flat, on_delete=models.SET_NULL, null=True, blank=True)
    visiting_for = models.CharField(max_length=200, blank=True)
    vehicle_number = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    in_time = models.DateTimeField(auto_now_add=True)
    out_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')

    def __str__(self):
        return f"{self.visitor_name} - {self.status}"
