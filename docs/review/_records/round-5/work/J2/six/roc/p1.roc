Status : [Pending, Paid, Refunded]
Order : { id : U64, customer : Str, total : I64, status : Status }

top : List(Order), U64 -> List((Str, I64))
top = |orders, n| {
    var $totals = Dict.empty()
    for o in orders {
        if o.status == Paid {
            $totals = $totals.insert(o.customer, $totals.get(o.customer).with_default(0) + o.total)
        }
    }
    $totals.to_list().sort_with(|a, b| I64.compare(b.1, a.1)).take_first(n)
}
