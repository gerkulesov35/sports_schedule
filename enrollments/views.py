from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from accounts.models import Profile
from .models import Enrollment
from .serializers import EnrollmentSerializer
from .services import cancel_enrollment


class CancelEnrollmentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        enrollment = get_object_or_404(Enrollment, pk=pk)
        try:
            cancel_enrollment(request.user, enrollment)
            messages.success(request, 'Запись отменена.')
        except ValidationError as exc:
            messages.error(request, exc.messages[0] if hasattr(exc, 'messages') else str(exc))
        return redirect(request.POST.get('next') or 'dashboard')


class EnrollmentViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        role = getattr(getattr(user, 'profile', None), 'role', None)
        queryset = Enrollment.objects.select_related('session__section', 'session__hall', 'session__coach__user')
        if user.is_staff or role == Profile.Role.ADMIN:
            return queryset
        if role == Profile.Role.COACH and hasattr(user, 'coach_profile'):
            return queryset.filter(session__coach=user.coach_profile)
        return queryset.filter(user=user)

    def perform_create(self, serializer):
        role = getattr(getattr(self.request.user, 'profile', None), 'role', None)
        if role != Profile.Role.USER:
            raise PermissionDenied('Создавать записи может только участник.')
        serializer.save()

    def perform_update(self, serializer):
        enrollment = self.get_object()
        status = serializer.validated_data.get('status')
        if status == Enrollment.Status.CANCELLED:
            cancel_enrollment(self.request.user, enrollment)
        else:
            serializer.save()
