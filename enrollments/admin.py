from django.contrib import admin

from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'session', 'status', 'created_at')
    search_fields = ('user__username', 'session__section__title')
    list_filter = ('status', 'created_at', 'session__section')
    ordering = ('-created_at',)
