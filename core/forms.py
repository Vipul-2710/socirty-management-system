from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from django.utils.text import slugify
from .models import Complaint, Payment, Notice, Visitor, Member, Facility, Booking, VisitorLog, Flat
from django.contrib.auth import get_user_model
User = get_user_model()


class RoleLoginForm(forms.Form):
    ROLE_CHOICES = (('resident', 'Resident'), ('admin', 'Admin'), ('security', 'Security'))
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={'class':'form-select'}))

    def __init__(self, *args, **kwargs):
        # accept optional request for authenticate()
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        first_name = cleaned.get('first_name')
        password = cleaned.get('password')
        role = cleaned.get('role')
        if not (first_name and password):
            raise forms.ValidationError('Please provide both first name and password.')

        users = User.objects.filter(first_name__iexact=first_name)
        if role:
            users = users.filter(groups__name__iexact=role)

        if not users.exists():
            raise forms.ValidationError('No user found with that first name and role.')
        if users.count() > 1:
            raise forms.ValidationError('Multiple users found with that first name; please contact admin.')

        user = users.first()
        user = authenticate(self.request, username=user.username, password=password)
        if user is None:
            raise forms.ValidationError('Invalid credentials.')

        cleaned['user'] = user
        return cleaned


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['subject', 'description']


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'month_for', 'reference']


class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title', 'content', 'is_event', 'event_date', 'published']
        widgets = {
            'event_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class VisitorForm(forms.ModelForm):
    class Meta:
        model = Visitor
        fields = ['name', 'visiting_for', 'vehicle_number', 'phone']


class VisitorLogForm(forms.ModelForm):
    class Meta:
        model = VisitorLog
        fields = ['visitor_name', 'flat', 'visiting_for', 'vehicle_number', 'phone']
        widgets = {
            'visitor_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Visitor name'}),
            'flat': forms.Select(attrs={'class': 'form-select'}),
            'visiting_for': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Visiting for'}),
            'vehicle_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Vehicle number'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone (optional)'}),
        }


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['user', 'role']


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['facility', 'start_time', 'end_time', 'purpose']
        widgets = {
            'start_time': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'facility': forms.Select(attrs={'class': 'form-select'}),
            'purpose': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_time')
        end = cleaned.get('end_time')
        facility = cleaned.get('facility')
        if start and end and start >= end:
            raise forms.ValidationError('End time must be after start time.')
        # prevent overlapping approved bookings
        if facility and start and end:
            overlapping = Booking.objects.filter(facility=facility, status='Approved')
            overlapping = overlapping.filter(start_time__lt=end, end_time__gt=start)
            if overlapping.exists():
                raise forms.ValidationError('The facility is already booked for the selected time range.')
        return cleaned


from .models import FacilityBooking


class FacilityBookingForm(forms.ModelForm):
    class Meta:
        model = FacilityBooking
        fields = ['facility', 'start_time', 'end_time', 'reason', 'details', 'attendees']
        widgets = {
            'start_time': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'details': forms.Textarea(attrs={'rows':3, 'class': 'form-control'}),
            'facility': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.TextInput(attrs={'class': 'form-control'}),
            'attendees': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_time')
        end = cleaned.get('end_time')
        facility = cleaned.get('facility')
        if start and end and start >= end:
            raise forms.ValidationError('End time must be after start time.')
        if facility and start and end:
            overlapping = FacilityBooking.objects.filter(facility=facility, status='Approved')
            overlapping = overlapping.filter(start_time__lt=end, end_time__gt=start)
            if overlapping.exists():
                raise forms.ValidationError('The facility is already booked for the selected time range.')
        return cleaned


class FacilityForm(forms.ModelForm):
    class Meta:
        model = Facility
        fields = ['name', 'description', 'capacity']


from django.contrib.auth.forms import UserCreationForm


class RegistrationForm(UserCreationForm):
    ROLE_CHOICES = (('resident', 'Resident'), ('admin', 'Admin'), ('security', 'Security'))
    first_name = forms.CharField(max_length=30, required=True, label='First name')
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=False)
    flat_number = forms.CharField(max_length=20)
    phone = forms.CharField(max_length=20, required=False)
    is_owner = forms.BooleanField(required=False, label='Owner?')
    role = forms.ChoiceField(choices=ROLE_CHOICES, initial='resident', widget=forms.Select(attrs={'class':'form-select'}), label='Role')

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'flat_number', 'phone', 'is_owner', 'role', 'password1', 'password2')

    def _generate_username(self, base_name):
        base = slugify(base_name) or 'user'
        username = base
        i = 0
        while User.objects.filter(username=username).exists():
            i += 1
            username = f"{base}{i}"
        return username

    def save(self, commit=True):
        first_name = self.cleaned_data.get('first_name') or 'user'
        username = self._generate_username(first_name)
        role = self.cleaned_data.get('role', 'resident')
        user = User(username=username,
                    first_name=first_name,
                    last_name=self.cleaned_data.get('last_name', ''),
                    email=self.cleaned_data.get('email', ''))
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            # assign to chosen group
            from django.contrib.auth.models import Group
            grp, _ = Group.objects.get_or_create(name=role)
            user.groups.add(grp)

            # Create associated profile objects
            if role == 'resident':
                from .models import Resident
                Resident.objects.create(user=user,
                                        flat_number=self.cleaned_data['flat_number'],
                                        phone=self.cleaned_data.get('phone', ''),
                                        is_owner=self.cleaned_data.get('is_owner', False))
            else:
                # Create Staff record for admin/security roles
                from .models import Staff
                Staff.objects.create(user=user, position=role.capitalize())
                if role == 'admin':
                    # allow access to Django admin if desired
                    user.is_staff = True
                    user.save()
        return user


