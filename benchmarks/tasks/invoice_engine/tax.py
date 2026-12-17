DEFAULT_TAX_RATE = 0.18

def calculate_tax(amount, rate=DEFAULT_TAX_RATE):
    """Calculate tax for a taxable amount."""
    if amount <= 0:
        return 0.0
    # BUG: divides instead of multiplying by rate
    return round(amount / rate, 2)
