import re

_TIME_RE = re.compile(r"^(\d{2,}):([0-5]\d):([0-5]\d)$")


def parse_time(text):
    """Parse 'HH:MM:SS' into seconds; return None if invalid."""
    m = _TIME_RE.match(text)
    if not m:
        return None
    h, mnt, s = (int(g) for g in m.groups())
    return h * 3600 + mnt * 60 + s


def format_time(seconds):
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


class Stopwatch:
    READY = "ready"
    RUNNING = "running"
    STOPPED = "stopped"

    def __init__(self):
        self.state = self.READY
        self.current = 0
        self.laps = []

    def start(self):
        if self.state not in (self.READY, self.STOPPED):
            return False
        self.state = self.RUNNING
        return True

    def stop(self):
        if self.state != self.RUNNING:
            return False
        self.state = self.STOPPED
        return True

    def lap(self):
        if self.state != self.RUNNING:
            return False
        self.laps.append(self.current)
        self.current = 0
        return True

    def reset(self):
        if self.state != self.STOPPED:
            return False
        self.state = self.READY
        self.current = 0
        self.laps = []
        return True

    def advance(self, seconds):
        if self.state == self.RUNNING:
            self.current += seconds

    def total(self):
        return self.current + sum(self.laps)


def run(operations):
    sw = Stopwatch()
    commands = {"start": sw.start, "stop": sw.stop, "lap": sw.lap, "reset": sw.reset}
    results = []
    for name, arg in operations:
        if name in commands:
            results.append("ok" if commands[name]() else "error")
        elif name == "advance":
            secs = parse_time(arg)
            if secs is None:
                results.append("error")
            else:
                sw.advance(secs)
                results.append("ok")
        elif name == "state":
            results.append(sw.state)
        elif name == "current_lap":
            results.append(format_time(sw.current))
        elif name == "previous_laps":
            results.append("[" + ",".join(format_time(t) for t in sw.laps) + "]")
        elif name == "total":
            results.append(format_time(sw.total()))
        else:
            results.append("error")
    return results
