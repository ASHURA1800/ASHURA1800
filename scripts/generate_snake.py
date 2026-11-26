#!/usr/bin/env python3
from datetime import date, timedelta
from urllib.request import Request, urlopen
import json, html, os

USERNAME = os.environ.get("GITHUB_USERNAME", "ASHURA1800")
API = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"

def main():
    req = Request(API, headers={"User-Agent": "ASHURA1800-contribution-snake/1.0"})
    with urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    counts = {item["date"]: int(item.get("count", 0)) for item in payload.get("contributions", [])}

    today = date.today()
    end = today - timedelta(days=(today.weekday() + 1) % 7)
    start = end - timedelta(days=370)
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    weeks = [[days[w * 7 + d] for d in range(7)] for w in range(53)]
    max_count = max(counts.values(), default=0)
    palette = ["#101827", "#12334a", "#155b78", "#168eae", "#55e6ff"]

    def level(n):
        if n <= 0: return 0
        if max_count <= 1: return 4
        return min(4, max(1, int((n / max_count) * 4 + 0.5)))

    def pos(w, d):
        return 70 + w * 14 + d * 7, 82 + w * 7 + d * 4

    cubes, centers = [], []
    for w, week in enumerate(weeks):
        for d, day in enumerate(week):
            x, y = pos(w, d)
            c = palette[level(counts.get(day.isoformat(), 0))]
            top = f"{x},{y-5} {x+6},{y-2} {x},{y+1} {x-6},{y-2}"
            left = f"{x-6},{y-2} {x},{y+1} {x},{y+6} {x-6},{y+3}"
            right = f"{x},{y+1} {x+6},{y-2} {x+6},{y+3} {x},{y+6}"
            cubes.append(f'<polygon points="{left}" fill="{c}" opacity=".68"/><polygon points="{right}" fill="{c}" opacity=".88"/><polygon points="{top}" fill="{c}" stroke="#8beaff" stroke-opacity=".16" stroke-width=".6"/>')
            centers.append((x, y))

    path = "M " + " L ".join(f"{x} {y-1}" for x, y in centers)
    safe_user = html.escape(USERNAME)
    legend = "".join(f'<rect x="{90+i*18}" y="495" width="12" height="8" rx="2" fill="{c}"/>' for i, c in enumerate(palette))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="540" viewBox="0 0 920 540" role="img" aria-label="Animated isometric GitHub contribution snake for {safe_user}">
<defs>
<linearGradient id="snake" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#a8ffff"/><stop offset=".48" stop-color="#16cfff"/><stop offset="1" stop-color="#8b5cf6"/></linearGradient>
<radialGradient id="head"><stop stop-color="#fff"/><stop offset=".35" stop-color="#a8ffff"/><stop offset="1" stop-color="#00b8ff"/></radialGradient>
<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="floor" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#101a30"/><stop offset="1" stop-color="#070b16"/></linearGradient>
</defs>
<rect width="920" height="540" rx="24" fill="url(#floor)"/>
<path d="M45 470 L850 470" stroke="#1b3150" stroke-width="1"/>
<text x="54" y="42" fill="#d9faff" font-family="Inter,Arial,sans-serif" font-size="18" font-weight="700" letter-spacing="2">CONTRIBUTION MATRIX</text>
<text x="54" y="62" fill="#6688a8" font-family="Inter,Arial,sans-serif" font-size="10" letter-spacing="2">{safe_user.upper()} / GITHUB HISTORY</text>
<g>{''.join(cubes)}</g>
<path d="{path}" fill="none" stroke="#00cfff" stroke-width="10" opacity=".13" filter="url(#glow)" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{path}" fill="none" stroke="url(#snake)" stroke-width="3.5" opacity=".88" stroke-dasharray="10 8" stroke-linecap="round" stroke-linejoin="round"><animate attributeName="stroke-dashoffset" from="0" to="-180" dur="5s" repeatCount="indefinite"/></path>
<g filter="url(#glow)"><circle r="8" fill="url(#head)" stroke="#e7ffff" stroke-width="1.2"><animateMotion dur="24s" repeatCount="indefinite" rotate="auto" path="{path}"/></circle></g>
<text x="54" y="505" fill="#6688a8" font-family="Inter,Arial,sans-serif" font-size="10">LOW</text>
{legend}
<text x="190" y="505" fill="#6688a8" font-family="Inter,Arial,sans-serif" font-size="10">HIGH</text>
<text x="850" y="505" text-anchor="end" fill="#49647f" font-family="Inter,Arial,sans-serif" font-size="10">AUTO-UPDATED DAILY</text>
</svg>'''
    os.makedirs("assets", exist_ok=True)
    with open("assets/contribution-snake.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    static = svg.replace('<animate attributeName="stroke-dashoffset" from="0" to="-180" dur="5s" repeatCount="indefinite"/>', "")
    static = static.replace(f'<animateMotion dur="24s" repeatCount="indefinite" rotate="auto" path="{path}"/>', "")
    with open("assets/contribution-snake-static.svg", "w", encoding="utf-8") as f:
        f.write(static)
    print(f"Generated isometric contribution snake for {USERNAME}; {len(counts)} dates fetched.")

if __name__ == "__main__":
    main()
