@dataclass(frozen=True)
class Circle:
    radius: float
@dataclass(frozen=True)
class Rect:
    w: float
    h: float
type Shape = Circle | Rect

def area(shape: Shape):
    match shape:
        case Circle(radius=r):
            return 3.14159 * r * r
        case Rect(h=h, w=w):
            return w * h

def label(shape: Shape):
    return "large" if area(shape) > 100.0 else "small"

big = Rect(20.0, 10.0)
label(big)
