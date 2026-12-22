def run_exchange(events, close_time, max_open, collar_pct, fee_bps, rebate_bps):
    orders = {}  # id -> order state, in order of acceptance
    trades = []
    fees = {}
    rejected = []
    reference = None

    def expire(now):
        for o in orders.values():
            if (o["status"] == "open" and o["expires"] is not None
                    and o["expires"] <= now):
                o["status"] = "expired"

    def working_limit(event):
        if event["price"] is not None:
            return event["price"]
        if reference is None:
            return None
        band = reference * collar_pct // 100
        if event["side"] == "buy":
            return reference + band
        return reference - band

    def find_candidates(event):
        limit = working_limit(event)
        buying = event["side"] == "buy"
        found = []
        for o in orders.values():
            if o["status"] != "open" or o["side"] == event["side"]:
                continue
            if limit is not None:
                if buying and o["price"] > limit:
                    continue
                if not buying and o["price"] < limit:
                    continue
            found.append(o)
        # The sort is stable, so acceptance order breaks price ties.
        found.sort(key=lambda o: o["price"] if buying else -o["price"])
        return found

    def make_plan(event):
        remainder = event["qty"]
        marked = []
        fills = []
        for o in find_candidates(event):
            if remainder == 0:
                break
            if o["owner"] == event["owner"]:
                marked.append(o)
                continue
            amount = min(remainder, o["left"])
            if amount < o["minimum"]:
                continue
            fills.append((o, amount))
            remainder -= amount
        if event["qty"] - remainder < event["min_qty"]:
            return [], []
        return marked, fills

    def carry_out(event, incoming, marked, fills):
        nonlocal reference
        for o in marked:
            o["status"] = "cancelled"
        notional = 0
        for o, amount in fills:
            price = o["price"]
            buying = event["side"] == "buy"
            trades.append({
                "time": event["time"],
                "buy_id": event["id"] if buying else o["id"],
                "sell_id": o["id"] if buying else event["id"],
                "price": price,
                "qty": amount,
            })
            for side in (o, incoming):
                side["left"] -= amount
                side["filled"] += amount
                side["minimum"] = 0
            if o["left"] == 0:
                o["status"] = "filled"
            value = price * amount
            notional += value
            rebate = value * rebate_bps // 10000
            fees[o["owner"]] = fees.get(o["owner"], 0) - rebate
            reference = price
        if fills:
            fee = (notional * fee_bps + 9999) // 10000
            fees[event["owner"]] = fees.get(event["owner"], 0) + fee

    def final_status(event, incoming):
        if incoming["left"] == 0:
            return "filled"
        if event["price"] is None:
            return "cancelled"
        resting = sum(
            1 for o in orders.values()
            if o["status"] == "open" and o["owner"] == event["owner"]
        )
        return "cancelled" if resting >= max_open else "open"

    def handle_new(event):
        if event["id"] in orders:
            return False
        if event["expires"] is not None and event["expires"] <= event["time"]:
            return False
        incoming = {
            "id": event["id"],
            "owner": event["owner"],
            "side": event["side"],
            "price": event["price"],
            "expires": event["expires"],
            "left": event["qty"],
            "filled": 0,
            "minimum": event["min_qty"],
            "status": "open",
        }
        marked, fills = make_plan(event)
        carry_out(event, incoming, marked, fills)
        incoming["status"] = final_status(event, incoming)
        orders[event["id"]] = incoming
        return True

    def handle_change(event):
        o = orders.get(event["id"])
        if (o is None or o["status"] != "open"
                or o["owner"] != event["owner"]):
            return False
        if event["kind"] == "cancel" or event["qty"] >= o["left"]:
            o["status"] = "cancelled"
        else:
            o["left"] -= event["qty"]
            o["minimum"] = min(o["minimum"], o["left"])
        return True

    for index, event in enumerate(events):
        expire(event["time"])
        if event["kind"] == "new":
            accepted = handle_new(event)
        else:
            accepted = handle_change(event)
        if not accepted:
            rejected.append(index)
    expire(close_time)

    return {
        "trades": trades,
        "orders": [
            {
                "id": o["id"],
                "status": o["status"],
                "filled": o["filled"],
                "open": o["left"] if o["status"] == "open" else 0,
            }
            for o in orders.values()
        ],
        "fees": fees,
        "rejected": rejected,
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Event:
    kind: object
    time: object
    id: object
    owner: object
    side: object
    price: object
    qty: object
    min_qty: object
    expires: object

@dataclass
class Trade:
    time: object
    buy_id: object
    sell_id: object
    price: object
    qty: object

@dataclass
class OrderState:
    id: object
    status: object
    filled: object
    open: object

@dataclass
class Report:
    trades: object
    orders: object
    fees: object
    rejected: object

_FIELDS = {'Event': [('kind', ('str',)), ('time', ('int',)), ('id', ('str',)), ('owner', ('str',)), ('side', ('str',)), ('price', ('option', ('int',))), ('qty', ('int',)), ('min_qty', ('int',)), ('expires', ('option', ('int',)))], 'Trade': [('time', ('int',)), ('buy_id', ('str',)), ('sell_id', ('str',)), ('price', ('int',)), ('qty', ('int',))], 'OrderState': [('id', ('str',)), ('status', ('str',)), ('filled', ('int',)), ('open', ('int',))], 'Report': [('trades', ('list', ('record', 'Trade'))), ('orders', ('list', ('record', 'OrderState'))), ('fees', ('map', ('str',), ('int',))), ('rejected', ('list', ('int',)))]}
_solve = run_exchange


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


def run_exchange(events, close_time, max_open, collar_pct, fee_bps, rebate_bps):
    return _made(_solve(_plain(events), _plain(close_time), _plain(max_open), _plain(collar_pct), _plain(fee_bps), _plain(rebate_bps)), ('record', 'Report'))
