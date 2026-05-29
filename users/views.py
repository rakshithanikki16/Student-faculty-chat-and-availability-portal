from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.messages import get_messages
from django.db import DatabaseError
from django.db.models import Count, Max, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from appointments.models import Appointment
from campus.forms import (
    AnnouncementForm,
    FacultyAvailabilityForm,
    IssueReportForm,
    LeaveRequestForm,
    TimetableEntryForm,
)
from campus.holidays import LEAVE_VALIDATION_MESSAGES, serialize_leave_holidays
from campus.models import (
    ActivityLog,
    Announcement,
    FacultyAvailability,
    IssueReport,
    LeaveRequest,
    Notification,
    TimetableEntry,
)
from campus.utils import get_faculty_status_snapshot

from .decorators import role_required
from .forms import ChatMessageForm, FacultyCreationForm, RoleLoginForm, StudentRegistrationForm
from .models import Message, MessageAttachment, MessageReaction, User


CHAT_REACTIONS = ['👍', '❤️', '😊', '🔥']


def _safe_log(user, action, metadata=None):
    try:
        ActivityLog.objects.create(user=user, action=action, metadata=metadata or {})
    except DatabaseError:
        pass


def _mark_user_active(user):
    if getattr(user, 'is_authenticated', False):
        User.objects.filter(id=user.id).update(last_seen=timezone.now())


def _presence_snapshot(user, online_window_seconds=120):
    if not user.last_seen:
        return {
            'is_online': False,
            'label': 'Offline',
            'detail': 'No recent activity yet.',
        }

    delta = timezone.now() - user.last_seen
    if delta.total_seconds() <= online_window_seconds:
        return {
            'is_online': True,
            'label': 'Online',
            'detail': 'Active now',
        }

    return {
        'is_online': False,
        'label': 'Offline',
        'detail': f'Last seen {timezone.localtime(user.last_seen).strftime("%d %b %Y, %H:%M")}',
    }


def _redirect_for_role(user):
    if user.role == 'admin' or user.is_staff or user.is_superuser:
        return redirect('admin_dashboard')
    if user.role == 'faculty':
        return redirect('faculty_dashboard')
    if user.role == 'student':
        return redirect('student_dashboard')
    return redirect('portal_home')


def _announcement_queryset_for(user):
    queryset = Announcement.objects.filter(is_active=True)
    if not getattr(user, 'is_authenticated', False):
        return queryset.filter(audience='all')[:5]

    audiences = ['all']
    if user.role == 'student':
        audiences.append('students')
    elif user.role == 'faculty':
        audiences.append('faculty')
    else:
        audiences.extend(['students', 'faculty'])
    return queryset.filter(audience__in=audiences).distinct()[:5]


def portal_home(request):
    login_form = RoleLoginForm(request.POST or None)
    portal_messages = []

    if request.method == 'POST':
        if login_form.is_valid():
            role = login_form.cleaned_data['role']
            username = login_form.cleaned_data['username']
            password = login_form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is None:
                messages.error(request, 'Invalid username or password.')
            elif role == 'admin' and not (user.role == 'admin' or user.is_staff or user.is_superuser):
                messages.error(request, 'This account does not have admin access.')
            elif role != 'admin' and user.role != role:
                messages.error(request, f'This account belongs to the {user.get_role_display()} portal.')
            elif not user.is_active:
                messages.error(request, 'This account is inactive. Please contact the administrator.')
            else:
                login(request, user)
                _safe_log(user, 'Logged in', {'role': role})
                return _redirect_for_role(user)
        portal_messages = list(get_messages(request))
    else:
        list(get_messages(request))

    return render(
        request,
        'users/portal_home.html',
        {
            'login_form': login_form,
            'portal_messages': portal_messages,
        },
    )


def role_login(request, role):
    return redirect('portal_home')


def student_register(request):
    if request.user.is_authenticated:
        return _redirect_for_role(request.user)

    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        _safe_log(user, 'Registered student account', {'username': user.username})
        messages.success(request, 'Student account created successfully.')
        return redirect('student_dashboard')

    return render(request, 'users/student_register.html', {'form': form})


