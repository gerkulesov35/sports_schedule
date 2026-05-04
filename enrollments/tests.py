from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from sections.models import CoachProfile, Hall, SportSection, TrainingSession
from .models import Enrollment
from .services import enroll_user


class EnrollmentServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='pass12345')
        coach_user = User.objects.create_user(username='coach', password='pass12345')
        self.coach = CoachProfile.objects.create(user=coach_user, specialization='Футбол', experience_years=5)
        self.section = SportSection.objects.create(
            title='Футбол',
            description='Тестовая секция',
            level=SportSection.Level.BEGINNER,
            age_group='12+',
        )
        self.hall = Hall.objects.create(name='Зал 1', address='Адрес', capacity=10)
        self.session = TrainingSession.objects.create(
            section=self.section,
            coach=self.coach,
            hall=self.hall,
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=1),
            max_participants=1,
        )

    def test_user_can_enroll_once(self):
        enrollment = enroll_user(self.user, self.session)
        self.assertEqual(enrollment.status, Enrollment.Status.ACTIVE)

        with self.assertRaises(ValidationError):
            enroll_user(self.user, self.session)

    def test_cannot_enroll_when_session_is_full(self):
        other_user = User.objects.create_user(username='other', password='pass12345')
        enroll_user(other_user, self.session)

        with self.assertRaises(ValidationError):
            enroll_user(self.user, self.session)

    def test_cannot_enroll_to_cancelled_session(self):
        self.session.status = TrainingSession.Status.CANCELLED
        self.session.save()

        with self.assertRaises(ValidationError):
            enroll_user(self.user, self.session)

    def test_cannot_enroll_to_past_session(self):
        past_session = TrainingSession.objects.create(
            section=self.section,
            coach=self.coach,
            hall=self.hall,
            start_time=timezone.now() - timedelta(days=1),
            end_time=timezone.now() - timedelta(days=1, hours=-1),
            max_participants=10,
        )

        with self.assertRaises(ValidationError):
            enroll_user(self.user, past_session)
