@dataclass(frozen=True)
class MissingEquals:
    line: Nat
@dataclass(frozen=True)
class EmptyKey:
    line: Nat
type ConfigError = MissingEquals | EmptyKey

def parse(text: str) -> dict[str, str]:
    out = {}
    for i, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if line == "" or line.startswith("#"):
            continue
        match split_once(line, "="):
            case None:
                raise MissingEquals(i + 1)
            case Some((key, value)):
                if key.strip() == "":
                    raise EmptyKey(i + 1)
                out[key.strip()] = value.strip()
    return out
