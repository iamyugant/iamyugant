"""Live GitHub data for the widgets (GraphQL + avatar). Falls back to a local cache offline."""
import base64
import json
import os
import subprocess
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

API = "https://api.github.com/graphql"
CACHE = Path(__file__).with_name(".cache.json")


def get_token():
    for k in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(k):
            return os.environ[k]
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return ""


def gql(query, variables, token):
    req = urllib.request.Request(
        API, data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-kit"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


PROFILE_Q = """
query($login:String!){ user(login:$login){
  id name login bio avatarUrl(size:200)
  followers{totalCount}
  repositories(privacy:PUBLIC, ownerAffiliations:OWNER){totalCount}
  contributionsCollection{ contributionCalendar{ totalContributions
    weeks{ contributionDays{ date contributionCount } } } }
}}"""

REPO_Q = """
query($owner:String!,$name:String!){ repository(owner:$owner,name:$name){
  name description homepageUrl url stargazerCount forkCount
  primaryLanguage{name} }}"""

RHYTHM_Q = """
query($login:String!,$id:ID!){ user(login:$login){
  repositories(first:60, ownerAffiliations:OWNER, orderBy:{field:PUSHED_AT,direction:DESC}){
    nodes{ defaultBranchRef{ target{ ... on Commit{
      history(first:100, author:{id:$id}){ nodes{ committedDate } } } } } } } }}"""


def fetch_avatar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-kit"})
    with urllib.request.urlopen(req, timeout=30) as r:
        mime = r.headers.get("content-type", "image/png").split(";")[0]
        return f"data:{mime};base64," + base64.b64encode(r.read()).decode()


def fetch(cfg, offline=False):
    if offline and CACHE.exists():
        return json.loads(CACHE.read_text())
    token = get_token()
    login = cfg["login"]
    try:
        u = gql(PROFILE_Q, {"login": login}, token)["data"]["user"]
        weeks = [[{"date": d["date"], "count": d["contributionCount"]} for d in w["contributionDays"]]
                 for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]]
        repos = {}
        for r in cfg.get("repos", []):
            try:
                rr = gql(REPO_Q, {"owner": login, "name": r["name"]}, token)["data"]["repository"]
                repos[r["name"]] = {
                    "description": rr["description"] or "", "homepage": rr["homepageUrl"] or "",
                    "url": rr["url"], "stars": rr["stargazerCount"], "forks": rr["forkCount"],
                    "language": (rr["primaryLanguage"] or {}).get("name", "")}
            except Exception:
                pass
        times = []
        try:
            rh = gql(RHYTHM_Q, {"login": login, "id": u["id"]}, token)["data"]["user"]
            for n in rh["repositories"]["nodes"]:
                tgt = (n.get("defaultBranchRef") or {}).get("target") or {}
                for c in (tgt.get("history") or {}).get("nodes", []):
                    times.append(c["committedDate"])
        except Exception:
            pass
        data = {
            "login": u["login"], "name": u["name"] or u["login"], "bio": u["bio"] or "",
            "avatar": fetch_avatar(u["avatarUrl"]), "followers": u["followers"]["totalCount"],
            "public_repos": u["repositories"]["totalCount"],
            "weeks": weeks,
            "total": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "repos": repos, "commit_times": times,
        }
        CACHE.write_text(json.dumps(data))
        return data
    except Exception as e:  # network / auth problem: use the last good data if we have it
        if CACHE.exists():
            print(f"warning: live fetch failed ({e}); using cached data")
            return json.loads(CACHE.read_text())
        raise


# ---- derived stats -------------------------------------------------------------------------

def flat_days(weeks):
    return [d for w in weeks for d in w]


def streaks(weeks):
    days = [d for d in flat_days(weeks) if d["date"] <= date.today().isoformat()]
    best = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        best = max(best, run)
    cur, i = 0, len(days) - 1
    if i >= 0 and days[i]["count"] == 0:   # today may simply not have a commit yet
        i -= 1
    while i >= 0 and days[i]["count"] > 0:
        cur += 1
        i -= 1
    return cur, best, days[-14:]


def hour_histogram(times, tz_name):
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(tz_name) if tz_name else None
    hist = [0] * 24
    for t in times:
        dt = datetime.fromisoformat(t.replace("Z", "+00:00"))
        hist[(dt.astimezone(tz) if tz else dt).hour] += 1
    return hist
