#!/usr/bin/env python3
"""Gera os SVGs dinâmicos do perfil (preto e branco) a partir dos seus repositórios reais.
Só usa a biblioteca padrão do Python. Variáveis: GH_USER, GH_TOKEN, INCLUDE_PRIVATE, TZ_NAME, DEMO."""
import os, sys, json, random, datetime as dt
import urllib.request
from collections import Counter
from html import escape
from zoneinfo import ZoneInfo

USER = os.environ.get("GH_USER", "arthurmi681")
TOKEN = os.environ.get("GH_TOKEN", "")
TZ = ZoneInfo(os.environ.get("TZ_NAME", "America/Campo_Grande"))
PRIVATE = os.environ.get("INCLUDE_PRIVATE", "false").lower() == "true"
DEMO = os.environ.get("DEMO") == "1"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "generated")
FONT = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
GRAYS = ["#ffffff", "#d0d0d0", "#a8a8a8", "#808080", "#5c5c5c", "#3d3d3d"]

# ---------- coleta ----------
def call(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None)
    req.add_header("User-Agent", "profile-readme-generator")
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def rest(path):
    try:
        return call("https://api.github.com" + path)
    except Exception as e:
        print("aviso:", path, e, file=sys.stderr)
        return None

def paged(path):
    out, p = [], 1
    while True:
        d = rest(f"{path}{'&' if '?' in path else '?'}per_page=100&page={p}")
        if not d:
            break
        out += d
        if len(d) < 100:
            break
        p += 1
    return out

def get_repos():
    repos = paged("/user/repos?affiliation=owner") if (TOKEN and PRIVATE) else []
    if not repos:
        repos = paged(f"/users/{USER}/repos?type=owner")
    return [r for r in repos if not r["fork"] and r["owner"]["login"].lower() == USER.lower()]

def repo_commits(full):
    hours, n = Counter(), 0
    for p in (1, 2, 3):
        d = rest(f"/repos/{full}/commits?author={USER}&per_page=100&page={p}")
        if not d:
            break
        for c in d:
            t = dt.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(TZ)
            hours[t.hour] += 1
            n += 1
        if len(d) < 100:
            break
    return hours, n

