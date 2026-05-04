from django.urls import path

from .views import CancelEnrollmentView

urlpatterns = [
    path('<int:pk>/cancel/', CancelEnrollmentView.as_view(), name='cancel_enrollment'),
]
