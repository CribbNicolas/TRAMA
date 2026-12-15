struct Ledger(Movable):
    var balances: Dict[String, Int]
    var count: Int

    def __init__(out self):
        self.balances = Dict[String, Int]()
        self.count = 0

def deposit(mut ledger: Ledger, account: String, amount: Int):
    ledger.balances[account] = ledger.balances.get(account, 0) + amount
    ledger.count += 1

def deposit_all(mut ledger: Ledger, deposits: List[Tuple[String, Int]]):
    for d in deposits:
        deposit(ledger, d[0], d[1])
