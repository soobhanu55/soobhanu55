"""Draws the pictures on my GitHub profile. The arena card uses the newest settled day of GridArb.

    python build.py assets
"""
import json, sys, urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

DATA = "https://gridarb.z1.web.core.windows.net/data"
INK, PANEL, HOT, SKY, SOFT = "#06222e", "#123a4a", "#ff6242", "#8fd3ea", "#cfe3eb"
FONT = "font-family=\"'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif\""


def get(path):
    with urllib.request.urlopen(f"{DATA}/{path}", timeout=30) as r:
        return json.load(r)


def text(x, y, s, size, color="#fff", weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(s)}</text>'


def svg(w, h, body, title, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT} role="img"><title>{escape(title)}</title>'
            f'<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{INK}"/>{body}</g></svg>\n')


def chart(prices, trades, w, top, bottom):
    lo, hi, n = min(0, *prices), max(prices), len(prices)
    y = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)
    bars = "".join(f'<rect x="{i*w/n:.2f}" y="{y(p):.1f}" width="{w/n+.3:.2f}" height="{bottom-y(p):.1f}" '
                   f'fill="{HOT if t < -.01 else SKY if t > .01 else PANEL}"/>' for i, (p, t) in enumerate(zip(prices, trades)))
    pts = " ".join([f"0,{y(prices[0]):.1f}"] + [f"{(i+.5)*w/n:.1f},{y(p):.1f}" for i, p in enumerate(prices)] + [f"{w},{y(prices[-1]):.1f}"])
    return f'<g shape-rendering="crispEdges">{bars}</g><polyline class="line" pathLength="1" points="{pts}" fill="none" stroke="#fff" stroke-width="2.5"/>'


DRAW = ".line{stroke-dasharray:1;animation:d 2.4s ease-out}@keyframes d{from{stroke-dashoffset:1}}"


