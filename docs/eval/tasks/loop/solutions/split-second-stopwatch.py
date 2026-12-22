from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


def seconds_of(text: str) -> int:
    hours, minutes, seconds = map(int, text.split(":"))
    return hours * 3600 + minutes * 60 + seconds


def text_of(seconds: int) -> str:
    return f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}"


class Stopwatch:
    def __init__(self) -> None:
        self.now = "ready"
        self.lap_seconds = 0
        self.laps: list[int] = []

    def need(self, state: str) -> None:
        if self.now != state:
            raise Failure(f"the stopwatch is {self.now}, not {state}")

    def start(self) -> None:
        if self.now == "running":
            raise Failure("the stopwatch is already running")
        self.now = "running"

    def stop(self) -> None:
        self.need("running")
        self.now = "stopped"

    def lap(self) -> None:
        self.need("running")
        self.laps.append(self.lap_seconds)
        self.lap_seconds = 0

    def reset(self) -> None:
        self.need("stopped")
        self.now, self.lap_seconds, self.laps = "ready", 0, []

    def advance_time(self, by: str) -> None:
        if self.now == "running":
            self.lap_seconds += seconds_of(by)

    def state(self) -> str:
        return self.now

    def current_lap(self) -> str:
        return text_of(self.lap_seconds)

    def total(self) -> str:
        return text_of(self.lap_seconds + sum(self.laps))

    def previous_laps(self) -> list[str]:
        return [text_of(lap) for lap in self.laps]
