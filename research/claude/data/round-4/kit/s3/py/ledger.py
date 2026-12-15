from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    name: str
    cents: int


@dataclass(frozen=True)
class Transfer:
    from_: str  # "from" is a reserved word in Python
    to: str
    cents: int


def ledger(accounts: list[Account], transfers: list[Transfer]) -> list[Account]:
    """Apply transfers in order and return the accounts in their original order.

    A transfer is skipped when either name is unknown, both names are equal,
    or the source holds less than the amount.
    """
    names = [a.name for a in accounts]
    balances = [a.cents for a in accounts]
    index = {name: i for i, name in enumerate(names)}
    for t in transfers:
        src = index.get(t.from_)
        dst = index.get(t.to)
        if src is None or dst is None or src == dst:
            continue
        if balances[src] < t.cents:
            continue
        balances[src] -= t.cents
        balances[dst] += t.cents
    return [Account(name, cents) for name, cents in zip(names, balances)]
