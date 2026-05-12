from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied as ApiPermissionDenied
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated

from accounts.models import Profile
from enrollments.models import Enrollment
from enrollments.services import enroll_user
from .forms import SportSectionForm, TrainingSessionForm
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
        user = self.request.user
        if self.request.user.is_authenticated:
            context['my_enrollment'] = Enrollment.objects.filter(
                user=user,
                session=self.object,
                status=Enrollment.Status.ACTIVE,
            ).first()
        role = getattr(getattr(user, 'profile', None), 'role', None)
        can_view_participants = (
            user.is_authenticated
            and (
                user.is_staff
                or role == Profile.Role.ADMIN
                or (hasattr(user, 'coach_profile') and self.object.coach_id == user.coach_profile.id)
            )
        )
        context['can_view_participants'] = can_view_participants
        if can_view_participants:
            context['participants'] = self.object.enrollments.filter(
                status=Enrollment.Status.ACTIVE,
            ).select_related('user')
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


class CoachRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        role = getattr(getattr(request.user, 'profile', None), 'role', None)
        if not request.user.is_staff and role != Profile.Role.COACH:
            raise PermissionDenied('Эта страница доступна только тренеру.')
        if role == Profile.Role.COACH and not hasattr(request.user, 'coach_profile'):
            raise PermissionDenied('Для тренера не создан профиль CoachProfile.')
        return super().dispatch(request, *args, **kwargs)

    def get_coach(self):
        return self.request.user.coach_profile


class CoachDashboardView(CoachRequiredMixin, TemplateView):
    template_name = 'sections/coach_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        coach = self.get_coach()
        sessions = TrainingSession.objects.filter(coach=coach).select_related('section', 'hall')
        context['sections'] = SportSection.objects.filter(coach=coach)
        context['sessions'] = sessions.order_by('start_time')[:5]
        context['planned_count'] = sessions.filter(status=TrainingSession.Status.PLANNED).count()
        context['participants_count'] = Enrollment.objects.filter(
            session__coach=coach,
            status=Enrollment.Status.ACTIVE,
        ).count()
        return context


class CoachSectionListView(CoachRequiredMixin, ListView):
    template_name = 'sections/coach_section_list.html'
    context_object_name = 'sections'

    def get_queryset(self):
        return SportSection.objects.filter(coach=self.get_coach())


class CoachSectionCreateView(CoachRequiredMixin, CreateView):
    form_class = SportSectionForm
    template_name = 'sections/coach_section_form.html'
    success_url = reverse_lazy('coach_section_list')

    def form_valid(self, form):
        form.instance.coach = self.get_coach()
        messages.success(self.request, 'Секция создана.')
        return super().form_valid(form)


class CoachSectionUpdateView(CoachRequiredMixin, UpdateView):
    form_class = SportSectionForm
    template_name = 'sections/coach_section_form.html'
    success_url = reverse_lazy('coach_section_list')

    def get_queryset(self):
        return SportSection.objects.filter(coach=self.get_coach())

    def form_valid(self, form):
        messages.success(self.request, 'Секция обновлена.')
        return super().form_valid(form)


class CoachSessionListView(CoachRequiredMixin, ListView):
    template_name = 'sections/coach_session_list.html'
    context_object_name = 'sessions'

    def get_queryset(self):
        return TrainingSession.objects.filter(coach=self.get_coach()).select_related('section', 'hall')


class CoachSessionCreateView(CoachRequiredMixin, CreateView):
    form_class = TrainingSessionForm
    template_name = 'sections/coach_session_form.html'
    success_url = reverse_lazy('coach_session_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['coach'] = self.get_coach()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Занятие создано.')
        return super().form_valid(form)


class CoachSessionUpdateView(CoachRequiredMixin, UpdateView):
    form_class = TrainingSessionForm
    template_name = 'sections/coach_session_form.html'
    success_url = reverse_lazy('coach_session_list')

    def get_queryset(self):
        return TrainingSession.objects.filter(coach=self.get_coach()).select_related('section', 'hall')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['coach'] = self.get_coach()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Занятие обновлено.')
        return super().form_valid(form)


class CoachSessionParticipantsView(CoachRequiredMixin, DetailView):
    template_name = 'sections/coach_session_participants.html'
    context_object_name = 'session'

    def get_queryset(self):
        return TrainingSession.objects.filter(coach=self.get_coach()).select_related('section', 'hall')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['participants'] = self.object.enrollments.filter(
            status=Enrollment.Status.ACTIVE,
        ).select_related('user')
        return context


class CoachSessionStatusView(CoachRequiredMixin, View):
    status = None
    message = ''

    def post(self, request, pk):
        session = get_object_or_404(TrainingSession, pk=pk, coach=self.get_coach())
        session.status = self.status
        session.save(update_fields=['status'])
        messages.success(request, self.message)
        return redirect('coach_session_list')


class CoachOrAdminWritePermission(BasePermission):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if not request.user.is_authenticated:
            return False
        role = getattr(getattr(request.user, 'profile', None), 'role', None)
        return request.user.is_staff or role in (Profile.Role.COACH, Profile.Role.ADMIN)


class SportSectionViewSet(viewsets.ModelViewSet):
    queryset = SportSection.objects.filter(is_active=True)
    serializer_class = SportSectionSerializer
    permission_classes = [CoachOrAdminWritePermission]

    def get_queryset(self):
        queryset = SportSection.objects.filter(is_active=True)
        if self.request.method in ('PUT', 'PATCH', 'DELETE') and hasattr(self.request.user, 'coach_profile'):
            return queryset.filter(coach=self.request.user.coach_profile)
        return queryset

    def perform_create(self, serializer):
        user = self.request.user
        if user.is_staff or getattr(getattr(user, 'profile', None), 'role', None) == Profile.Role.ADMIN:
            serializer.save()
            return
        serializer.save(coach=user.coach_profile)


class TrainingSessionViewSet(viewsets.ModelViewSet):
    queryset = TrainingSession.objects.select_related('section', 'coach__user', 'hall')
    serializer_class = TrainingSessionSerializer
    permission_classes = [CoachOrAdminWritePermission]

    def get_queryset(self):
        queryset = TrainingSession.objects.select_related('section', 'coach__user', 'hall')
        if self.request.method in ('PUT', 'PATCH', 'DELETE') and hasattr(self.request.user, 'coach_profile'):
            return queryset.filter(coach=self.request.user.coach_profile)
        return queryset

    def perform_create(self, serializer):
        user = self.request.user
        section = serializer.validated_data['section']
        if user.is_staff or getattr(getattr(user, 'profile', None), 'role', None) == Profile.Role.ADMIN:
            coach = section.coach or serializer.validated_data.get('coach')
            if coach is None:
                raise ApiPermissionDenied('Для занятия нужен тренер.')
            serializer.save(coach=coach)
            return
        if section.coach_id != user.coach_profile.id:
            raise ApiPermissionDenied('Нельзя создать занятие для чужой секции.')
        serializer.save(coach=user.coach_profile)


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
