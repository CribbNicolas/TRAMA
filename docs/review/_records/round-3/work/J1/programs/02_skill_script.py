stale = filter(github.issues("acme/web", Open), lambda i: i.updated < now() - days(30))

for issue in take(stale, 20):
    slack.post("#triage", f"{issue.title} ({issue.url})")

len(stale)
