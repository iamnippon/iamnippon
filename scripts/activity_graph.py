#!/usr/bin/env python3
"""Generate assets/activity-graph.svg from GitHub's contribution calendar.

Self-hosted: fetches the last year of daily contributions via the GitHub GraphQL
API and renders a themed area/line chart as a static SVG committed to this repo.
No third-party rendering service at display time.

    GITHUB_TOKEN=<token> GH_USER=iamnippon python3 scripts/activity_graph.py

In GitHub Actions the built-in GITHUB_TOKEN and ${{ github.repository_owner }} are enough.
"""
import json
import os
import sys
import urllib.request

USER = os.environ.get("GH_USER", "iamnippon")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "activity-graph.svg")

# palette (matches the profile README)
BG = "#0D1117"
GRID = "#1f2733"
LINE = "#764ba2"
LINE2 = "#667eea"
TEXT = "#c9d1d9"
MUTED = "#8b949e"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

QUERY = """
query($login:String!){
  user(login:$login){
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount } }
      }
    }
  }
}"""


def fetch():
    if not TOKEN:
        sys.exit("No GITHUB_TOKEN/GH_TOKEN in the environment.")
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", body,
        {"Authorization": "bearer " + TOKEN, "Content-Type": "application/json",
         "User-Agent": "activity-graph-generator"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit("GraphQL error: " + json.dumps(data["errors"]))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return days, cal["totalContributions"]


def moving_avg(values, k=7):
    out = []
    for i in range(len(values)):
        lo = max(0, i - k + 1)
        window = values[lo:i + 1]
        out.append(sum(window) / len(window))
    return out


def render(days, total):
    W, H = 880, 240
    L, R, T, B = 46, 18, 44, 30
    pw, ph = W - L - R, H - T - B
    n = len(days)
    counts = [c for _, c in days]
    smooth = moving_avg(counts, 7)
    peak = max(counts) if counts else 0
    ymax = max(max(smooth) if smooth else 1, 1) * 1.15
    busiest = max(counts) if counts else 0

    def x(i):
        return L + (i / (n - 1) * pw if n > 1 else 0)

    def y(v):
        return max(T, T + ph - (v / ymax) * ph)

    # gridlines + y labels (0, mid, top)
    grid = []
    for frac in (0.0, 0.5, 1.0):
        gy = T + ph - frac * ph
        val = round(ymax * frac)
        grid.append(f'<line x1="{L}" y1="{gy:.1f}" x2="{W-R}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        grid.append(f'<text x="{L-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{MUTED}">{val}</text>')

    # month ticks
    months = []
    last_m = None
    for i, (date, _) in enumerate(days):
        m = date[5:7]
        if m != last_m:
            last_m = m
            mi = int(m) - 1
            if i > 2 and i < n - 2:
                months.append(f'<text x="{x(i):.1f}" y="{H-10}" text-anchor="middle" font-size="10" fill="{MUTED}">{MONTHS[mi]}</text>')

    # area + line both follow the 7-day rolling average, so spikes never shoot off-canvas
    area_pts = " ".join(f"{x(i):.1f},{y(c):.1f}" for i, c in enumerate(smooth))
    area = f'<polygon points="{x(0):.1f},{T+ph:.1f} {area_pts} {x(n-1):.1f},{T+ph:.1f}" fill="url(#areaGrad)"/>'
    line = f'<polyline points="{" ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(smooth))}" fill="none" stroke="url(#lineGrad)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>'
    # highlight the most recent point
    last_dot = f'<circle cx="{x(n-1):.1f}" cy="{y(smooth[-1]):.1f}" r="3.2" fill="{LINE2}"/>' if n else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution activity for {USER}">
  <defs>
    <linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{LINE2}"/><stop offset="1" stop-color="{LINE}"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{LINE}" stop-opacity="0.45"/><stop offset="1" stop-color="{LINE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="10" fill="{BG}"/>
  <text x="{L}" y="24" font-size="15" font-weight="600" fill="{LINE}" font-family="Segoe UI,Helvetica,Arial,sans-serif">Contribution Activity</text>
  <text x="{W-R}" y="24" text-anchor="end" font-size="12" fill="{TEXT}" font-family="Segoe UI,Helvetica,Arial,sans-serif">{total} in the last year · 7-day average · busiest day {busiest}</text>
  {''.join(grid)}
  {area}
  {line}
  {last_dot}
  {''.join(months)}
</svg>'''


def main():
    days, total = fetch()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(render(days, total))
    print(f"Wrote {OUT} ({len(days)} days, {total} contributions)")


if __name__ == "__main__":
    main()
