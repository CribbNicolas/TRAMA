DAY = 1440
NIGHT_END = 420
NIGHT_START = 1140


def _pair_events(events):
    """Rules 1 to 4: closed stays per plate, open entries, ignored count."""
    order = sorted(
        range(len(events)),
        key=lambda i: (events[i]["time"], 1 if events[i]["kind"] == "in" else 0, i),
    )
    inside = {}
    stays = {}
    ignored = 0
    for i in order:
        event = events[i]
        plate = event["plate"]
        if event["kind"] == "in":
            if plate in inside:
                ignored += 1
            else:
                inside[plate] = event["time"]
        elif plate in inside:
            entry = inside.pop(plate)
            stay = (entry, event["time"], event["kind"] == "lost")
            stays.setdefault(plate, []).append(stay)
        else:
            ignored += 1
    return stays, inside, ignored


def _has_pass(passes, kind, day):
    return any(
        p["kind"] == kind and p["first_day"] <= day <= p["last_day"] for p in passes
    )


def _uncovered_minutes(passes, day, begin, end):
    """Rule 8: minutes of [begin, end), within one day, that no pass covers."""
    if _has_pass(passes, "full", day):
        return 0
    if _has_pass(passes, "night", day):
        begin = max(begin, day * DAY + NIGHT_END)
        end = min(end, day * DAY + NIGHT_START)
    return max(0, end - begin)


def _piece_price(minutes, day, tariff):
    """Rules 10 and 11."""
    size = tariff["block_minutes"]
    blocks = (minutes + size - 1) // size
    price = tariff["block_price"]
    if day % 7 in (5, 6):
        price = (price + 1) // 2
    return blocks * price


def _time_charge(day_sums, passes, tariff):
    """Rules 12 to 14."""
    capped = {}
    for day, amount in day_sums.items():
        cap = tariff["daily_cap"]
        if _has_pass(passes, "night", day):
            cap //= 2
        capped[day] = min(amount, cap)

    total = 0
    for day, amount in capped.items():
        if (
            amount > 0
            and capped.get(day - 1, 0) > 0
            and capped.get(day - 2, 0) > 0
        ):
            amount //= 2
        total += amount
    return (total + 5) // 10 * 10


def _bill(plate, stays, passes, tariff):
    visits = 0
    allowance = 0
    granted_days = set()
    day_sums = {}
    fees = 0
    lost_charge = 0
    prev_exit = None
    prev_lost = False

    for entry, exit_time, lost in stays:
        start = entry
        if lost:
            # Rule 5, and rule 6: a lost stay is a visit of its own.
            start = entry // DAY * DAY
            if prev_exit is not None:
                start = max(start, prev_exit)
            visits += 1
            allowance = 0
        else:
            continues = (
                prev_exit is not None
                and not prev_lost
                and entry - prev_exit <= tariff["reentry_gap"]
            )
            if not continues:
                visits += 1
                entry_day = entry // DAY
                if entry_day in granted_days:
                    allowance = 0
                else:
                    granted_days.add(entry_day)
                    allowance = tariff["free_minutes"]

        for day in range(start // DAY, (exit_time - 1) // DAY + 1):
            begin = max(start, day * DAY)
            end = min(exit_time, (day + 1) * DAY)
            minutes = _uncovered_minutes(passes, day, begin, end)
            free = min(minutes, allowance)
            allowance -= free
            price = _piece_price(minutes - free, day, tariff)
            day_sums[day] = day_sums.get(day, 0) + price

        # Rule 15.
        if lost and not _has_pass(passes, "full", exit_time // DAY):
            fees += 1
            lost_charge += tariff["lost_fee"] * (1 if fees == 1 else 2)

        prev_exit = exit_time
        prev_lost = lost

    time_charge = _time_charge(day_sums, passes, tariff)
    return {
        "plate": plate,
        "visits": visits,
        "time_charge": time_charge,
        "lost_charge": lost_charge,
        "total": time_charge + lost_charge,
    }


def car_park_charges(events, passes, tariff):
    stays, inside, ignored = _pair_events(events)
    bills = []
    for plate, plate_stays in stays.items():
        own_passes = [p for p in passes if p["plate"] == plate]
        bills.append(_bill(plate, plate_stays, own_passes, tariff))
    bills.sort(key=lambda b: (-b["total"], b["plate"]))
    return {
        "bills": bills,
        "still_inside": sorted(inside),
        "ignored": ignored,
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Event:
    time: object
    plate: object
    kind: object

@dataclass
class Pass:
    plate: object
    kind: object
    first_day: object
    last_day: object

@dataclass
class Tariff:
    free_minutes: object
    reentry_gap: object
    block_minutes: object
    block_price: object
    daily_cap: object
    lost_fee: object

@dataclass
class Bill:
    plate: object
    visits: object
    time_charge: object
    lost_charge: object
    total: object

@dataclass
class Report:
    bills: object
    still_inside: object
    ignored: object

_FIELDS = {'Event': [('time', ('int',)), ('plate', ('str',)), ('kind', ('str',))], 'Pass': [('plate', ('str',)), ('kind', ('str',)), ('first_day', ('int',)), ('last_day', ('int',))], 'Tariff': [('free_minutes', ('int',)), ('reentry_gap', ('int',)), ('block_minutes', ('int',)), ('block_price', ('int',)), ('daily_cap', ('int',)), ('lost_fee', ('int',))], 'Bill': [('plate', ('str',)), ('visits', ('int',)), ('time_charge', ('int',)), ('lost_charge', ('int',)), ('total', ('int',))], 'Report': [('bills', ('list', ('record', 'Bill'))), ('still_inside', ('list', ('str',))), ('ignored', ('int',))]}
_solve = car_park_charges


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


def car_park_charges(events, passes, tariff):
    return _made(_solve(_plain(events), _plain(passes), _plain(tariff)), ('record', 'Report'))
