class LedgerError(Exception):
    pass


class Ledger:
    def __init__(self) -> None:
        self.balances: dict[str, int] = {}

    def open(self, account: str, deposit: int = 0) -> None:
        if account in self.balances:
            raise LedgerError(f"account exists: {account}")
        if deposit < 0:
            raise LedgerError("negative deposit")
        self.balances[account] = deposit

    def balance(self, account: str) -> int:
        if account not in self.balances:
            raise LedgerError(f"unknown account: {account}")
        return self.balances[account]

    def transfer(self, src: str, dst: str, amount: int) -> None:
        if amount < 0:
            raise LedgerError("negative amount")
        available = self.balance(src)
        self.balance(dst)
        if available < amount:
            raise LedgerError(f"insufficient funds in {src}: {available} < {amount}")
        self.balances[src] -= amount
        self.balances[dst] += amount
