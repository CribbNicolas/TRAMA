use std::collections::HashMap;

#[derive(Default)]
pub struct Ledger { pub balances: HashMap<String, i64>, pub count: u64 }

pub fn deposit(ledger: &mut Ledger, account: &str, amount: i64) {
    *ledger.balances.entry(account.to_string()).or_insert(0) += amount;
    ledger.count += 1;
}

pub fn deposit_all(ledger: &mut Ledger, deposits: &[(String, i64)]) {
    for (account, amount) in deposits { deposit(ledger, account, *amount); }
}
