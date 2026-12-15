busy = []
for repo in ["acme/web", "acme/api"]:
    try:
        n = len(github.issues(repo, Open))
    except Exception:
        n = 0
    if n > 50:
        busy.append(repo)
busy
