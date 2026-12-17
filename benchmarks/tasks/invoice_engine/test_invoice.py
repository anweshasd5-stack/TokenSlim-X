from invoice import build_invoice_total
from tax import calculate_tax

def test_calculate_tax():
    assert calculate_tax(100.0, 0.18) == 18.0
    assert calculate_tax(0.0, 0.18) == 0.0

def test_invoice_total_with_discount():
    # (100 * 2) = 200 -> 10% discount = 180 -> 18% tax = 32.4 -> total = 212.4
    assert build_invoice_total([(100.0, 2)], discount_percent=10.0, tax_rate=0.18) == 212.4
