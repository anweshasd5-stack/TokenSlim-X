BASE_OVERTIME_MULTIPLIER = 1.5

def calculate_overtime_rate(hourly_rate, multiplier=BASE_OVERTIME_MULTIPLIER):
    """Calculate the overtime hourly rate."""
    if hourly_rate <= 0:
        return 0.0
    # BUG: adds multiplier instead of multiplying
    return round(hourly_rate + multiplier, 2)
