from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from sections.models import CoachProfile, Hall, SportSection, TrainingSession
from .models import Enrollment
from .services import cancel_enrollment, enroll_user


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

    def test_cannot_cancel_someone_else_enrollment(self):
        other_user = User.objects.create_user(username='other-cancel', password='pass12345')
        enrollment = enroll_user(self.user, self.session)

        with self.assertRaises(ValidationError):
            cancel_enrollment(other_user, enrollment)

    def test_cannot_cancel_inactive_enrollment(self):
        enrollment = enroll_user(self.user, self.session)
        cancel_enrollment(self.user, enrollment)

        with self.assertRaises(ValidationError):
            cancel_enrollment(self.user, enrollment)


class EnrollmentApiAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student_api', password='pass12345')
        self.other_user = User.objects.create_user(username='other_api', password='pass12345')

        coach_user = User.objects.create_user(username='coach_api', password='pass12345')
        coach_user.profile.role = Profile.Role.COACH
        coach_user.profile.save()
        self.coach = CoachProfile.objects.create(user=coach_user, specialization='Футбол', experience_years=5)

        other_coach_user = User.objects.create_user(username='coach_other_api', password='pass12345')
        other_coach_user.profile.role = Profile.Role.COACH
        other_coach_user.profile.save()
        self.other_coach = CoachProfile.objects.create(
            user=other_coach_user,
            specialization='Плавание',
            experience_years=4,
        )

        section = SportSection.objects.create(
            title='Футбол API',
            description='Тестовая секция',
            level=SportSection.Level.BEGINNER,
            age_group='12+',
        )
        hall = Hall.objects.create(name='Зал API', address='Адрес', capacity=10)
        self.session = TrainingSession.objects.create(
            section=section,
            coach=self.coach,
            hall=hall,
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=1),
            max_participants=5,
        )
        self.other_session = TrainingSession.objects.create(
            section=section,
            coach=self.other_coach,
            hall=hall,
            start_time=timezone.now() + timedelta(days=2),
            end_time=timezone.now() + timedelta(days=2, hours=1),
            max_participants=5,
        )
        self.enrollment = Enrollment.objects.create(user=self.user, session=self.session)
        self.other_enrollment = Enrollment.objects.create(user=self.other_user, session=self.other_session)

    def test_user_sees_only_own_enrollments(self):
        self.client.force_login(self.user)

        response = self.client.get('/api/enrollments/')

        self.assertEqual(response.status_code, 200)
        ids = {item['id'] for item in response.json()}
        self.assertIn(self.enrollment.id, ids)
        self.assertNotIn(self.other_enrollment.id, ids)

    def test_coach_sees_only_own_sessions(self):
        self.client.force_login(self.coach.user)

        response = self.client.get('/api/coach/sessions/')

        self.assertEqual(response.status_code, 200)
        ids = {item['id'] for item in response.json()}
        self.assertIn(self.session.id, ids)
        self.assertNotIn(self.other_session.id, ids)
