from rates import calculate_overtime_rate
from payroll import calculate_total_pay

def test_calculate_overtime_rate():
    assert calculate_overtime_rate(100.0) == 150.0
    assert calculate_overtime_rate(0.0) == 0.0

def test_calculate_total_pay():
    # 40 regular hrs @ 100 + 10 OT hrs @ 150 = 5500
    assert calculate_total_pay(100.0, 40, 10) == 5500.0
