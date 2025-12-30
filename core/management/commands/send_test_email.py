from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings


class Command(BaseCommand):
    help = 'Send a test email using current email settings'

    def add_arguments(self, parser):
        parser.add_argument('to', nargs=1, type=str, help='Recipient email address')
        parser.add_argument('--subject', default='Test email from Smart Society')
        parser.add_argument('--message', default='This is a test message sent from Smart Society application.')

    def handle(self, *args, **options):
        to = options['to'][0]
        subject = options['subject']
        message = options['message']
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [to])
            self.stdout.write(self.style.SUCCESS(f'Success: test email sent to {to}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error sending email: {e}'))
