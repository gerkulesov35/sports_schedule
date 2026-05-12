from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from enrollments.models import Enrollment
from sections.models import SportSection, TrainingSession
from .forms import SignUpForm
from .models import Profile


def role_redirect_url(user):
    if user.is_superuser or getattr(getattr(user, 'profile', None), 'role', None) == Profile.Role.ADMIN:
        return '/admin/'
    if getattr(getattr(user, 'profile', None), 'role', None) == Profile.Role.COACH:
        return '/coach/'
    return '/dashboard/'


def home_view(request):
    context = {
        'sections_count': SportSection.objects.filter(is_active=True).count(),
        'sessions_count': TrainingSession.objects.filter(status=TrainingSession.Status.PLANNED).count(),
        'latest_sections': SportSection.objects.filter(is_active=True)[:3],
    }
    return render(request, 'home.html', context)


def about_view(request):
    return render(request, 'about.html')


class SignUpView(FormView):
    template_name = 'accounts/register.html'
    form_class = SignUpForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        self.success_url = role_redirect_url(user)
        return super().form_valid(form)


class RoleLoginView(LoginView):
    template_name = 'registration/login.html'

    def get_success_url(self):
        return role_redirect_url(self.request.user)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        role = getattr(getattr(request.user, 'profile', None), 'role', None)
        if request.user.is_superuser or role == Profile.Role.ADMIN:
            return redirect('/admin/')
        if role == Profile.Role.COACH:
            return redirect('coach_dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_template_names(self):
        profile = getattr(self.request.user, 'profile', None)
        if profile and profile.role == Profile.Role.COACH and hasattr(self.request.user, 'coach_profile'):
            return ['accounts/coach_dashboard.html']
        return [self.template_name]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if hasattr(user, 'coach_profile'):
            sessions = TrainingSession.objects.filter(coach=user.coach_profile).select_related('section', 'hall')
            context['coach_sessions'] = sessions
        context['enrollments'] = Enrollment.objects.filter(user=user).select_related(
            'session__section', 'session__hall', 'session__coach__user'
        )
        return context


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        return Response({
            'id': request.user.id,
            'username': request.user.username,
            'full_name': request.user.get_full_name(),
            'email': request.user.email,
            'role': profile.role if profile else Profile.Role.USER,
        })
