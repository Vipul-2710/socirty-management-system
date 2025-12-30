from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from .models import Resident, Member


class BasicTests(TestCase):
    def setUp(self):
        # Ensure groups exist
        for name in ('resident', 'admin', 'security'):
            Group.objects.get_or_create(name=name)

        # create user with a generated username but set first_name as the login identifier
        User = get_user_model()
        self.user = User.objects.create_user(username='res1_auto', password='pass123', first_name='res1')
        resident_group = Group.objects.get(name='resident')
        self.user.groups.add(resident_group)
        Resident.objects.create(user=self.user, flat_number='A-101')

    def test_home(self):
        c = Client()
        resp = c.get('/')
        self.assertEqual(resp.status_code, 200)

    def test_login(self):
        c = Client()
        resp = c.post('/login/', {'first_name': 'res1', 'password': 'pass123', 'role': 'resident'})
        # should redirect to resident dashboard
        self.assertEqual(resp.status_code, 302)

    def test_login_redirect_when_authenticated(self):
        c = Client()
        # login via credentials
        logged_in = c.login(username='res1_auto', password='pass123')
        self.assertTrue(logged_in)
        # visit login page while authenticated and follow redirects
        resp = c.get(reverse('login'), follow=True)
        # final response should be the home page
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.request['PATH_INFO'], reverse('home'))
        # should display our informative message
        self.assertContains(resp, 'You are already signed in.')
