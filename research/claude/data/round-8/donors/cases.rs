// Rust side of round 8: the nearest spelling of each spec/cases row, run.
use std::collections::HashSet;
use std::panic;
use std::hint::black_box as b;

fn run<T: std::fmt::Debug, F: FnOnce() -> T + panic::UnwindSafe>(id: &str, f: F) {
    let r = match panic::catch_unwind(f) {
        Ok(v) => format!("{:?}", v),
        Err(_) => "panics".to_string(),
    };
    println!("{}\t{}", id, r);
}

fn main() {
    panic::set_hook(Box::new(|_| {}));
    let nan = f64::NAN;
    run("div.7/2", || b(7i64) / b(2));
    run("div.7%2", || b(7u64) % b(2));
    run("div.-7%2", || b(-7i64) % b(2));
    run("div.min%-1", || b(i64::MIN) % b(-1));
    run("div.min.wrapping_rem(-1)", || b(i64::MIN).wrapping_rem(b(-1)));
    run("div.min.rem_euclid(-1)", || b(i64::MIN).rem_euclid(b(-1)));
    run("div.min/-1", || b(i64::MIN) / b(-1));
    run("div.-7.div_euclid(2)", || b(-7i64).div_euclid(b(2)));
    run("div.-7.rem_euclid(2)", || b(-7i64).rem_euclid(b(2)));
    run("div.5.5%2.0", || b(5.5f64) % b(2.0));
    run("flt.1.0/0.0", || b(1.0f64) / b(0.0));
    run("flt.[nan]==[nan]", || vec![nan] == vec![nan]);
    run("flt.min(nan,1.0)", || b(nan).min(1.0));
    run("flt.max(nan,1.0)", || b(nan).max(1.0));
    run("flt.min(0.0,-0.0)", || format!("{}", b(0.0f64).min(-0.0)));
    run("flt.min(-0.0,0.0)", || format!("{}", b(-0.0f64).min(0.0)));
    run("flt.len(uniq([0.0,-0.0])) via to_bits", || [0.0f64, -0.0].iter().map(|x| x.to_bits()).collect::<HashSet<_>>().len());
    run("flt.sum([]) to_str", || format!("{}", Vec::<f64>::new().iter().sum::<f64>()));
    run("flt.sum([]) fold 0.0", || format!("{}", Vec::<f64>::new().iter().fold(0.0, |a, x| a + x)));
    let made = b(0.0f64) / b(0.0);
    run("ord.0.0/0.0 sign_negative", move || made.is_sign_negative());
    run("ord.sort_by(total_cmp) [nan,1.0,-0.0,0.0]", move || { let mut v = vec![made, 1.0, -0.0, 0.0]; v.sort_by(|a, c| a.total_cmp(c)); format!("{:?}", v) });
    run("ord.max_by(total_cmp) [nan,1.0]", move || [made, 1.0].into_iter().max_by(|a, c| a.total_cmp(c)));
    run("ord.max_by(total_cmp) [f64::NAN,1.0]", || [f64::NAN, 1.0].into_iter().max_by(|a, c| a.total_cmp(c)));
    run("rnd.round(2.5)", || b(2.5f64).round());
    run("rnd.round(-2.5)", || b(-2.5f64).round());
    run("rnd.round(0.5)", || b(0.5f64).round());
    run("rnd.round_ties_even(2.5)", || b(2.5f64).round_ties_even());
    run("rnd.round(1e30) as i64", || b(1e30f64).round() as i64);
    run("rnd.round(nan) as i64", || b(nan).round() as i64);
    run("rnd.round(inf) as i64", || b(f64::INFINITY).round() as i64);
    run("rnd.to_int(2.7) as i64", || b(2.7f64) as i64);
    run("rnd.to_int(-2.7) as i64", || b(-2.7f64) as i64);
    run("rnd.to_float(2^53+1)", || b(9007199254740993i64) as f64);
    run("rnd.300 as u8", || b(300i32) as u8);
    run("rnd.u8::try_from(300)", || u8::try_from(b(300i32)).is_err());
    run("str.to_str(1.0)", || format!("{}", b(1.0f64)));
    run("str.to_str(1.0) debug", || format!("{:?}", b(1.0f64)));
    run("str.to_str(0.1+0.2)", || format!("{}", b(0.1f64) + b(0.2)));
    run("str.to_str(1e21)", || format!("{}", b(1e21f64)));
    run("str.to_str(1e21) debug", || format!("{:?}", b(1e21f64)));
    run("str.to_str(1e-7)", || format!("{}", b(1e-7f64)));
    run("str.to_str(1e-7) debug", || format!("{:?}", b(1e-7f64)));
    run("str.to_str(1e15) debug", || format!("{:?}", b(1e15f64)));
    run("str.to_str(1e16) debug", || format!("{:?}", b(1e16f64)));
    run("str.to_str(1e-5) debug", || format!("{:?}", b(1e-5f64)));
    run("str.to_str(1e-4) debug", || format!("{:?}", b(1e-4f64)));
    run("str.to_str(-0.0)", || format!("{}", b(-0.0f64)));
    run("str.to_str(nan)", || format!("{}", nan));
    run("str.to_str(inf)", || format!("{}", f64::INFINITY));
    for s in ["1e5", ".5", "5.", "+5", " 5", "1_0.0", "1e999", "inf", "NaN", "infinity", "INF"] {
        let s2 = s.to_string();
        run(&format!("pf.parse_float({:?})", s), move || s2.parse::<f64>().map_err(|_| "err"));
    }
    run("txt.len(\u{F1})", || "\u{f1}".len());
    run("txt.len(\u{1F600})", || "\u{1F600}".len());
    run("txt.len(e+acute)", || "e\u{301}".len());
    run("txt.chars().count(e+acute)", || "e\u{301}".chars().count());
    run("txt.slice(a\u{F1}b,0,2)", || { let s = b("a\u{f1}b"); s[0..2].to_string() });
    run("txt.find(a\u{F1}b,b)", || "a\u{f1}b".find('b'));
    run("txt.slice(abc,2,1)", || { let s = b("abc"); let (i, j) = b((2, 1)); s[i..j].to_string() });
    run("txt.slice(abc,1,99)", || { let s = b("abc"); s[1..b(99)].to_string() });
    run("trm.trim(nbsp x nbsp)", || "\u{a0}x\u{a0}".trim().to_string());
    run("trm.trim(zwsp x)", || "\u{200b}x\u{200b}".trim().to_string());
    run("trm.trim(bom x)", || "\u{feff}x\u{feff}".trim().to_string());
    run("trm.trim(tab cr lf x)", || "\t\r\n x".trim().to_string());
    run("cas.lower(\u{C0}\u{C9})", || "\u{c0}\u{c9}".to_lowercase());
    run("cas.upper(\u{DF})", || "\u{df}".to_uppercase());
    run("cas.lower(\u{130})", || "\u{130}".to_lowercase());
    run("cas.lower(\u{38C}\u{3A3}\u{39F}\u{3A3})", || "\u{38c}\u{3a3}\u{39f}\u{3a3}".to_lowercase());
    run("cas.words( a  b\\n)", || " a  b\n".split_whitespace().collect::<Vec<_>>());
    for s in ["a\nb", "a\nb\n", "", "\n", "a\n\nb", "a\r\nb\r\n", "a\rb", "a\u{2028}b", "a\u{85}b", "a\r", "a\r\n\r"] {
        run(&format!("lin.lines({:?})", s), move || s.lines().collect::<Vec<_>>());
    }
    run("lin.split(a,,b|,)", || "a,,b".split(',').collect::<Vec<_>>());
    run("lin.split(|,)", || "".split(',').collect::<Vec<_>>());
    run("lin.split(a,|,)", || "a,".split(',').collect::<Vec<_>>());
    run("lin.split(abc|)", || "abc".split("").collect::<Vec<_>>());
    for s in ["42", "007", "0", "", "+5", "-0", " 5", "5 ", "1_000", "\u{663}", "5.0", "0x1f", "18446744073709551615", "18446744073709551616"] {
        let s2 = s.to_string();
        run(&format!("pn.parse_nat({:?}) u64", s), move || s2.parse::<u64>().map_err(|_| "err"));
    }
    for s in ["-5", "-0", "+5", "--5", "- 5", "-9223372036854775808", "9223372036854775808"] {
        let s2 = s.to_string();
        run(&format!("pn.parse_int({:?}) i64", s), move || s2.parse::<i64>().map_err(|_| "err"));
    }
}
