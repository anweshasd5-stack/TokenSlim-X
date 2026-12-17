from tax import calculate_tax

def apply_discount(subtotal, discount_percent):
    if discount_percent <= 0:
        return subtotal
    return round(subtotal * (1 - discount_percent / 100.0), 2)

def compute_line_total(unit_price, quantity, discount_percent=0.0, tax_rate=0.18):
    subtotal = unit_price * quantity
    discounted = apply_discount(subtotal, discount_percent)
    tax = calculate_tax(discounted, tax_rate)
    return round(discounted + tax, 2)
