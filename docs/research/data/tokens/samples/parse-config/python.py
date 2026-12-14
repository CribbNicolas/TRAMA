class MissingEquals(Exception):
    def __init__(self, line):
        self.line = line


class EmptyKey(Exception):
    def __init__(self, line):
        self.line = line


def parse(text):
    out = {}
    for i, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if line == "" or line.startswith("#"):
            continue
        if "=" not in line:
            raise MissingEquals(i + 1)
        key, value = line.split("=", 1)
        if key.strip() == "":
            raise EmptyKey(i + 1)
        out[key.strip()] = value.strip()
    return out
