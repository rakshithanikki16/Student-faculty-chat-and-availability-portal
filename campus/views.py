from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from users.decorators import role_required

from .forms import AnnouncementForm, FacultyAvailabilityForm, IssueReportForm, LeaveRequestForm, TimetableEntryForm
from .models import ActivityLog, Announcement, FacultyAvailability, IssueReport, LeaveRequest, Notification, TimetableEntry

User = get_user_model()


def _log(user, action, metadata=None):
    ActivityLog.objects.create(user=user, action=action, metadata=metadata or {})


def _show_form_errors(request, form, fallback_message):
    shown_errors = False
    for error in form.non_field_errors():
        messages.error(request, error)
        shown_errors = True
    for field_errors in form.errors.values():
        for error in field_errors:
            messages.error(request, error)
            shown_errors = True
    if not shown_errors:
        messages.error(request, fallback_message)


@role_required('faculty')
def update_availability(request):
    availability, _ = FacultyAvailability.objects.get_or_create(faculty=request.user)
    if request.method == 'POST':
        form = FacultyAvailabilityForm(request.POST, instance=availability, prefix='availability')
        if form.is_valid():
            form.save()
            _log(request.user, 'Updated faculty availability', {'status': availability.manual_status})
            messages.success(request, 'Availability updated.')
        else:
            messages.error(request, 'Availability update failed. Please check the form and try again.')
    return redirect('faculty_dashboard')


@role_required('faculty')
def add_timetable_entry(request):
    if request.method == 'POST':
        form = TimetableEntryForm(request.POST, prefix='timetable')
        if form.is_valid():
            entry = form.save(commit=False)
            entry.faculty = request.user
            entry.save()
            _log(request.user, 'Added timetable entry', {'subject': entry.subject})
            messages.success(request, 'Timetable entry added.')
        else:
            messages.error(request, 'Timetable update failed. Please complete all timetable fields correctly.')
    return redirect('faculty_dashboard')


@require_POST
@role_required('faculty')
def delete_timetable_entry(request, entry_id):
    entry = get_object_or_404(TimetableEntry, id=entry_id, faculty=request.user)
    subject = entry.subject
    entry.delete()
    _log(request.user, 'Deleted timetable entry', {'subject': subject, 'entry_id': entry_id})
    messages.success(request, 'Timetable entry removed.')
    return redirect('faculty_dashboard')


@role_required('faculty')
def create_leave_request(request):
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST, prefix='leave')
        if form.is_valid():
            leave = form.save(commit=False)
            leave.faculty = request.user
            leave.save()
            FacultyAvailability.objects.get_or_create(faculty=request.user)
            _log(request.user, 'Created leave request', {'from': str(leave.start_date), 'to': str(leave.end_date)})
            messages.success(request, 'Leave request submitted.')
        else:
            _show_form_errors(request, form, 'Leave request could not be submitted. Please review the dates and reason.')
    return redirect('faculty_dashboard')


@require_POST
@role_required('admin')
def update_leave_request_status(request, leave_id, status):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    if status not in {'approved', 'rejected'}:
        messages.error(request, 'Invalid leave action.')
        return redirect('admin_dashboard')

    leave.status = status
    leave.save(update_fields=['status'])

    Notification.objects.create(
        recipient=leave.faculty,
        title='Leave request updated',
        body=f'Your leave request has been {status}.',
        notification_type='leave',
        action_url='/dashboard/faculty/',
    )
    _log(request.user, 'Updated leave request', {'leave_id': leave.id, 'status': status})
    messages.success(request, f'Leave request {status}.')
    return redirect('admin_dashboard')


@role_required('student', 'faculty', 'admin')
def create_issue_report(request):
    if request.method == 'POST':
        form = IssueReportForm(request.POST)
        if form.is_valid():
            issue = form.save(commit=False)
            issue.reporter = request.user
            issue.save()
            for admin_user in User.objects.filter(is_staff=True):
                Notification.objects.create(
                    recipient=admin_user,
                    title='New issue report',
                    body=f'{request.user.username} reported: {issue.title}',
                    notification_type='system',
                    action_url='/dashboard/admin/',
                )
            _log(request.user, 'Reported issue', {'title': issue.title})
            messages.success(request, 'Issue reported successfully.')
    return redirect('portal_home' if not request.user.is_authenticated else 'student_dashboard' if request.user.role == 'student' else 'faculty_dashboard' if request.user.role == 'faculty' else 'admin_dashboard')


@require_POST
@role_required('admin')
def update_issue_report_status(request, issue_id, status):
    issue = get_object_or_404(IssueReport, id=issue_id)
    if status not in {'open', 'in_review', 'resolved'}:
        messages.error(request, 'Invalid issue status.')
        return redirect('admin_dashboard')

    issue.status = status
    issue.save(update_fields=['status'])

    Notification.objects.create(
        recipient=issue.reporter,
        title='Issue report updated',
        body=f'Your report "{issue.title}" is now {issue.get_status_display()}.',
        notification_type='system',
        action_url='/dashboard/student/' if issue.reporter.role == 'student' else '/dashboard/faculty/' if issue.reporter.role == 'faculty' else '/dashboard/admin/',
    )
    _log(request.user, 'Updated issue report', {'issue_id': issue.id, 'status': status})
    messages.success(request, f'Issue marked as {issue.get_status_display()}.')
    return redirect('admin_dashboard')


@role_required('admin')
def create_announcement(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            recipients = User.objects.filter(is_active=True)
            if announcement.audience == 'students':
                recipients = recipients.filter(role='student')
            elif announcement.audience == 'faculty':
                recipients = recipients.filter(role='faculty')
            for recipient in recipients.exclude(id=request.user.id):
                Notification.objects.create(
                    recipient=recipient,
                    title=f'Announcement: {announcement.title}',
                    body=announcement.body[:180],
                    notification_type='announcement',
                    action_url='/',
                )
            _log(request.user, 'Created announcement', {'title': announcement.title})
            messages.success(request, 'Announcement created.')
    return redirect('admin_dashboard')


@role_required('student', 'faculty', 'admin')
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.is_read = True
    notification.save(update_fields=['is_read'])
    return redirect(request.GET.get('next') or 'portal_home')
