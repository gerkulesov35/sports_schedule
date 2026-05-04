from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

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
