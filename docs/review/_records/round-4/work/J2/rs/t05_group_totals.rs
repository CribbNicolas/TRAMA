use std::collections::HashMap;

pub struct Sale {
    pub region: String,
    pub amount: i64,
}

pub fn totals(sales: &[Sale]) -> Vec<(String, i64)> {
    let mut acc: HashMap<&str, i64> = HashMap::new();
    for s in sales {
        *acc.entry(s.region.as_str()).or_insert(0) += s.amount;
    }
    let mut out: Vec<(String, i64)> = acc.into_iter().map(|(k, v)| (k.to_string(), v)).collect();
    out.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    out
}
