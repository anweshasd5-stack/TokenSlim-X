def build_slip_email(employee_name, net_pay, pay_period="current month"):
    return {
        "subject": f"Payslip for {employee_name} ({pay_period})",
        "body": (
            f"Hello {employee_name},\n\n"
            f"Your net pay for {pay_period} is {net_pay:.2f}.\n"
            "Please contact HR if you notice any discrepancy."
        ),
    }

def build_discrepancy_alert(employee_id, expected, actual):
    diff = round(actual - expected, 2)
    return {
        "subject": f"Payroll Discrepancy Alert: {employee_id}",
        "body": f"Expected {expected:.2f}, got {actual:.2f} (diff: {diff:+.2f}).",
    }
