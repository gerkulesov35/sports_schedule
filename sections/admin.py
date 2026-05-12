from django.contrib import admin

from .models import CoachProfile, Hall, SportSection, TrainingSession


@admin.register(SportSection)
class SportSectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'coach', 'level', 'age_group', 'is_active', 'created_at')
    search_fields = ('title', 'description', 'age_group', 'coach__user__username')
    list_filter = ('level', 'coach', 'is_active', 'created_at')
    ordering = ('title',)


@admin.register(CoachProfile)
class CoachProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'experience_years')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'specialization')
    list_filter = ('specialization',)
    ordering = ('user__last_name', 'user__first_name')


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'capacity')
    search_fields = ('name', 'address')
    list_filter = ('capacity',)
    ordering = ('name',)


@admin.register(TrainingSession)
class TrainingSessionAdmin(admin.ModelAdmin):
    list_display = ('section', 'coach', 'hall', 'start_time', 'end_time', 'status', 'max_participants')
    search_fields = ('section__title', 'coach__user__username', 'hall__name')
    list_filter = ('status', 'section', 'hall', 'start_time')
    ordering = ('start_time',)
