def squares_of_even(xs: list[Nat]):
    return sum(x * x for x in xs if x % 2 == 0)
