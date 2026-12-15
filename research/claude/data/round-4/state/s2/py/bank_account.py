"""A bank account that can be opened, closed, and transacted on."""


class AccountError(Exception):
    pass


class BankAccount:
    def __init__(self):
        self._open = False
        self._balance = 0

    def _require_open(self):
        if not self._open:
            raise AccountError("account not open")

    def open(self):
        if self._open:
            raise AccountError("account already open")
        self._open = True
        self._balance = 0

    def close(self):
        self._require_open()
        self._open = False

    def deposit(self, amount):
        self._require_open()
        if amount <= 0:
            raise AccountError("amount must be greater than 0")
        self._balance += amount

    def withdraw(self, amount):
        self._require_open()
        if amount <= 0:
            raise AccountError("amount must be greater than 0")
        if amount > self._balance:
            raise AccountError("amount must be less than balance")
        self._balance -= amount

    @property
    def balance(self):
        self._require_open()
        return self._balance


def run(operations):
    account = BankAccount()
    results = []
    for name, arg in operations:
        try:
            if name == "open":
                account.open()
                results.append("ok")
            elif name == "close":
                account.close()
                results.append("ok")
            elif name == "deposit":
                account.deposit(arg)
                results.append("ok")
            elif name == "withdraw":
                account.withdraw(arg)
                results.append("ok")
            elif name == "balance":
                results.append(str(account.balance))
            else:
                results.append("error")
        except AccountError:
            results.append("error")
    return results