@role_required('student')
def student_dashboard(request):
    _mark_user_active(request.user)
    faculty_query = (request.GET.get('faculty_search') or '').strip()
    faculties = (
        User.objects.filter(role='faculty', is_active=True, is_blocked=False)
        .select_related('availability_profile')
        .prefetch_related('timetable_entries', 'leave_requests')
    )
    if faculty_query:
        faculties = faculties.filter(
            Q(username__icontains=faculty_query) |
            Q(first_name__icontains=faculty_query) |
            Q(last_name__icontains=faculty_query) |
            Q(department__icontains=faculty_query)
        )
    faculties = list(faculties.order_by('first_name', 'username'))
    for faculty in faculties:
        faculty.status_snapshot = get_faculty_status_snapshot(faculty)
        faculty.presence_snapshot = _presence_snapshot(faculty)

    appointment_status = (request.GET.get('appointment_status') or '').strip()
    appointment_query = (request.GET.get('appointment_query') or '').strip()
    appointments = Appointment.objects.filter(student=request.user).select_related('faculty')
    if appointment_status:
        appointments = appointments.filter(status=appointment_status)
    if appointment_query:
        appointments = appointments.filter(
            Q(faculty__username__icontains=appointment_query) |
            Q(faculty__first_name__icontains=appointment_query) |
            Q(faculty__last_name__icontains=appointment_query) |
            Q(reason__icontains=appointment_query)
        )
    appointments = appointments.order_by('-date_time')

    return render(
        request,
        'users/student_dashboard.html',
        {
            'faculties': faculties,
            'appointments': appointments,
            'notifications': Notification.objects.filter(recipient=request.user)[:8],
            'unread_notifications_count': Notification.objects.filter(recipient=request.user, is_read=False).count(),
            'unread_message_count': Message.objects.filter(receiver=request.user, delivery_status__in=['sent', 'delivered']).count(),
            'announcements': _announcement_queryset_for(request.user),
            'issues': IssueReport.objects.filter(reporter=request.user)[:5],
            'issue_form': IssueReportForm(prefix='issue'),
            'faculty_search': faculty_query,
            'appointment_status': appointment_status,
            'appointment_query': appointment_query,
        },
    )


