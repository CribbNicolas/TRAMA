"""Stopwatch with lap times, driven by simulated time."""

READY = "ready"
RUNNING = "running"
STOPPED = "stopped"


def parse_time(text):
    """Parse HH:MM:SS (HH at least two digits) into seconds, or None if invalid."""
    parts = text.split(":")
    if len(parts) != 3:
        return None
    h, m, s = parts
    if len(h) < 2 or len(m) != 2 or len(s) != 2:
        return None
    if not (h.isascii() and h.isdigit() and m.isascii() and m.isdigit()
            and s.isascii() and s.isdigit()):
        return None
    mi, si = int(m), int(s)
    if mi >= 60 or si >= 60:
        return None
    return int(h) * 3600 + mi * 60 + si


def format_time(seconds):
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


class Stopwatch:
    def __init__(self):
        self.state = READY
        self.current = 0
        self.laps = []

    def start(self):
        if self.state not in (READY, STOPPED):
            return False
        self.state = RUNNING
        return True

    def stop(self):
        if self.state != RUNNING:
            return False
        self.state = STOPPED
        return True

    def lap(self):
        if self.state != RUNNING:
            return False
        self.laps.append(self.current)
        self.current = 0
        return True

    def reset(self):
        if self.state != STOPPED:
            return False
        self.state = READY
        self.current = 0
        self.laps = []
        return True

    def advance(self, seconds):
        if self.state == RUNNING:
            self.current += seconds

    def total(self):
        return self.current + sum(self.laps)


def run(operations):
    sw = Stopwatch()
    out = []
    commands = {"start": sw.start, "stop": sw.stop, "lap": sw.lap, "reset": sw.reset}
    for name, arg in operations:
        if name in commands:
            out.append("ok" if commands[name]() else "error")
        elif name == "advance":
            secs = parse_time(arg) if isinstance(arg, str) else None
            if secs is None:
                out.append("error")
            else:
                sw.advance(secs)
                out.append("ok")
        elif name == "state":
            out.append(sw.state)
        elif name == "current_lap":
            out.append(format_time(sw.current))
        elif name == "previous_laps":
            out.append("[" + ",".join(format_time(t) for t in sw.laps) + "]")
        elif name == "total":
            out.append(format_time(sw.total()))
        else:
            out.append("error")
    return out
