PUNCT = {"(": "lparen", ")": "rparen"}


def tokenize(source: str) -> list[tuple[str, object]]:
    tokens: list[tuple[str, object]] = []
    i = 0
    n = len(source)
    while i < n:
        c = source[i]
        if c.isspace():
            i += 1
        elif c.isdigit():
            start = i
            while i < n and source[i].isdigit():
                i += 1
            tokens.append(("num", int(source[start:i])))
        elif c.isalpha() or c == "_":
            start = i
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
            tokens.append(("ident", source[start:i]))
        elif c in "+-*/=":
            tokens.append(("op", c))
            i += 1
        elif c in PUNCT:
            tokens.append((PUNCT[c], c))
            i += 1
        else:
            raise ValueError(f"unexpected character {c!r} at {i}")
    return tokens
