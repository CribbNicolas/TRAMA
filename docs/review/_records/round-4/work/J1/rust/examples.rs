// The four canonical examples, translated by hand following SCHEME.md (scheme v1).
#![allow(dead_code, unused_variables)]
mod trama_rt;
use std::rc::Rc;
use trama_rt::*;

// ======================= shop.trama
#[derive(Clone, PartialEq, Debug)]
pub enum Status { Pending, Paid, Refunded { reason: Str } }
#[derive(Clone, PartialEq, Eq, Hash, PartialOrd, Ord, Debug)]
pub struct CustomerId(pub Str);
pub type Money = Int;
#[derive(Clone, PartialEq, Debug)]
pub struct Order { pub id: Nat, pub customer: CustomerId, pub total: Money, pub status: Status }

pub fn shop_top(orders: &List<Order>, n: Nat) -> List<(CustomerId, Money)> {
    let t1 = filter(orders, |o| o.status == Status::Paid);
    let t2 = group_by(&t1, |o| o.customer.clone());
    drop(t1);
    let t3 = map_pairs(&t2, |c, os| (c.clone(), sum_by_i(os, |o| o.total, "shop.top 15:26")));
    drop(t2);
    let t4 = sort_desc(&t3, |t| t.1);
    drop(t3);
    take(&t4, n)
}
pub fn law_shop_top_is_bounded(orders: &List<Order>, n: Nat) -> bool { len(&shop_top(orders, n)) <= n }
pub fn law_shop_top_is_sorted(orders: &List<Order>, n: Nat) -> bool {
    let t1 = shop_top(orders, n);
    let totals = map(&t1, |t| t.1);
    totals == sort_desc(&totals, |t| *t)
}
pub fn law_shop_top_of_empty() -> bool { shop_top(&list(vec![]), 3) == list(vec![]) }
pub fn law_shop_top_ignores_unpaid(orders: &List<Order>, n: Nat) -> bool {
    shop_top(orders, n) == shop_top(&filter(orders, |o| o.status == Status::Paid), n)
}

// ======================= settings.trama
#[derive(Clone, PartialEq, Debug)]
pub enum ConfigError { MissingEquals { line: Nat }, EmptyKey { line: Nat } }

pub fn settings_parse(text: &Str) -> Result<Map<Str, Str>, ConfigError> {
    let mut out: Map<Str, Str> = map_new();
    let t1 = enumerate(&lines(text));
    for (i, raw) in t1.iter() {
        let line = trim(raw);
        if &*line == "" || starts_with(&line, "#") { continue; }
        match split_once(&line, "=") {
            None => return Err(ConfigError::MissingEquals { line: add_n(*i, 1, "settings.parse 12:42") }),
            Some((key, value)) => {
                if &*trim(&key) == "" { return Err(ConfigError::EmptyKey { line: add_n(*i, 1, "settings.parse 14:54") }); }
                map_put(&mut out, trim(&key), trim(&value));
            }
        }
    }
    Ok(out)
}
pub fn settings_port(config: &Map<Str, Str>) -> Nat {
    match map_get(config, &s("port")) {
        Some(text) => match parse_nat(&text) { Ok(v) => v, Err(_) => 8080 },
        None => 8080,
    }
}
pub fn settings_port_of(text: &Str) -> Result<Nat, ConfigError> {
    let config = settings_parse(text)?; // `try`
    Ok(settings_port(&config))
}
pub fn law_settings_parse_skips_blanks_and_comments() -> Result<bool, ConfigError> {
    Ok(settings_parse(&s("a=1\n\n# note\nb = 2"))? == map_of([(s("a"), s("1")), (s("b"), s("2"))]))
}
pub fn law_settings_parse_reports_the_line() -> Result<bool, ConfigError> {
    let t1 = match settings_parse(&s("a=1\noops")) {
        Ok(v) => v,
        Err(ConfigError::MissingEquals { line: l }) => map_of([(s("line"), to_str_n(l))]),
        Err(e) => return Err(e), // the part of the row the arms do not cover
    };
    Ok(t1 == map_of([(s("line"), s("2"))]))
}
pub fn law_settings_port_has_a_default(config: &Map<Str, Str>) -> Option<bool> {
    if map_has(config, &s("port")) { None } else { Some(settings_port(config) == 8080) }
}

