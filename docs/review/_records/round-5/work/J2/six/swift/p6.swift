@Test func topIsBounded() {
    var rng = SystemRandomNumberGenerator()
    for _ in 0..<200 {
        let orders = (0..<Int.random(in: 0...30, using: &rng)).map { i in
            Order(id: UInt(i), customer: "c\(Int.random(in: 0...5, using: &rng))",
                  total: Int.random(in: -1000...1000, using: &rng),
                  status: [.pending, .paid, .refunded].randomElement(using: &rng)!)
        }
        let n = Int.random(in: 0...40, using: &rng)
        #expect(top(orders, n).count <= n)
    }
}
