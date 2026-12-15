from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Label:
    value: float
    unit: str
    tolerance: str | None


VALUES = ["black", "brown", "red", "orange", "yellow", "green", "blue", "violet", "grey", "white"]
TOLERANCE = {"grey": "±0.05%", "violet": "±0.1%", "blue": "±0.25%", "green": "±0.5%",
             "brown": "±1%", "red": "±2%", "gold": "±5%", "silver": "±10%"}


def label_decoder(colors: list[str]) -> Label:
    if len(colors) == 1:
        return Label(value=float(VALUES.index(colors[0])), unit="ohms", tolerance=None)
    digits = colors[:-2]
    number = 0
    for color in digits:
        number = number * 10 + VALUES.index(color)
    ohms = number * 10 ** VALUES.index(colors[-2])
    for scale, unit in [(10 ** 9, "gigaohms"), (10 ** 6, "megaohms"), (10 ** 3, "kiloohms"), (1, "ohms")]:
        if ohms >= scale or scale == 1:
            return Label(value=ohms / scale, unit=unit, tolerance=TOLERANCE[colors[-1]])
    raise AssertionError
