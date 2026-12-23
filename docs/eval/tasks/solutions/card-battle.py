def two_row_fight(left, right, max_turns):
    def enter(creature):
        c = dict(creature)
        c["max_health"] = c["health"]
        c["poison"] = 0
        c["is_fallen"] = False
        return c

    # rows[0] is the left row, rows[1] the right row; index 0 is the front.
    rows = [[enter(c) for c in left], [enter(c) for c in right]]
    fallen_names = []

    def standing(c):
        return c["health"] > 0 and not c["is_fallen"]

    def hit(target, size):
        """Resolve one hit; return True if it lands."""
        if size == 0:
            return False
        if target["shield"] > 0:
            target["shield"] -= 1
            return False
        target["health"] -= max(1, size - target["armour"])
        if target["armour"] > 0:
            target["armour"] -= 1
        return True

    def poison_step():
        for row in rows:
            for c in row:
                if c["poison"] > 0:
                    c["health"] -= c["poison"]
                    c["poison"] -= 1

    def strength(c):
        if c["poison"] > 0:
            return (c["attack"] + 1) // 2
        return c["attack"]

    def strike_step():
        fronts = [rows[0][0], rows[1][0]]
        strengths = [strength(fronts[0]), strength(fronts[1])]
        for side in (0, 1):
            striker = fronts[side]
            target = fronts[1 - side]
            if hit(target, strengths[side]):
                target["poison"] += striker["venom"]
            enemy_row = rows[1 - side]
            if target["health"] < 0 and len(enemy_row) > 1:
                hit(enemy_row[1], -target["health"])
        for side in (0, 1):
            if fronts[side]["health"] > 0 and fronts[1 - side]["health"] <= 0:
                fronts[side]["attack"] += 1

    def first_standing(creatures):
        for c in creatures:
            if standing(c):
                return c
        return None

    def death_effect(side, position):
        c = rows[side][position]
        enemies = rows[1 - side]
        kind = c["death"]
        power = c["power"]
        if kind == "burst":
            for enemy in enemies:
                if standing(enemy):
                    hit(enemy, power)
        elif kind == "plague":
            target = first_standing(enemies)
            if target is not None:
                target["poison"] += power
        elif kind == "mend":
            target = first_standing(rows[side][position + 1:])
            if target is not None:
                target["health"] = min(target["max_health"],
                                       target["health"] + power)
                target["poison"] = 0
        elif kind == "gift":
            target = first_standing(rows[side][position + 1:])
            if target is not None:
                target["armour"] += power
                target["shield"] += 1
        elif kind == "rise":
            c["health"] = (c["max_health"] + 1) // 2
            c["armour"] = 0
            c["shield"] = 0
            c["poison"] = 0
            c["death"] = "none"
            c["is_fallen"] = False

    def death_step(turn):
        side_order = (0, 1) if turn % 2 == 1 else (1, 0)
        while True:
            wave = []
            for side in side_order:
                for position, c in enumerate(rows[side]):
                    if c["health"] <= 0:
                        c["is_fallen"] = True
                        wave.append((side, position))
                        fallen_names.append(c["name"])
            if not wave:
                return
            # Positions stay valid: nobody is removed before the wave ends.
            for side, position in wave:
                death_effect(side, position)
            for side in (0, 1):
                rows[side] = [c for c in rows[side] if not c["is_fallen"]]

    def regroup_step():
        for row in rows:
            if len(row) >= 2 and 3 * row[0]["health"] < row[0]["max_health"]:
                row.append(row.pop(0))

    def some_row_empty():
        return not rows[0] or not rows[1]

    turns = 0
    while not some_row_empty() and turns < max_turns:
        turns += 1
        poison_step()
        death_step(turns)
        if some_row_empty():
            break
        strike_step()
        death_step(turns)
        if some_row_empty():
            break
        regroup_step()

    def verdict():
        if not rows[0] and not rows[1]:
            return "draw"
        if not rows[1]:
            return "left"
        if not rows[0]:
            return "right"
        scores = [(sum(c["health"] for c in row), len(row)) for row in rows]
        if scores[0] > scores[1]:
            return "left"
        if scores[1] > scores[0]:
            return "right"
        return "draw"

    def survivors(row):
        keys = ("name", "attack", "health", "armour", "shield", "poison")
        return [{key: c[key] for key in keys} for c in row]

    return {
        "winner": verdict(),
        "turns": turns,
        "left": survivors(rows[0]),
        "right": survivors(rows[1]),
        "fallen": fallen_names,
    }


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


@dataclass
class Creature:
    name: object
    attack: object
    health: object
    armour: object
    shield: object
    venom: object
    death: object
    power: object

@dataclass
class Survivor:
    name: object
    attack: object
    health: object
    armour: object
    shield: object
    poison: object

@dataclass
class Outcome:
    winner: object
    turns: object
    left: object
    right: object
    fallen: object

_FIELDS = {'Creature': [('name', ('str',)), ('attack', ('int',)), ('health', ('int',)), ('armour', ('int',)), ('shield', ('int',)), ('venom', ('int',)), ('death', ('str',)), ('power', ('int',))], 'Survivor': [('name', ('str',)), ('attack', ('int',)), ('health', ('int',)), ('armour', ('int',)), ('shield', ('int',)), ('poison', ('int',))], 'Outcome': [('winner', ('str',)), ('turns', ('int',)), ('left', ('list', ('record', 'Survivor'))), ('right', ('list', ('record', 'Survivor'))), ('fallen', ('list', ('str',)))]}
_solve = two_row_fight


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


def two_row_fight(left, right, max_turns):
    return _made(_solve(_plain(left), _plain(right), _plain(max_turns)), ('record', 'Outcome'))