@role_required('faculty')
def faculty_dashboard(request):
    _mark_user_active(request.user)
    availability, _ = FacultyAvailability.objects.get_or_create(faculty=request.user)
    appointment_status = (request.GET.get('appointment_status') or '').strip()
    appointment_query = (request.GET.get('appointment_query') or '').strip()
    message_search = (request.GET.get('message_search') or '').strip()
    message_type_filter = (request.GET.get('message_type') or '').strip()

    appointments = Appointment.objects.filter(faculty=request.user).select_related('student')
    if appointment_status:
        appointments = appointments.filter(status=appointment_status)
    if appointment_query:
        appointments = appointments.filter(
            Q(student__username__icontains=appointment_query) |
            Q(student__first_name__icontains=appointment_query) |
            Q(student__last_name__icontains=appointment_query) |
            Q(reason__icontains=appointment_query)
        )
    appointments = appointments.order_by('date_time')

    recent_messages = Message.objects.filter(receiver=request.user).select_related('sender')
    if message_search:
        recent_messages = recent_messages.filter(
            Q(content__icontains=message_search) |
            Q(sender__username__icontains=message_search) |
            Q(attachments__file_name__icontains=message_search)
        )
    if message_type_filter == 'files':
        recent_messages = recent_messages.filter(attachments__isnull=False)
    elif message_type_filter:
        recent_messages = recent_messages.filter(message_type=message_type_filter)
    recent_messages = recent_messages.distinct()

    latest_message_ids = (
        recent_messages.values('sender')
        .annotate(latest_id=Max('id'))
        .values_list('latest_id', flat=True)
    )
    recent_messages = Message.objects.filter(id__in=latest_message_ids).select_related('sender').order_by('-timestamp')[:10]

    unread_message_counts = {
        item['sender']: item['total_count']
        for item in Message.objects.filter(
            receiver=request.user,
            delivery_status__in=['sent', 'delivered'],
        ).values('sender').annotate(total_count=Count('id'))
    }
    for message in recent_messages:
        message.unread_count = unread_message_counts.get(message.sender_id, 0)

    timetable_entries = list(TimetableEntry.objects.filter(faculty=request.user, is_active=True))
    timetable_by_day = []
    for weekday_value, weekday_label in TimetableEntry.WEEKDAY_CHOICES:
        entries = [entry for entry in timetable_entries if entry.weekday == weekday_value]
        if entries:
            timetable_by_day.append({'label': weekday_label, 'entries': entries})

    return render(
        request,
        'users/faculty_dashboard.html',
        {
            'appointments': appointments,
            'recent_messages': recent_messages,
            'availability': availability,
            'availability_snapshot': get_faculty_status_snapshot(request.user),
            'notifications': Notification.objects.filter(recipient=request.user)[:8],
            'unread_notifications_count': Notification.objects.filter(recipient=request.user, is_read=False).count(),
            'timetable_entries': timetable_entries[:8],
            'timetable_by_day': timetable_by_day,
            'leave_requests': LeaveRequest.objects.filter(faculty=request.user)[:5],
            'announcements': _announcement_queryset_for(request.user),
            'unread_message_counts': unread_message_counts,
            'availability_form': FacultyAvailabilityForm(instance=availability, prefix='availability'),
            'timetable_form': TimetableEntryForm(prefix='timetable'),
            'leave_form': LeaveRequestForm(prefix='leave'),
            'leave_holidays': serialize_leave_holidays(),
            'leave_validation_messages': LEAVE_VALIDATION_MESSAGES,
            'issue_form': IssueReportForm(prefix='issue'),
            'appointment_status': appointment_status,
            'appointment_query': appointment_query,
            'message_search': message_search,
            'message_type_filter': message_type_filter,
        },
    )


@role_required('admin')
def admin_dashboard(request):
    _mark_user_active(request.user)
    user_search = (request.GET.get('user_search') or '').strip()
    log_user_query = (request.GET.get('log_user') or '').strip()
    log_action_query = (request.GET.get('log_action') or '').strip()
    log_date = (request.GET.get('log_date') or '').strip()

    latest_users = User.objects.order_by('-date_joined')
    if user_search:
        latest_users = latest_users.filter(
            Q(username__icontains=user_search) |
            Q(first_name__icontains=user_search) |
            Q(last_name__icontains=user_search) |
            Q(role__icontains=user_search)
        )
    latest_users = latest_users[:12]

    recent_logs = ActivityLog.objects.select_related('user')
    if log_user_query:
        recent_logs = recent_logs.filter(
            Q(user__username__icontains=log_user_query) |
            Q(user__first_name__icontains=log_user_query) |
            Q(user__last_name__icontains=log_user_query)
        )
    if log_action_query:
        recent_logs = recent_logs.filter(action__icontains=log_action_query)
    if log_date:
        recent_logs = recent_logs.filter(created_at__date=log_date)
    recent_logs = recent_logs[:20]

    return render(
        request,
        'users/admin_dashboard_v2.html',
        {
            'student_count': User.objects.filter(role='student').count(),
            'faculty_count': User.objects.filter(role='faculty').count(),
            'admin_count': User.objects.filter(role='admin').count(),
            'appointment_count': Appointment.objects.count(),
            'message_count': Message.objects.count(),
            'announcement_count': Announcement.objects.count(),
            'open_issues_count': IssueReport.objects.filter(status='open').count(),
            'leave_pending_count': LeaveRequest.objects.filter(status='pending').count(),
            'latest_users': latest_users,
            'latest_announcements': Announcement.objects.all()[:5],
            'latest_issues': IssueReport.objects.all()[:5],
            'recent_logs': recent_logs,
            'notifications': Notification.objects.filter(recipient=request.user)[:8],
            'unread_notifications_count': Notification.objects.filter(recipient=request.user, is_read=False).count(),
            'announcement_form': AnnouncementForm(prefix='announcement'),
            'faculty_form': FacultyCreationForm(prefix='faculty'),
            'pending_leaves': LeaveRequest.objects.filter(status='pending').select_related('faculty')[:8],
            'user_search': user_search,
            'log_user': log_user_query,
            'log_action': log_action_query,
            'log_date': log_date,
            'login_log_count': ActivityLog.objects.filter(action__icontains='Logged in').count(),
            'logout_log_count': ActivityLog.objects.filter(action__icontains='Logged out').count(),
            'chat_log_count': ActivityLog.objects.filter(action__icontains='message').count(),
            'issue_log_count': IssueReport.objects.count(),
        },
    )


