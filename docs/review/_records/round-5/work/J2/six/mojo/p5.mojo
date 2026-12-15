def is_stale(updated_ns: Int, at_ns: Int, limit_ns: Int) -> Bool:
    return at_ns - updated_ns > limit_ns

def stale_now(updated_ns: Int) -> Bool:
    return is_stale(updated_ns, Int(perf_counter_ns()), 30 * 86400 * 1_000_000_000)
