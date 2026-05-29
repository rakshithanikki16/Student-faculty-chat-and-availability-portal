# Student Faculty Chat and Availability Portal

Real-time Research Project / Societal Related Project / Field-Based Research Project

Submitted in partial fulfilment of the requirements for completion of

Bachelor of Technology

in

Computer Science and Engineering

by

`[YOUR NAME] ([YOUR ROLL NUMBER])`

Under the guidance of

`[MENTOR NAME]`

Assistant Professor

Department of Computer Science and Engineering

Mahatma Gandhi Institute of Technology

Gandipet, Hyderabad - 500075, India

Academic Year: 2025-2026

GitHub Repository: `[PASTE YOUR GITHUB REPOSITORY LINK HERE]`

---

# Certificate

This is to certify that the Real-time Research Project / Societal Related Project / Field-Based Research Project entitled **"Student Faculty Chat and Availability Portal"** is being submitted by `[YOUR NAME]`, bearing Roll No. `[YOUR ROLL NUMBER]`, in partial fulfilment for completion of Bachelor of Technology in Computer Science and Engineering at Mahatma Gandhi Institute of Technology.

This project is a record of bonafide work carried out under our guidance and supervision. The results embodied in this project have not been submitted to any other University or Institute for the award of any degree or diploma.

Project Guide: `[MENTOR NAME]`

Assistant Professor, Department of CSE

Head of the Department: `[HOD NAME]`

Professor, Department of CSE

---

# Declaration

I hereby declare that the work reported in the project titled **"Student Faculty Chat and Availability Portal"** is a record of work done by me in the Department of Computer Science and Engineering, Mahatma Gandhi Institute of Technology, Hyderabad.

No part of this work has been copied from books, journals, internet sources, or any other project. Wherever external references or technologies have been used, they have been duly acknowledged. This report is based on the work implemented and tested as part of the project.

`[YOUR NAME]`

`[YOUR ROLL NUMBER]`

---

# Acknowledgement

The successful completion of this project would not have been possible without the support, guidance, and encouragement of many individuals. I would like to express my sincere gratitude to the Principal of Mahatma Gandhi Institute of Technology for providing the facilities and environment required to complete this project.

I extend my sincere thanks to the Head of the Department, Department of Computer Science and Engineering, for continuous support and encouragement throughout the project work.

I am especially thankful to my project guide, `[MENTOR NAME]`, Assistant Professor, Department of CSE, for valuable guidance, timely suggestions, and constant support during the development of this project.

I also thank all faculty members, staff, friends, and classmates who helped directly or indirectly in completing this project.

`[YOUR NAME]`

`[YOUR ROLL NUMBER]`

---

# Table of Contents

1. Abstract
2. Introduction
3. Problem Definition
4. Existing Systems
5. Proposed System
6. Requirements Specification
7. Literature Survey
8. Methodology
9. System Design
10. Modules
11. Implementation
12. Testing and Results
13. Conclusion and Future Scope
14. Bibliography
15. Appendix

---

# List of Figures

Figure 1: Login Page

Figure 2: Student Dashboard

Figure 3: Faculty Dashboard

Figure 4: Admin Dashboard

Figure 5: Faculty Directory

Figure 6: Chat Interface

Figure 7: Appointment Request Page

Figure 8: Leave Validation

Figure 9: System Architecture Diagram

Figure 10: Entity Relationship Diagram

---

# List of Tables

Table 1: Software Requirements

Table 2: Hardware Requirements

Table 3: Literature Survey Table

Table 4: User Roles and Permissions

Table 5: Testing and Results

---

# List of Abbreviations

AI: Artificial Intelligence

API: Application Programming Interface

CRUD: Create, Read, Update, Delete

CSS: Cascading Style Sheets

DBMS: Database Management System

HTML: HyperText Markup Language

HTTP: HyperText Transfer Protocol

JS: JavaScript

OTP: One-Time Password

PWA: Progressive Web App

RBAC: Role-Based Access Control

SQL: Structured Query Language

UI: User Interface

UX: User Experience

---

# Abstract

The **Student Faculty Chat and Availability Portal** is a web-based academic communication system designed to improve interaction between students, faculty, and administrators. In many institutions, students face difficulty in knowing faculty availability, requesting appointments, tracking responses, and communicating academic doubts through a centralized system. Faculty members also require a structured way to manage availability, timetable, appointments, leave requests, and student messages.

This project provides a unified portal with role-based login for students, faculty, and administrators. Students can register, view faculty availability, communicate with faculty, request appointments, track appointment status, and receive notifications. Faculty members can manage their availability, timetable, leave requests, appointments, and chat communication. Administrators can create faculty accounts, manage users, approve leave requests, publish announcements, monitor reports, and view system activity logs.

