from datetime import timedelta


LEAVE_VALIDATION_MESSAGES = {
    'sunday': 'Leave cannot be applied on Sunday as it is already a weekly holiday.',
    'national': 'Leave cannot be applied on national holidays.',
    'festival': 'Leave cannot be applied on government-declared holidays.',
    'empty': 'Please fill all required fields.',
}


NATIONAL_HOLIDAY_MONTH_DAYS = {
    (1, 26): 'Republic Day',
    (8, 15): 'Independence Day',
    (10, 2): 'Gandhi Jayanti',
}


# Central gazetted/festival holidays used by the portal. Update this list yearly.
LEAVE_HOLIDAYS = [
    {'date': '2026-03-04', 'name': 'Holi', 'type': 'festival'},
    {'date': '2026-03-21', 'name': 'Id-ul-Fitr', 'type': 'festival'},
    {'date': '2026-03-26', 'name': 'Ram Navami', 'type': 'festival'},
    {'date': '2026-03-31', 'name': 'Mahavir Jayanti', 'type': 'festival'},
    {'date': '2026-04-03', 'name': 'Good Friday', 'type': 'festival'},
    {'date': '2026-05-01', 'name': 'Buddha Purnima', 'type': 'festival'},
    {'date': '2026-05-27', 'name': 'Id-ul-Zuha (Bakrid)', 'type': 'festival'},
    {'date': '2026-06-26', 'name': 'Muharram', 'type': 'festival'},
    {'date': '2026-08-26', 'name': 'Id-e-Milad', 'type': 'festival'},
    {'date': '2026-09-04', 'name': 'Janmashtami', 'type': 'festival'},
    {'date': '2026-10-20', 'name': 'Dussehra', 'type': 'festival'},
    {'date': '2026-11-08', 'name': 'Diwali (Deepavali)', 'type': 'festival'},
    {'date': '2026-11-24', 'name': 'Guru Nanak Jayanti', 'type': 'festival'},
    {'date': '2026-12-25', 'name': 'Christmas Day', 'type': 'festival'},
]


def _date_key(value):
    return value.isoformat()


def _holiday_lookup():
    return {holiday['date']: holiday for holiday in LEAVE_HOLIDAYS}


def iter_date_range(start_date, end_date):
    current = start_date
    while current <= end_date:
        yield current
        current += timedelta(days=1)


def get_leave_date_blockers(start_date, end_date):
    blockers = []
    holiday_lookup = _holiday_lookup()

    for selected_date in iter_date_range(start_date, end_date):
        if selected_date.weekday() == 6:
            blockers.append(
                {
                    'date': selected_date,
                    'name': 'Sunday',
                    'type': 'sunday',
                    'message': LEAVE_VALIDATION_MESSAGES['sunday'],
                }
            )

        national_name = NATIONAL_HOLIDAY_MONTH_DAYS.get((selected_date.month, selected_date.day))
        if national_name:
            blockers.append(
                {
                    'date': selected_date,
                    'name': national_name,
                    'type': 'national',
                    'message': LEAVE_VALIDATION_MESSAGES['national'],
                }
            )

        holiday = holiday_lookup.get(_date_key(selected_date))
        if holiday:
            blockers.append(
                {
                    'date': selected_date,
                    'name': holiday['name'],
                    'type': holiday['type'],
                    'message': LEAVE_VALIDATION_MESSAGES['festival'],
                }
            )

    return blockers


def serialize_leave_holidays():
    holidays = [
        {
            'date': f'{year}-{month:02d}-{day:02d}',
            'name': name,
            'type': 'national',
        }
        for year in range(2026, 2031)
        for (month, day), name in NATIONAL_HOLIDAY_MONTH_DAYS.items()
    ]
    holidays.extend(LEAVE_HOLIDAYS)
    return holidays
