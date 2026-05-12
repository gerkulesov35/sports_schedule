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
    coach_name = serializers.SerializerMethodField()

    class Meta:
        model = SportSection
        fields = (
            'id', 'title', 'description', 'level', 'level_display',
            'age_group', 'coach', 'coach_name', 'is_active', 'created_at',
        )
        read_only_fields = ('coach',)

    def get_coach_name(self, obj):
        return str(obj.coach) if obj.coach else ''


class TrainingSessionSerializer(serializers.ModelSerializer):
    section = SportSectionSerializer(read_only=True)
    section_id = serializers.PrimaryKeyRelatedField(
        queryset=SportSection.objects.all(),
        source='section',
        write_only=True,
    )
    coach = CoachProfileSerializer(read_only=True)
    hall = HallSerializer(read_only=True)
    hall_id = serializers.PrimaryKeyRelatedField(
        queryset=Hall.objects.all(),
        source='hall',
        write_only=True,
    )
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    free_places = serializers.IntegerField(read_only=True)

    class Meta:
        model = TrainingSession
        fields = (
            'id', 'section', 'section_id', 'coach', 'hall', 'hall_id', 'start_time', 'end_time',
            'max_participants', 'free_places', 'status', 'status_display', 'created_at',
        )
        read_only_fields = ('coach',)
