class EmptyInput: pass
type MeanError = EmptyInput | Never

def mean(xs: list[float]):
    if len(xs) == 0:
        raise EmptyInput()
    total = 0.0
    for x in xs:
        total += x
    return total / to_float(len(xs))
