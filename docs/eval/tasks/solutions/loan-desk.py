def library_ledger(policy, copies, readers, events):
    free = dict(copies)
    waiting = {title: [] for title in copies}
    holds = {}  # (title, reader) -> last day
    loans = {}  # (title, reader) -> {"due": int, "renewals": int}
    debts = {reader: 0 for reader in readers}
    suspended = set()

    def blocked(reader, day):
        if reader in suspended:
            return True
        return any(
            who == reader and loan["due"] < day
            for (_, who), loan in loans.items()
        )

    def place_copy(title, day):
        for reader in waiting[title]:
            if not blocked(reader, day):
                waiting[title].remove(reader)
                holds[(title, reader)] = day + policy["hold_days"]
                return
        free[title] += 1

    def charge(reader, amount, day):
        debts[reader] += amount
        if reader in suspended or debts[reader] < policy["block_limit"]:
            return
        suspended.add(reader)
        for title in sorted(t for (t, who) in holds if who == reader):
            del holds[(title, reader)]
            place_copy(title, day)

    def expire_holds(today):
        while True:
            stale = [
                (last, title, reader)
                for (title, reader), last in holds.items()
                if last < today
            ]
            if not stale:
                return
            last, title, reader = min(stale)
            del holds[(title, reader)]
            charge(reader, policy["no_show_fee"], last + 1)
            place_copy(title, last + 1)

    def is_open(title, reader, day):
        queue = waiting[title]
        ahead = queue[:queue.index(reader)] if reader in queue else queue
        return free[title] > sum(1 for r in ahead if not blocked(r, day))

    def loan_period(title):
        if waiting[title]:
            return (policy["loan_days"] + 1) // 2
        return policy["loan_days"]

    def borrow(reader, title, day):
        key = (title, reader)
        if key in loans:
            return "has_loan"
        if blocked(reader, day):
            return "blocked"
        if sum(1 for (_, who) in loans if who == reader) >= policy["max_loans"]:
            return "loan_limit"
        if key in holds:
            del holds[key]
        elif is_open(title, reader, day):
            free[title] -= 1
            if reader in waiting[title]:
                waiting[title].remove(reader)
        else:
            return "unavailable"
        loans[key] = {"due": day + loan_period(title), "renewals": 0}
        return "lent"

    def renew(reader, title, day):
        loan = loans.get((title, reader))
        if loan is None:
            return "no_loan"
        if blocked(reader, day):
            return "blocked"
        if loan["renewals"] >= policy["max_renewals"]:
            return "renew_limit"
        if any(not blocked(r, day) for r in waiting[title]):
            return "reserved"
        loan["due"] = max(loan["due"], day + loan_period(title))
        loan["renewals"] += 1
        return "renewed"

    def give_back(reader, title, day):
        key = (title, reader)
        if key not in loans:
            return "no_loan"
        late = max(0, day - loans[key]["due"])
        fine = 0
        if late > policy["grace_days"]:
            rate = policy["daily_fine"] * (2 if waiting[title] else 1)
            fine = min(late * rate, policy["fine_cap"])
        del loans[key]
        if fine > 0:
            charge(reader, fine, day)
        place_copy(title, day)
        return "fined" if fine > 0 else "returned"

    def reserve(reader, title, day):
        key = (title, reader)
        if key in loans:
            return "has_loan"
        if key in holds or reader in waiting[title]:
            return "already_reserved"
        if blocked(reader, day):
            return "blocked"
        count = sum(1 for (_, who) in holds if who == reader)
        count += sum(1 for queue in waiting.values() if reader in queue)
        if count >= policy["max_reservations"]:
            return "reserve_limit"
        if is_open(title, reader, day):
            return "available"
        waiting[title].append(reader)
        return "queued"

    def cancel(reader, title, day):
        key = (title, reader)
        if key in holds:
            del holds[key]
            place_copy(title, day)
            return "hold_released"
        if reader in waiting[title]:
            waiting[title].remove(reader)
            return "cancelled"
        return "no_reservation"

    def pay(reader, amount):
        if debts[reader] == 0:
            return "no_debt"
        debts[reader] = max(0, debts[reader] - amount)
        if reader in suspended and debts[reader] <= policy["block_limit"] // 2:
            suspended.remove(reader)
            return "reinstated"
        return "paid"

    handlers = {
        "borrow": borrow,
        "renew": renew,
        "return": give_back,
        "reserve": reserve,
        "cancel": cancel,
    }
    outcomes = []
    for event in events:
        day = event["day"]
        expire_holds(day)
        if event["kind"] == "pay":
            outcomes.append(pay(event["reader"], event["amount"]))
        else:
            handler = handlers[event["kind"]]
            outcomes.append(handler(event["reader"], event["title"], day))

    return {
        "outcomes": outcomes,
        "debts": debts,
        "suspended": sorted(suspended),
        "free": free,
        "loans": [
            {
                "title": title,
                "reader": reader,
                "due": loans[(title, reader)]["due"],
                "renewals": loans[(title, reader)]["renewals"],
            }
            for title, reader in sorted(loans)
        ],
        "holds": [
            {"title": title, "reader": reader, "last_day": holds[(title, reader)]}
            for title, reader in sorted(holds)
        ],
        "waiting": waiting,
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Policy:
    loan_days: object
    hold_days: object
    grace_days: object
    max_loans: object
    max_renewals: object
    max_reservations: object
    daily_fine: object
    fine_cap: object
    no_show_fee: object
    block_limit: object

@dataclass
class Event:
    day: object
    kind: object
    reader: object
    title: object
    amount: object

@dataclass
class Loan:
    title: object
    reader: object
    due: object
    renewals: object

@dataclass
class Hold:
    title: object
    reader: object
    last_day: object

@dataclass
class Report:
    outcomes: object
    debts: object
    suspended: object
    free: object
    loans: object
    holds: object
    waiting: object

_FIELDS = {'Policy': [('loan_days', ('int',)), ('hold_days', ('int',)), ('grace_days', ('int',)), ('max_loans', ('int',)), ('max_renewals', ('int',)), ('max_reservations', ('int',)), ('daily_fine', ('int',)), ('fine_cap', ('int',)), ('no_show_fee', ('int',)), ('block_limit', ('int',))], 'Event': [('day', ('int',)), ('kind', ('str',)), ('reader', ('str',)), ('title', ('str',)), ('amount', ('int',))], 'Loan': [('title', ('str',)), ('reader', ('str',)), ('due', ('int',)), ('renewals', ('int',))], 'Hold': [('title', ('str',)), ('reader', ('str',)), ('last_day', ('int',))], 'Report': [('outcomes', ('list', ('str',))), ('debts', ('map', ('str',), ('int',))), ('suspended', ('list', ('str',))), ('free', ('map', ('str',), ('int',))), ('loans', ('list', ('record', 'Loan'))), ('holds', ('list', ('record', 'Hold'))), ('waiting', ('map', ('str',), ('list', ('str',))))]}
_solve = library_ledger


def _plain(value):
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return {k: _plain(v) for k, v in value.items()} if isinstance(value, dict) else value


def _made(value, tree):
    kind = tree[0]
    if kind == "record":
        return globals()[tree[1]](**{n: _made(value[n], t) for n, t in _FIELDS[tree[1]]})
    if kind == "option":
        return None if value is None else _made(value, tree[1])
    if kind == "list":
        return [_made(v, tree[1]) for v in value]
    if kind == "map":
        return {k: _made(v, tree[2]) for k, v in value.items()}
    return tuple(_made(v, t) for v, t in zip(value, tree[1])) if kind == "tuple" else value


def library_ledger(policy, copies, readers, events):
    return _made(_solve(_plain(policy), _plain(copies), _plain(readers), _plain(events)), ('record', 'Report'))
