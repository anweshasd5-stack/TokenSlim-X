def render_header(company_name, invoice_id):
    return f"=== {company_name} | INV-{invoice_id} ==="

def render_footer(notes="Thank you for your business."):
    return f"--- {notes} ---"

def export_pdf_bytes(header, body, footer):
    return f"{header}\n{body}\n{footer}".encode("utf-8")
