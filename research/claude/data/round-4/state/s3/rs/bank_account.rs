#[derive(Debug, PartialEq, Eq)]
pub enum AccountError {
    NotOpen,
    AlreadyOpen,
    InvalidAmount,
    InsufficientFunds,
}

pub struct BankAccount {
    open: bool,
    balance: i64,
}

impl BankAccount {
    pub fn new() -> Self {
        BankAccount { open: false, balance: 0 }
    }

    pub fn open(&mut self) -> Result<(), AccountError> {
        if self.open {
            return Err(AccountError::AlreadyOpen);
        }
        self.open = true;
        self.balance = 0;
        Ok(())
    }

    pub fn close(&mut self) -> Result<(), AccountError> {
        self.require_open()?;
        self.open = false;
        Ok(())
    }

    pub fn deposit(&mut self, amount: i64) -> Result<(), AccountError> {
        self.require_open()?;
        if amount <= 0 {
            return Err(AccountError::InvalidAmount);
        }
        self.balance = self.balance.checked_add(amount).ok_or(AccountError::InvalidAmount)?;
        Ok(())
    }

    pub fn withdraw(&mut self, amount: i64) -> Result<(), AccountError> {
        self.require_open()?;
        if amount <= 0 {
            return Err(AccountError::InvalidAmount);
        }
        if amount > self.balance {
            return Err(AccountError::InsufficientFunds);
        }
        self.balance -= amount;
        Ok(())
    }

    pub fn balance(&self) -> Result<i64, AccountError> {
        self.require_open()?;
        Ok(self.balance)
    }

    fn require_open(&self) -> Result<(), AccountError> {
        if self.open {
            Ok(())
        } else {
            Err(AccountError::NotOpen)
        }
    }
}

impl Default for BankAccount {
    fn default() -> Self {
        Self::new()
    }
}

pub fn run(ops: &[(String, i64)]) -> Vec<String> {
    let mut acct = BankAccount::new();
    ops.iter()
        .map(|(name, arg)| {
            let ok = |r: Result<(), AccountError>| r.map(|_| "ok".to_string());
            let res = match name.as_str() {
                "open" => ok(acct.open()),
                "close" => ok(acct.close()),
                "deposit" => ok(acct.deposit(*arg)),
                "withdraw" => ok(acct.withdraw(*arg)),
                "balance" => acct.balance().map(|b| b.to_string()),
                _ => Err(AccountError::InvalidAmount),
            };
            res.unwrap_or_else(|_| "error".to_string())
        })
        .collect()
}
