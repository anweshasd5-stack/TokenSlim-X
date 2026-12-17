def normalize_note(text):
    return " ".join(text.strip().split())

def truncate_note(text, limit=120):
    cleaned = normalize_note(text)
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3] + "..."
