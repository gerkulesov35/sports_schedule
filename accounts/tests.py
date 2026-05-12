from django.contrib.auth.models import User
from django.test import TestCase

from sections.models import CoachProfile
from .models import Profile


class RegistrationRoleTests(TestCase):
    def test_user_registration_creates_user_profile(self):
        response = self.client.post('/accounts/register/', {
            'username': 'new_user',
            'email': 'new_user@example.com',
            'phone': '+7 900 111-11-11',
            'role': Profile.Role.USER,
            'password1': 'StrongPass12345',
            'password2': 'StrongPass12345',
        })

        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='new_user')
        self.assertEqual(user.profile.role, Profile.Role.USER)
        self.assertFalse(hasattr(user, 'coach_profile'))

    def test_coach_registration_creates_profile_and_coach_profile(self):
        response = self.client.post('/accounts/register/', {
            'username': 'new_coach',
            'email': 'new_coach@example.com',
            'phone': '+7 900 222-22-22',
            'role': Profile.Role.COACH,
            'specialization': 'Баскетбол',
            'experience_years': 3,
            'bio': 'Тренер учебной группы.',
            'password1': 'StrongPass12345',
            'password2': 'StrongPass12345',
        })

        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='new_coach')
        self.assertEqual(user.profile.role, Profile.Role.COACH)
        self.assertTrue(CoachProfile.objects.filter(user=user, specialization='Баскетбол').exists())
