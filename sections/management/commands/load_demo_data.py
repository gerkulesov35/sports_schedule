from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from sections.models import CoachProfile, Hall, SportSection, TrainingSession


class Command(BaseCommand):
    help = 'Создаёт демо-данные для защиты курсового проекта.'

    def handle(self, *args, **options):
        sections = [
            SportSection.objects.get_or_create(
                title='Футбол',
                defaults={
                    'description': 'Командные тренировки по технике, пасу, игре в защите и мини-матчам.',
                    'level': SportSection.Level.BEGINNER,
                    'age_group': '12-16 лет',
                },
            )[0],
            SportSection.objects.get_or_create(
                title='Плавание',
                defaults={
                    'description': 'Занятия для развития выносливости и правильной техники плавания.',
                    'level': SportSection.Level.INTERMEDIATE,
                    'age_group': '10-18 лет',
                },
            )[0],
            SportSection.objects.get_or_create(
                title='Йога',
                defaults={
                    'description': 'Групповые тренировки на гибкость, баланс и восстановление.',
                    'level': SportSection.Level.BEGINNER,
                    'age_group': '16+',
                },
            )[0],
        ]

        halls = [
            Hall.objects.get_or_create(name='Большой зал', defaults={'address': 'ул. Спортивная, 1', 'capacity': 30})[0],
            Hall.objects.get_or_create(name='Бассейн', defaults={'address': 'ул. Водная, 5', 'capacity': 20})[0],
            Hall.objects.get_or_create(name='Зал гимнастики', defaults={'address': 'пр. Победы, 12', 'capacity': 18})[0],
        ]

        coach_data = [
            ('coach_ivanov', 'Иван', 'Иванов', 'Футбол', 6),
            ('coach_smirnova', 'Анна', 'Смирнова', 'Плавание', 8),
            ('coach_petrov', 'Пётр', 'Петров', 'Йога', 4),
        ]
        coaches = []
        for username, first_name, last_name, specialization, years in coach_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'first_name': first_name, 'last_name': last_name, 'email': f'{username}@example.com'},
            )
            if created:
                user.set_password('demo12345')
                user.save()
            Profile.objects.update_or_create(user=user, defaults={'role': Profile.Role.COACH})
            coach, _ = CoachProfile.objects.get_or_create(
                user=user,
                defaults={
                    'specialization': specialization,
                    'experience_years': years,
                    'bio': f'Тренер по направлению {specialization}.',
                },
            )
            coaches.append(coach)

        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        for index, section in enumerate(sections):
            for week in range(2):
                start = now + timedelta(days=index + week * 3 + 1, hours=18)
                TrainingSession.objects.get_or_create(
                    section=section,
                    coach=coaches[index],
                    hall=halls[index],
                    start_time=start,
                    defaults={
                        'end_time': start + timedelta(hours=1, minutes=30),
                        'max_participants': min(halls[index].capacity, 16 + index * 2),
                        'status': TrainingSession.Status.PLANNED,
                    },
                )

        self.stdout.write(self.style.SUCCESS('Демо-данные созданы. Пароль тренеров: demo12345'))
