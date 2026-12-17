def make_audit_entry(event_type, actor, payload):
    return {"event": event_type, "actor": actor, "payload": payload}

def format_audit_line(entry):
    return f"[{entry['event']}] by {entry['actor']}: {entry['payload']}"
