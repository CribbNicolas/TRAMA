from __future__ import annotations


PARTS = [("house that Jack built", ""), ("malt", "lay in"), ("rat", "ate"), ("cat", "killed"), ("dog", "worried"),
         ("cow with the crumpled horn", "tossed"), ("maiden all forlorn", "milked"), ("man all tattered and torn", "kissed"),
         ("priest all shaven and shorn", "married"), ("rooster that crowed in the morn", "woke"),
         ("farmer sowing his corn", "kept"), ("horse and the hound and the horn", "belonged to")]


def recite(start_verse: int, end_verse: int) -> list[str]:
    def verse(n: int) -> str:
        text = f"This is the {PARTS[n][0]}"
        for i in range(n, 0, -1):
            text += f" that {PARTS[i][1]} the {PARTS[i - 1][0]}"
        return text + "."
    return [verse(n - 1) for n in range(start_verse, end_verse + 1)]
