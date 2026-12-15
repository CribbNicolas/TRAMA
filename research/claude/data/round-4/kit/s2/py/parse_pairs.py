def parse_pairs(text: str) -> list[tuple[str, str]]:
    """Parse `key=value` entries separated by semicolons.

    Later values replace earlier ones; each key keeps the position of its first
    occurrence. Entries without '=' (including empty ones) are ignored.
    """
    settings: dict[str, str] = {}
    for entry in text.split(";"):
        key, sep, value = entry.partition("=")
        if not sep:
            continue
        settings[key.strip(" ")] = value.strip(" ")
    return list(settings.items())
