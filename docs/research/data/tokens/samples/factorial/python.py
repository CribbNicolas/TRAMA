def factorial(n):
    result = 1
    x = n
    while x > 1:
        result = result * x
        x -= 1
    return result