The system is developed using Django, SQLite, HTML, CSS, Bootstrap, and JavaScript. The project includes secure authentication, password hashing, role-based access control, chat with media attachments, appointment conflict handling, timetable-based availability, leave management, notifications, announcements, issue reporting, search/filter features, and advanced JavaScript validation for leave applications.

The recent validation module ensures that faculty cannot apply leave on Sundays, national holidays, or major Indian government/festival holidays. It validates the complete date range, highlights invalid dates, and disables form submission until all required validations pass. The project is also uploaded to a GitHub repository for version control and future collaboration.

Keywords: Django, academic portal, faculty availability, student-faculty chat, appointment scheduling, leave management, role-based access control, JavaScript validation.

---

# 1. Introduction

Academic communication between students and faculty is an important part of institutional workflow. Students often need to contact faculty for doubts, project guidance, appointments, timetable-related queries, and announcements. However, without a centralized system, communication may become scattered across different platforms such as messaging apps, emails, and manual notices.

The Student Faculty Chat and Availability Portal addresses this problem by providing a single web-based platform for academic communication. It allows students to check faculty availability, send messages, request appointments, and receive updates. Faculty can control their status, manage timetable slots, respond to appointment requests, apply leave, and communicate with students. Admin users can monitor the system and manage users, announcements, leave approvals, and issue reports.

The project is designed to be simple, practical, and useful for an academic environment. It combines communication, availability tracking, appointment scheduling, leave management, and admin monitoring into one platform.

## 1.1 Problem Definition

In colleges, student-faculty communication is often handled through informal channels. Students may not know whether a faculty member is available, busy, in class, or on leave. Appointment requests may be handled manually, leading to confusion, missed meetings, and scheduling conflicts. Admins may also find it difficult to monitor communication, user accounts, leave approvals, and announcements from a single place.

The main problem is the absence of a centralized platform that connects students, faculty, and administrators with role-based access and real-time academic communication features.

## 1.2 Existing Systems

Existing systems such as learning management systems, messaging apps, email, and ERP portals provide partial solutions. Learning management systems focus mostly on course content. Messaging applications provide chat but do not provide academic role-based workflows. ERP systems manage institutional data but may not include live faculty availability, student-faculty chat, leave validation, and appointment scheduling in a simple interface.

The limitation of existing systems is that they are either too general or too module-specific. They do not provide a combined academic communication portal with faculty availability, chat, appointment management, timetable automation, leave approval, notifications, and admin monitoring.

## 1.3 Proposed System

The proposed system is a Django-based web portal that provides a single platform for student-faculty communication and availability tracking. It includes three major roles: student, faculty, and admin.

Students can register, log in, search faculty, view availability, chat with faculty, send media, request appointments, and track status. Faculty can log in, manage availability, add timetable slots, apply leave, respond to appointments, and chat with students. Admins can create faculty accounts, block or delete users, approve leave requests, publish announcements, manage issue reports, and monitor system logs.

The project also includes advanced leave validation using JavaScript and Django backend validation. Faculty cannot apply leave on Sundays, national holidays, or government/festival holidays. The complete selected date range is checked before submission.

---

# 2. Requirements Specification

## 2.1 Software Requirements

| Requirement | Specification |
| --- | --- |
| Operating System | Windows 10 or later |
| Programming Language | Python |
| Framework | Django |
| Database | SQLite |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Image Handling | Pillow |
| Browser | Chrome, Edge, or Firefox |
| Version Control | Git and GitHub |
| IDE | VS Code or any code editor |

## 2.2 Hardware Requirements

| Requirement | Specification |
| --- | --- |
| Processor | Intel Core i3 or above |
| RAM | Minimum 4 GB, recommended 8 GB |
| Storage | Minimum 2 GB free space |
| Display | 1366 x 768 or higher |
| Internet | Required for GitHub and online resources |

---

# 3. Literature Survey

The literature and system review focuses on existing academic communication platforms, learning management systems, appointment tools, and chat applications. These systems provide useful features but often lack an integrated approach suitable for student-faculty communication and availability tracking.

## 3.1 Literature Survey Table

