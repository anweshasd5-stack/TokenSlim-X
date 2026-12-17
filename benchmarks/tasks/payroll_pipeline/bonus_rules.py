RATING_BANDS = {5: 0.20, 4: 0.12, 3: 0.06, 2: 0.0, 1: 0.0}

def annual_performance_bonus(base_salary, rating):
    if base_salary <= 0:
        return 0.0
    return round(base_salary * RATING_BANDS.get(rating, 0.0), 2)

def festival_bonus(base_salary, fixed_pct=0.05, cap=15000.0):
    if base_salary <= 0:
        return 0.0
    return round(min(base_salary * fixed_pct, cap), 2)

def tenure_bonus(base_salary, years_of_service):
    if years_of_service < 2:
        return 0.0
    pct = min(0.02 * years_of_service, 0.15)
    return round(base_salary * pct, 2)

def total_bonus_payout(base_salary, rating, years_of_service):
    return round(
        annual_performance_bonus(base_salary, rating)
        + festival_bonus(base_salary)
        + tenure_bonus(base_salary, years_of_service),
        2,
    )
