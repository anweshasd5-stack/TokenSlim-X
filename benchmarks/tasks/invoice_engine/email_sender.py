def format_email_subject(invoice_id):
    return f"Invoice #{invoice_id} from Billing"

def build_email_body(customer_name, amount_due):
    return f"Hi {customer_name},\n\nYour invoice total is ${amount_due:.2f}. Please pay within 30 days."

def send_invoice_email(to_address, subject, body):
    return {"status": "queued", "to": to_address, "subject": subject, "length": len(body)}
