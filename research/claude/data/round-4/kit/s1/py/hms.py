def hms(seconds: int) -> str:
    """Format seconds as H:MM:SS with unpadded hours."""
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    return f"{h}:{m:02d}:{s:02d}"
