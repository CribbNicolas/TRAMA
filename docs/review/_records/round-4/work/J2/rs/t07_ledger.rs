use std::collections::HashMap;

#[derive(Debug, PartialEq)]
pub enum LedgerError {
    UnknownAccount(String),
    AccountExists(String),
    InsufficientFunds { account: String, balance: u64, needed: u64 },
}

#[derive(Default)]
pub struct Ledger {
    balances: HashMap<String, u64>,
}

impl Ledger {
    pub fn open(&mut self, account: &str, deposit: u64) -> Result<(), LedgerError> {
        if self.balances.contains_key(account) {
            return Err(LedgerError::AccountExists(account.to_string()));
        }
        self.balances.insert(account.to_string(), deposit);
        Ok(())
    }

    pub fn balance(&self, account: &str) -> Result<u64, LedgerError> {
        self.balances
            .get(account)
            .copied()
            .ok_or_else(|| LedgerError::UnknownAccount(account.to_string()))
    }

    pub fn transfer(&mut self, from: &str, to: &str, amount: u64) -> Result<(), LedgerError> {
        let available = self.balance(from)?;
        self.balance(to)?;
        if available < amount {
            return Err(LedgerError::InsufficientFunds {
                account: from.to_string(),
                balance: available,
                needed: amount,
            });
        }
        *self.balances.get_mut(from).unwrap() -= amount;
        *self.balances.get_mut(to).unwrap() += amount;
        Ok(())
    }
}
