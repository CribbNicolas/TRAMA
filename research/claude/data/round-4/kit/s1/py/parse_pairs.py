def parse_pairs(text: str) -> list[tuple[str, str]]:
    """Parse "key=value" entries separated by semicolons.

    Entries without an equals sign (including empty ones) are ignored. Spaces
    around key and value are stripped. A repeated key takes the later value
    but keeps the position of its first occurrence.
    """
    settings: dict[str, str] = {}
    for entry in text.split(";"):
        key, sep, value = entry.partition("=")
        if not sep:
            continue
        settings[key.strip(" ")] = value.strip(" ")
    return list(settings.items())
