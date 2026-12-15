indirect enum Expr { case num(Int), add(Expr, Expr), mul(Expr, Expr), neg(Expr) }

func eval(_ e: Expr) -> Int {
    switch e {
    case .num(let n): n
    case .add(let a, let b): eval(a) + eval(b)
    case .mul(let a, let b): eval(a) * eval(b)
    case .neg(let a): -eval(a)
    }
}
