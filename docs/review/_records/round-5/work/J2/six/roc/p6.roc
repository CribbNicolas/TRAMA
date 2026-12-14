expect top([], 3) == []

expect {
    orders = [
        { id: 1, customer: "a", total: 5, status: Paid },
        { id: 2, customer: "b", total: 7, status: Paid },
        { id: 3, customer: "a", total: 1, status: Pending },
    ]
    top(orders, 1).len() <= 1
}