| S. No | Existing System / Study Area | Merits | Demerits |
| --- | --- | --- | --- |
| 1 | Learning Management Systems | Useful for course content, assignments, and student resources | Limited faculty availability and appointment workflow |
| 2 | Google Classroom | Easy to use for classes and notices | Does not provide detailed faculty status or appointment management |
| 3 | Microsoft Teams | Supports chat, meetings, and collaboration | Not designed specifically for college faculty availability tracking |
| 4 | WhatsApp / Telegram | Fast communication and media sharing | No academic role control, admin monitoring, or appointment workflow |
| 5 | Email Systems | Formal communication and document sharing | Slow response, no live status, and difficult tracking |
| 6 | ERP Portals | Manage institutional data and student records | Often complex and may lack real-time chat and availability features |
| 7 | Appointment Scheduling Tools | Help in booking meeting slots | Usually separate from chat, timetable, and academic user roles |
| 8 | Helpdesk / Issue Tracking Systems | Useful for complaint reporting and resolution tracking | Not connected with faculty chat and academic appointments |

From the above review, it is clear that an integrated academic portal is useful for combining chat, faculty availability, appointments, notifications, timetable, leave management, and admin monitoring.

---

# 4. Methodology

The project was developed using an incremental development approach. The system was divided into smaller modules and implemented step by step. Each module was tested after implementation and then integrated into the complete portal.

## 4.1 Development Process

1. Requirement analysis for student, faculty, and admin modules.
2. Database design for users, messages, appointments, leave, timetable, notifications, and logs.
3. Implementation of role-based login and dashboards.
4. Development of chat, file sharing, and notification features.
5. Development of faculty availability and timetable logic.
6. Development of appointment scheduling and conflict detection.
7. Development of leave management and admin approval workflow.
8. Addition of advanced JavaScript leave validation.
9. UI improvement using Bootstrap and custom CSS.
10. Testing, debugging, and GitHub upload.

## 4.2 Technologies Used

Django was used as the main backend framework because it provides authentication, routing, models, forms, templates, and admin panel support. SQLite was used as the database for local development. Bootstrap and custom CSS were used for responsive UI design. JavaScript was used for client-side validation, dynamic leave validation, and chat-related interactions.

---

# 5. System Design

## 5.1 System Architecture

The system follows a standard web application architecture.

User Browser -> Django Views -> Django Models -> SQLite Database

The browser sends requests to Django routes. Django views process the requests, apply role-based checks, interact with models, and return rendered templates. The database stores users, messages, appointments, timetable entries, leave requests, announcements, notifications, issue reports, and activity logs.

## 5.2 Entity Relationship and Database Schema

Main entities used in the project:

- User
- Message
- MessageAttachment
- MessageReaction
- Appointment
- FacultyAvailability
- TimetableEntry
- LeaveRequest
- Notification
- Announcement
- IssueReport
- ActivityLog

Important relationships:

- One user can send many messages.
- One message can have attachments and reactions.
- One student can request many appointments.
- One faculty can receive many appointment requests.
- One faculty can have many timetable entries.
- One faculty can apply for many leave requests.
- One admin can create many announcements.
- Users can receive many notifications.

## 5.3 Activity Workflow

Student workflow:

1. Student registers or logs in.
2. Student searches faculty.
3. Student checks availability.
4. Student chats with faculty or requests appointment.
5. Student receives appointment/message notifications.
6. Student tracks appointment and issue status.

Faculty workflow:

1. Faculty logs in.
2. Faculty updates availability and timetable.
3. Faculty receives messages and appointment requests.
4. Faculty accepts or rejects appointments.
5. Faculty applies leave if required.
6. Faculty receives leave approval notifications.

Admin workflow:

1. Admin logs in.
2. Admin creates faculty accounts.
3. Admin manages users.
4. Admin approves or rejects leave requests.
5. Admin publishes announcements.
6. Admin reviews issue reports.
7. Admin monitors system logs.

---

# 6. Modules

## 6.1 User Management Module

The user management module handles student, faculty, and admin accounts. Students can register from the portal. Faculty accounts can be created by admin. Admin can block, unblock, or delete users.

## 6.2 Authentication and Security Module

The system uses Django authentication with password hashing. Role-based access control ensures that students, faculty, and admins can access only their authorized pages. Login, logout, session management, and forgot password flow are included.

## 6.3 Chat Module

The chat module supports one-to-one student-faculty messaging. Users can send text messages and attachments. Chat history, timestamps, sender information, reply, forward, reactions, search, and delivery status are supported. The interface is styled similar to WhatsApp with message bubbles and alignment.

## 6.4 Media and File Sharing Module

Users can share images, videos, audio files, PDFs, and documents in chat. File type and file size validations are included. Images, audio, and video files are previewed in the chat interface, while documents are shown as downloadable cards.

## 6.5 Faculty Availability Module

Faculty availability is calculated using priority logic:

