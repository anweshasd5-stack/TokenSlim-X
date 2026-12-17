PUBLIC_HOLIDAYS = {
    "2026-01-26": "Republic Day",
    "2026-08-15": "Independence Day",
    "2026-10-02": "Gandhi Jayanti",
    "2026-12-25": "Christmas Day",
}

def is_public_holiday(date_str):
    return date_str in PUBLIC_HOLIDAYS

def get_holiday_name(date_str):
    return PUBLIC_HOLIDAYS.get(date_str)

def list_holidays_for_month(year_month):
    return {d: name for d, name in PUBLIC_HOLIDAYS.items() if d.startswith(year_month)}
