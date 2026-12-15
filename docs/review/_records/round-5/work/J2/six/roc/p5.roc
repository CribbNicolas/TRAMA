is_stale : Utc, Utc, Duration -> Bool
is_stale = |updated, at, limit| Utc.delta(at, updated) > limit

stale_now! : Utc => Bool
stale_now! = |updated| is_stale(updated, Utc.now!(), Duration.days(30))
