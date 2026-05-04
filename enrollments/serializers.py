from rest_framework import serializers

from sections.models import TrainingSession
from sections.serializers import TrainingSessionSerializer
from .models import Enrollment
from .services import enroll_user


class EnrollmentSerializer(serializers.ModelSerializer):
    session = TrainingSessionSerializer(read_only=True)
    session_id = serializers.PrimaryKeyRelatedField(
        queryset=TrainingSession.objects.all(),
        source='session',
        write_only=True,
    )
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Enrollment
        fields = ('id', 'session', 'session_id', 'status', 'status_display', 'created_at')
        read_only_fields = ('created_at',)

    def create(self, validated_data):
        request = self.context['request']
        return enroll_user(request.user, validated_data['session'])
