use std::collections::HashMap;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Account {
    pub name: String,
    pub cents: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Transfer {
    pub from: String,
    pub to: String,
    pub cents: u64,
}

/// Applies transfers in order and returns the accounts afterwards, in their original order.
///
/// A transfer is skipped when either name is not an account, when both names are the
/// same, or when the source holds less than the amount.
pub fn ledger(accounts: &[Account], transfers: &[Transfer]) -> Vec<Account> {
    let mut result = accounts.to_vec();
    let index: HashMap<&str, usize> = accounts
        .iter()
        .enumerate()
        .map(|(i, a)| (a.name.as_str(), i))
        .collect();

    for t in transfers {
        let (Some(&src), Some(&dst)) = (index.get(t.from.as_str()), index.get(t.to.as_str()))
        else {
            continue;
        };
        if src == dst || result[src].cents < t.cents {
            continue;
        }
        result[src].cents -= t.cents;
        result[dst].cents += t.cents;
    }
    result
}
