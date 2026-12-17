from datetime import datetime

def record_payroll_event(employee_id, event_type, amount, metadata=None):
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "employee_id": employee_id,
        "event": event_type,
        "amount": round(float(amount), 2),
        "metadata": metadata or {},
    }

def format_audit_entry(entry):
    return f"[{entry['timestamp']}] [{entry['employee_id']}] {entry['event']}: {entry['amount']:.2f}"

def filter_events_by_type(entries, event_type):
    return [e for e in entries if e.get("event") == event_type]

def summarize_audit_totals(entries):
    totals = {}
    for entry in entries:
        ev = entry.get("event", "unknown")
        totals[ev] = round(totals.get(ev, 0.0) + float(entry.get("amount", 0.0)), 2)
    return totals
