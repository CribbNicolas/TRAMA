def test_top_is_bounded() raises:
    seed(1)
    for _ in range(200):
        var orders = List[Order]()
        for i in range(Int(random_ui64(0, 30))):
            orders.append(Order(i, String("c", random_ui64(0, 5)), Int(random_si64(-1000, 1000)), random_ui64(0, 2) == 1))
        var n = Int(random_ui64(0, 40))
        assert_true(len(top(orders, n)) <= n)
