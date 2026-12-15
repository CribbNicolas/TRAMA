struct Ledger { var balances: [String: Int] = [:]; var count = 0 }

func deposit(_ ledger: inout Ledger, _ account: String, _ amount: Int) {
    ledger.balances[account, default: 0] += amount
    ledger.count += 1
}

func depositAll(_ ledger: inout Ledger, _ deposits: [(String, Int)]) {
    for (account, amount) in deposits { deposit(&ledger, account, amount) }
}
