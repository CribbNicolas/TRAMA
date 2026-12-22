from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


ARITHMETIC = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b}
NEEDS = {"+": 2, "-": 2, "*": 2, "/": 2, "dup": 1, "drop": 1, "swap": 2, "over": 2}


def is_number(word: str) -> bool:
    digits = word[1:] if word[0] == "-" else word
    return digits.isascii() and digits.isdigit()


def run(word, stack: list[int]) -> None:
    if isinstance(word, int):
        stack.append(word)
        return
    if len(stack) < NEEDS[word]:
        raise Failure("too few values on the stack")
    if word in ARITHMETIC:
        b, a = stack.pop(), stack.pop()
        stack.append(ARITHMETIC[word](a, b))
    elif word == "/":
        b, a = stack.pop(), stack.pop()
        if b == 0:
            raise Failure("divide by zero")
        quotient = abs(a) // abs(b)
        stack.append(quotient if (a < 0) == (b < 0) else -quotient)
    elif word == "dup":
        stack.append(stack[-1])
    elif word == "drop":
        stack.pop()
    elif word == "swap":
        stack[-1], stack[-2] = stack[-2], stack[-1]
    else:
        stack.append(stack[-2])


def evaluate(instructions: list[str]) -> list[int]:
    stack: list[int] = []
    defined: dict[str, list] = {}

    def meaning(word: str) -> list:
        """The built-in words and numbers a word stands for now."""
        if is_number(word):
            return [int(word)]
        if word in defined:
            return defined[word]
        if word in NEEDS:
            return [word]
        raise Failure("undefined operation")

    for line in instructions:
        words = iter(line.lower().split())
        for word in words:
            if word != ":":
                for part in meaning(word):
                    run(part, stack)
                continue
            name = next(words, None)
            if name is None or is_number(name):
                raise Failure("illegal operation")
            body = []
            for inner in words:
                if inner == ";":
                    break
                body += meaning(inner)
            defined[name] = body
    return stack


def evaluate_both(instructions_first: list[str], instructions_second: list[str]) -> list[list[int]]:
    return [evaluate(instructions_first), evaluate(instructions_second)]
