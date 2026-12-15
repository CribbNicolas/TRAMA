from collections import defaultdict
from dataclasses import dataclass


@dataclass
class Sale:
    region: str
    amount: int


def totals(sales: list[Sale]) -> list[tuple[str, int]]:
    acc: dict[str, int] = defaultdict(int)
    for s in sales:
        acc[s.region] += s.amount
    return sorted(acc.items(), key=lambda kv: kv[1], reverse=True)
