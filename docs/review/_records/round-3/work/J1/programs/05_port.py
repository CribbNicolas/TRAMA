def port(config: dict[str, str]) -> Nat:
    match config.get("port"):
        case Some(text):
            try:
                return parse_nat(text)
            except Exception:
                return 8080
        case None:
            return 8080

def port_of(text: str) -> Nat:
    config = parse(text)
    return port(config)
