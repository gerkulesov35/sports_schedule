from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import DashboardView, MeView, RoleLoginView, SignUpView, about_view, home_view
from enrollments.views import EnrollmentViewSet
from sections.views import (
    CoachDashboardView,
    CoachSectionCreateView,
    CoachSectionListView,
    CoachSectionUpdateView,
    CoachSessionCreateView,
    CoachSessionListView,
    CoachSessionParticipantsView,
    CoachSessionStatusView,
    CoachSessionUpdateView,
    CoachSessionViewSet,
    EnrollSessionView,
    ScheduleListView,
    SportSectionViewSet,
    TrainingSessionDetailView,
    TrainingSessionViewSet,
)

router = DefaultRouter()
router.register('sections', SportSectionViewSet, basename='api-sections')
router.register('sessions', TrainingSessionViewSet, basename='api-sessions')
router.register('enrollments', EnrollmentViewSet, basename='api-enrollments')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('accounts/login/', RoleLoginView.as_view(), name='login'),
    path('accounts/register/', SignUpView.as_view(), name='register'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('register/', SignUpView.as_view(), name='register'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('sections/', include('sections.urls')),
    path('schedule/', ScheduleListView.as_view(), name='schedule'),
    path('sessions/<int:pk>/', TrainingSessionDetailView.as_view(), name='session_detail'),
    path('sessions/<int:pk>/enroll/', EnrollSessionView.as_view(), name='session_enroll'),
    path('coach/', CoachDashboardView.as_view(), name='coach_dashboard'),
    path('coach/sections/', CoachSectionListView.as_view(), name='coach_section_list'),
    path('coach/sections/create/', CoachSectionCreateView.as_view(), name='coach_section_create'),
    path('coach/sections/<int:pk>/edit/', CoachSectionUpdateView.as_view(), name='coach_section_edit'),
    path('coach/sessions/', CoachSessionListView.as_view(), name='coach_session_list'),
    path('coach/sessions/create/', CoachSessionCreateView.as_view(), name='coach_session_create'),
    path('coach/sessions/<int:pk>/edit/', CoachSessionUpdateView.as_view(), name='coach_session_edit'),
    path('coach/sessions/<int:pk>/participants/', CoachSessionParticipantsView.as_view(), name='coach_session_participants'),
    path(
        'coach/sessions/<int:pk>/cancel/',
        CoachSessionStatusView.as_view(status='cancelled', message='Занятие отменено.'),
        name='coach_session_cancel',
    ),
    path(
        'coach/sessions/<int:pk>/complete/',
        CoachSessionStatusView.as_view(status='completed', message='Занятие завершено.'),
        name='coach_session_complete',
    ),
    path('enrollments/', include('enrollments.urls')),
    path('api/', include(router.urls)),
    path('api/me/', MeView.as_view(), name='api-me'),
    path('api/coach/sessions/', CoachSessionViewSet.as_view({'get': 'list'}), name='api-coach-sessions'),
]
