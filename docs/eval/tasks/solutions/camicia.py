from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GameResult:
    status: str
    cards: int
    tricks: int


def simulate_game(player_a: list[str], player_b: list[str]) -> GameResult:
    from collections import deque
    payment = {"J": 1, "Q": 2, "K": 3, "A": 4}
    decks = [deque(player_a), deque(player_b)]
    starter, cards, tricks = 0, 0, 0
    seen = set()
    while True:
        key = tuple(tuple(c if c in payment else "N" for c in deck) for deck in decks)
        if key in seen:
            return GameResult(status="loop", cards=cards, tricks=tricks)
        seen.add(key)
        pile: list[str] = []
        turn, owed, last = starter, 0, None
        while True:
            if not decks[turn]:
                winner = 1 - turn
                break
            card = decks[turn].popleft()
            pile.append(card)
            cards += 1
            if card in payment:
                owed, last, turn = payment[card], turn, 1 - turn
            elif owed:
                owed -= 1
                if owed == 0:
                    winner = last
                    break
            else:
                turn = 1 - turn
        decks[winner].extend(pile)
        tricks += 1
        starter = winner
        if not decks[1 - winner]:
            return GameResult(status="finished", cards=cards, tricks=tricks)
