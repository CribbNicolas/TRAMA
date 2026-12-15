func isStale(_ updated: Date, at: Date, limit: TimeInterval) -> Bool {
    at.timeIntervalSince(updated) > limit
}

func staleNow(_ updated: Date) -> Bool {
    isStale(updated, at: Date(), limit: 30 * 86400)
}
