from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


def gamestate(board: list[str]) -> str:
    cells = "".join(board)
    x, o = cells.count("X"), cells.count("O")
    if o > x:
        raise Failure("Wrong turn order: O started")
    if x > o + 1:
        raise Failure("Wrong turn order: X went twice")
    lines = [board[r] for r in range(3)] + ["".join(board[r][c] for r in range(3)) for c in range(3)]
    lines += ["".join(board[i][i] for i in range(3)), "".join(board[i][2 - i] for i in range(3))]
    x_won, o_won = "XXX" in lines, "OOO" in lines
    if (x_won and o_won) or (x_won and x != o + 1) or (o_won and x != o):
        raise Failure("Impossible board: game should have ended after the game was won")
    if x_won or o_won:
        return "win"
    if " " not in cells:
        return "draw"
    return "ongoing"
