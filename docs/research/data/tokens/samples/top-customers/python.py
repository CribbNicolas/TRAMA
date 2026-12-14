from collections import defaultdict


def top(orders, n):
    totals = defaultdict(int)
    for order in orders:
        if order.status == Status.PAID:
            totals[order.customer] += order.total
    return sorted(totals.items(), key=lambda item: item[1], reverse=True)[:n]
