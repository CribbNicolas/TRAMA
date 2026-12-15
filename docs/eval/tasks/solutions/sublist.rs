pub fn sublist(list_one: Vec<i64>, list_two: Vec<i64>) -> String {
    fn inside(small: &[i64], big: &[i64]) -> bool {
        small.is_empty() || big.windows(small.len()).any(|w| w == small)
    }
    if list_one == list_two {
        "equal"
    } else if inside(&list_one, &list_two) {
        "sublist"
    } else if inside(&list_two, &list_one) {
        "superlist"
    } else {
        "unequal"
    }
    .to_string()
}
