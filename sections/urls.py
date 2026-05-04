from django.urls import path

from .views import (
    EnrollSessionView,
    ScheduleListView,
    SportSectionDetailView,
    SportSectionListView,
    TrainingSessionDetailView,
)

urlpatterns = [
    path('', SportSectionListView.as_view(), name='section_list'),
    path('<int:pk>/', SportSectionDetailView.as_view(), name='section_detail'),
    path('schedule/', ScheduleListView.as_view(), name='schedule'),
    path('sessions/<int:pk>/', TrainingSessionDetailView.as_view(), name='session_detail'),
    path('sessions/<int:pk>/enroll/', EnrollSessionView.as_view(), name='session_enroll'),
]