1. Approved leave
2. Manual override
3. Timetable-based class status
4. Available status

Students can view faculty status from the dashboard and faculty directory.

## 6.6 Timetable Management Module

Faculty can add and delete timetable entries. Timetable entries are grouped by weekday. The timetable affects automatic availability and prevents appointment booking during class hours.

## 6.7 Leave Management Module

Faculty can apply leave by selecting From Date, To Date, and reason. Admin can approve or reject leave requests. Approved leave changes faculty availability and notifies the faculty.

Advanced validation is implemented:

- Required fields are checked.
- Leave cannot be applied on Sundays.
- Leave cannot be applied on national holidays.
- Leave cannot be applied on major Indian government/festival holidays.
- Complete date range is validated.
- Invalid fields and invalid dates are highlighted.
- Submit button is disabled until validation passes.
- Backend validation is also implemented for safety.

## 6.8 Appointment Scheduling Module

Students can request appointments with faculty. The system checks timetable conflicts, leave conflicts, and existing appointment conflicts. Suggested available slots are shown to students. Faculty can accept or reject appointment requests.

## 6.9 Notification Module

Notifications are generated for messages, appointment updates, leave updates, announcements, and issue report updates. Users can mark notifications as read.

## 6.10 Announcement Module

Admin can publish announcements for all users, students, or faculty. Announcements are displayed in relevant dashboards.

## 6.11 Admin Dashboard Module

Admin can view user counts, appointment counts, message counts, announcements, pending leave requests, issue reports, notifications, and activity logs. Admin can also create faculty accounts and manage users.

## 6.12 Report and Feedback Module

Users can submit issue reports. Admin can update issue status as Open, In Review, or Resolved. The reporter receives notifications when the status changes.

## 6.13 Search and Filter Module

The system supports searching faculty, appointments, chats, messages, files, and logs. Appointment status filters and message type filters are also included.

## 6.14 System Logging and Monitoring Module

The system records activity logs such as login, logout, chat activity, user management actions, leave updates, and issue updates. Admin can filter logs by user, action, and date.

---

# 7. Implementation

## 7.1 Database Integration

SQLite is used as the database during development. Django models define all major tables. Migrations are used to create and update database schema. The database stores users, chats, files, appointments, timetable entries, leave records, notifications, announcements, issue reports, and logs.

## 7.2 Authentication and RBAC

Django's built-in authentication system is used for secure login and password hashing. A custom user role field is used to identify student, faculty, and admin users. Views are protected using role-based decorators so that unauthorized users cannot access restricted dashboards.

## 7.3 Chat Implementation

The chat module stores messages in the database with sender, receiver, timestamp, delivery status, message type, reply reference, and forward reference. Attachments are stored using a related attachment model. Message reactions are stored separately.

## 7.4 Faculty Availability Implementation

The faculty availability status is computed dynamically. If an approved leave exists for the current date, the status becomes On Leave. If manual status is set, it is used next. If a timetable slot is currently active, the status becomes In Class. Otherwise, the faculty is shown as Available.

## 7.5 Leave Validation Implementation

Leave validation is implemented both on the frontend and backend.

Frontend validation uses JavaScript to:

- Read From Date and To Date.
- Generate all dates in the selected range.
- Check whether any selected date is Sunday.
- Compare dates with national and festival holiday arrays.
- Show exact error messages.
- Highlight invalid date fields.
- Disable the Apply Leave button until the form becomes valid.

Backend validation uses Django form validation to ensure the same rules are enforced even if JavaScript is bypassed.

Validation messages:

- Sunday: "Leave cannot be applied on Sunday as it is already a weekly holiday."
- National holiday: "Leave cannot be applied on national holidays."
- Festival holiday: "Leave cannot be applied on government-declared holidays."
- Empty fields: "Please fill all required fields."

## 7.6 Appointment Implementation

Appointment requests are stored with student, faculty, date/time, reason, and status. Faculty can accept or reject pending appointments. The system prevents appointment creation during timetable class periods, approved leave, or already booked appointment slots.

## 7.7 Admin Implementation

Admin dashboard provides central control for user management, faculty creation, announcements, leave approvals, issue tracking, and activity monitoring. Admin can access read-only chat records using the Django admin panel.

## 7.8 User Interface Implementation

The UI is developed using Bootstrap and custom CSS. The portal includes MGIT branding, modern login page, responsive dashboards, clean cards, buttons, forms, dark mode toggle, status indicators, and WhatsApp-style chat layout.

## 7.9 Security Implementation

Security features include:

- Password hashing
- Role-based page access
- Session-based login/logout
- CSRF protection for forms
- Input validation through Django forms
- File upload validation
- Backend validation for leave and appointment workflows

