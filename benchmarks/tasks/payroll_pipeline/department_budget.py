def remaining_budget(allocated, spent):
    return round(allocated - spent, 2)

def is_over_budget(allocated, spent):
    return spent > allocated

def utilization_ratio(allocated, spent):
    if allocated <= 0:
        return 0.0
    return round((spent / allocated) * 100.0, 2)

def forecast_quarter_end(monthly_spend, months_remaining, current_spent):
    projected = current_spent + (monthly_spend * months_remaining)
    return round(projected, 2)
