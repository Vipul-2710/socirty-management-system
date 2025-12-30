from django.db import migrations


def create_default_facilities(apps, schema_editor):
    Facility = apps.get_model('core', 'Facility')
    Facility.objects.get_or_create(name='Clubhouse', defaults={'description': 'Community clubhouse', 'capacity': 100})
    Facility.objects.get_or_create(name='Garden', defaults={'description': 'Community garden', 'capacity': 50})
    Facility.objects.get_or_create(name='Hall', defaults={'description': 'Community hall', 'capacity': 200})


def remove_default_facilities(apps, schema_editor):
    Facility = apps.get_model('core', 'Facility')
    Facility.objects.filter(name__in=['Clubhouse', 'Garden', 'Hall']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_facility_booking'),
    ]

    operations = [
        migrations.RunPython(create_default_facilities, remove_default_facilities),
    ]
