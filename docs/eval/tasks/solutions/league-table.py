def final_table(teams, matches, penalties, withdrawals, relegated):
    n = len(teams)
    withdrawn = set(withdrawals)

    # Rule 1: only the last appearance of a fixture counts.
    last = {}
    for m in matches:
        last[(m["home"], m["away"])] = m

    # Rule 2.
    def at_fault(m):
        outcome = m["outcome"]
        guilty = []
        if outcome in ("home_forfeit", "both_forfeit"):
            guilty.append(m["home"])
        if outcome in ("away_forfeit", "both_forfeit"):
            guilty.append(m["away"])
        return guilty

    # Rule 3: matches honoured, counted before anything is removed.
    honoured = {t: 0 for t in teams}
    for (h, a), m in last.items():
        guilty = at_fault(m)
        for t in (h, a):
            if t not in guilty:
                honoured[t] += 1
    expunged = {t for t in withdrawals if honoured[t] < n - 1}

    # Each settled match: pair -> (home side, away side, played on the field),
    # a side being (match points, goals scored, goals conceded).
    def by_score(hg, ag):
        hp = 3 if hg > ag else 1 if hg == ag else 0
        ap = 3 if ag > hg else 1 if hg == ag else 0
        return (hp, hg, ag), (ap, ag, hg)

    both_lose = ((0, 0, 3), (0, 0, 3))

    def settle(m):
        hg, ag, outcome = m["home_goals"], m["away_goals"], m["outcome"]
        if outcome == "both_forfeit":
            return both_lose
        if outcome == "home_forfeit" and ag - hg < 3:
            hg, ag = 0, 3
        elif outcome == "away_forfeit" and hg - ag < 3:
            hg, ag = 3, 0
        return by_score(hg, ag)

    counted = {}
    faults = {t: 0 for t in teams}
    for (h, a), m in last.items():
        if h in expunged or a in expunged:
            continue
        home_side, away_side = settle(m)
        counted[(h, a)] = (home_side, away_side, m["outcome"] == "played")
        for t in at_fault(m):
            faults[t] += 1

    # Rule 4: missing fixtures of withdrawn teams that are not expunged.
    for h in teams:
        for a in teams:
            if h == a or (h, a) in last or h in expunged or a in expunged:
                continue
            if h in withdrawn and a in withdrawn:
                sides = both_lose
            elif h in withdrawn:
                sides = by_score(0, 3)
            elif a in withdrawn:
                sides = by_score(3, 0)
            else:
                continue
            counted[(h, a)] = (sides[0], sides[1], False)

    # Totals over all counted matches.
    points = {t: 0 for t in teams}
    difference = {t: 0 for t in teams}
    field_goals = {t: 0 for t in teams}
    field_wins = {t: 0 for t in teams}
    for (h, a), (home_side, away_side, played) in counted.items():
        for t, (pts, scored, conceded) in ((h, home_side), (a, away_side)):
            points[t] += pts
            difference[t] += scored - conceded
            if played:
                field_goals[t] += scored
                if pts == 3:
                    field_wins[t] += 1

    # Rule 12: every entry, replayed ones too, unless a team is expunged.
    cards = {t: 0 for t in teams}
    for m in matches:
        if m["home"] in expunged or m["away"] in expunged:
            continue
        cards[m["home"]] += m["home_cards"]
        cards[m["away"]] += m["away_cards"]

    # Rules 8 to 10.
    for t in teams:
        if t in expunged:
            continue
        total = points[t] - max(0, faults[t] - 1)
        active = [
            p for p in penalties
            if p["team"] == t and (not p["suspended"] or faults[t] > 0)
        ]
        for p in active:
            if p["kind"] == "points":
                total -= p["amount"]
        for p in active:
            if p["kind"] == "percent" and total > 0:
                total -= (total * p["amount"] + 99) // 100
        points[t] = total

    # Rule 11: values are such that the highest is the best.
    def criteria(group):
        pairs = [(h, a) for h in group for a in group if h != a]
        if all(pair in counted for pair in pairs):
            mini_points = {t: 0 for t in group}
            mini_difference = {t: 0 for t in group}
            for h, a in pairs:
                home_side, away_side, _ = counted[(h, a)]
                for t, side in ((h, home_side), (a, away_side)):
                    mini_points[t] += side[0]
                    mini_difference[t] += side[1] - side[2]
            yield mini_points
            yield mini_difference
        yield difference
        yield field_goals
        yield field_wins
        yield {t: -cards[t] for t in group}

    def parts_by(group, value):
        levels = sorted({value[t] for t in group}, reverse=True)
        return [[t for t in group if value[t] == level] for level in levels]

    def resolve(group):
        if len(group) == 1:
            return [group]
        for value in criteria(group):
            parts = parts_by(group, value)
            if len(parts) > 1:
                return [g for part in parts for g in resolve(part)]
        return [group]

    ranked = [t for t in teams if t not in withdrawn]
    groups = [g for level in parts_by(ranked, points) for g in resolve(level)]

    # Rules 13, 15 and 16.
    line = len(ranked) - max(0, relegated - len(withdrawals))
    rows = []

    def add(place, team, status):
        rows.append({
            "place": place,
            "team": team,
            "points": 0 if team in expunged else points[team],
            "goal_difference": 0 if team in expunged else difference[team],
            "status": status,
        })

    first = 1
    for group in groups:
        end = first + len(group) - 1
        if len(group) > 1 and (first == 1 or first <= line < end):
            status = "playoff"
        elif first == 1:
            status = "champion"
        elif first > line:
            status = "relegated"
        else:
            status = "safe"
        for t in group:
            add(first, t, status)
        first = end + 1

    # Rule 14.
    latest_first = list(reversed(withdrawals))
    leavers = [t for t in latest_first if t not in expunged]
    leavers += [t for t in latest_first if t in expunged]
    for t in leavers:
        add(first, t, "withdrawn")
        first += 1
    return rows


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Match:
    home: object
    away: object
    home_goals: object
    away_goals: object
    home_cards: object
    away_cards: object
    outcome: object

@dataclass
class Penalty:
    team: object
    kind: object
    amount: object
    suspended: object

@dataclass
class Row:
    place: object
    team: object
    points: object
    goal_difference: object
    status: object

_FIELDS = {'Match': [('home', ('str',)), ('away', ('str',)), ('home_goals', ('int',)), ('away_goals', ('int',)), ('home_cards', ('int',)), ('away_cards', ('int',)), ('outcome', ('str',))], 'Penalty': [('team', ('str',)), ('kind', ('str',)), ('amount', ('int',)), ('suspended', ('bool',))], 'Row': [('place', ('int',)), ('team', ('str',)), ('points', ('int',)), ('goal_difference', ('int',)), ('status', ('str',))]}
_solve = final_table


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


def final_table(teams, matches, penalties, withdrawals, relegated):
    return _made(_solve(_plain(teams), _plain(matches), _plain(penalties), _plain(withdrawals), _plain(relegated)), ('list', ('record', 'Row')))
