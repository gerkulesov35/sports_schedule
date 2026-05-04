from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import DetailView, ListView
from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from accounts.models import Profile
from enrollments.models import Enrollment
from enrollments.services import enroll_user
from .models import SportSection, TrainingSession
from .serializers import SportSectionSerializer, TrainingSessionSerializer


class SportSectionListView(ListView):
    model = SportSection
    template_name = 'sections/section_list.html'
    context_object_name = 'sections'
    paginate_by = 9

    def get_queryset(self):
        return SportSection.objects.filter(is_active=True)


class SportSectionDetailView(DetailView):
    model = SportSection
    template_name = 'sections/section_detail.html'
    context_object_name = 'section'

    def get_queryset(self):
        return SportSection.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sessions'] = self.object.sessions.select_related('coach__user', 'hall')
        return context


class ScheduleListView(ListView):
    model = TrainingSession
    template_name = 'sections/schedule.html'
    context_object_name = 'sessions'

    def get_queryset(self):
        return TrainingSession.objects.select_related('section', 'coach__user', 'hall').order_by('start_time')


class TrainingSessionDetailView(DetailView):
    model = TrainingSession
    template_name = 'sections/session_detail.html'
    context_object_name = 'session'

    def get_queryset(self):
        return TrainingSession.objects.select_related('section', 'coach__user', 'hall')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['my_enrollment'] = Enrollment.objects.filter(
                user=self.request.user,
                session=self.object,
                status=Enrollment.Status.ACTIVE,
            ).first()
        context['participants'] = self.object.enrollments.filter(status=Enrollment.Status.ACTIVE).select_related('user')
        return context


class EnrollSessionView(LoginRequiredMixin, DetailView):
    model = TrainingSession

    def post(self, request, *args, **kwargs):
        session = self.get_object()
        try:
            enroll_user(request.user, session)
            messages.success(request, 'Вы записались на занятие.')
        except ValidationError as exc:
            messages.error(request, exc.messages[0] if hasattr(exc, 'messages') else str(exc))
        return redirect('session_detail', pk=session.pk)


class SportSectionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SportSection.objects.filter(is_active=True)
    serializer_class = SportSectionSerializer
    permission_classes = [AllowAny]


class TrainingSessionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TrainingSession.objects.select_related('section', 'coach__user', 'hall')
    serializer_class = TrainingSessionSerializer
    permission_classes = [AllowAny]


class CoachSessionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TrainingSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(getattr(user, 'profile', None), 'role', None) == Profile.Role.ADMIN:
            return TrainingSession.objects.select_related('section', 'coach__user', 'hall')
        if hasattr(user, 'coach_profile'):
            return TrainingSession.objects.filter(coach=user.coach_profile).select_related('section', 'coach__user', 'hall')
        return TrainingSession.objects.none()
