"""Draws a tennis rally over the real GitHub contribution graph (light and dark).

GITHUB_TOKEN=... python3 scripts/rally.py <github user> <output folder>
Standard library only, so the daily GitHub Action installs nothing.
"""
import json, os, sys, urllib.request
from pathlib import Path

QUERY = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
THEMES = {
    "light": dict(panel="#FFFFFF", line="#1B2140", shadow="#6B9BD7", lv=["#E9EDF5", "#C5DAF6", "#8DB4EA", "#4F7FBE", "#24427A"]),
    "dark": dict(panel="#1B2242", line="#DCE6FA", shadow="#4F7FBE", lv=["#28315A", "#35568C", "#4F7FBE", "#8DB4EA", "#D3E4FC"]),
}
STEP, X0, Y0, W, H = 16.6, 62, 34, 1000, 196
SHOTS, SPEED, HOLD = 16, 560, 3.0      # crossings, px per second, seconds of rest at the end


def fetch(user):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": user}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "readme-rally"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data


def draw(data, theme):
    t, cal = THEMES[theme], data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    cells = {(c, d["weekday"]): LEVEL[d["contributionLevel"]] for c, w in enumerate(cal["weeks"][-53:]) for d in w["contributionDays"]}
    left, right, top, bot = 46, W - 62, Y0 - 6, Y0 + 7 * STEP + 2
    # Straight shots between the rackets, each aimed at the row with most squares left.
    gone, path, now, x, y = {}, [(0, left, top + 60)], 0.0, left, top + 60
    for shot in range(SHOTS):
        nx = right if x == left else left
        def hits(ty):
            out = []
            for (c, r), lv in cells.items():
                cx, cy = X0 + c * STEP + 7, Y0 + r * STEP + 7
                k = (cx - x) / (nx - x)
                if lv and (c, r) not in gone and abs(y + (ty - y) * k - cy) < 12:
                    out.append((k, c, r))
            return out
        ty = max((top + 8 + i * (bot - top - 16) / 12 for i in range(13)), key=lambda v: (len(hits(v)), -abs(v - y)))
        dur = abs(nx - x) / SPEED
        for k, c, r in hits(ty):
            gone[(c, r)] = now + k * dur
        now += dur; x, y = nx, ty; path.append((now, x, y))
    total = now + HOLD
    pc = lambda s: f"{100*s/total:.2f}%"
    css = [".c{transform-box:fill-box;transform-origin:center}"]
    css.append("@keyframes ball{" + "".join(f"{pc(s)}{{transform:translate({a:.0f}px,{b:.0f}px)}}" for s, a, b in path) + f"100%{{transform:translate({path[-1][1]:.0f}px,{path[-1][2]:.0f}px)}}}}")
    for name, side in (("rl", left), ("rr", right)):
        pts = [(s, b) for s, a, b in path if a == side]
        css.append(f"@keyframes {name}{{0%{{transform:translateY({pts[0][1]:.0f}px)}}" + "".join(f"{pc(s)}{{transform:translateY({b:.0f}px)}}" for s, b in pts) + f"100%{{transform:translateY({pts[0][1]:.0f}px)}}}}"
                   f".{name}{{transform:translateY({pts[0][1]:.0f}px);animation:{name} {total:.1f}s ease-in-out infinite}}")
    css.append(f".ball{{transform:translate({path[0][1]}px,{path[0][2]}px);animation:ball {total:.1f}s linear infinite}}")
    buckets = {}
    for k, s in gone.items():
        buckets.setdefault(round(s, 1), []).append(k)
    ids, back = {}, pc(now + 1.2)
    for i, (s, ks) in enumerate(sorted(buckets.items())):
        css.append(f"@keyframes g{i}{{0%,{pc(s)}{{transform:none}}{pc(s+.12)}{{transform:scale(1.5)}}{pc(s+.3)},{back}{{transform:scale(0)}}{pc(now+1.8)},100%{{transform:none}}}}.g{i}{{animation:g{i} {total:.1f}s infinite}}")
        ids.update({k: i for k in ks})
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    px = lambda c: X0 + c * STEP
    py = lambda r: Y0 + r * STEP
    base = "".join(f'<rect x="{px(c):.1f}" y="{py(r):.1f}" width="14" height="14" rx="3" fill="{t["lv"][0]}"/>' for c, r in cells)
    top_ = "".join(f'<rect{f" class=\"c g{ids[k]}\"" if k in ids else ""} x="{px(k[0]):.1f}" y="{py(k[1]):.1f}" width="14" height="14" rx="3" fill="{t["lv"][lv]}"/>' for k, lv in cells.items() if lv)
    racket = lambda cls, rx, flip: (f'<g class="{cls}"><g transform="translate({rx} 0) scale({flip} 1)"><path d="M0 18v24" stroke="{t["line"]}" stroke-width="7" stroke-linecap="round"/>'
                                    f'<ellipse rx="11" ry="19" fill="{t["panel"]}" stroke="#FF9A5C" stroke-width="5"/><path d="M-4-14v28M4-14v28M-8-6h16M-8 5h16" stroke="{t["line"]}" stroke-width="1.5"/></g></g>')
    n = f'{cal["totalContributions"]:,}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{n} contributions in the last year, with a tennis rally clearing the squares</title><style>{"".join(css)}</style>'
            f'<rect x="12" y="12" width="980" height="176" rx="18" fill="{t["shadow"]}"/><rect x="4" y="4" width="980" height="176" rx="18" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="4"/>'
            f'{base}{top_}{racket("rl", left-18, 1)}{racket("rr", right+18, -1)}'
            f'<g class="ball"><circle r="10" fill="#DFFF3D" stroke="#1B2140" stroke-width="3"/><path d="M-6-7q6 7 0 14M6-7q-6 7 0 14" fill="none" stroke="#1B2140" stroke-width="1.8"/></g></svg>')


if __name__ == "__main__":
    user, out = sys.argv[1], Path(sys.argv[2])
    data = fetch(user)
    out.mkdir(parents=True, exist_ok=True)
    for th in THEMES:
        (out / f"rally-{th}.svg").write_text(draw(data, th))
    print("rally drawn")
