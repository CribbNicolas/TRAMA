from dataclasses import dataclass


@dataclass
class Account:
    name: str
    cents: int


@dataclass
class Transfer:
    from_: str  # "from" is a reserved word in Python
    to: str
    cents: int


def ledger(accounts: list[Account], transfers: list[Transfer]) -> list[Account]:
    """Apply transfers in order and return the resulting accounts in original order.

    A transfer is skipped when either name is unknown, both names are the same,
    or the source holds less than the amount. The input accounts are not modified.
    """
    result = [Account(a.name, a.cents) for a in accounts]
    index = {a.name: i for i, a in enumerate(result)}
    for t in transfers:
        src = index.get(t.from_)
        dst = index.get(t.to)
        if src is None or dst is None or src == dst:
            continue
        if result[src].cents < t.cents:
            continue
        result[src].cents -= t.cents
        result[dst].cents += t.cents
    return result