# Password-reset forms
class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))


class VerifyCodeForm(forms.Form):
    code = forms.CharField(max_length=10, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))


class SetNewPasswordForm(forms.Form):
    password1 = forms.CharField(label='New password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if not p1 or not p2:
            raise forms.ValidationError('Please enter the new password twice.')
        if p1 != p2:
            raise forms.ValidationError('The two password fields didn\'t match.')
        return cleaned


class EventForm(forms.ModelForm):
    class Meta:
        model = None
        # set dynamically to avoid circular import issues

    def __init__(self, *args, **kwargs):
        from .models import Event
        self._meta.model = Event
        self.Meta.model = Event
        super().__init__(*args, **kwargs)
        # define fields now
        self.fields['title'] = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-control'}))
        self.fields['event_type'] = forms.ChoiceField(choices=Event.TYPE_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
        self.fields['description'] = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':3, 'class':'form-control'}))
        self.fields['location'] = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control'}))
        self.fields['start_time'] = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type':'datetime-local', 'class':'form-control'}))
        self.fields['end_time'] = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type':'datetime-local', 'class':'form-control'}))
        self.fields['published'] = forms.BooleanField(required=False)

    def save(self, commit=True):
        from .models import Event
        data = {k: self.cleaned_data.get(k) for k in ['title','event_type','description','location','start_time','end_time','published']}
        if self.instance and getattr(self.instance, 'pk', None):
            for k,v in data.items():
                setattr(self.instance, k, v)
            if commit:
                self.instance.save()
            return self.instance
        e = Event(**data)
        if commit:
            e.save()
        return e


class MaintenanceBillForm(forms.Form):
    month_for = forms.CharField(max_length=50, help_text='e.g. 2025-12', widget=forms.TextInput(attrs={'class':'form-control'}))
    amount = forms.DecimalField(max_digits=10, decimal_places=2, widget=forms.NumberInput(attrs={'class':'form-control'}))


class MaintenancePaymentProcessForm(forms.Form):
    METHOD_CHOICES = (('upi','UPI'), ('debit_card','Debit Card'), ('credit_card','Credit Card'))
    method = forms.ChoiceField(choices=METHOD_CHOICES, widget=forms.Select(attrs={'class':'form-select'}))
    reference = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={'class':'form-control'}))


class StaffForm(forms.Form):
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    position = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(max_length=128, required=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Password (optional)')
    password2 = forms.CharField(max_length=128, required=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirm password')

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 or p2:
            if p1 != p2:
                raise forms.ValidationError('Passwords do not match.')
        return cleaned

    def save(self, commit=True):
        from django.utils.text import slugify
        from django.contrib.auth import get_user_model
        from .models import Staff
        import random

        User = get_user_model()
        first = self.cleaned_data.get('first_name') or 'staff'
        last = self.cleaned_data.get('last_name') or ''
        email = self.cleaned_data.get('email') or ''
        position = self.cleaned_data.get('position') or 'Staff'
        phone = self.cleaned_data.get('phone') or ''
        pwd = self.cleaned_data.get('password1')

        base = slugify(first) or 'staff'
        username = base
        i = 0
        while User.objects.filter(username=username).exists():
            i += 1
            username = f"{base}{i}"

        user = User(username=username, first_name=first, last_name=last, email=email)
        if pwd:
            user.set_password(pwd)
            generated = False
        else:
            # generate random temporary password
            tmp = ''.join([str(random.randint(0,9)) for _ in range(8)])
            user.set_password(tmp)
            pwd = tmp
            generated = True
        if commit:
            user.save()
            # assign to a 'staff' group for basic role grouping
            from django.contrib.auth.models import Group
            grp, _ = Group.objects.get_or_create(name='staff')
            user.groups.add(grp)
            # create Staff record
            Staff.objects.create(user=user, position=position, phone=phone)
        return {'user': user, 'password': pwd, 'generated': generated}