// ======================= kernel.trama
pub fn kernel_norm2(xs: &List<f32>) -> f32 {
    let t1 = map(xs, |x| *x * *x);
    sum_f32(&t1)
}
pub fn kernel_histogram(data: &List<u8>) -> List<Nat> {
    let mut counts = repeat(0u64, 256);
    for byte in data.iter() {
        let c = at_mut(&mut counts, to_nat_u8(*byte), "kernel.histogram 11:22");
        *c = add_n(*c, 1, "kernel.histogram 11:22");
    }
    counts
}
pub fn law_kernel_norm2_is_non_negative(xs: &List<f32>) -> bool { kernel_norm2(xs) >= 0.0 }
pub fn law_kernel_histogram_counts_everything(data: &List<u8>) -> bool {
    sum_n(&kernel_histogram(data), "kernel.histogram_counts_everything 16:52") == len(data)
}

// ======================= triage.trama (a script; tools are stubs behind the host)
#[derive(Clone, PartialEq, Debug)]
pub enum IssueState { Open, Closed }
#[derive(Clone, PartialEq, Debug)]
pub struct Issue { pub title: Str, pub url: Str, pub updated: Time }
#[derive(Clone, PartialEq, Debug)]
pub enum ToolError { Timeout, Refused, NotFound, InvalidResult, RateLimited, Other }
pub trait Host {
    fn now(&mut self) -> Time;
    fn github_issues(&mut self, repo: &Str, state: IssueState) -> Result<List<Issue>, ToolError>;
    fn slack_post(&mut self, channel: &Str, text: &Str) -> Result<(), ToolError>;
}
const D30: i64 = 30 * 86_400 * 1_000_000_000;
pub fn script_triage(host: &mut dyn Host) -> Result<Nat, ToolError> {
    let t1 = host.github_issues(&s("acme/web"), IssueState::Open)?;
    let t2 = filter(&t1, |i| i.updated < sub_i(host.now(), D30, "triage 10:24")); // one clock read per issue, as written
    drop(t1);
    let stale = sort_by(&t2, |i| i.updated);
    drop(t2);
    for issue in take(&stale, 20).iter() {
        host.slack_post(&s("#triage"), &Str::from(format!("{} ({})", issue.title, issue.url)))?;
    }
    Ok(len(&stale))
}
struct StubHost { clock: Time, clock_reads: u32, posts: Vec<String> }
impl Host for StubHost {
    fn now(&mut self) -> Time { self.clock_reads += 1; self.clock += 1; self.clock }
    fn github_issues(&mut self, _repo: &Str, _state: IssueState) -> Result<List<Issue>, ToolError> {
        Ok(list((0..50).map(|k| Issue { title: Str::from(format!("issue {k}")), url: Str::from(format!("https://example.test/{k}")), updated: (k % 7) * 20 * 86_400 * 1_000_000_000 }).collect()))
    }
    fn slack_post(&mut self, _c: &Str, text: &Str) -> Result<(), ToolError> { self.posts.push(text.to_string()); Ok(()) }
}

// ======================= bench.order_demo: two readings of one pipeline
#[derive(Clone, PartialEq, Debug)]
pub struct Big { pub value: Int }
pub fn order_demo_stage_by_stage(xs: &List<Int>) -> Result<List<Int>, Big> {
    let t1 = map(xs, |x| div_i(10, *x, "bench.order_demo 47:17"));
    try_map(&t1, |y| if *y > 5 { Err(Big { value: *y }) } else { Ok(*y) })
}
pub fn order_demo_fused(xs: &List<Int>) -> Result<List<Int>, Big> {
    let mut out = Vec::new();
    for x in xs.iter() {
        let y = div_i(10, *x, "bench.order_demo 47:17");
        if y > 5 { return Err(Big { value: y }); }
        out.push(y);
    }
    Ok(list(out))
}

