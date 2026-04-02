from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Organization, UserProfile

class TeamManagementTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.org = Organization.objects.create(name="Salon Test")
        
        # Admin user
        self.admin_user = User.objects.create_user(username='admin_user', password='password123')
        self.admin_profile = UserProfile.objects.create(user=self.admin_user, organization=self.org, role='admin')
        
        # Employee user
        self.employee_user = User.objects.create_user(username='employee_user', password='password123')
        self.employee_profile = UserProfile.objects.create(user=self.employee_user, organization=self.org, role='employee')

    def test_admin_can_access_team_list(self):
        self.client.login(username='admin_user', password='password123')
        response = self.client.get(reverse('team_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Membres de l'équipe")
        self.assertContains(response, "admin_user")
        self.assertContains(response, "employee_user")

    def test_employee_cannot_access_team_list(self):
        self.client.login(username='employee_user', password='password123')
        response = self.client.get(reverse('team_list'))
        # AdminRequiredMixin uses UserPassesTestMixin which redirects to login or returns 403
        # Depending on how it's configured. By default, it might return 403 if authenticated but failed test.
        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_team_member(self):
        self.client.login(username='admin_user', password='password123')
        data = {
            'username': 'new_groomer',
            'first_name': 'New',
            'last_name': 'Groomer',
            'email': 'new@example.com',
            'password': 'password456',
            'role': 'employee',
            'phone': '0102030405'
        }
        response = self.client.post(reverse('team_create'), data)
        self.assertEqual(response.status_code, 302) # Redirect to team_list
        self.assertTrue(User.objects.filter(username='new_groomer').exists())
        new_user = User.objects.get(username='new_groomer')
        self.assertEqual(new_user.profile.organization, self.org)
        self.assertEqual(new_user.profile.role, 'employee')

    def test_admin_can_delete_team_member(self):
        self.client.login(username='admin_user', password='password123')
        response = self.client.post(reverse('team_delete', args=[self.employee_user.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(username='employee_user').exists())
