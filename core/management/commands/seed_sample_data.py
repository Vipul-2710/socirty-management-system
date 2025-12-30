from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from core.models import Resident, Flat, MaintenancePayment, Event, Facility, FacilityBooking, VisitorLog
from django.utils import timezone

class Command(BaseCommand):
    help = 'Seed sample data for Smart Society demo'

    def handle(self, *args, **options):
        # create groups
        for g in ['resident','admin','security']:
            Group.objects.get_or_create(name=g)

        User = get_user_model()
        # create admin
        admin, _ = User.objects.get_or_create(username='admin', defaults={'first_name':'Admin','email':'admin@local'})
        admin.set_password('admin')
        admin.is_superuser = True
        admin.is_staff = True
        admin.save()

        # create a resident user
        u, created = User.objects.get_or_create(username='resident1', defaults={'first_name':'Resident','email':'resident1@example.com'})
        if created:
            u.set_password('password')
            u.save()
        grp = Group.objects.get(name='resident')
        u.groups.add(grp)

        f, _ = Flat.objects.get_or_create(number='A-101', block='A', owner=u)
        r, _ = Resident.objects.get_or_create(user=u, flat_number='A-101')

        # maintenance payment
        MaintenancePayment.objects.get_or_create(resident=r, amount=2500.00, month_for='Dec 2025')

        # facility
        facility, _ = Facility.objects.get_or_create(name='Clubhouse')

        # event
        Event.objects.get_or_create(title='Society Meeting', start_time=timezone.now(), end_time=timezone.now()+timezone.timedelta(hours=2), description='Monthly meeting', location='Clubhouse')

        # booking
        FacilityBooking.objects.get_or_create(resident=r, facility=facility, start_time=timezone.now()+timezone.timedelta(days=2), end_time=timezone.now()+timezone.timedelta(days=2, hours=2), attendees=20)

        # visitor
        VisitorLog.objects.get_or_create(visitor_name='Guest John', flat=f, visiting_for='Visit relative')

        self.stdout.write(self.style.SUCCESS('Sample data seeded'))