// ======================= generators the translator would derive from the types, and main
fn gen_order(g: &mut Gen) -> Order {
    Order {
        id: g.below(1000),
        customer: CustomerId(Str::from(format!("c{}", g.below(5)))),
        total: g.below(10_000) as Int - 100,
        status: match g.below(3) { 0 => Status::Pending, 1 => Status::Paid, _ => Status::Refunded { reason: s("r") } },
    }
}
fn gen_config(g: &mut Gen) -> Map<Str, Str> {
    let mut m = map_new();
    for _ in 0..g.below(4) {
        let k = ["port", "host", "mode", "x"][g.below(4) as usize];
        map_put(&mut m, s(k), to_str_n(g.below(70000)));
    }
    m
}

fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    run_law("shop.top_is_bounded", 200, |g| Some(law_shop_top_is_bounded(&g.list(30, gen_order), g.below(8))));
    run_law("shop.top_is_sorted", 200, |g| Some(law_shop_top_is_sorted(&g.list(30, gen_order), g.below(8))));
    run_law("shop.top_of_empty", 1, |_| Some(law_shop_top_of_empty()));
    run_law("shop.top_ignores_unpaid", 200, |g| Some(law_shop_top_ignores_unpaid(&g.list(30, gen_order), g.below(8))));
    run_law("settings.parse_skips_blanks_and_comments", 1, |_| Some(law_settings_parse_skips_blanks_and_comments() == Ok(true)));
    run_law("settings.parse_reports_the_line", 1, |_| Some(law_settings_parse_reports_the_line() == Ok(true)));
    run_law("settings.port_has_a_default", 200, |g| law_settings_port_has_a_default(&gen_config(g)));
    run_law("kernel.norm2_is_non_negative", 200, |g| Some(law_kernel_norm2_is_non_negative(&g.list(50, |g| (g.below(2001) as f32 - 1000.0) / 7.0))));
    run_law("kernel.histogram_counts_everything", 200, |g| Some(law_kernel_histogram_counts_everything(&g.list(500, |g| g.below(256) as u8))));

    // values that must be the same in every target
    let orders = list((0..12u64).map(|k| Order { id: k, customer: CustomerId(Str::from(format!("c{}", k * 5 % 4))), total: (k as Int * 37) % 11 * 100, status: if k % 4 == 3 { Status::Pending } else { Status::Paid } }).collect());
    let top = shop_top(&orders, 3);
    println!("shop.top = {:?}", top.iter().map(|(c, t)| format!("{}:{}", c.0, t)).collect::<Vec<_>>());
    println!("settings.port_of = {:?}", settings_port_of(&s("# c\nhost = h\nport = 9090\n")));
    println!("settings.port_of = {:?}", settings_port_of(&s("a=1\n =2")));
    println!("settings.port_of = {:?}", settings_port_of(&s("\u{a0}port\u{a0}=\u{a0}9090")));
    let xs = list((0..1000).map(|k| (k as f32) * 0.1 - 37.3).collect());
    println!("kernel.norm2 = {:08x}", kernel_norm2(&xs).to_bits());
    let h = kernel_histogram(&list((0..5000u32).map(|k| (k * k % 251) as u8).collect()));
    println!("kernel.histogram[0..4] = {:?}", &h[0..4]);
    let mut host = StubHost { clock: 100 * 86_400 * 1_000_000_000, clock_reads: 0, posts: vec![] };
    println!("triage = {:?}, posts {}, first {:?}, clock reads {}", script_triage(&mut host), host.posts.len(), host.posts.first(), host.clock_reads);

    // what a run-time error looks like
    run_law("demo.overflow_in_sum_by", 1, |_| {
        let big = list(vec![Order { id: 1, customer: CustomerId(s("a")), total: i64::MAX, status: Status::Paid }, Order { id: 2, customer: CustomerId(s("a")), total: 1, status: Status::Paid }]);
        Some(len(&shop_top(&big, 1)) == 1)
    });
    // evaluation order of a pipeline whose two stages can both stop
    let xs = list(vec![1i64, 0]);
    let a = std::panic::catch_unwind(|| order_demo_stage_by_stage(&list(vec![1i64, 0])));
    println!("order_demo stage by stage: {}", match a { Ok(r) => format!("{:?}", r), Err(_) => "panic (division by zero)".to_string() });
    println!("order_demo fused:          {:?}", order_demo_fused(&xs));
    let _ = Rc::strong_count(&xs);
}
