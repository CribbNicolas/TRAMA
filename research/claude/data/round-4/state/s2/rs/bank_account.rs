//! A bank account that can be opened, closed, and transacted on.

#[derive(Debug, PartialEq, Eq)]
pub enum AccountError {
    NotOpen,
    AlreadyOpen,
    InvalidAmount,
    InsufficientFunds,
}

#[derive(Default)]
pub struct BankAccount {
    open: bool,
    balance: i64,
}

impl BankAccount {
    pub fn new() -> Self {
        Self::default()
    }

    fn require_open(&self) -> Result<(), AccountError> {
        if self.open {
            Ok(())
        } else {
            Err(AccountError::NotOpen)
        }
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
}

fn status(r: Result<(), AccountError>) -> String {
    match r {
        Ok(()) => "ok".to_string(),
        Err(_) => "error".to_string(),
    }
}

pub fn run(ops: &[(String, i64)]) -> Vec<String> {
    let mut account = BankAccount::new();
    ops.iter()
        .map(|(name, arg)| match name.as_str() {
            "open" => status(account.open()),
            "close" => status(account.close()),
            "deposit" => status(account.deposit(*arg)),
            "withdraw" => status(account.withdraw(*arg)),
            "balance" => match account.balance() {
                Ok(b) => b.to_string(),
                Err(_) => "error".to_string(),
            },
            _ => "error".to_string(),
        })
        .collect()
}
