"""Draws assets/pulse.svg: one neuron per day of the last year, from real GitHub data."""
import json, os, urllib.request, datetime

USER = os.environ.get("GH_USER", "MonikaAruldoss")
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def draw(cal):
    weeks = cal["weeks"]
    peak = max([d["contributionCount"] for w in weeks for d in w["contributionDays"]] + [1])
    step = 940 / max(len(weeks), 1)
    dots = ""
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            n = day["contributionCount"]
            x, y = 30 + i * step + step / 2, 70 + day["weekday"] * 18
            if n:
                r = 3.5 + 4 * (n / peak) ** 0.5
                dots += (f'<circle class="a" style="animation-delay:{i * 0.07:.2f}s" cx="{x:.1f}" cy="{y}" '
                         f'r="{r:.1f}" fill="#f472b6"/>')
            else:
                dots += f'<circle cx="{x:.1f}" cy="{y}" r="2.5" fill="#2d2a45"/>'
    today = datetime.date.today().strftime("%d %b %Y")
    mono = "font-family:ui-monospace,Consolas,monospace"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="220" viewBox="0 0 1000 220" role="img" aria-label="{cal["totalContributions"]} contributions in the last year">
<style>.a{{animation:p 4s ease-in-out infinite}}@keyframes p{{0%,100%{{opacity:1}}8%{{opacity:.25}}}}</style>
<rect x="1" y="1" width="998" height="218" rx="18" fill="#0f0e1a" stroke="#2d2a45" stroke-width="2"/>
<text x="30" y="38" style="{mono}" font-size="16" fill="#9ccfd8">neural_activity: {cal["totalContributions"]} contributions in the last year</text>
{dots}
<text x="970" y="202" text-anchor="end" style="{mono}" font-size="12" fill="#8b86a8">redrawn {today}</text>
</svg>'''

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    with open("assets/pulse.svg", "w", encoding="utf-8") as f:
        f.write(draw(fetch()))
