fn top(orders: &[Order], n: usize) -> Vec<(CustomerId, i64)> {
    let mut totals: IndexMap<CustomerId, i64> = IndexMap::new();
    for order in orders {
        if order.status == Status::Paid {
            *totals.entry(order.customer.clone()).or_insert(0) += order.total;
        }
    }
    let mut ranked: Vec<_> = totals.into_iter().collect();
    ranked.sort_by(|a, b| b.1.cmp(&a.1));
    ranked.truncate(n);
    ranked
}
