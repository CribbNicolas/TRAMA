use std::collections::HashMap;

#[derive(Clone, Debug, PartialEq)]
pub enum Status { Pending, Paid, Refunded }

#[derive(Clone, Debug)]
pub struct Order { pub id: u64, pub customer: String, pub total: i64, pub status: Status }

pub fn top(orders: &[Order], n: usize) -> Vec<(String, i64)> {
    let mut index: HashMap<&str, usize> = HashMap::new();
    let mut totals: Vec<(String, i64)> = Vec::new();
    for o in orders.iter().filter(|o| o.status == Status::Paid) {
        match index.get(o.customer.as_str()) {
            Some(&i) => totals[i].1 += o.total,
            None => {
                index.insert(&o.customer, totals.len());
                totals.push((o.customer.clone(), o.total));
            }
        }
    }
    totals.sort_by(|a, b| b.1.cmp(&a.1));
    totals.truncate(n);
    totals
}
