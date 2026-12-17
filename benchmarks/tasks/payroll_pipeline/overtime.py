from rates import calculate_overtime_rate

def compute_overtime_pay(hourly_rate, overtime_hours):
    if overtime_hours <= 0:
        return 0.0
    ot_rate = calculate_overtime_rate(hourly_rate)
    return round(ot_rate * overtime_hours, 2)
