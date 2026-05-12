from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from .models import CoachProfile, Hall, SportSection, TrainingSession


class TrainingSessionModelTests(TestCase):
    def test_end_time_must_be_after_start_time(self):
        coach_user = User.objects.create_user(username='coach')
        coach = CoachProfile.objects.create(user=coach_user, specialization='Йога', experience_years=3)
        section = SportSection.objects.create(title='Йога', description='Описание', age_group='16+')
        hall = Hall.objects.create(name='Зал', address='Адрес', capacity=12)
        start = timezone.now() + timedelta(days=1)

        with self.assertRaises(ValidationError):
            TrainingSession.objects.create(
                section=section,
                coach=coach,
                hall=hall,
                start_time=start,
                end_time=start,
                max_participants=10,
            )


class CoachSectionAccessTests(TestCase):
    def setUp(self):
        self.coach_user = User.objects.create_user(username='coach_owner', password='pass12345')
        self.coach_user.profile.role = Profile.Role.COACH
        self.coach_user.profile.save()
        self.coach = CoachProfile.objects.create(user=self.coach_user, specialization='Футбол', experience_years=5)

        self.other_coach_user = User.objects.create_user(username='coach_foreign', password='pass12345')
        self.other_coach_user.profile.role = Profile.Role.COACH
        self.other_coach_user.profile.save()
        self.other_coach = CoachProfile.objects.create(
            user=self.other_coach_user,
            specialization='Плавание',
            experience_years=4,
        )

        self.section = SportSection.objects.create(
            title='Своя секция',
            description='Описание',
            age_group='12+',
            coach=self.coach,
        )
        self.other_section = SportSection.objects.create(
            title='Чужая секция',
            description='Описание',
            age_group='12+',
            coach=self.other_coach,
        )

    def test_coach_can_create_section(self):
        self.client.force_login(self.coach_user)

        response = self.client.post('/coach/sections/create/', {
            'title': 'Новая секция',
            'description': 'Описание новой секции',
            'level': SportSection.Level.BEGINNER,
            'age_group': '10+',
            'is_active': 'on',
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(SportSection.objects.filter(title='Новая секция', coach=self.coach).exists())

    def test_coach_cannot_edit_foreign_section(self):
        self.client.force_login(self.coach_user)

        response = self.client.post(f'/coach/sections/{self.other_section.pk}/edit/', {
            'title': 'Попытка изменить',
            'description': 'Нельзя',
            'level': SportSection.Level.ADVANCED,
            'age_group': '18+',
            'is_active': 'on',
        })

        self.assertEqual(response.status_code, 404)
        self.other_section.refresh_from_db()
        self.assertEqual(self.other_section.title, 'Чужая секция')
