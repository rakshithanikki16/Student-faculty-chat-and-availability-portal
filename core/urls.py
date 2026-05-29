from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.urls import path
from appointments.views import request_appointment, update_appointment_status
from campus.views import (
    add_timetable_entry,
    create_announcement,
    create_issue_report,
    create_leave_request,
    update_issue_report_status,
    delete_timetable_entry,
    mark_notification_read,
    update_leave_request_status,
    update_availability,
)
from users.views import (
    admin_dashboard,
    chat_updates,
    create_faculty_account,
    faculty_dashboard,
    faculty_list,
    presence_ping,
    portal_home,
    portal_logout,
    react_to_message,
    role_login,
    send_message,
    student_dashboard,
    student_register,
    update_user_status,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', portal_home, name='portal_home'),
    path('register/student/', student_register, name='student_register'),
    path('login/<str:role>/', role_login, name='role_login'),
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt',
            success_url='/forgot-password/done/',
            form_class=__import__('users.forms', fromlist=['PortalPasswordResetForm']).PortalPasswordResetForm,
        ),
        name='password_reset',
    ),
    path('forgot-password/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html', success_url='/reset/done/'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
    path('logout/', portal_logout, name='logout'),
    path('dashboard/student/', student_dashboard, name='student_dashboard'),
    path('dashboard/faculty/', faculty_dashboard, name='faculty_dashboard'),
    path('dashboard/admin/', admin_dashboard, name='admin_dashboard'),
    path('faculty/', faculty_list, name='faculty_list'),
    path('chat/<int:user_id>/', send_message, name='send_message'),
    path('chat/<int:user_id>/updates/', chat_updates, name='chat_updates'),
    path('chat/reaction/<int:message_id>/', react_to_message, name='react_to_message'),
    path('presence/ping/', presence_ping, name='presence_ping'),
    path('appointments/request/<int:faculty_id>/', request_appointment, name='request_appointment'),
    path('faculty/availability/', update_availability, name='update_availability'),
    path('faculty/timetable/add/', add_timetable_entry, name='add_timetable_entry'),
    path('faculty/timetable/<int:entry_id>/delete/', delete_timetable_entry, name='delete_timetable_entry'),
    path('faculty/leave/create/', create_leave_request, name='create_leave_request'),
    path('leave/<int:leave_id>/<str:status>/', update_leave_request_status, name='update_leave_request_status'),
    path('faculty/create/', create_faculty_account, name='create_faculty_account'),
    path('users/<int:user_id>/<str:action>/', update_user_status, name='update_user_status'),
    path('reports/create/', create_issue_report, name='create_issue_report'),
    path('reports/<int:issue_id>/<str:status>/', update_issue_report_status, name='update_issue_report_status'),
    path('announcements/create/', create_announcement, name='create_announcement'),
    path('notifications/<int:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    path(
        'appointments/<int:appointment_id>/<str:status>/',
        update_appointment_status,
        name='update_appointment_status',
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
