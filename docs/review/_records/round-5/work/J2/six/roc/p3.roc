Ledger : { balances : Dict(Str, I64), count : U64 }

deposit : Ledger, Str, I64 -> Ledger
deposit = |ledger, account, amount| {
    old = ledger.balances.get(account).with_default(0)
    { balances: ledger.balances.insert(account, old + amount), count: ledger.count + 1 }
}

deposit_all : Ledger, List((Str, I64)) -> Ledger
deposit_all = |ledger, deposits| {
    var $l = ledger
    for (account, amount) in deposits {
        $l = deposit($l, account, amount)
    }
    $l
}