QUERY = """query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){createdAt
followers{totalCount} pullRequests{totalCount} issues{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount}}
contributionsCollection(from:$from,to:$to){totalCommitContributions restrictedContributionsCount
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def graphql():
    if not TOKEN:
        return None
    now = dt.datetime.now(dt.timezone.utc)
    v = {"u": USER, "from": (now - dt.timedelta(days=365)).isoformat(), "to": now.isoformat()}
    try:
        return call("https://api.github.com/graphql", {"query": QUERY, "variables": v})["data"]["user"]
    except Exception as e:
        print("aviso: graphql falhou:", e, file=sys.stderr)
        return None

def collect():
    if DEMO:
        random.seed(7)
        langs = Counter({"Python": 480000, "Rust": 310000, "TypeScript": 260000, "Kotlin": 90000,
                         "Java": 60000, "Shell": 30000, "HTML": 25000, "Makefile": 9000})
        repos = [("black-void", "Rust", 412, 6), ("void-api", "Python", 301, 3), ("void-web", "TypeScript", 220, 1),
                 ("void-mobile", "Kotlin", 96, 0), ("dotfiles", "Shell", 44, 2)]
        hours = Counter({h: int(random.random() * 20 + (30 if 20 <= h or h <= 1 else 0)) for h in range(24)})
        days = [(dt.date.today() - dt.timedelta(days=370 - i)) for i in range(371)]
        cal = [(d, random.choice([0, 0, 0, 1, 2, 4, 7, 12])) for d in days]
        s = dict(commits=1260, prs=25, issues=31, stars=12, repos=14, followers=7, total=sum(c for _, c in cal))
        return langs, repos, hours, cal, s
    repos = get_repos()
    langs, hours, rows = Counter(), Counter(), []
    for r in sorted(repos, key=lambda r: r["pushed_at"], reverse=True):
        for k, v in (rest(f"/repos/{r['full_name']}/languages") or {}).items():
            langs[k] += v
        h, n = repo_commits(r["full_name"]) if rows.__len__() < 40 else (Counter(), 0)
        hours.update(h)
        rows.append((r["name"], r["language"] or "-", n, r["stargazers_count"]))
    rows.sort(key=lambda x: (-x[2], -x[3]))
    g = graphql()
    stars = sum(r["stargazers_count"] for r in repos)
    if g:
        cc = g["contributionsCollection"]
        cal = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
               for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
        s = dict(commits=cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
                 prs=g["pullRequests"]["totalCount"], issues=g["issues"]["totalCount"], stars=stars,
                 repos=g["repositories"]["totalCount"], followers=g["followers"]["totalCount"],
                 total=cc["contributionCalendar"]["totalContributions"])
    else:
        u = rest(f"/users/{USER}") or {}
        cnt = lambda t: (rest(f"/search/issues?q=author:{USER}+type:{t}&per_page=1") or {}).get("total_count", 0)
        cal = []
        s = dict(commits=sum(x[2] for x in rows), prs=cnt("pr"), issues=cnt("issue"), stars=stars,
                 repos=len(repos), followers=u.get("followers", 0), total=0)
    return langs, rows, hours, cal, s

# ---------- desenho ----------
def card(w, h, title, body, right=""):
    r = f'<text x="{w-24}" y="34" text-anchor="end" fill="#555" font-size="11">{escape(right)}</text>' if right else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">\n'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="#000" stroke="#262626"/>\n'
            f'<text x="24" y="34" fill="#8a8a8a" font-size="11" letter-spacing="2.5">{escape(title)}</text>{r}\n{body}\n</svg>')

def save(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)

def fmt(n):
    return f"{n:,}".replace(",", ".")

def stats_svg(s):
    items = [("commits · 12 meses", s["commits"]), ("pull requests", s["prs"]), ("issues", s["issues"]),
             ("stars", s["stars"]), ("repositórios", s["repos"]), ("seguidores", s["followers"])]
    b = ""
    for i, (lab, val) in enumerate(items):
        x, y = 24 + (i % 2) * 206, 86 + (i // 2) * 56
        b += (f'<text x="{x}" y="{y}" fill="#fff" font-size="28" font-weight="700">{fmt(val)}</text>'
              f'<text x="{x}" y="{y+19}" fill="#6b6b6b" font-size="11" letter-spacing="1">{lab.upper()}</text>')
    return card(440, 250, "STATS", b, f"@{USER}")

def langs_svg(langs):
    tot = sum(langs.values()) or 1
    top = langs.most_common(5)
    rest_b = tot - sum(v for _, v in top)
    if rest_b > 0:
        top.append(("Outras", rest_b))
    b = ""
    for i, (k, v) in enumerate(top):
        y = 70 + i * 29
        pct = v / tot * 100
        b += (f'<text x="24" y="{y}" fill="#fff" font-size="12">{escape(k)}</text>'
              f'<rect x="130" y="{y-8}" width="210" height="6" rx="3" fill="#161616"/>'
              f'<rect x="130" y="{y-8}" width="{max(3, 210*v/tot):.1f}" height="6" rx="3" fill="{GRAYS[i]}"/>'
              f'<text x="416" y="{y}" text-anchor="end" fill="#8a8a8a" font-size="12">{pct:.1f}%</text>')
    return card(440, 250, "LINGUAGENS · POR BYTES", b or '<text x="24" y="80" fill="#555" font-size="12">sem dados</text>')

def hours_svg(hours):
    mx = max(hours.values(), default=0) or 1
    peak = max(range(24), key=lambda h: hours[h]) if hours else 0
    b = ""
    for h in range(24):
        v = hours[h]
        bh = 3 if not v else max(4, 120 * v / mx)
        x = 24 + h * 16.3
        fill = "#fff" if (v and h == peak) else "#5c5c5c" if v else "#1a1a1a"
        b += f'<rect x="{x:.1f}" y="{192-bh:.1f}" width="11" height="{bh:.1f}" rx="2" fill="{fill}"/>'
    for h in (0, 6, 12, 18, 23):
        b += f'<text x="{24+h*16.3+5.5:.1f}" y="214" text-anchor="middle" fill="#6b6b6b" font-size="10">{h:02d}h</text>'
    off = dt.datetime.now(TZ).utcoffset().total_seconds() / 3600
    tz = f"UTC{off:+.0f}"
    return card(440, 250, "COMMITS POR HORA", b, f"pico {peak:02d}h · {tz}" if hours else tz)

def repos_svg(rows):
    top = rows[:5]
    mx = max((r[2] for r in top), default=0) or 1
    b = ""
    for i, (name, lang, n, st) in enumerate(top):
        y = 68 + i * 35
        b += (f'<text x="24" y="{y}" fill="#fff" font-size="12">{escape(name[:24])}</text>'
              f'<text x="416" y="{y}" text-anchor="end" fill="#8a8a8a" font-size="11">{escape(lang)} · {n} commits · ★ {st}</text>'
              f'<rect x="24" y="{y+9}" width="392" height="3" rx="1.5" fill="#161616"/>'
              f'<rect x="24" y="{y+9}" width="{max(3, 392*n/mx):.1f}" height="3" rx="1.5" fill="{GRAYS[min(i,5)]}"/>')
    return card(440, 250, "REPOSITÓRIOS · MAIS ATIVOS", b or '<text x="24" y="80" fill="#555" font-size="12">sem dados</text>')

def heat_svg(cal, total):
    W, b = 900, ""
    if cal:
        first = cal[0][0]
        pad = (first.weekday() + 1) % 7  # semana começa no domingo
        cells = [None] * pad + cal
        mx = max(c for _, c in cal) or 1
        last_m = None
        for i, c in enumerate(cells):
            if not c:
                continue
            d, n = c
            col, row = i // 7, i % 7
            x, y = 26 + col * 16, 62 + row * 16
            lvl = 0 if n == 0 else 1 + min(3, int(3 * n / mx))
            fill = ["#141414", "#3a3a3a", "#6b6b6b", "#a5a5a5", "#ffffff"][lvl]
            b += f'<rect x="{x}" y="{y}" width="13" height="13" rx="3" fill="{fill}"><title>{d} · {n}</title></rect>'
            if row == 0 and d.month != last_m:
                last_m = d.month
                b += f'<text x="{x}" y="54" fill="#6b6b6b" font-size="10">{d.strftime("%b").lower()}</text>'
        for i, f in enumerate(["#141414", "#3a3a3a", "#6b6b6b", "#a5a5a5", "#ffffff"]):
            b += f'<rect x="{W-142+i*17}" y="186" width="13" height="13" rx="3" fill="{f}"/>'
        b += f'<text x="{W-150}" y="197" text-anchor="end" fill="#6b6b6b" font-size="10">menos</text><text x="{W-52}" y="197" fill="#6b6b6b" font-size="10">mais</text>'
    else:
        b = '<text x="26" y="100" fill="#555" font-size="12">defina o secret PROFILE_TOKEN para habilitar o gráfico de contribuições</text>'
    return card(W, 215, "CONTRIBUIÇÕES · ÚLTIMOS 12 MESES", b, f"{fmt(total)} contribuições" if total else "")

if __name__ == "__main__":
    langs, rows, hours, cal, s = collect()
    save("stats.svg", stats_svg(s))
    save("languages.svg", langs_svg(langs))
    save("commit-hours.svg", hours_svg(hours))
    save("repos.svg", repos_svg(rows))
    save("activity.svg", heat_svg(cal, s["total"]))
    print("ok:", s)
