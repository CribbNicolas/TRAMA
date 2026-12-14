use proptest::prelude::*;

fn order() -> impl Strategy<Value = Order> {
    (any::<u64>(), "[a-e]", -1000i64..1000, prop_oneof![Just(Status::Pending), Just(Status::Paid), Just(Status::Refunded)])
        .prop_map(|(id, customer, total, status)| Order { id, customer, total, status })
}

proptest! {
    #[test]
    fn top_is_bounded(orders in prop::collection::vec(order(), 0..30), n in 0usize..40) {
        prop_assert!(top(&orders, n).len() <= n);
    }
}
