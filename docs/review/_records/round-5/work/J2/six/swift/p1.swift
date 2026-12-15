enum Status { case pending, paid, refunded }
struct Order { var id: UInt; var customer: String; var total: Int; var status: Status }

func top(_ orders: [Order], _ n: Int) -> [(String, Int)] {
    var totals: [String: Int] = [:]
    var seen: [String] = []
    for o in orders where o.status == .paid {
        if totals[o.customer] == nil { seen.append(o.customer) }
        totals[o.customer, default: 0] += o.total
    }
    let ranked = seen.enumerated().sorted {
        (totals[$0.element]!, $1.offset) > (totals[$1.element]!, $0.offset)
    }
    return ranked.prefix(n).map { ($0.element, totals[$0.element]!) }
}
