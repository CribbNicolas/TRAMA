Expr := [Num(I64), Add(Expr, Expr), Mul(Expr, Expr), Neg(Expr)]

eval : Expr -> I64
eval = |e| match e {
    Num(n) => n
    Add(a, b) => eval(a) + eval(b)
    Mul(a, b) => eval(a) * eval(b)
    Neg(a) => -eval(a)
}
