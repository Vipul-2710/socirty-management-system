"""Generated migration for Announcement model."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0010_complaint_remarks'),
    ]

    operations = [
        migrations.CreateModel(
            name='Announcement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('description', models.TextField(blank=True)),
                ('announcement_type', models.CharField(choices=[('event', 'Event'), ('notice', 'Notice')], default='notice', max_length=20)),
                ('event_date', models.DateTimeField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
