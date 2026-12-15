//! Bank account that can be opened, closed, and reopened.

#[derive(Debug, PartialEq, Eq)]
pub enum AccountError {
    AlreadyOpen,
    NotOpen,
    InvalidAmount,
    InsufficientFunds,
    Overflow,
}

pub struct BankAccount {
    balance: Option<i64>, // None when the account is not open
}

impl BankAccount {
    pub fn new() -> Self {
        BankAccount { balance: None }
    }

    pub fn open(&mut self) -> Result<(), AccountError> {
        if self.balance.is_some() {
            return Err(AccountError::AlreadyOpen);
        }
        self.balance = Some(0);
        Ok(())
    }

    pub fn close(&mut self) -> Result<(), AccountError> {
        self.balance.take().map(|_| ()).ok_or(AccountError::NotOpen)
    }

    pub fn balance(&self) -> Result<i64, AccountError> {
        self.balance.ok_or(AccountError::NotOpen)
    }

    pub fn deposit(&mut self, amount: i64) -> Result<(), AccountError> {
        let bal = self.balance.as_mut().ok_or(AccountError::NotOpen)?;
        if amount <= 0 {
            return Err(AccountError::InvalidAmount);
        }
        *bal = bal.checked_add(amount).ok_or(AccountError::Overflow)?;
        Ok(())
    }

    pub fn withdraw(&mut self, amount: i64) -> Result<(), AccountError> {
        let bal = self.balance.as_mut().ok_or(AccountError::NotOpen)?;
        if amount <= 0 {
            return Err(AccountError::InvalidAmount);
        }
        if amount > *bal {
            return Err(AccountError::InsufficientFunds);
        }
        *bal -= amount;
        Ok(())
    }
}

impl Default for BankAccount {
    fn default() -> Self {
        Self::new()
    }
}

pub fn run(operations: &[(String, i64)]) -> Vec<String> {
    let mut acct = BankAccount::new();
    let mut out = Vec::with_capacity(operations.len());
    for (name, arg) in operations {
        let ok = |r: Result<(), AccountError>| r.map(|_| "ok".to_string());
        let res = match name.as_str() {
            "open" => ok(acct.open()),
            "close" => ok(acct.close()),
            "deposit" => ok(acct.deposit(*arg)),
            "withdraw" => ok(acct.withdraw(*arg)),
            "balance" => acct.balance().map(|b| b.to_string()),
            _ => Err(AccountError::InvalidAmount),
        };
        out.push(res.unwrap_or_else(|_| "error".to_string()));
    }
    out
}
