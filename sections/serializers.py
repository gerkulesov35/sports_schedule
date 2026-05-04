from rest_framework import serializers

from .models import CoachProfile, Hall, SportSection, TrainingSession


class CoachProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='__str__', read_only=True)

    class Meta:
        model = CoachProfile
        fields = ('id', 'full_name', 'specialization', 'experience_years', 'bio')


class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = ('id', 'name', 'address', 'capacity')


class SportSectionSerializer(serializers.ModelSerializer):
    level_display = serializers.CharField(source='get_level_display', read_only=True)

    class Meta:
        model = SportSection
        fields = ('id', 'title', 'description', 'level', 'level_display', 'age_group', 'is_active', 'created_at')


class TrainingSessionSerializer(serializers.ModelSerializer):
    section = SportSectionSerializer(read_only=True)
    coach = CoachProfileSerializer(read_only=True)
    hall = HallSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    free_places = serializers.IntegerField(read_only=True)

    class Meta:
        model = TrainingSession
        fields = (
            'id', 'section', 'coach', 'hall', 'start_time', 'end_time',
            'max_participants', 'free_places', 'status', 'status_display', 'created_at',
        )
