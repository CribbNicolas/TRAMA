parse_port : Str -> Try(U64, [NotANumber(Str), OutOfRange(U64)])
parse_port = |text| {
    n = U64.from_str(text.trim()).map_err(|_| NotANumber(text))?
    if n == 0 or n > 65535 {
        Err(OutOfRange(n))
    } else {
        Ok(n)
    }
}

ports : List(Str) -> Try(List(U64), [NotANumber(Str), OutOfRange(U64)])
ports = |texts| texts.map_try(parse_port)
