# Mojo 1.2 has no enum with payloads and no `match`: the tree is an arena of tagged nodes.
@fieldwise_init
struct Node(Copyable, Movable):
    var kind: Int  # 0 Num, 1 Add, 2 Mul, 3 Neg
    var value: Int
    var a: Int
    var b: Int

def eval(nodes: List[Node], i: Int) -> Int:
    var e = nodes[i].copy()
    if e.kind == 0:
        return e.value
    elif e.kind == 1:
        return eval(nodes, e.a) + eval(nodes, e.b)
    elif e.kind == 2:
        return eval(nodes, e.a) * eval(nodes, e.b)
    else:
        return -eval(nodes, e.a)
