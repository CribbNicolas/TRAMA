def run_warehouse(products, events, end_day):
    prods = {p["sku"]: p for p in products}
    batches = {}
    orders = {}  # insertion order is the order of reservation
    money = {"revenue": 0, "refunds": 0, "loss": 0}
    refused = []

    def allocated(o):
        return sum(o["alloc"].values())

    def waiting(o):
        return o["due"] - allocated(o)

    def free(bid):
        used = sum(o["alloc"].get(bid, 0) for o in orders.values())
        return batches[bid]["on_hand"] - used

    def pick_key(bid):
        return (batches[bid]["expiry"], bid)

    def refill_order():
        live = [o for o in orders.values() if o["status"] == "open"]
        # sorted() is stable, so reservation order is kept within each group
        return sorted(live, key=lambda o: 0 if o["urgent"] else 1)

    def close(o, status):
        o["status"] = status
        o["alloc"] = {}
        o["due"] = 0

    def refill(day):
        for o in refill_order():
            need = waiting(o)
            if need <= 0:
                continue
            eligible = sorted(
                (bid for bid, b in batches.items()
                 if b["sku"] == o["sku"] and b["expiry"] - day >= o["min_life"]),
                key=pick_key)
            if o["whole"] and sum(free(bid) for bid in eligible) < need:
                continue
            for bid in eligible:
                n = min(need, free(bid))
                if n > 0:
                    o["alloc"][bid] = o["alloc"].get(bid, 0) + n
                    need -= n
                if need == 0:
                    break

    def open_day(day):
        for bid, b in batches.items():
            if b["expiry"] == day:
                money["loss"] += (b["on_hand"] + b["quarantine"]) * b["cost"]
                b["on_hand"] = 0
                b["quarantine"] = 0
                for o in orders.values():
                    o["alloc"].pop(bid, None)
        for b in batches.values():
            b["on_hand"] += b["quarantine"]
            b["quarantine"] = 0
        for o in orders.values():
            if o["status"] != "open":
                continue
            if day - o["clock"] == prods[o["sku"]]["hold_days"]:
                if waiting(o) == 0 and not o["extended"]:
                    o["extended"] = True
                    o["clock"] = day
                else:
                    close(o, "lapsed")
        refill(day)

    def receive(e):
        day, bid = e["day"], e["batch"]
        if e["expiry"] <= day:
            return False
        b = batches.get(bid)
        if b is None:
            batches[bid] = {"sku": e["sku"], "expiry": e["expiry"],
                            "cost": e["cost"], "on_hand": e["qty"],
                            "quarantine": 0, "missing": 0}
            return True
        if b["sku"] != e["sku"] or b["expiry"] != e["expiry"]:
            return False
        old = b["on_hand"] + b["quarantine"]
        total = old + e["qty"]
        value = old * b["cost"] + e["qty"] * e["cost"]
        b["cost"] = (2 * value + total) // (2 * total)
        b["on_hand"] += e["qty"]
        return True

    def reserve(e):
        if e["order"] in orders:
            return False
        orders[e["order"]] = {
            "sku": e["sku"], "status": "open", "due": e["qty"], "alloc": {},
            "clock": e["day"], "extended": False, "shipments": 0,
            "min_life": e["min_life"], "urgent": e["urgent"],
            "whole": e["whole"], "lines": [], "shipped": 0, "returned": 0}
        return True

    def ship(e):
        day = e["day"]
        o = orders.get(e["order"])
        if o is None or o["status"] != "open" or allocated(o) == 0:
            return False
        if o["whole"] and (waiting(o) > 0 or e["qty"] < o["due"]):
            return False
        p = prods[o["sku"]]
        n = min(e["qty"], allocated(o))
        left = n
        for bid in sorted(o["alloc"], key=pick_key):
            if left == 0:
                break
            k = min(left, o["alloc"][bid])
            if k == 0:
                continue
            b = batches[bid]
            o["alloc"][bid] -= k
            if o["alloc"][bid] == 0:
                del o["alloc"][bid]
            b["on_hand"] -= k
            left -= k
            price = p["price"]
            if b["expiry"] - day < o["min_life"]:
                price = price * (100 - p["short_pct"]) // 100
            o["lines"].append({"batch": bid, "left": k, "day": day, "price": price})
            money["revenue"] += k * price
        o["due"] -= n
        o["shipped"] += n
        o["shipments"] += 1
        if o["due"] == 0:
            close(o, "done")
        elif o["shipments"] == p["max_shipments"]:
            close(o, "cut")
        else:
            o["clock"] = day
        return True

    def cancel(e):
        o = orders.get(e["order"])
        if o is None or o["status"] != "open":
            return False
        close(o, "cancelled")
        return True

    def take_back(e):
        day = e["day"]
        o = orders.get(e["order"])
        if o is None or e["qty"] > o["shipped"] - o["returned"]:
            return False
        window = prods[o["sku"]]["return_days"]
        left = e["qty"]
        for line in reversed(o["lines"]):
            if left == 0:
                break
            k = min(left, line["left"])
            if k == 0:
                continue
            line["left"] -= k
            left -= k
            b = batches[line["batch"]]
            timely = day - line["day"] <= window
            amount = k * line["price"]
            money["refunds"] += amount if timely else amount // 2
            if timely and b["expiry"] > day:
                b["quarantine"] += k
            else:
                money["loss"] += k * b["cost"]
        o["returned"] += e["qty"]
        return True

    def adjust(e):
        bid = e["batch"]
        b = batches.get(bid)
        if b is None or b["expiry"] <= e["day"]:
            return False
        diff = e["qty"] - b["on_hand"]
        b["on_hand"] = e["qty"]
        if diff < 0:
            money["loss"] += -diff * b["cost"]
            b["missing"] += -diff
            excess = -free(bid)
            for o in reversed(refill_order()):
                if excess <= 0:
                    break
                k = min(excess, o["alloc"].get(bid, 0))
                if k > 0:
                    o["alloc"][bid] -= k
                    if o["alloc"][bid] == 0:
                        del o["alloc"][bid]
                    excess -= k
        elif diff > 0:
            m = min(diff, b["missing"])
            money["loss"] -= m * b["cost"]
            b["missing"] -= m
        return True

    handlers = {"receive": receive, "reserve": reserve, "ship": ship,
                "cancel": cancel, "return": take_back, "adjust": adjust}
    today = 0
    for i, e in enumerate(events):
        while today < e["day"]:
            today += 1
            open_day(today)
        if handlers[e["kind"]](e):
            refill(today)
        else:
            refused.append(i)
    while today < end_day:
        today += 1
        open_day(today)

    return {
        "revenue": money["revenue"],
        "refunds": money["refunds"],
        "loss": money["loss"],
        "refused": refused,
        "orders": [
            {"order": oid, "status": o["status"], "shipped": o["shipped"],
             "returned": o["returned"], "allocated": allocated(o),
             "waiting": waiting(o)}
            for oid, o in orders.items()],
        "batches": [
            {"batch": bid, "on_hand": batches[bid]["on_hand"],
             "quarantine": batches[bid]["quarantine"],
             "unit_cost": batches[bid]["cost"]}
            for bid in sorted(batches)],
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Product:
    sku: object
    price: object
    hold_days: object
    max_shipments: object
    return_days: object
    short_pct: object

@dataclass
class Event:
    day: object
    kind: object
    order: object
    sku: object
    batch: object
    qty: object
    expiry: object
    cost: object
    min_life: object
    urgent: object
    whole: object

@dataclass
class OrderReport:
    order: object
    status: object
    shipped: object
    returned: object
    allocated: object
    waiting: object

@dataclass
class BatchReport:
    batch: object
    on_hand: object
    quarantine: object
    unit_cost: object

@dataclass
class Report:
    revenue: object
    refunds: object
    loss: object
    refused: object
    orders: object
    batches: object

_FIELDS = {'Product': [('sku', ('str',)), ('price', ('int',)), ('hold_days', ('int',)), ('max_shipments', ('int',)), ('return_days', ('int',)), ('short_pct', ('int',))], 'Event': [('day', ('int',)), ('kind', ('str',)), ('order', ('str',)), ('sku', ('str',)), ('batch', ('str',)), ('qty', ('int',)), ('expiry', ('int',)), ('cost', ('int',)), ('min_life', ('int',)), ('urgent', ('bool',)), ('whole', ('bool',))], 'OrderReport': [('order', ('str',)), ('status', ('str',)), ('shipped', ('int',)), ('returned', ('int',)), ('allocated', ('int',)), ('waiting', ('int',))], 'BatchReport': [('batch', ('str',)), ('on_hand', ('int',)), ('quarantine', ('int',)), ('unit_cost', ('int',))], 'Report': [('revenue', ('int',)), ('refunds', ('int',)), ('loss', ('int',)), ('refused', ('list', ('int',))), ('orders', ('list', ('record', 'OrderReport'))), ('batches', ('list', ('record', 'BatchReport')))]}
_solve = run_warehouse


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


def run_warehouse(products, events, end_day):
    return _made(_solve(_plain(products), _plain(events), _plain(end_day)), ('record', 'Report'))
