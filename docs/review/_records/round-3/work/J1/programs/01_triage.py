stale = sorted(
    [i for i in github.issues("acme/web", Open) if i.updated < now() - days(30)],
    key=lambda i: i.updated,
)

for issue in take(stale, 20):
    slack.post("#triage", f"{issue.title} ({issue.url})")

len(stale)