def main(out):
    out.mkdir(exist_ok=True)
    s = get("summary.json")
    last = s["days"][-1]["day"]
    d = get(f"days/{last}.json")
    ai, day = d["entries"]["chronos2"], date.fromisoformat(last)
    when = f"{day.day} {day:%B %Y}"

    head = (text(48, 78, "Bhanu Prakash", 46, weight=700)
            + text(48, 118, "I build AI systems and check that they really work.", 22, SOFT)
            + text(48, 152, "M.Sc. Artificial Intelligence, BTU Cottbus-Senftenberg. Open to working student and internship roles in Germany.", 15.5, SKY)
            + chart(d["actual"], ai["trades"], 1000, 190, 300))
    (out / "header.svg").write_text(svg(1000, 300, head, "Bhanu Prakash. I build AI systems and check that they really work.", DRAW), encoding="utf-8")

    plain = {"yesterday": "Copy of yesterday", "last_week": "Copy of last week"}
    rows = sorted(((plain.get(k, s["models"][k]["name"]), v["profit"]) for k, v in d["entries"].items() if k in s["models"]), key=lambda r: -r[1])
    top, body = max(d["perfect"]["profit"], 1), ""
    for i, (name, profit) in enumerate(rows):
        y = 112 + i * 34
        body += text(48, y + 16, name, 16) + f'<rect class="bar" x="210" y="{y}" width="{max(profit, 0)/top*600:.1f}" height="22" rx="4" fill="{HOT if i == 0 else SKY}"/>'
        body += text(218 + max(profit, 0) / top * 600, y + 17, f"EUR {profit:,.0f}", 15, SOFT)
    kind = "live forecast" if d["mode"] == "live" else "replayed day"
    h = 112 + len(rows) * 34 + 38
    body = (text(48, 52, f"Who ran the battery best on {when}?", 26, weight=700)
            + text(48, 80, f"Profit on real German power prices, {kind}. Perfect hindsight would have made EUR {d['perfect']['profit']:,.0f}.", 15.5, SOFT)
            + body + text(48, h - 16, "Updated every day by GridArb", 13.5, SKY))
    (out / "arena.svg").write_text(svg(1000, h, body, f"GridArb results for {when}: " + ", ".join(f"{n} EUR {p:.0f}" for n, p in rows),
                                       ".bar{animation:g 1.2s ease-out;transform-origin:210px 0}@keyframes g{from{transform:scaleX(0)}}"), encoding="utf-8")

    for f, name, a, b, big, cap in (
        ("invoiceflow", "InvoiceFlow", "An AI agent checks invoices against", "their orders and asks a person if unsure.", "21 of 21", "test cases correct with a real model"),
        ("gridarb", "GridArb Arena", "Can you out-trade the AI? Run a battery", "on real German power prices.", "92.5%", "of perfect profit, 180 replayed days")):
        card = (text(32, 52, name, 28, weight=700) + f'<circle class="dot" cx="392" cy="43" r="6" fill="{HOT}"/>' + text(406, 49, "Live", 17, weight=600)
                + text(32, 86, a, 17.5, SOFT) + text(32, 111, b, 17.5, SOFT) + text(32, 170, big, 38, HOT, 700) + text(32, 198, cap, 16, SOFT))
        (out / f"{f}.svg").write_text(svg(480, 224, card, f"{name}: {a} {b} {big} {cap}.", ".dot{animation:p 2s infinite}@keyframes p{50%{opacity:.35}}"), encoding="utf-8")

    mid = 'text-anchor="middle"'
    # AeroGate, across the full width: a cut through one real test plate, small dent on top, large damage below (not to scale)
    cracks = "".join(f'<path class="k" style="animation-delay:{i*.12:.2f}s" d="M{800-w} {116+i*13}h{2*w}" stroke="{HOT}" stroke-width="4" stroke-linecap="round"/>' for i, w in enumerate((26, 48, 66, 78, 62)))
    layers = "".join(f'<path d="M620 {116+i*13}h360" stroke="{INK}" stroke-width="1.5"/>' for i in range(6))
    card = (text(32, 52, "AeroGate", 28, weight=700) + f'<circle class="dot" cx="186" cy="43" r="6" fill="{HOT}"/>' + text(200, 49, "Live", 17, weight=600)
            + text(32, 88, "Finds hidden damage in carbon fibre from a surface scan.", 17.5, SOFT) + text(32, 113, "When it is not sure, the part goes to ultrasound.", 17.5, SOFT)
            + text(32, 170, "0 of 76", 38, HOT, 700) + text(32, 198, "too-damaged lab plates released, at a 300 mm² test limit", 16, SOFT)
            + f'<path d="M620 96h166q14 14 28 0h166v88h-360z" fill="{PANEL}" stroke="{SKY}" stroke-width="2"/>{layers}{cracks}'
            + text(800, 66, "Dent: 0.17 mm deep", 16, extra=mid) + f'<path d="M800 74v20" stroke="#fff" stroke-width="1.5"/>' + text(800, 208, "Damage inside: 335 mm²", 16, HOT, 700, mid))
    (out / "aerogate.svg").write_text(svg(1000, 224, card, "AeroGate finds hidden damage in carbon fibre from a surface scan. 0 of 76 too-damaged lab plates released at a 300 mm² test limit. Example: a dent 0.17 mm deep with 335 mm² of damage inside.",
                                         ".dot{animation:p 2s infinite}@keyframes p{50%{opacity:.35}}.k{animation:k .8s ease-out backwards;transform-origin:800px 0}@keyframes k{from{transform:scaleX(0)}}"), encoding="utf-8")

    # JobPulse, across the full width: the real job ads of the last seven days
    with urllib.request.urlopen("https://jobpulse-students.vercel.app/jobs.json", timeout=30) as r:
        feed = json.load(r)
    end = date.fromisoformat(feed["updated"][:10])
    days = [end - timedelta(6 - i) for i in range(7)]
    counts = [sum(j["d"] == str(x) for j in feed["jobs"]) for x in days]
    week = ""
    for i, (x, n) in enumerate(zip(days, counts)):
        h = 3 + 100 * n / max(1, *counts)
        week += (f'<rect class="d" style="animation-delay:{i*.08:.2f}s" x="{640+i*46}" y="{168-h:.1f}" width="34" height="{h:.1f}" rx="4" fill="{SKY}"/>'
                 + text(657 + i * 46, 160 - h, str(n), 14, extra=mid) + text(657 + i * 46, 192, f"{x:%a}", 14, SOFT, extra=mid))
    card = (text(32, 52, "JobPulse", 28, weight=700) + f'<circle class="dot" cx="172" cy="43" r="6" fill="{HOT}"/>' + text(186, 49, "Live", 17, weight=600)
            + text(32, 88, "Type a job and see current student jobs in Germany.", 17.5, SOFT) + text(32, 113, "Add a CV to see what fits and what to learn next.", 17.5, SOFT)
            + text(32, 170, f"{sum(counts)} jobs", 38, HOT, 700) + text(32, 198, "new in the last 7 days. The CV never leaves your device.", 16, SOFT) + week)
    (out / "jobpulse.svg").write_text(svg(1000, 224, card, f"JobPulse: {sum(counts)} new student jobs in Germany in the last 7 days. Type a job, or add a CV to see what fits.",
                                         ".dot{animation:p 2s infinite}@keyframes p{50%{opacity:.35}}.d{animation:u .7s ease-out backwards;transform-origin:0 168px}@keyframes u{from{transform:scaleY(0)}}"), encoding="utf-8")

    # four more projects, each with a small picture of its result
    frames = "".join(f'<rect x="{300+i*44}" y="118" width="32" height="32" rx="6" fill="{SKY}"/><path d="M{308+i*44} 134l6 6 11-12" fill="none" stroke="{INK}" stroke-width="3.5"/>' for i in range(6))
    blocked = "".join(f'<rect class="q" style="animation-delay:{i*.04:.2f}s" x="{314+i%8*17}" y="{92+i//8*17}" width="13" height="13" rx="3" fill="{HOT}"/>' for i in range(48))
    alarms = (f'<rect x="330" y="86" width="40" height="96" rx="5" fill="{SKY}"/><rect x="396" y="178" width="40" height="4" rx="2" fill="{HOT}"/>'
              + text(350, 78, "24%", 16, extra=mid) + text(416, 170, "1%", 16, extra=mid))
    cap = (f'<rect x="314" y="126" width="132" height="20" rx="10" fill="{PANEL}"/><rect class="b" x="314" y="126" width="112" height="20" rx="10" fill="{SKY}"/>'
           f'<path d="M430 108v56" stroke="{HOT}" stroke-width="5" stroke-linecap="round"/>' + text(406, 98, "Stop", 16, HOT, 700))
    for f, name, a, b, big, note, art, style in (
        ("inspectai", "InspectAI", "Camera inspection for steel,", "run on Azure Kubernetes Service.", "0 of 600", "frames lost in restart tests",
         f'<g class="m">{frames}</g><path d="M300 164h180" stroke="{PANEL}" stroke-width="8"/>', ".m{animation:m 2.5s linear infinite}@keyframes m{to{transform:translateX(-44px)}}"),
        ("querymind", "QueryMind", "Ask an SQL database questions", "in plain language.", "48 of 48", "attack prompts blocked",
         blocked, ".q{animation:q .5s ease-out backwards}@keyframes q{from{opacity:0}}"),
        ("evaltrack", "EvalTrack", "Stops the build when an", "AI model gets worse.", "24% to 1%", "false alarms, in simulation", alarms, ""),
        ("lexpilot", "LexPilot", "AI agents that answer questions", "about the EU AI Act.", "$0.01", "cost cap on every request",
         cap, ".b{animation:b 2s ease-out;transform-origin:314px 0}@keyframes b{from{transform:scaleX(0)}}")):
        card = (f'<g clip-path="url(#r)">{art}</g><clipPath id="r"><path d="M300 0h180v224H300z"/></clipPath>' + text(32, 52, name, 28, weight=700)
                + text(32, 86, a, 17, SOFT) + text(32, 110, b, 17, SOFT) + text(32, 168, big, 36, HOT, 700) + text(32, 196, note, 16, SOFT))
        (out / f"{f}.svg").write_text(svg(480, 224, card, f"{name}: {a} {b} {big} {note}.", style), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
