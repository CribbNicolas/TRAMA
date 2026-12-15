g = github
for t in ["issues"]:
    getattr(g, t)("acme/web", "open")
