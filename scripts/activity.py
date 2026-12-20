"""Draws the last 31 days of contributions as assets/activity.svg."""
import json, os, urllib.request, datetime as dt

USER = os.environ.get("GH_USER", "Mora22T")
end = dt.datetime.utcnow().replace(hour=23, minute=59, second=59)
start = (end - dt.timedelta(days=30)).replace(hour=0, minute=0, second=0)
q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
body = json.dumps({"query": q, "variables": {"u": USER, "f": start.isoformat() + "Z", "t": end.isoformat() + "Z"}}).encode()
req = urllib.request.Request("https://api.github.com/graphql", body,
                             {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
data = json.load(urllib.request.urlopen(req))
days = [d for w in data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]][-31:]

W, H, L, R, T, B = 900, 300, 50, 20, 50, 40
vals = [d["contributionCount"] for d in days]
top = max(max(vals), 4)
x = lambda i: L + i * (W - L - R) / (len(vals) - 1)
y = lambda v: H - B - v * (H - T - B) / top
pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
area = f"{L},{H-B} {pts} {W-R},{H-B}"
length = int(sum(((x(i + 1) - x(i)) ** 2 + (y(vals[i + 1]) - y(vals[i])) ** 2) ** 0.5 for i in range(len(vals) - 1))) + 10
grid = "".join(f'<line x1="{L}" x2="{W-R}" y1="{y(top*k/4):.1f}" y2="{y(top*k/4):.1f}" stroke="#30363d" stroke-dasharray="3 4"/>'
               f'<text x="{L-10}" y="{y(top*k/4)+4:.1f}" text-anchor="end">{round(top*k/4)}</text>' for k in range(5))
labels = "".join(f'<text x="{x(i):.1f}" y="{H-B+20}" text-anchor="middle">{dt.date.fromisoformat(d["date"]).day}</text>'
                 for i, d in enumerate(days) if i % 3 == 0)
dots = "".join(f'<circle class="dot" style="animation-delay:{0.4 + i * 1.6 / len(vals):.2f}s" cx="{x(i):.1f}" cy="{y(v):.1f}" r="3.2" fill="#0d1117" stroke="#D9B779" stroke-width="2"/>' for i, v in enumerate(vals))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9B779" stop-opacity=".35"/><stop offset="1" stop-color="#D9B779" stop-opacity="0"/></linearGradient></defs><style>
.line{{stroke-dasharray:{length};stroke-dashoffset:{length};animation:draw 2s ease-out .3s forwards}}
.area{{opacity:0;animation:fade 1s ease-out 1.2s forwards}}
.dot{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .35s ease-out forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes fade{{to{{opacity:1}}}}
@keyframes pop{{from{{opacity:0;transform:scale(0)}}to{{opacity:1;transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{.line,.area,.dot{{animation:none;opacity:1;stroke-dashoffset:0}}}}
</style>
<rect width="{W}" height="{H}" rx="12" fill="#0d1117" stroke="#30363d"/>
<text x="{W/2}" y="30" text-anchor="middle" fill="#e6edf3" font-size="16" font-weight="600">{USER}'s contributions, last 31 days</text>
<g fill="#8b949e" font-size="11">{grid}{labels}</g>
<polygon class="area" points="{area}" fill="url(#g)"/>
<polyline class="line" points="{pts}" fill="none" stroke="#D9B779" stroke-width="2.5" stroke-linejoin="round"/>{dots}
</svg>'''
os.makedirs("assets", exist_ok=True)
open("assets/activity.svg", "w").write(svg)
print("days:", len(vals), "total:", sum(vals))
