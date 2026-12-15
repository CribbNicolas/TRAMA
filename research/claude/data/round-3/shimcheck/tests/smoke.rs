//! Runs a few shims, to show that a card rustc accepts also behaves as the card says,
//! and one place where it does not (a mutable borrow returned as a copy).
use shimcheck::{regex_shims as r, serde_json_shims as j};
#[test]
fn regex_cards_run() {
    let re = r::Regex__new("a+b".to_string()).unwrap();
    assert!(r::Regex__is_match(re.clone(), "xaab".to_string()));
    assert_eq!(r::Regex__replace_all__cand0(re.clone(), "ab aab".to_string(), "X".to_string()), "X X");
    let mut b = r::RegexBuilder__new("A".to_string());
    let _copy = r::RegexBuilder__case_insensitive(&mut b, true); // the update lands in b
    assert!(r::Regex__is_match(r::RegexBuilder__build(b).unwrap(), "a".to_string()));
    // Match borrows the haystack in Rust; the card returns an owned record instead.
    let found = r::Regex__find_iter(re, "ab xaab".to_string());
    assert_eq!(found.iter().map(|m| (m.start, m.end, m.as_str.clone())).collect::<Vec<_>>(),
               vec![(0, 2, "ab".to_string()), (4, 7, "aab".to_string())]);
}
#[test]
fn serde_json_cards_run() {
    let v = j::from_str__cand0("{\"k\": [1, 2]}".to_string()).unwrap();
    assert_eq!(j::to_string__cand0(v.clone()).unwrap(), "{\"k\":[1,2]}");
    let mut m = j::Map__new();
    assert_eq!(j::Map__insert(&mut m, "a".to_string(), v.clone()), None);
    // get_mut through a card returns a copy: writing to it does not reach the map.
    let mut got = j::Map__get_mut__cand1(&mut m, "a".to_string()).unwrap();
    got = serde_json::Value::Null;
    let _ = got;
    assert_eq!(j::Map__get__cand1(m.clone(), "a".to_string()), Some(v));
}
