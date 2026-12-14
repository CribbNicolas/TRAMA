class Pending: pass
class Paid: pass
@dataclass(frozen=True)
class Refunded:
    reason: str
type Status = Pending | Paid | Refunded
CustomerId = NewType("CustomerId", str)
type Money = int
@dataclass(frozen=True)
class Order:
    id: Nat
    customer: CustomerId
    total: Money
    status: Status

def top(orders: list[Order], n: Nat) -> list[tuple[CustomerId, Money]]:
    return take(
        sorted(
            map(
                group_by([o for o in orders if o.status == Paid()], lambda o: o.customer),
                lambda c, os: (c, sum_by(os, lambda o: o.total)),
            ),
            key=lambda t: t[1],
            reverse=True,
        ),
        n,
    )

@law
def top_is_bounded(orders: list[Order], n: Nat):
    return len(top(orders, n)) <= n