---

# 8. Testing and Results

## 8.1 Testing Table

| Test Case | Expected Result | Actual Result | Status |
| --- | --- | --- | --- |
| Student registration | Student account should be created | Account created successfully | Pass |
| Role-based login | User should go to correct dashboard | Correct dashboard opened | Pass |
| Faculty creation by admin | Admin should create faculty account | Faculty account created | Pass |
| Student-faculty chat | Message should be stored and displayed | Message visible in chat history | Pass |
| File attachment upload | Valid file should upload | File uploaded and previewed | Pass |
| Invalid file upload | Invalid file should be blocked | Validation shown | Pass |
| Appointment request | Student should request appointment | Request saved as pending | Pass |
| Appointment conflict | Conflicting slot should be blocked | Conflict prevented | Pass |
| Faculty accept appointment | Status should become accepted | Status updated | Pass |
| Faculty reject appointment | Status should become rejected | Status updated | Pass |
| Timetable add | Timetable entry should save | Entry displayed by weekday | Pass |
| Timetable delete | Entry should be removed | Entry deleted | Pass |
| Leave on Sunday | Leave should be blocked | Error message displayed | Pass |
| Leave on national holiday | Leave should be blocked | Error message displayed | Pass |
| Leave on festival holiday | Leave should be blocked | Error message displayed | Pass |
| Empty leave fields | Submit should be disabled | Submit disabled and error shown | Pass |
| Admin leave approval | Leave should be approved/rejected | Status updated | Pass |
| Issue report submission | Issue should be saved | Issue visible to admin | Pass |
| Issue status update | Reporter should receive update | Notification generated | Pass |
| Logout | Session should end | User logged out | Pass |

## 8.2 Results

The project successfully provides a centralized portal for academic communication between students, faculty, and administrators. The role-based dashboards work correctly. Chat, appointments, faculty availability, timetable, leave management, notifications, announcements, issue reporting, and admin monitoring features are functional.

The advanced leave validation improves reliability by preventing unnecessary leave applications on Sundays and holidays. The UI is responsive and supports a clean user experience across major pages.

---

# 9. Conclusion and Future Scope

## 9.1 Conclusion

The Student Faculty Chat and Availability Portal provides an effective solution for centralized academic communication. It reduces confusion in student-faculty interaction by providing faculty availability, chat, appointments, notifications, timetable, leave management, and admin monitoring in one platform.

The project improves communication transparency, reduces manual appointment handling, and provides structured dashboards for each user role. Advanced leave validation ensures that leave applications follow institutional rules and avoid weekly and holiday conflicts.

## 9.2 Future Scope

Future improvements can include:

- True WebSocket-based real-time chat.
- Push notifications.
- Progressive Web App support.
- Voice message recording.
- AI-based smart reply suggestions.
- AI appointment scheduler.
- AI chat summarizer.
- AI doubt solver.
- Cloud deployment.
- Email/SMS OTP verification.
- Advanced analytics dashboard.

---

# 10. Bibliography

1. Django Documentation, https://docs.djangoproject.com/
2. Bootstrap Documentation, https://getbootstrap.com/
3. Python Documentation, https://docs.python.org/
4. SQLite Documentation, https://www.sqlite.org/docs.html
5. MDN Web Docs - JavaScript, https://developer.mozilla.org/
6. GitHub Docs, https://docs.github.com/
7. OWASP Web Security Guidelines, https://owasp.org/
8. Bootstrap Icons Documentation, https://icons.getbootstrap.com/

---

# Appendix A: Project Setup and Run Commands

To activate the virtual environment:

```cmd
venv\Scripts\activate
```

To run migrations:

```cmd
python manage.py migrate
```

To create admin user:

```cmd
python manage.py createsuperuser
```

To start the server:

```cmd
python manage.py runserver
```

Open the project:

```text
http://127.0.0.1:8000/
```

# Appendix B: GitHub Upload Commands

```cmd
cd C:\Users\raksh\OneDrive\Desktop\darling
git init
git add .
git status
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/student-faculty-chat-availability-portal.git
git push -u origin main
```

# Appendix C: Screenshot Checklist

Add screenshots for the following pages before final submission:

1. Login page
2. Student registration page
3. Student dashboard
4. Faculty dashboard
5. Admin dashboard
6. Faculty directory
7. Chat interface
8. Appointment request page
9. Leave validation error for Sunday
10. Leave validation error for national holiday
11. Leave validation error for festival holiday
12. Admin leave approval
13. Issue report tracking
14. GitHub repository page

