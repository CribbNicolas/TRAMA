@fieldwise_init
struct PortError(Copyable, Movable):
    var not_a_number: Bool
    var text: String
    var value: Int

def parse_port(text: String) raises PortError -> Int:
    var n: Int
    try:
        n = Int(text.strip())
    except:
        raise PortError(True, text, 0)
    if n <= 0 or n > 65535:
        raise PortError(False, text, n)
    return n

def ports(texts: List[String]) raises PortError -> List[Int]:
    var out = List[Int]()
    for t in texts:
        out.append(parse_port(t))
    return out.copy()
