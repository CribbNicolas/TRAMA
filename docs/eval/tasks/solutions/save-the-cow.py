from __future__ import annotations

from dataclasses import dataclass


class Failure(Exception):
    """The declared failure: raise it, with any message."""


@dataclass
class GameState:
    state: str
    masked_word: str
    remaining_failures: int


def guess(word: str, guesses: list[str]) -> GameState:
    found: set[str] = set()
    remaining, state = 9, "Ongoing"
    for letter in guesses:
        if state == "Win":
            raise Failure("cannot guess after the game is won")
        if state == "Lose":
            raise Failure("cannot guess after the game is lost")
        if letter in word and letter not in found:
            found.add(letter)
            if all(c in found for c in word):
                state = "Win"
        elif remaining == 0:
            state = "Lose"
        else:
            remaining -= 1
    masked = "".join(c if c in found else "_" for c in word)
    return GameState(state=state, masked_word=masked, remaining_failures=remaining)
