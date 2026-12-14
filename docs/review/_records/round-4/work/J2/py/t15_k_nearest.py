import heapq

Point = tuple[float, float]


def nearest(points: list[Point], query: Point, k: int) -> list[Point]:
    qx, qy = query
    return heapq.nsmallest(k, points, key=lambda p: (p[0] - qx) ** 2 + (p[1] - qy) ** 2)
