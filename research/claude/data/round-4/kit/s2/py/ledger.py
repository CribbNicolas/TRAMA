from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    name: str
    cents: int


@dataclass(frozen=True)
class Transfer:
    from_: str  # trailing underscore because `from` is a keyword
    to: str
    cents: int


def ledger(accounts: list[Account], transfers: list[Transfer]) -> list[Account]:
    """Apply transfers in order and return the accounts in their original order.

    A transfer is skipped when either name is unknown, both names are the same,
    or the source balance is smaller than the amount.
    """
    names = [a.name for a in accounts]
    balances = {a.name: a.cents for a in accounts}
    for t in transfers:
        src, dst, amount = t.from_, t.to, t.cents
        if src == dst or src not in balances or dst not in balances:
            continue
        if balances[src] < amount:
            continue
        balances[src] -= amount
        balances[dst] += amount
    return [Account(name, balances[name]) for name in names]
