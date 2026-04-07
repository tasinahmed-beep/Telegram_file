def normalize_reference(value: str) -> str:
    return value.strip().upper()


def looks_like_reference(value: str) -> bool:
    normalized = normalize_reference(value)
    return normalized.startswith("REF-") and normalized[4:].isdigit()
