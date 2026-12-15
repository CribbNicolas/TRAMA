"""Lap-tracking stopwatch driven by simulated time."""

READY = "ready"
RUNNING = "running"
STOPPED = "stopped"


class StopwatchError(Exception):
    pass


def parse_time(text):
    """Parse 'HH:MM:SS' (two or more hour digits) into seconds."""
    parts = text.split(":")
    if len(parts) != 3:
        raise ValueError(f"invalid time: {text!r}")
    h, m, s = parts
    if len(h) < 2 or len(m) != 2 or len(s) != 2:
        raise ValueError(f"invalid time: {text!r}")
    if not (h.isdigit() and m.isdigit() and s.isdigit()) or not (h + m + s).isascii():
        raise ValueError(f"invalid time: {text!r}")
    hours, minutes, seconds = int(h), int(m), int(s)
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"invalid time: {text!r}")
    return hours * 3600 + minutes * 60 + seconds


def format_time(seconds):
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


class Stopwatch:
    def __init__(self):
        self.state = READY
        self.current_lap = 0
        self.previous_laps = []

    def start(self):
        if self.state == RUNNING:
            raise StopwatchError("cannot start a running stopwatch")
        self.state = RUNNING

    def stop(self):
        if self.state != RUNNING:
            raise StopwatchError("cannot stop a stopwatch that is not running")
        self.state = STOPPED

    def lap(self):
        if self.state != RUNNING:
            raise StopwatchError("cannot lap a stopwatch that is not running")
        self.previous_laps.append(self.current_lap)
        self.current_lap = 0

    def reset(self):
        if self.state != STOPPED:
            raise StopwatchError("cannot reset a stopwatch that is not stopped")
        self.state = READY
        self.current_lap = 0
        self.previous_laps = []

    def advance(self, seconds):
        if self.state == RUNNING:
            self.current_lap += seconds

    @property
    def total(self):
        return self.current_lap + sum(self.previous_laps)


def run(operations):
    sw = Stopwatch()
    results = []
    commands = {"start": sw.start, "stop": sw.stop, "lap": sw.lap, "reset": sw.reset}
    for name, arg in operations:
        try:
            if name in commands:
                commands[name]()
                results.append("ok")
            elif name == "advance":
                sw.advance(parse_time(arg))
                results.append("ok")
            elif name == "state":
                results.append(sw.state)
            elif name == "current_lap":
                results.append(format_time(sw.current_lap))
            elif name == "previous_laps":
                results.append("[" + ",".join(format_time(t) for t in sw.previous_laps) + "]")
            elif name == "total":
                results.append(format_time(sw.total))
            else:
                results.append("error")
        except (StopwatchError, ValueError):
            results.append("error")
    return results
