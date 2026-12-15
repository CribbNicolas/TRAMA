pub mod p1; pub mod p2; pub mod p3; pub mod p4; pub mod p5;
#[cfg(test)]
mod p6 { use crate::p1::*; include!("p6.rs"); }
#[cfg(test)]
mod t {
    use crate::{p1::*, p2::*, p3::*, p4::*, p5::*};
    #[test] fn all() {
        let o = |c: &str, t, s| Order { id: 1, customer: c.into(), total: t, status: s };
        let os = vec![o("a", 5, Status::Paid), o("b", 7, Status::Paid), o("a", 3, Status::Paid), o("c", 99, Status::Pending)];
        assert_eq!(top(&os, 2), vec![("a".to_string(), 8), ("b".to_string(), 7)]);
        assert_eq!(parse_port(" 80 "), Ok(80));
        assert_eq!(parse_port("x"), Err(PortError::NotANumber("x".into())));
        assert_eq!(ports(&["1".into(), "70000".into()]), Err(PortError::OutOfRange(70000)));
        let mut l = Ledger::default();
        deposit_all(&mut l, &[("a".into(), 5), ("a".into(), 2)]);
        assert_eq!((l.balances["a"], l.count), (7, 2));
        let e = Expr::Add(Box::new(Expr::Num(2)), Box::new(Expr::Neg(Box::new(Expr::Mul(Box::new(Expr::Num(3)), Box::new(Expr::Num(4)))))));
        assert_eq!(eval(&e), -10);
        assert!(!stale_now(std::time::SystemTime::now()));
    }
}
