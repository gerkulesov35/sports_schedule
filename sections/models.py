from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class SportSection(models.Model):
    class Level(models.TextChoices):
        BEGINNER = 'beginner', 'Начальный'
        INTERMEDIATE = 'intermediate', 'Средний'
        ADVANCED = 'advanced', 'Продвинутый'

    title = models.CharField(max_length=120)
    description = models.TextField()
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.BEGINNER)
    age_group = models.CharField(max_length=50)
    coach = models.ForeignKey(
        'CoachProfile',
        on_delete=models.SET_NULL,
        related_name='sections',
        null=True,
        blank=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Спортивная секция'
        verbose_name_plural = 'Спортивные секции'
        ordering = ('title',)

    def __str__(self):
        return self.title


class CoachProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coach_profile')
    bio = models.TextField(blank=True)
    specialization = models.CharField(max_length=120)
    experience_years = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Тренер'
        verbose_name_plural = 'Тренеры'
        ordering = ('user__last_name', 'user__first_name', 'user__username')

    def __str__(self):
        full_name = self.user.get_full_name()
        return full_name or self.user.username


class Hall(models.Model):
    name = models.CharField(max_length=120)
    address = models.CharField(max_length=255)
    capacity = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Зал'
        verbose_name_plural = 'Залы'
        ordering = ('name',)

    def __str__(self):
        return self.name


class TrainingSession(models.Model):
    class Status(models.TextChoices):
        PLANNED = 'planned', 'Запланировано'
        CANCELLED = 'cancelled', 'Отменено'
        COMPLETED = 'completed', 'Завершено'

    section = models.ForeignKey(SportSection, on_delete=models.CASCADE, related_name='sessions')
    coach = models.ForeignKey(CoachProfile, on_delete=models.CASCADE, related_name='sessions')
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name='sessions')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    max_participants = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Занятие'
        verbose_name_plural = 'Расписание занятий'
        ordering = ('start_time',)

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError({'end_time': 'Время окончания должно быть позже времени начала.'})
        if self.max_participants <= 0:
            raise ValidationError({'max_participants': 'Количество участников должно быть больше нуля.'})
        if self.section_id and self.coach_id and self.section.coach_id and self.section.coach_id != self.coach_id:
            raise ValidationError({'section': 'Тренер может создать занятие только для своей секции.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def active_enrollments_count(self):
        return self.enrollments.filter(status='active').count()

    @property
    def free_places(self):
        return max(self.max_participants - self.active_enrollments_count, 0)

    def __str__(self):
        return f'{self.section.title} — {self.start_time:%d.%m.%Y %H:%M}'
