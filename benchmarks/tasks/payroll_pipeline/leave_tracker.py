def deduct_leave(balance, days_taken):
    if days_taken < 0:
        raise ValueError("days_taken must be non-negative")
    return round(max(0.0, balance - days_taken), 2)

def accrue_monthly_leave(balance, monthly_rate=1.5, max_carry_forward=30.0):
    return round(min(balance + monthly_rate, max_carry_forward), 2)

def calculate_unpaid_days(requested_days, available_balance):
    if requested_days <= available_balance:
        return 0.0
    return round(requested_days - available_balance, 2)
