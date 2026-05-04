from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import DashboardView, MeView, SignUpView, about_view, home_view
from enrollments.views import EnrollmentViewSet
from sections.views import CoachSessionViewSet, SportSectionViewSet, TrainingSessionViewSet

router = DefaultRouter()
router.register('sections', SportSectionViewSet, basename='api-sections')
router.register('sessions', TrainingSessionViewSet, basename='api-sessions')
router.register('enrollments', EnrollmentViewSet, basename='api-enrollments')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('register/', SignUpView.as_view(), name='register'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('sections/', include('sections.urls')),
    path('enrollments/', include('enrollments.urls')),
    path('api/', include(router.urls)),
    path('api/me/', MeView.as_view(), name='api-me'),
    path('api/coach/sessions/', CoachSessionViewSet.as_view({'get': 'list'}), name='api-coach-sessions'),
]
