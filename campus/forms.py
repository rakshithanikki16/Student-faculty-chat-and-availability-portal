from django import forms
from django.core.exceptions import ValidationError

from .holidays import get_leave_date_blockers
from .models import Announcement, FacultyAvailability, IssueReport, LeaveRequest, TimetableEntry


class FacultyAvailabilityForm(forms.ModelForm):
    class Meta:
        model = FacultyAvailability
        fields = ['manual_status', 'auto_reply_enabled', 'auto_reply_text']


class TimetableEntryForm(forms.ModelForm):
    class Meta:
        model = TimetableEntry
        fields = ['weekday', 'start_time', 'end_time', 'subject', 'room']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['start_date', 'end_date', 'reason']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'reason': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        reason = (cleaned_data.get('reason') or '').strip()

        if not start_date or not end_date or not reason:
            raise ValidationError('Please fill all required fields.')

        if start_date > end_date:
            raise ValidationError('From Date cannot be later than To Date.')

        blockers = get_leave_date_blockers(start_date, end_date)
        if blockers:
            messages = []
            for blocker in blockers:
                label = blocker['date'].strftime('%d %b %Y')
                messages.append(f"{blocker['message']} ({label} - {blocker['name']})")
            raise ValidationError(messages)

        return cleaned_data


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'body', 'audience', 'is_active']
        widgets = {'body': forms.Textarea(attrs={'rows': 4})}


class IssueReportForm(forms.ModelForm):
    class Meta:
        model = IssueReport
        fields = ['category', 'title', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}
