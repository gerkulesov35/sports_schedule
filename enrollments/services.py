from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Enrollment
from sections.models import TrainingSession


def enroll_user(user, session):
    if not user.is_authenticated:
        raise ValidationError('Для записи нужно войти в систему.')
    if getattr(getattr(user, 'profile', None), 'role', None) != 'USER':
        raise ValidationError('Записываться на занятия может только участник.')
    if session.status != TrainingSession.Status.PLANNED:
        raise ValidationError('Записаться можно только на запланированное занятие.')
    if session.start_time <= timezone.now():
        raise ValidationError('Нельзя записаться на занятие в прошлом.')
    if session.active_enrollments_count >= session.max_participants:
        raise ValidationError('Свободных мест на занятии нет.')

    try:
        with transaction.atomic():
            enrollment, created = Enrollment.objects.get_or_create(
                user=user,
                session=session,
                defaults={'status': Enrollment.Status.ACTIVE},
            )
            if not created and enrollment.status == Enrollment.Status.ACTIVE:
                raise ValidationError('Вы уже записаны на это занятие.')
            if not created and enrollment.status == Enrollment.Status.CANCELLED:
                enrollment.status = Enrollment.Status.ACTIVE
                enrollment.save(update_fields=['status'])
            return enrollment
    except IntegrityError as exc:
        raise ValidationError('Вы уже записаны на это занятие.') from exc


def cancel_enrollment(user, enrollment):
    if enrollment.user_id != user.id:
        raise ValidationError('Можно отменять только свои записи.')
    if enrollment.status != Enrollment.Status.ACTIVE:
        raise ValidationError('Можно отменить только активную запись.')
    enrollment.status = Enrollment.Status.CANCELLED
    enrollment.save(update_fields=['status'])
    return enrollment
