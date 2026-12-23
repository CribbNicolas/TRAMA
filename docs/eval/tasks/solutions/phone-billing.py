def _half_up(numerator, denominator):
    """Round a non-negative fraction to the nearest integer, halves up."""
    return (2 * numerator + denominator) // (2 * denominator)


def _segments(days, start_plan, changes):
    """Rule 1: list of (plan name, first day, last day)."""
    by_day = {}
    for change in changes:
        by_day[change["day"]] = change["plan"]  # the latest in the list wins

    starts = [(1, start_plan)]
    for day in sorted(by_day):
        name = by_day[day]
        if name == starts[-1][1]:
            continue
        if day == 1:
            starts[0] = (1, name)
        else:
            starts.append((day, name))

    result = []
    for i, (first, name) in enumerate(starts):
        last = starts[i + 1][0] - 1 if i + 1 < len(starts) else days
        result.append((name, first, last))
    return result


def _excess_cost(already, count, bands, extra):
    """Rules 11 and 12: cost, in sixtieths of a cent, of `count` excess
    seconds that follow `already` earlier ones."""
    cost = 0
    position = already
    end = already + count
    for band in bands:
        top = end if band["limit"] is None else min(end, band["limit"])
        if top > position:
            cost += (top - position) * (band["price"] + extra)
            position = top
    return cost


def _split(amount, costs):
    """Rule 14: divide `amount` cents in proportion to `costs`."""
    whole = sum(costs.values())
    if whole == 0:
        return {line: 0 for line in costs}
    parts = {}
    fractions = []
    for line, cost in costs.items():
        quotient, remainder = divmod(amount * cost, whole)
        parts[line] = quotient
        fractions.append((-remainder, line))
    left_over = amount - sum(parts.values())
    fractions.sort()
    for _, line in fractions[:left_over]:
        parts[line] += 1
    return parts


def monthly_phone_bill(days, plans, start_plan, changes, calls,
                       carried, credit, tax):
    segments = _segments(days, start_plan, changes)
    ordered_calls = sorted(calls, key=lambda call: call["day"])  # stable

    line_usage = {call["line"]: 0 for call in calls}
    plan_fees = 0
    exit_fees = 0
    usage = 0
    excess_count = 0      # never restarts within the month
    pool = 0              # what is left in the current segment's pool
    previous = None       # plan of the segment before

    for name, first, last in segments:
        plan = plans[name]
        length = last - first + 1

        # Rule 2
        plan_fees += _half_up(plan["fee"] * length, days)

        # Rules 3 and 4
        opening = plan["allowance"] * length // days
        if previous is not None:
            if plan["fee"] < previous["fee"]:
                exit_fees += previous["exit_fee"]
            else:
                opening += pool
        pool = opening
        line_limit = opening * plan["share"] // 100
        taken = {}
        costs = {}

        for call in ordered_calls:
            if not first <= call["day"] <= last:
                continue
            # Rule 6
            if call["seconds"] < plan["free_under"]:
                continue
            line = call["line"]

            # Rule 7
            step = plan["step"]
            remaining = (call["seconds"] + step - 1) // step * step

            # Rule 8
            weight = 2 if call["abroad"] else 1

            # Rule 9
            covered = min(remaining, carried // weight)
            carried -= covered * weight
            remaining -= covered

            # Rule 10
            used = taken.get(line, 0)
            available = min(pool, line_limit - used)
            covered = min(remaining, available // weight)
            pool -= covered * weight
            taken[line] = used + covered * weight
            remaining -= covered

            # Rules 11 and 12
            extra = plan["abroad_extra"] if call["abroad"] else 0
            cost = _excess_cost(excess_count, remaining, plan["bands"], extra)
            excess_count += remaining
            costs[line] = costs.get(line, 0) + cost

        # Rule 13
        segment_usage = _half_up(sum(costs.values()), 60)
        if plan["ceiling"] is not None:
            segment_usage = min(segment_usage,
                                plan["ceiling"] * length // days)
        usage += segment_usage

        # Rule 14
        for line, part in _split(segment_usage, costs).items():
            line_usage[line] += part

        previous = plan

    # Rule 15
    on_fees = min(credit, plan_fees)
    on_usage = min(credit - on_fees, usage // 2)
    spent = on_fees + on_usage

    # Rule 16
    taxable = plan_fees + usage - spent
    tax_amount = _half_up(taxable * tax, 100)
    total = taxable + tax_amount + exit_fees

    # Rule 17: `previous` is now the last segment's plan
    carry_out = min(pool, previous["allowance"]) if previous["rollover"] else 0

    return {
        "plan_fees": plan_fees,
        "exit_fees": exit_fees,
        "usage": usage,
        "line_usage": line_usage,
        "credit_left": credit - spent,
        "tax": tax_amount,
        "total": total,
        "carry_out": carry_out,
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Band:
    limit: object
    price: object

@dataclass
class Plan:
    fee: object
    allowance: object
    share: object
    free_under: object
    step: object
    bands: object
    abroad_extra: object
    ceiling: object
    exit_fee: object
    rollover: object

@dataclass
class Change:
    day: object
    plan: object

@dataclass
class Call:
    day: object
    line: object
    seconds: object
    abroad: object

@dataclass
class Bill:
    plan_fees: object
    exit_fees: object
    usage: object
    line_usage: object
    credit_left: object
    tax: object
    total: object
    carry_out: object

_FIELDS = {'Band': [('limit', ('option', ('int',))), ('price', ('int',))], 'Plan': [('fee', ('int',)), ('allowance', ('int',)), ('share', ('int',)), ('free_under', ('int',)), ('step', ('int',)), ('bands', ('list', ('record', 'Band'))), ('abroad_extra', ('int',)), ('ceiling', ('option', ('int',))), ('exit_fee', ('int',)), ('rollover', ('bool',))], 'Change': [('day', ('int',)), ('plan', ('str',))], 'Call': [('day', ('int',)), ('line', ('str',)), ('seconds', ('int',)), ('abroad', ('bool',))], 'Bill': [('plan_fees', ('int',)), ('exit_fees', ('int',)), ('usage', ('int',)), ('line_usage', ('map', ('str',), ('int',))), ('credit_left', ('int',)), ('tax', ('int',)), ('total', ('int',)), ('carry_out', ('int',))]}
_solve = monthly_phone_bill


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


def monthly_phone_bill(days, plans, start_plan, changes, calls, carried, credit, tax):
    return _made(_solve(_plain(days), _plain(plans), _plain(start_plan), _plain(changes), _plain(calls), _plain(carried), _plain(credit), _plain(tax)), ('record', 'Bill'))
