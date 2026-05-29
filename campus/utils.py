from django.utils import timezone

from .models import FacultyAvailability


STATUS_LABELS = {
    FacultyAvailability.STATUS_AVAILABLE: 'Available',
    FacultyAvailability.STATUS_BUSY: 'Busy',
    FacultyAvailability.STATUS_IN_CLASS: 'In Class',
    FacultyAvailability.STATUS_ON_LEAVE: 'On Leave',
}


def get_faculty_status_snapshot(faculty, when=None, include_manual_override=True):
    moment = timezone.localtime(when or timezone.now())
    current_date = moment.date()
    current_time = moment.time()

    availability = getattr(faculty, 'availability_profile', None)
    manual_status = getattr(availability, 'manual_status', FacultyAvailability.STATUS_AVAILABLE)
    auto_reply_enabled = getattr(availability, 'auto_reply_enabled', False)
    auto_reply_text = getattr(availability, 'auto_reply_text', '')

    leaves = list(getattr(faculty, '_prefetched_objects_cache', {}).get('leave_requests', []))
    if not leaves:
        leaves = list(faculty.leave_requests.all())
    active_leave = next(
        (
            leave for leave in leaves
            if leave.status == 'approved' and leave.start_date <= current_date <= leave.end_date
        ),
        None,
    )
    if active_leave or manual_status == FacultyAvailability.STATUS_ON_LEAVE:
        return {
            'status_key': FacultyAvailability.STATUS_ON_LEAVE,
            'status_label': STATUS_LABELS[FacultyAvailability.STATUS_ON_LEAVE],
            'reason': 'Approved leave is active for this date.',
            'auto_reply_enabled': auto_reply_enabled,
            'auto_reply_text': auto_reply_text,
            'current_slot': None,
            'is_accepting_appointments': False,
        }

    if include_manual_override and manual_status in {
        FacultyAvailability.STATUS_BUSY,
        FacultyAvailability.STATUS_IN_CLASS,
    }:
        reason = 'Manual override is active.'
        if manual_status == FacultyAvailability.STATUS_IN_CLASS:
            reason = 'Manual in-class override is active.'
        return {
            'status_key': manual_status,
            'status_label': STATUS_LABELS[manual_status],
            'reason': reason,
            'auto_reply_enabled': auto_reply_enabled,
            'auto_reply_text': auto_reply_text,
            'current_slot': None,
            'is_accepting_appointments': manual_status == FacultyAvailability.STATUS_BUSY,
        }

    entries = list(getattr(faculty, '_prefetched_objects_cache', {}).get('timetable_entries', []))
    if not entries:
        entries = list(faculty.timetable_entries.filter(is_active=True))
    active_slot = next(
        (
            entry for entry in entries
            if entry.is_active
            and entry.weekday == moment.weekday()
            and entry.start_time <= current_time < entry.end_time
        ),
        None,
    )
    if active_slot:
        slot_reason = f'In class for {active_slot.subject}'
        if active_slot.room:
            slot_reason += f' in {active_slot.room}'
        return {
            'status_key': FacultyAvailability.STATUS_IN_CLASS,
            'status_label': STATUS_LABELS[FacultyAvailability.STATUS_IN_CLASS],
            'reason': slot_reason,
            'auto_reply_enabled': auto_reply_enabled,
            'auto_reply_text': auto_reply_text,
            'current_slot': active_slot,
            'is_accepting_appointments': False,
        }

    return {
        'status_key': FacultyAvailability.STATUS_AVAILABLE,
        'status_label': STATUS_LABELS[FacultyAvailability.STATUS_AVAILABLE],
        'reason': 'No leave or timetable conflict right now.',
        'auto_reply_enabled': auto_reply_enabled,
        'auto_reply_text': auto_reply_text,
        'current_slot': None,
        'is_accepting_appointments': True,
    }
