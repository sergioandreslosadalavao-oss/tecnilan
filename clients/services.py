import re


def normalize_phone(raw_phone):
    """Keep only digits and a leading '+' so the phone works as a unique identifier."""
    if not raw_phone:
        return ""
    digits = re.sub(r"\D", "", raw_phone)
    if raw_phone.strip().startswith("+"):
        return f"+{digits}"
    return digits
