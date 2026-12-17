from overtime import compute_overtime_pay

def calculate_total_pay(hourly_rate, regular_hours, overtime_hours=0):
    regular_pay = round(hourly_rate * regular_hours, 2)
    ot_pay = compute_overtime_pay(hourly_rate, overtime_hours)
    return round(regular_pay + ot_pay, 2)
