enum PortError: Error { case notANumber(String), outOfRange(Int) }

func parsePort(_ text: String) throws(PortError) -> Int {
    guard let n = Int(text.trimmingCharacters(in: .whitespaces)) else { throw .notANumber(text) }
    guard n > 0 && n <= 65535 else { throw .outOfRange(n) }
    return n
}

func ports(_ texts: [String]) throws(PortError) -> [Int] {
    try texts.map(parsePort)
}
