from __future__ import annotations


RANKS = {str(n): n for n in range(2, 11)} | {"J": 11, "Q": 12, "K": 13, "A": 14}


def best_hands(hands: list[str]) -> list[str]:
    scores = [_score(hand) for hand in hands]
    best = max(scores)
    return [hand for hand, s in zip(hands, scores) if s == best]


def _score(hand: str):
    cards = hand.split()
    ranks = sorted((RANKS[c[:-1]] for c in cards), reverse=True)
    suits = {c[-1] for c in cards}
    if ranks == [14, 5, 4, 3, 2]:
        ranks = [5, 4, 3, 2, 1]
    groups = sorted(((ranks.count(r), r) for r in set(ranks)), reverse=True)
    counts = [g[0] for g in groups]
    order = [g[1] for g in groups]
    straight = len(set(ranks)) == 5 and ranks[0] - ranks[4] == 4
    flush = len(suits) == 1
    if straight and flush:
        kind = 8
    elif counts == [4, 1]:
        kind = 7
    elif counts == [3, 2]:
        kind = 6
    elif flush:
        kind = 5
    elif straight:
        kind = 4
    elif counts == [3, 1, 1]:
        kind = 3
    elif counts == [2, 2, 1]:
        kind = 2
    elif counts == [2, 1, 1, 1]:
        kind = 1
    else:
        kind = 0
    return (kind, order)
