def parse_pairs(text: str) -> list[tuple[str, str]]:
    """Parse 'key=value' entries separated by semicolons.

    Entries without '=' are ignored. Later values replace earlier ones while
    the key keeps the position of its first occurrence.
    """
    settings: dict[str, str] = {}
    for entry in text.split(";"):
        key, sep, value = entry.partition("=")
        if not sep:
            continue
        settings[key.strip(" ")] = value.strip(" ")
    return list(settings.items())
