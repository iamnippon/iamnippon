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
LINE = "#a06ee0"
LINE2 = "#7c8cff"
MID = "#b18bff"
GRIDV = "#161e29"
BORDER = "#222c38"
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
    ymax = max(max(smooth) if smooth else 1, 1) * 1.18
    busiest = max(counts) if counts else 0
    base = T + ph

    def x(i):
        return L + (i / (n - 1) * pw if n > 1 else 0)

    def y(v):
        return max(T, base - (v / ymax) * ph)

    # horizontal gridlines (dashed above baseline) + y labels
    grid = []
    for frac in (0.0, 0.5, 1.0):
        gy = base - frac * ph
        dash = "" if frac == 0 else ' stroke-dasharray="2 5"'
        grid.append(f'<line x1="{L}" y1="{gy:.1f}" x2="{W-R}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"{dash}/>')
        grid.append(f'<text x="{L-9}" y="{gy+3.5:.1f}" text-anchor="end" font-size="10" fill="{MUTED}">{round(ymax*frac)}</text>')

    # month boundaries: faint vertical guide + label
    vlines, months = [], []
    last_m = None
    for i, (date, _) in enumerate(days):
        m = date[5:7]
        if m != last_m:
            last_m = m
            xx = x(i)
            vlines.append(f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{base:.1f}" stroke="{GRIDV}" stroke-width="1"/>')
            if 2 < i < n - 6:
                months.append(f'<text x="{xx:.1f}" y="{H-11}" text-anchor="middle" font-size="10" fill="{MUTED}">{MONTHS[int(m)-1]}</text>')

    # area + line both follow the 7-day rolling average, so spikes never shoot off-canvas
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(smooth))
    area = f'<polygon points="{x(0):.1f},{base:.1f} {pts} {x(n-1):.1f},{base:.1f}" fill="url(#areaGrad)"/>'
    glow = f'<polyline points="{pts}" fill="none" stroke="url(#lineGrad)" stroke-width="7" opacity="0.22" stroke-linejoin="round" stroke-linecap="round"/>'
    line = f'<polyline points="{pts}" fill="none" stroke="url(#lineGrad)" stroke-width="2.9" stroke-linejoin="round" stroke-linecap="round"/>'
    ex, ey = x(n - 1), y(smooth[-1])
    dot = (f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="{LINE2}" opacity="0.22"/>'
           f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3.4" fill="{LINE2}"/>'
           f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="1.3" fill="#ffffff"/>') if n else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution activity for {USER}">
  <defs>
    <linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{LINE2}"/><stop offset="0.5" stop-color="{MID}"/><stop offset="1" stop-color="{LINE}"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{LINE}" stop-opacity="0.55"/>
      <stop offset="0.55" stop-color="{LINE}" stop-opacity="0.14"/>
      <stop offset="1" stop-color="{LINE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>
  <rect x="{L}" y="13" width="4" height="15" rx="2" fill="url(#lineGrad)"/>
  <text x="{L+12}" y="25" font-size="15" font-weight="600" fill="{LINE2}" font-family="Segoe UI,Helvetica,Arial,sans-serif">Contribution Activity</text>
  <text x="{W-R}" y="25" text-anchor="end" font-size="12" fill="{TEXT}" font-family="Segoe UI,Helvetica,Arial,sans-serif">{total} in the last year · 7-day average · busiest day {busiest}</text>
  {''.join(vlines)}
  {''.join(grid)}
  {area}
  {glow}
  {line}
  {dot}
  {''.join(months)}
</svg>'''


def main():
    days, total = fetch()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(render(days, total))
    print(f"Wrote {OUT} ({len(days)} days, {total} contributions)")


if __name__ == "__main__":
    main()
