def hms(seconds: int) -> str:
    """Format a duration as H:MM:SS with unpadded hours."""
    minutes, secs = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}"
