from __future__ import annotations

from dataclasses import dataclass


@dataclass
class User:
    name: str
    owes: dict[str, float]
    owed_by: dict[str, float]
    balance: float


@dataclass
class Database:
    users: list[User]


@dataclass
class UserNames:
    users: list[str]


@dataclass
class Iou:
    lender: str
    borrower: str
    amount: float


def get(database: Database, url: str, payload: UserNames | None) -> Database:
    chosen = [u for u in database.users if payload is None or u.name in payload.users]
    return Database(sorted(chosen, key=lambda u: u.name))


def lend(user: User, other: str, amount: float) -> User:
    """The user after lending `amount` to `other`; a negative amount is borrowed."""
    net = user.owed_by.get(other, 0.0) - user.owes.get(other, 0.0) + amount
    owes = {name: owed for name, owed in user.owes.items() if name != other}
    owed_by = {name: owed for name, owed in user.owed_by.items() if name != other}
    if net > 0:
        owed_by[other] = net
    elif net < 0:
        owes[other] = -net
    return User(user.name, owes, owed_by, sum(owed_by.values()) - sum(owes.values()))


def post(database: Database, url: str, payload: Iou) -> Database:
    users = {u.name: u for u in database.users}
    lender = lend(users[payload.lender], payload.borrower, payload.amount)
    borrower = lend(users[payload.borrower], payload.lender, -payload.amount)
    return Database(sorted([lender, borrower], key=lambda u: u.name))
