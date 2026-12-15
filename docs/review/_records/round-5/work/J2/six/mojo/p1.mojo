@fieldwise_init
struct Order(Copyable, Movable):
    var id: Int
    var customer: String
    var total: Int
    var paid: Bool

@fieldwise_init
struct Total(Copyable, Movable):
    var customer: String
    var total: Int

def by_total_desc(a: Total, b: Total) -> Bool:
    return a.total > b.total

def top(orders: List[Order], n: Int) -> List[Total]:
    var totals = Dict[String, Int]()
    for o in orders:
        if o.paid:
            totals[o.customer] = totals.get(o.customer, 0) + o.total
    var ranked = List[Total]()
    for item in totals.items():
        ranked.append(Total(item.key, item.value))
    sort(ranked, by_total_desc)
    while len(ranked) > n:
        _ = ranked.pop()
    return ranked.copy()
