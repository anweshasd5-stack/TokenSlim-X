from pricing import compute_line_total

def build_invoice_total(items, discount_percent=0.0, tax_rate=0.18):
    """items: list of (unit_price, quantity) tuples."""
    total = 0.0
    for unit_price, quantity in items:
        total += compute_line_total(unit_price, quantity, discount_percent, tax_rate)
    return round(total, 2)
