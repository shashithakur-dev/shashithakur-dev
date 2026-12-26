import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape

USERNAME = "shashithakur-dev"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = "dist"
PALETTE = ["#67E8F9", "#818CF8", "#34D399", "#FBBF24", "#F472B6", "#A78BFA", "#60A5FA", "#FB923C"]


def api(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "shashi-profile-assets",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def svg_shell(title, width, height, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0B1220"/><stop offset="1" stop-color="#17152D"/></linearGradient></defs>
<rect width="100%" height="100%" rx="16" fill="url(#bg)"/>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="15" fill="none" stroke="#334155"/>
{body}</svg>'''


def text(x, y, value, size=14, color="#C9D1D9", weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>'


def main():
    os.makedirs(OUT, exist_ok=True)
    user = api(f"/users/{USERNAME}")
    repos = api(f"/users/{USERNAME}/repos?type=owner&sort=updated&per_page=100")
    repos = [r for r in repos if not r.get("fork") and not r.get("archived")]
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)

    stats = [
        ("PUBLIC REPOS", len(repos)),
        ("TOTAL STARS", stars),
        ("TOTAL FORKS", forks),
        ("FOLLOWERS", user.get("followers", 0)),
    ]
    cells = []
    for i, (label, value) in enumerate(stats):
        x = 28 + i * 184
        cells.append(text(x, 82, label, 11, "#8B9BB4", 700))
        cells.append(text(x, 126, value, 30, PALETTE[i], 700))
        if i:
            cells.append(f'<path d="M{x-22} 48V145" stroke="#334155"/>')
    cells.append(text(28, 172, "Public repository overview · refreshed daily", 11, "#71829C"))
    with open(f"{OUT}/github-stats.svg", "w", encoding="utf-8") as f:
        f.write(svg_shell("GitHub public statistics", 760, 195, "".join(cells)))

    language_totals = Counter()
    for repo in repos:
        try:
            langs = api(f"/repos/{USERNAME}/{repo['name']}/languages")
            language_totals.update(langs)
        except Exception:
            continue
    top = language_totals.most_common(6)
    total = sum(language_totals.values()) or 1
    cx, cy, radius = 110, 112, 65
    circumference = 2 * 3.141592653589793 * radius
    offset = 0
    rings = []
    legend = []
    for i, (name, amount) in enumerate(top):
        length = circumference * amount / total
        color = PALETTE[i % len(PALETTE)]
        rings.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="17" stroke-dasharray="{length:.2f} {circumference-length:.2f}" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})"/>')
        offset += length
        y = 62 + i * 29
        legend.append(f'<circle cx="235" cy="{y-4}" r="5" fill="{color}"/>')
        legend.append(text(250, y, name, 13, "#D7E0EF", 600))
        legend.append(text(420, y, f"{amount/total*100:.1f}%", 12, "#8B9BB4"))
    if not top:
        legend.append(text(235, 80, "Language data not available yet", 13, "#8B9BB4"))
    donut = "".join(rings) + text(cx, cy+5, "LANGUAGES", 11, "#D7E0EF", 700)
    with open(f"{OUT}/top-languages.svg", "w", encoding="utf-8") as f:
        f.write(svg_shell("Most used programming languages", 500, 230, donut + "".join(legend)))

    events = api(f"/users/{USERNAME}/events/public?per_page=100")
    today = datetime.now(timezone.utc).date()
    counts = Counter()
    for event in events:
        if event.get("type") != "PushEvent":
            continue
        try:
            day = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).date()
            if (today - day).days < 30:
                counts[day] += max(1, len(event.get("payload", {}).get("commits", [])))
        except Exception:
            pass
    values = [counts[today - timedelta(days=29-i)] for i in range(30)]
    max_value = max(values) or 1
    bars = []
    for i, value in enumerate(values):
        x = 28 + i * 22
        h = max(3, 74 * value / max_value)
        bars.append(f'<rect x="{x}" y="{118-h:.1f}" width="12" height="{h:.1f}" rx="3" fill="{PALETTE[0]}" opacity="{0.35 + 0.65*value/max_value:.2f}"/>')
    graph = text(28, 34, "PUBLIC PUSH ACTIVITY · LAST 30 DAYS", 11, "#8B9BB4", 700)
    graph += "".join(bars)
    graph += f'<path d="M28 120H680" stroke="#334155"/>'
    graph += text(28, 151, (today - timedelta(days=29)).strftime("%d %b"), 10, "#71829C")
    graph += text(635, 151, today.strftime("%d %b"), 10, "#71829C")
    graph += text(28, 181, "Based on GitHub public events; GitHub only exposes a limited recent event window.", 10, "#71829C")
    with open(f"{OUT}/activity-graph.svg", "w", encoding="utf-8") as f:
        f.write(svg_shell("Recent public GitHub push activity", 710, 205, graph))


if __name__ == "__main__":
    main()
