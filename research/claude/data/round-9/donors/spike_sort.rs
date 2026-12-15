// Round 9: G6 and G6b against the run-time support of the round-4 Rust spike
// (docs/review/_records/round-4/work/J1/rust/trama_rt.rs), included unchanged by r9_order.sh.
use std::cell::Cell;
fn main() {
    let empty: List<Nat> = list(vec![]);
    // G6 with a panic in place of the failure: the spike's key cannot fail, so the nearest case is a key that panics on 0.
    let one = list(vec![0u64]);
    let r = std::panic::catch_unwind(|| sort_by(&one, |x| if *x == 0 { at(&empty, 0, "key") } else { *x }));
    println!("G6 spike sort_by([0], key that panics on 0)\t{}", match r { Ok(v) => format!("{:?}", v), Err(_) => "panic".into() });
    let calls = Cell::new(0u32);
    let five = list(vec![5u64, 3, 1, 4, 2]);
    let _ = sort_by(&five, |x| { calls.set(calls.get() + 1); *x });
    println!("G6b spike sort_by: key calls when sorting 5 elements\t{}", calls.get());
    calls.set(0);
    let _ = sort_desc(&five, |x| { calls.set(calls.get() + 1); *x });
    println!("G6b spike sort_desc: key calls when sorting 5 elements\t{}", calls.get());
}
