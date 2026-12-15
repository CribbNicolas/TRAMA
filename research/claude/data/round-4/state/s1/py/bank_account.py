"""Bank account that can be opened, closed, and reopened."""


class AccountError(Exception):
    pass


class BankAccount:
    def __init__(self):
        self._open = False
        self._balance = 0

    def open(self):
        if self._open:
            raise AccountError("account already open")
        self._open = True
        self._balance = 0

    def close(self):
        self._require_open()
        self._open = False
        self._balance = 0

    def deposit(self, amount):
        self._require_open()
        if amount <= 0:
            raise AccountError("amount must be positive")
        self._balance += amount

    def withdraw(self, amount):
        self._require_open()
        if amount <= 0:
            raise AccountError("amount must be positive")
        if amount > self._balance:
            raise AccountError("insufficient funds")
        self._balance -= amount

    @property
    def balance(self):
        self._require_open()
        return self._balance

    def _require_open(self):
        if not self._open:
            raise AccountError("account not open")


def run(operations):
    acct = BankAccount()
    out = []
    for name, arg in operations:
        try:
            if name == "open":
                acct.open()
                out.append("ok")
            elif name == "close":
                acct.close()
                out.append("ok")
            elif name == "deposit":
                acct.deposit(arg)
                out.append("ok")
            elif name == "withdraw":
                acct.withdraw(arg)
                out.append("ok")
            elif name == "balance":
                out.append(str(acct.balance))
            else:
                out.append("error")
        except AccountError:
            out.append("error")
    return out