@role_required('admin')
def create_faculty_account(request):
    if request.method == 'POST':
        form = FacultyCreationForm(request.POST, prefix='faculty')
        if form.is_valid():
            faculty = form.save()
            _safe_log(request.user, 'Created faculty account', {'faculty_username': faculty.username})
            Notification.objects.create(
                recipient=faculty,
                title='Faculty account created',
                body='Your faculty account is ready. Please log in from the portal.',
                notification_type='system',
                action_url='/',
            )
            messages.success(request, 'Faculty account created successfully.')
        else:
            messages.error(request, 'Please correct the faculty creation form.')
    return redirect('admin_dashboard')


@require_POST
@role_required('admin')
def update_user_status(request, user_id, action):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, 'You cannot modify your own admin account here.')
        return redirect('admin_dashboard')

    if action == 'block':
        target_user.is_active = False
        target_user.is_blocked = True
        target_user.save(update_fields=['is_active', 'is_blocked'])
        messages.success(request, f'{target_user.username} blocked.')
    elif action == 'unblock':
        target_user.is_active = True
        target_user.is_blocked = False
        target_user.save(update_fields=['is_active', 'is_blocked'])
        messages.success(request, f'{target_user.username} unblocked.')
    elif action == 'delete':
        username = target_user.username
        target_user.delete()
        _safe_log(request.user, 'Deleted user', {'username': username})
        messages.success(request, f'{username} deleted.')
        return redirect('admin_dashboard')
    else:
        messages.error(request, 'Invalid user action.')
        return redirect('admin_dashboard')

    _safe_log(request.user, 'Updated user status', {'username': target_user.username, 'action': action})
    return redirect('admin_dashboard')


@role_required('student', 'admin')
def faculty_list(request):
    _mark_user_active(request.user)
    search_query = (request.GET.get('q') or '').strip()
    faculties = (
        User.objects.filter(role='faculty', is_active=True, is_blocked=False)
        .select_related('availability_profile')
        .prefetch_related('timetable_entries', 'leave_requests')
    )
    if search_query:
        faculties = faculties.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(department__icontains=search_query)
        )
    faculties = list(faculties.order_by('first_name', 'username'))
    for faculty in faculties:
        faculty.status_snapshot = get_faculty_status_snapshot(faculty)
        faculty.presence_snapshot = _presence_snapshot(faculty)
    return render(request, 'users/faculty_directory.html', {'faculties': faculties, 'search_query': search_query})


def _conversation_queryset(current_user, other_user, chat_search='', chat_filter=''):
    conversation_filter = (
        Q(sender=current_user, receiver=other_user) |
        Q(sender=other_user, receiver=current_user)
    )
    messages_qs = (
        Message.objects.filter(conversation_filter)
        .select_related('sender', 'reply_to', 'forwarded_from')
        .prefetch_related('attachments', 'reactions')
        .order_by('timestamp')
    )
    if chat_filter == 'files':
        messages_qs = messages_qs.filter(attachments__isnull=False).distinct()
    elif chat_filter:
        messages_qs = messages_qs.filter(message_type=chat_filter)
    if chat_search:
        messages_qs = messages_qs.filter(
            Q(content__icontains=chat_search) |
            Q(sender__username__icontains=chat_search) |
            Q(reply_to__content__icontains=chat_search) |
            Q(forwarded_from__content__icontains=chat_search) |
            Q(attachments__file_name__icontains=chat_search)
        ).distinct()
    return conversation_filter, messages_qs


