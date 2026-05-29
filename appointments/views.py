from django import forms
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta

from campus.utils import get_faculty_status_snapshot
from campus.models import ActivityLog, LeaveRequest, Notification
from users.decorators import role_required
from users.models import User

from .models import Appointment


def _normalize_candidate(moment):
    if timezone.is_naive(moment):
        moment = timezone.make_aware(moment, timezone.get_current_timezone())
    return timezone.localtime(moment).replace(second=0, microsecond=0)


def _next_slot_suggestions(faculty, limit=6):
    now = timezone.localtime(timezone.now()).replace(second=0, microsecond=0)
    start = (now + timedelta(hours=1)).replace(minute=0)
    suggestions = []
    booked_slots = set(
        Appointment.objects.filter(
            faculty=faculty,
            date_time__gte=now,
            status__in=['pending', 'accepted'],
        ).values_list('date_time', flat=True)
    )
    booked_slots = {
        timezone.localtime(slot).replace(second=0, microsecond=0)
        for slot in booked_slots
    }

    for day_offset in range(0, 14):
        base_date = (start + timedelta(days=day_offset)).date()
        for hour in range(9, 17):
            candidate = timezone.make_aware(
                datetime.combine(base_date, datetime.min.time().replace(hour=hour)),
                timezone.get_current_timezone(),
            )
            candidate = _normalize_candidate(candidate)
            if candidate <= now or candidate in booked_slots:
                continue

            snapshot = get_faculty_status_snapshot(
                faculty,
                when=candidate,
                include_manual_override=False,
            )
            if snapshot['status_key'] != 'available':
                continue

            suggestions.append(
                {
                    'value': candidate.strftime('%Y-%m-%dT%H:%M'),
                    'label': candidate.strftime('%d %b %Y, %I:%M %p'),
                }
            )
            if len(suggestions) >= limit:
                return suggestions

    return suggestions


class AppointmentRequestForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['date_time', 'reason']
        widgets = {
            'date_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'reason': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_date_time(self):
        value = self.cleaned_data['date_time']
        if value <= timezone.now():
            raise forms.ValidationError('Please choose a future date and time.')
        return value


@role_required('student')
def request_appointment(request, faculty_id):
    faculty = get_object_or_404(User, id=faculty_id, role='faculty', is_active=True)
    initial = {}
    selected_slot = (request.GET.get('slot') or '').strip()
    if selected_slot:
        initial['date_time'] = selected_slot
    form = AppointmentRequestForm(request.POST or None, initial=initial)
    faculty_status_snapshot = get_faculty_status_snapshot(faculty)
    suggested_slots = _next_slot_suggestions(faculty)

    if request.method == 'POST' and form.is_valid():
        appointment = form.save(commit=False)
        appointment.student = request.user
        appointment.faculty = faculty

        active_leave = LeaveRequest.objects.filter(
            faculty=faculty,
            status='approved',
            start_date__lte=appointment.date_time.date(),
            end_date__gte=appointment.date_time.date(),
        ).exists()
        if active_leave:
            form.add_error('date_time', 'Faculty is on approved leave for that date.')
        else:
            requested_snapshot = get_faculty_status_snapshot(
                faculty,
                when=appointment.date_time,
                include_manual_override=False,
            )
            if requested_snapshot['status_key'] == 'in_class':
                form.add_error('date_time', f"Faculty is in class then: {requested_snapshot['reason']}.")
            else:
                conflict_exists = Appointment.objects.filter(
                    faculty=faculty,
                    date_time=appointment.date_time,
                    status__in=['pending', 'accepted'],
                ).exists()
                if conflict_exists:
                    form.add_error('date_time', 'This faculty member already has an appointment in that slot.')
                else:
                    appointment.save()
                    Notification.objects.create(
                        recipient=faculty,
                        title='New appointment request',
                        body=f'{request.user.username} requested an appointment.',
                        notification_type='appointment',
                        action_url='/dashboard/faculty/',
                    )
                    ActivityLog.objects.create(
                        user=request.user,
                        action='Requested appointment',
                        metadata={'faculty': faculty.username, 'appointment_id': appointment.id},
                    )
                    messages.success(request, 'Appointment request sent successfully.')
                    return redirect('student_dashboard')

    return render(
        request,
        'appointments/request_appointment.html',
        {
            'faculty': faculty,
            'faculty_status_snapshot': faculty_status_snapshot,
            'form': form,
            'suggested_slots': suggested_slots,
        },
    )


@require_POST
@role_required('faculty', 'admin')
def update_appointment_status(request, appointment_id, status):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.user.role == 'faculty' and appointment.faculty != request.user:
        messages.error(request, 'You can only manage your own appointments.')
        return redirect('faculty_dashboard')

    if status not in {'accepted', 'rejected', 'cancelled'}:
        messages.error(request, 'Invalid appointment action.')
        return redirect('faculty_dashboard' if request.user.role == 'faculty' else 'admin_dashboard')

    if appointment.status != 'pending' and status in {'accepted', 'rejected'}:
        messages.info(request, 'This appointment has already been processed.')
        return redirect('faculty_dashboard' if request.user.role == 'faculty' else 'admin_dashboard')

    appointment.status = status
    appointment.save(update_fields=['status'])
    Notification.objects.create(
        recipient=appointment.student,
        title='Appointment updated',
        body=f'Your appointment with {appointment.faculty.username} is now {status}.',
        notification_type='appointment',
        action_url='/dashboard/student/',
    )
    ActivityLog.objects.create(
        user=request.user,
        action='Updated appointment status',
        metadata={'appointment_id': appointment.id, 'status': status},
    )
    messages.success(request, f'Appointment marked as {status}.')
    return redirect('faculty_dashboard' if request.user.role == 'faculty' else 'admin_dashboard')
