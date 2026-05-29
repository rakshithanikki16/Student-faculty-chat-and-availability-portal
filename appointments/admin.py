from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'faculty', 'date_time', 'meeting_mode', 'status', 'created_at')
    list_filter = ('status', 'date_time')
    search_fields = ('student__username', 'faculty__username', 'reason')