@role_required('student', 'faculty', 'admin')
def send_message(request, user_id):
    _mark_user_active(request.user)
    other_user = get_object_or_404(User, id=user_id, is_active=True)
    form = ChatMessageForm(request.POST or None, request.FILES or None)
    chat_search = (request.GET.get('q') or '').strip()
    chat_filter = (request.GET.get('filter') or '').strip()

    if other_user == request.user:
        messages.error(request, 'You cannot open a chat with your own account.')
        return _redirect_for_role(request.user)

    allowed_roles = {request.user.role, other_user.role}
    if allowed_roles == {'student', 'admin'}:
        messages.error(request, 'Students and admins cannot chat directly in this flow.')
        return _redirect_for_role(request.user)

    conversation_filter, _ = _conversation_queryset(request.user, other_user)
    conversation_messages = Message.objects.filter(conversation_filter)

    reply_target = None
    forward_target = None
    reply_source = request.POST.get('reply_to_id') or request.GET.get('reply_to')
    if reply_source:
        reply_target = conversation_messages.filter(id=reply_source).first()

    forward_source = request.POST.get('forward_message_id') or request.GET.get('forward')
    if forward_source:
        forward_target = conversation_messages.filter(id=forward_source).first()

    if request.method != 'POST':
        form = ChatMessageForm(
            initial={
                'reply_to_id': reply_target.id if reply_target else '',
                'forward_message_id': forward_target.id if forward_target else '',
            }
        )

    if request.method == 'POST' and form.is_valid():
        content = form.cleaned_data['message_content']
        attachment = form.cleaned_data.get('attachment')
        reply_target = conversation_messages.filter(id=form.cleaned_data.get('reply_to_id')).first()
        forward_target = conversation_messages.filter(id=form.cleaned_data.get('forward_message_id')).first()
        if content or attachment or forward_target:
            message_type = 'text'
            if attachment:
                content_type = (attachment.content_type or '').lower()
                if content_type.startswith('image/'):
                    message_type = 'image'
                elif content_type.startswith('video/'):
                    message_type = 'video'
                elif content_type.startswith('audio/'):
                    message_type = 'audio'
                else:
                    message_type = 'document'
            elif forward_target:
                message_type = forward_target.message_type

            if forward_target and not content:
                content = forward_target.content or f'Forwarded {forward_target.get_message_type_display().lower()}'

            message_obj = Message.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content,
                message_type=message_type,
                reply_to=reply_target,
                forwarded_from=forward_target,
            )
            if attachment:
                MessageAttachment.objects.create(
                    message=message_obj,
                    file=attachment,
                    file_name=attachment.name,
                    file_type=attachment.content_type or '',
                )
            Notification.objects.create(
                recipient=other_user,
                title='New message received',
                body=f'{request.user.username} sent you a message.',
                notification_type='message',
                action_url=f'/chat/{request.user.id}/',
            )
            _safe_log(request.user, 'Sent message', {'message_id': message_obj.id, 'to': other_user.username})
            messages.success(request, 'Message sent.')
        return redirect('send_message', user_id=user_id)

    incoming_messages = Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        delivery_status__in=['sent', 'delivered'],
    )
    now = timezone.now()
    if incoming_messages.filter(delivery_status='sent').exists():
        incoming_messages.filter(delivery_status='sent').update(delivery_status='delivered', delivered_at=now)
    incoming_messages.update(delivery_status='seen', seen_at=now, delivered_at=now)
    Notification.objects.filter(
        recipient=request.user,
        notification_type='message',
        action_url=f'/chat/{other_user.id}/',
        is_read=False,
    ).update(is_read=True)

    _, messages_qs = _conversation_queryset(request.user, other_user, chat_search=chat_search, chat_filter=chat_filter)
    shared_files = MessageAttachment.objects.filter(
        message__in=Message.objects.filter(conversation_filter)
    ).order_by('-uploaded_at')[:6]

    return render(
        request,
        'users/chat_room_v2.html',
        {
            'other_user': other_user,
            'faculty': other_user,
            'chat_messages': messages_qs,
            'form': form,
            'reply_target': reply_target,
            'forward_target': forward_target,
            'reaction_options': CHAT_REACTIONS,
            'chat_search': chat_search,
            'chat_filter': chat_filter,
            'shared_files': shared_files,
            'total_message_count': Message.objects.filter(conversation_filter).count(),
            'filtered_message_count': messages_qs.count(),
            'other_user_presence': _presence_snapshot(other_user),
        },
    )


