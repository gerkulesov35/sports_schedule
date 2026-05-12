from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from enrollments.models import Enrollment
from enrollments.services import enroll_user
from sections.models import CoachProfile, Hall, SportSection, TrainingSession


class Command(BaseCommand):
    help = 'Создаёт демо-данные для защиты курсового проекта.'

    def handle(self, *args, **options):
        admin = self.create_user('admin', 'admin12345', Profile.Role.ADMIN, 'Администратор', 'Проекта')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        coach1_user = self.create_user('coach1', 'coach12345', Profile.Role.COACH, 'Иван', 'Тренеров')
        coach2_user = self.create_user('coach2', 'coach12345', Profile.Role.COACH, 'Анна', 'Наставникова')
        coach1 = self.create_coach(coach1_user, 'Футбол', 6, 'Тренер по командным видам спорта.')
        coach2 = self.create_coach(coach2_user, 'Плавание и йога', 8, 'Тренер по оздоровительным направлениям.')

        user1 = self.create_user('user1', 'user12345', Profile.Role.USER, 'Мария', 'Участникова')
        self.create_user('user2', 'user12345', Profile.Role.USER, 'Алексей', 'Спортсменов')

        halls = [
            Hall.objects.update_or_create(
                name='Большой зал',
                defaults={'address': 'ул. Спортивная, 1', 'capacity': 30},
            )[0],
            Hall.objects.update_or_create(
                name='Бассейн',
                defaults={'address': 'ул. Водная, 5', 'capacity': 20},
            )[0],
            Hall.objects.update_or_create(
                name='Зал гимнастики',
                defaults={'address': 'пр. Победы, 12', 'capacity': 18},
            )[0],
        ]

        sections = [
            self.create_section('Футбол', coach1, 'Командные тренировки по технике и тактике.', '12-16 лет', SportSection.Level.BEGINNER),
            self.create_section('Мини-футбол', coach1, 'Динамичные тренировки в зале и учебные матчи.', '14+', SportSection.Level.INTERMEDIATE),
            self.create_section('Плавание', coach2, 'Развитие выносливости и правильной техники плавания.', '10-18 лет', SportSection.Level.INTERMEDIATE),
            self.create_section('Йога', coach2, 'Тренировки на гибкость, баланс и восстановление.', '16+', SportSection.Level.BEGINNER),
        ]

        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        sessions = []
        for index, section in enumerate(sections):
            for week in range(2):
                start = now + timedelta(days=index + week * 4 + 1, hours=18)
                session, _ = TrainingSession.objects.update_or_create(
                    section=section,
                    start_time=start,
                    defaults={
                        'coach': section.coach,
                        'hall': halls[index % len(halls)],
                        'end_time': start + timedelta(hours=1, minutes=30),
                        'max_participants': 12 + index,
                        'status': TrainingSession.Status.PLANNED,
                    },
                )
                sessions.append(session)

        for session in sessions[:2]:
            if not Enrollment.objects.filter(user=user1, session=session, status=Enrollment.Status.ACTIVE).exists():
                enroll_user(user1, session)

        self.stdout.write(self.style.SUCCESS(
            'Демо-данные созданы: admin/admin12345, coach1/coach12345, coach2/coach12345, user1/user12345, user2/user12345'
        ))

    def create_user(self, username, password, role, first_name, last_name):
        user, _ = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        user.email = f'{username}@example.com'
        user.set_password(password)
        user.save()
        Profile.objects.update_or_create(
            user=user,
            defaults={'role': role, 'phone': '+7 900 000-00-00'},
        )
        return user

    def create_coach(self, user, specialization, years, bio):
        coach, _ = CoachProfile.objects.update_or_create(
            user=user,
            defaults={'specialization': specialization, 'experience_years': years, 'bio': bio},
        )
        return coach

    def create_section(self, title, coach, description, age_group, level):
        section, _ = SportSection.objects.update_or_create(
            title=title,
            defaults={
                'coach': coach,
                'description': description,
                'age_group': age_group,
                'level': level,
                'is_active': True,
            },
        )
        return section
