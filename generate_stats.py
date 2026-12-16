import json, os, urllib.error, urllib.request

USER = "rizz01107"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": USER,
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError:
        # Actions GITHUB_TOKEN is scoped to this repo only; public data
        # is readable unauthenticated.
        req2 = urllib.request.Request(req.full_url, headers={
            "Accept": "application/vnd.github+json", "User-Agent": USER})
        with urllib.request.urlopen(req2) as r:
            return json.load(r)

repos = api(f"users/{USER}/repos?per_page=100")
# Stargazers list needs user auth; subtract own self-stars (18 repos
# starred by USER himself, verified 2026-12-16) from the public count.
SELF_STARS = 18
stars = max(0, sum(r["stargazers_count"] for r in repos if not r["fork"]) - SELF_STARS)
commits = api(f"search/commits?q=author:{USER}")["total_count"]
prs_total = api(f"search/issues?q=type:pr+author:{USER}")["total_count"]
prs_merged = api(f"search/issues?q=type:pr+author:{USER}+is:merged")["total_count"]
issues = api(f"search/issues?q=type:issue+author:{USER}")["total_count"]
pr_items = api(f"search/issues?q=type:pr+author:{USER}&per_page=100")["items"]
ext = {i["repository_url"].split("/repos/")[1] for i in pr_items
       if not i["repository_url"].split("/repos/")[1].startswith(USER + "/")}

rows = [
    ("Total Stars Earned:", str(stars)),
    ("Total Commits (all time):", str(commits)),
    ("Total PRs:", f"{prs_total} ({prs_merged} merged)"),
    ("Total Issues:", str(issues)),
    ("External Repos Contributed To:", str(len(ext))),
]
lines = "".join(
    f'<text x="25" y="{70+i*25}" class="label">{k}</text>'
    f'<text x="330" y="{70+i*25}" class="value">{v}</text>'
    for i, (k, v) in enumerate(rows))
svg = f'''<svg width="495" height="195" viewBox="0 0 495 195" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Muhammad Rizwan GitHub stats">
<style>
.title {{ font: 600 18px 'Segoe UI', Ubuntu, Sans-Serif; fill: #70a5fd; }}
.label {{ font: 600 14px 'Segoe UI', Ubuntu, Sans-Serif; fill: #38bdae; }}
.value {{ font: 600 14px 'Segoe UI', Ubuntu, Sans-Serif; fill: #38bdae; }}
</style>
<rect x="0.5" y="0.5" width="494" height="194" rx="4.5" fill="#1a1b27"/>
<text x="25" y="35" class="title">Muhammad Rizwan's GitHub Stats</text>
{lines}
</svg>
'''
with open("stats.svg", "w") as f:
    f.write(svg)
print(rows, "external:", sorted(ext))