@role_required('student', 'faculty', 'admin')
def chat_updates(request, user_id):
    _mark_user_active(request.user)
    other_user = get_object_or_404(User, id=user_id, is_active=True)
    chat_search = (request.GET.get('q') or '').strip()
    chat_filter = (request.GET.get('filter') or '').strip()
    conversation_filter, messages_qs = _conversation_queryset(request.user, other_user, chat_search=chat_search, chat_filter=chat_filter)

    incoming_messages = Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        delivery_status__in=['sent', 'delivered'],
    )
    now = timezone.now()
    if incoming_messages.filter(delivery_status='sent').exists():
        incoming_messages.filter(delivery_status='sent').update(delivery_status='delivered', delivered_at=now)
    incoming_messages.update(delivery_status='seen', seen_at=now, delivered_at=now)
    Notification.objects.filter(
        recipient=request.user,
        notification_type='message',
        action_url=f'/chat/{other_user.id}/',
        is_read=False,
    ).update(is_read=True)

    html = render_to_string(
        'users/includes/chat_messages.html',
        {
            'chat_messages': messages_qs,
            'reaction_options': CHAT_REACTIONS,
            'user': request.user,
            'chat_search': chat_search,
        },
        request=request,
    )
    presence = _presence_snapshot(other_user)
    return JsonResponse(
        {
            'html': html,
            'filtered_message_count': messages_qs.count(),
            'total_message_count': Message.objects.filter(conversation_filter).count(),
            'presence_label': presence['label'],
            'presence_detail': presence['detail'],
            'is_online': presence['is_online'],
        }
    )


@require_POST
@role_required('student', 'faculty', 'admin')
def presence_ping(request):
    _mark_user_active(request.user)
    presence = _presence_snapshot(request.user)
    return JsonResponse(
        {
            'ok': True,
            'presence_label': presence['label'],
            'presence_detail': presence['detail'],
        }
    )


@require_POST
@role_required('student', 'faculty', 'admin')
def react_to_message(request, message_id):
    message_obj = get_object_or_404(Message, id=message_id)
    if request.user not in {message_obj.sender, message_obj.receiver}:
        messages.error(request, 'You can only react inside your own conversation.')
        return _redirect_for_role(request.user)

    emoji = (request.POST.get('emoji') or '').strip()
    if emoji not in CHAT_REACTIONS:
        messages.error(request, 'Invalid reaction selected.')
        other_user_id = message_obj.sender_id if message_obj.sender != request.user else message_obj.receiver_id
        return redirect('send_message', user_id=other_user_id)

    reaction, created = MessageReaction.objects.get_or_create(message=message_obj, user=request.user, emoji=emoji)
    if not created:
        reaction.delete()
        messages.success(request, 'Reaction removed.')
    else:
        messages.success(request, 'Reaction added.')

    other_user_id = message_obj.sender_id if message_obj.sender != request.user else message_obj.receiver_id
    return redirect('send_message', user_id=other_user_id)


def portal_logout(request):
    if request.user.is_authenticated:
        User.objects.filter(id=request.user.id).update(last_seen=timezone.now())
        _safe_log(request.user, 'Logged out', {'username': request.user.username})
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('portal_home')
