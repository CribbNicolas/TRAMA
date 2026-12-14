function top(orders: Order[], n: number): [CustomerId, number][] {
  const totals = new Map<CustomerId, number>();
  for (const order of orders) {
    if (order.status.kind === "paid") {
      totals.set(order.customer, (totals.get(order.customer) ?? 0) + order.total);
    }
  }
  return [...totals.entries()].sort((a, b) => b[1] - a[1]).slice(0, n);
}
