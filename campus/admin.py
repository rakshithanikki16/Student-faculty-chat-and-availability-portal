from django.contrib import admin

from .models import ActivityLog, Announcement, FacultyAvailability, IssueReport, LeaveRequest, Notification, TimetableEntry


@admin.register(FacultyAvailability)
class FacultyAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('faculty', 'manual_status', 'auto_status', 'auto_reply_enabled', 'last_updated')
    list_filter = ('manual_status', 'auto_status', 'auto_reply_enabled')


@admin.register(TimetableEntry)
class TimetableEntryAdmin(admin.ModelAdmin):
    list_display = ('faculty', 'weekday', 'start_time', 'end_time', 'subject', 'room', 'is_active')
    list_filter = ('weekday', 'is_active')
    search_fields = ('faculty__username', 'subject', 'room')


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('faculty', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('faculty__username', 'reason')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'audience', 'created_by', 'is_active', 'created_at')
    list_filter = ('audience', 'is_active')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'title', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read')
    search_fields = ('recipient__username', 'title', 'body')


@admin.register(IssueReport)
class IssueReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'reporter', 'category', 'status', 'created_at')
    list_filter = ('category', 'status')


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'user', 'created_at')
    search_fields = ('action', 'user__username')
