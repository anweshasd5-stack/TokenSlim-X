RATES = {"USD": 1.0, "EUR": 0.92, "INR": 83.5, "GBP": 0.79}

def convert_currency(amount, from_code="USD", to_code="USD"):
    if from_code not in RATES or to_code not in RATES:
        raise ValueError("Unsupported currency")
    usd = amount / RATES[from_code]
    return round(usd * RATES[to_code], 2)
