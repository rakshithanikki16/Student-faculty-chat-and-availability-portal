from datetime import date, datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from appointments.models import Appointment
from campus.models import (
    ActivityLog,
    Announcement,
    FacultyAvailability,
    IssueReport,
    LeaveRequest,
    Notification,
    TimetableEntry,
)
from users.models import Message, User


class Command(BaseCommand):
    help = "Create a complete demo dataset for the academic communication portal."

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete existing app data before seeding demo records.',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Resetting existing demo data...')
            ActivityLog.objects.all().delete()
            Notification.objects.all().delete()
            Announcement.objects.all().delete()
            IssueReport.objects.all().delete()
            LeaveRequest.objects.all().delete()
            TimetableEntry.objects.all().delete()
            FacultyAvailability.objects.all().delete()
            Appointment.objects.all().delete()
            Message.objects.all().delete()
            User.objects.exclude(is_superuser=True).delete()

        admin_user, _ = User.objects.update_or_create(
            username='admin',
            defaults={
                'email': 'admin@darling.local',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
                'first_name': 'System',
                'last_name': 'Admin',
                'department': 'Administration',
                'status': 'Monitoring campus',
            },
        )
        admin_user.set_password('admin123')
        admin_user.save()

        faculty_specs = [
            ('Mohan18', 'Mohan', 'Kumar', 'Computer Science', 'Available'),
            ('AnitaFaculty', 'Anita', 'Sharma', 'Information Technology', 'Busy'),
            ('RaviFaculty', 'Ravi', 'Menon', 'Electronics', 'In Class'),
        ]
        faculty_users = []
        for username, first_name, last_name, department, status in faculty_specs:
            user, _ = User.objects.update_or_create(
                username=username,
                defaults={
                    'email': f'{username.lower()}@darling.local',
                    'role': 'faculty',
                    'is_active': True,
                    'first_name': first_name,
                    'last_name': last_name,
                    'department': department,
                    'status': status,
                },
            )
            user.set_password('faculty123')
            user.save()
            faculty_users.append(user)

        student_specs = [
            ('shreehan', 'Shreehan', 'R', 'Computer Science'),
            ('AshaStudent', 'Asha', 'Nair', 'Information Technology'),
            ('RahulStudent', 'Rahul', 'Das', 'Electronics'),
        ]
        student_users = []
        for username, first_name, last_name, department in student_specs:
            user, _ = User.objects.update_or_create(
                username=username,
                defaults={
                    'email': f'{username.lower()}@darling.local',
                    'role': 'student',
                    'is_active': True,
                    'first_name': first_name,
                    'last_name': last_name,
                    'department': department,
                    'status': 'Ready to connect',
                },
            )
            user.set_password('student123')
            user.save()
            student_users.append(user)

        now = timezone.now()
        for index, faculty in enumerate(faculty_users):
            FacultyAvailability.objects.update_or_create(
                faculty=faculty,
                defaults={
                    'manual_status': 'available' if index == 0 else 'busy' if index == 1 else 'in_class',
                    'auto_status': 'in_class' if index == 2 else 'available',
                    'auto_reply_enabled': index != 0,
                    'auto_reply_text': 'I am currently in class. I will reply soon.' if index != 0 else '',
                },
            )

        timetable_rows = [
            (faculty_users[0], 0, time(9, 0), time(10, 0), 'Data Structures', 'Lab 101'),
            (faculty_users[0], 2, time(11, 0), time(12, 0), 'Algorithms', 'Room 204'),
            (faculty_users[1], 1, time(10, 0), time(11, 0), 'Database Systems', 'Room 305'),
            (faculty_users[2], 3, time(13, 0), time(14, 0), 'Digital Circuits', 'ECE Block'),
        ]
        for faculty, weekday, start_time, end_time, subject, room in timetable_rows:
            TimetableEntry.objects.update_or_create(
                faculty=faculty,
                weekday=weekday,
                start_time=start_time,
                end_time=end_time,
                subject=subject,
                defaults={'room': room, 'is_active': True},
            )

        leave, _ = LeaveRequest.objects.update_or_create(
            faculty=faculty_users[1],
            start_date=date.today() + timedelta(days=2),
            end_date=date.today() + timedelta(days=4),
            defaults={
                'reason': 'Conference participation',
                'status': 'pending',
                'admin_notes': '',
            },
        )

        Appointment.objects.update_or_create(
            student=student_users[0],
            faculty=faculty_users[0],
            date_time=now + timedelta(days=1),
            defaults={
                'reason': 'Project discussion',
                'status': 'pending',
                'meeting_mode': 'in_person',
                'faculty_notes': '',
                'student_notes': 'Need help with module planning',
            },
        )
        Appointment.objects.update_or_create(
            student=student_users[1],
            faculty=faculty_users[1],
            date_time=now + timedelta(days=2),
            defaults={
                'reason': 'Database viva preparation',
                'status': 'accepted',
                'meeting_mode': 'online',
                'faculty_notes': 'Bring ER diagram draft',
                'student_notes': '',
            },
        )

        msg1, _ = Message.objects.update_or_create(
            sender=student_users[0],
            receiver=faculty_users[0],
            timestamp=now - timedelta(hours=4),
            defaults={
                'content': 'Good morning sir, can I discuss my project topic today?',
                'message_type': 'text',
                'delivery_status': 'seen',
                'is_encrypted': True,
                'seen_at': now - timedelta(hours=3, minutes=50),
                'delivered_at': now - timedelta(hours=3, minutes=58),
            },
        )
        Message.objects.update_or_create(
            sender=faculty_users[0],
            receiver=student_users[0],
            timestamp=now - timedelta(hours=3),
            defaults={
                'content': 'Yes, send me your preferred appointment slot.',
                'message_type': 'text',
                'delivery_status': 'seen',
                'reply_to': msg1,
                'is_encrypted': True,
                'seen_at': now - timedelta(hours=2, minutes=45),
                'delivered_at': now - timedelta(hours=2, minutes=55),
            },
        )

        announcement_specs = [
            ('Mid-Sem Schedule Published', 'The updated mid-sem timetable has been published on the portal.', 'all'),
            ('Faculty Meeting Reminder', 'All faculty members are requested to join the review meeting on Friday.', 'faculty'),
            ('Project Review Window Open', 'Students can now book project review appointments from the dashboard.', 'students'),
        ]
        for title, body, audience in announcement_specs:
            Announcement.objects.update_or_create(
                title=title,
                defaults={
                    'body': body,
                    'audience': audience,
                    'created_by': admin_user,
                    'is_active': True,
                },
            )

        notification_specs = [
            (student_users[0], 'Appointment requested', 'Your appointment request has been sent to Mohan Kumar.', 'appointment', '/dashboard/student/'),
            (faculty_users[0], 'New student message', 'Shreehan sent a new message.', 'message', f'/chat/{student_users[0].id}/'),
            (admin_user, 'Pending leave approval', 'Anita Sharma submitted a leave request.', 'leave', '/dashboard/admin/'),
        ]
        for recipient, title, body, notification_type, action_url in notification_specs:
            Notification.objects.update_or_create(
                recipient=recipient,
                title=title,
                defaults={
                    'body': body,
                    'notification_type': notification_type,
                    'action_url': action_url,
                    'is_read': False,
                },
            )

        IssueReport.objects.update_or_create(
            reporter=student_users[1],
            title='Unable to upload assignment PDF',
            defaults={
                'category': 'bug',
                'description': 'The file upload stops at 50 percent during peak hours.',
                'status': 'open',
            },
        )

        log_rows = [
            (admin_user, 'Seeded demo dataset', {'source': 'management_command'}),
            (faculty_users[0], 'Updated faculty availability', {'status': 'available'}),
            (student_users[0], 'Requested appointment', {'faculty': faculty_users[0].username}),
        ]
        for user, action, metadata in log_rows:
            ActivityLog.objects.create(user=user, action=action, metadata=metadata)

        self.stdout.write(self.style.SUCCESS('Demo data ready.'))
        self.stdout.write('Admin login: admin / admin123')
        self.stdout.write('Faculty login: Mohan18 / faculty123')
        self.stdout.write('Student login: shreehan / student123')
