#!/usr/bin/env python3
"""CBSL policy rate card. Usage: python3 cbsl.py MODE(chart|table|both) YYYY-MM-DD out.jpg"""
import json, sys, os, subprocess, datetime as dt
from PIL import Image
H0 = os.path.dirname(os.path.abspath(__file__))
mode, day, out = sys.argv[1], dt.date.fromisoformat(sys.argv[2]), sys.argv[3]
h = json.load(open(os.path.join(H0, 'history.json')))
steps = [h['start']] + [c for c in h['changes'] if dt.date.fromisoformat(c[0]) <= day]
def at(d):
    r = steps[0]
    for s in steps:
        if dt.date.fromisoformat(s[0]) <= d: r = s
    return r
def lab(s): return f"{s[1]:.2f}%" if len(s) == 2 else f"{s[1]:.2f}–{s[2]:.2f}%"
now = steps[-1]; prev = steps[-2]
chg = now[1] - (prev[1] if len(prev) == 2 else (prev[1] + prev[2]) / 2)
last_d = dt.date.fromisoformat(now[0])
move = f"▲ Raised by {abs(chg)*100:.0f} bps on {last_d.strftime('%-d %b %Y')}" if chg > 0 else f"▼ Cut by {abs(chg)*100:.0f} bps on {last_d.strftime('%-d %b %Y')}"
mcol = "#EF4444" if chg > 0 else "#22C55E"
C = "#2DD4BF"
# chart
W, Hh = 988, (420 if mode == 'chart' else 300)
PL, PR, PT, PB = 52, 10, 20, 34
t0 = dt.date(day.year - 5, 1, 1); t1 = day
ymin, ymax = 0, 18
X = lambda d: PL + (d.toordinal() - t0.toordinal()) / (t1.toordinal() - t0.toordinal()) * (W - PL - PR)
Y = lambda v: PT + (ymax - v) / (ymax - ymin) * (Hh - PT - PB)
svg = [f'<svg width="{W}" height="{Hh}" xmlns="http://www.w3.org/2000/svg">']
for v in range(0, 19, 3):
    svg.append(f'<line x1="{PL}" x2="{W-PR}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#2a2c31" stroke-width="1"/><text x="{PL-10}" y="{Y(v)+6:.1f}" fill="#8a909a" font-size="17" font-family="Inter" text-anchor="end">{v}%</text>')
seg = []
pts = [(max(t0, dt.date.fromisoformat(steps[0][0])), steps[0])] + [(dt.date.fromisoformat(s[0]), s) for s in steps[1:] if dt.date.fromisoformat(s[0]) > t0]
pts = [(t0, at(t0))] + [p for p in pts if p[0] > t0] + [(t1, None)]
band_top, band_bot, line = [], [], []
for i in range(len(pts) - 1):
    d0, s = pts[i]; d1 = pts[i + 1][0]
    if len(s) == 3:
        svg.append(f'<rect x="{X(d0):.1f}" y="{Y(s[2]):.1f}" width="{X(d1)-X(d0):.1f}" height="{Y(s[1])-Y(s[2]):.1f}" fill="{C}" fill-opacity=".28"/>')
        svg.append(f'<line x1="{X(d0):.1f}" x2="{X(d1):.1f}" y1="{Y((s[1]+s[2])/2):.1f}" y2="{Y((s[1]+s[2])/2):.1f}" stroke="{C}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 4"/>')
    else:
        line.append((X(d0), Y(s[1]), X(d1)))
path = ""
for x0, y, x1 in line:
    path += (f"M{x0:.1f},{y:.1f}" if not path else f"L{x0:.1f},{y:.1f}") + f" L{x1:.1f},{y:.1f} "
if path: svg.append(f'<path d="{path}" fill="none" stroke="{C}" stroke-width="5"/>')
pk = max(steps, key=lambda s: s[-1])
pkd = dt.date.fromisoformat(pk[0])
if pkd >= t0:
    svg.append(f'<text x="{X(pkd)+8:.1f}" y="{Y(pk[-1])-8:.1f}" fill="#fff" font-size="19" font-family="Inter" font-weight="700">Peak: {lab(pk)} ({pkd.strftime("%b %Y")})</text>')
opr = dt.date(2024, 11, 27)
if t0 < opr < t1:
    svg.append(f'<line x1="{X(opr):.1f}" x2="{X(opr):.1f}" y1="{PT}" y2="{Hh-PB}" stroke="#ffffff" stroke-opacity=".35" stroke-dasharray="5 5"/>')
    svg.append(f'<text x="{X(opr)-8:.1f}" y="{Hh-PB-10}" fill="#aeb3bc" font-size="16" font-family="Inter" text-anchor="end">two rates</text><text x="{X(opr)+8:.1f}" y="{Hh-PB-10}" fill="#aeb3bc" font-size="16" font-family="Inter">one rate (OPR)</text>')
svg.append(f'<circle cx="{X(t1):.1f}" cy="{Y(now[1]):.1f}" r="9" fill="{C}" stroke="#111" stroke-width="3"/>')
for y in range(t0.year + 1, t1.year + 1):
    d = dt.date(y, 1, 1)
    if X(d) > W - 40: continue
    svg.append(f'<text x="{X(d):.1f}" y="{Hh-8}" fill="#9aa0ab" font-size="18" font-family="Inter" text-anchor="middle">{y}</text>')
svg.append('</svg>')
rows = []
for y in range(day.year - 7, day.year):
    s = at(dt.date(y, 12, 31)); rows.append((f"End {y}", lab(s)))
rows.append(("Today", lab(now)))
tbl = ''.join(f'<div class="r{" now" if n=="Today" else ""}"><span>{n}</span><b>{v}</b></div>' for n, v in rows)
body_chart = f'<div class="cl">LAST 5 YEARS · SHADED = OLD TWO-RATE SYSTEM</div><div class="ch">{"".join(svg)}</div>'
if mode == 'chart': mid = body_chart
elif mode == 'table': mid = f'<div class="tb big">{tbl}</div>'
else: mid = body_chart + f'<div class="tb small">{tbl}</div>'
page = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url(archivo-latin-900-normal.woff2);font-weight:900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1080px;background:#111214;color:#fff;font-family:Inter,sans-serif;position:relative;overflow:hidden}}
.glow{{position:absolute;right:-240px;top:-240px;width:720px;height:720px;border-radius:50%;background:radial-gradient({C}44,transparent 65%)}}
.hd{{position:absolute;top:46px;left:46px;right:46px;display:flex;justify-content:space-between}}
.logo{{font:900 40px A}} .logo b{{color:#E85A86}} .dt{{font:800 22px A;letter-spacing:2px;color:#cfd3da;margin-top:10px}}
.tag{{position:absolute;top:122px;left:46px;background:{C};color:#111;font:800 22px A;letter-spacing:2px;padding:9px 18px;border-radius:8px}}
.t{{position:absolute;top:176px;left:46px;font:900 50px/1.1 A}}
.rate{{position:absolute;top:246px;left:46px;font:900 150px/1 A;color:{C}}}
.rl{{position:absolute;top:268px;left:600px;right:46px;font-size:26px;color:#cfd3da;line-height:1.35}}
.mv{{position:absolute;top:410px;left:46px;font:900 30px A;color:{mcol}}}
.cl{{position:absolute;top:470px;left:48px;font:800 17px A;letter-spacing:2px;color:#9aa0ab}}
.ch{{position:absolute;top:494px;left:40px}}
.tb{{position:absolute;left:46px;right:46px;display:flex;gap:10px}}
.tb.big{{top:466px;flex-direction:column;gap:8px}}
.tb.big .r{{display:flex;justify-content:space-between;background:#1c1d21;border-radius:12px;padding:10px 26px;font-size:28px}}
.tb.big .r b{{font:900 30px A}}
.tb.small{{top:812px}}
.tb.small .r{{flex:1;background:#1c1d21;border-radius:12px;padding:12px 8px;text-align:center;font-size:17px;color:#aeb3bc}}
.tb.small .r b{{display:block;font:900 19px A;color:#fff;margin-top:4px}}
.r.now{{outline:3px solid {C}}} .r.now b{{color:{C}}}
.ft{{position:absolute;bottom:40px;left:46px;right:46px;display:flex;justify-content:space-between;font-size:20px;color:#aeb3bc;border-top:1px solid #2a2c31;padding-top:18px}} .ft b{{color:#fff}}
</style></head><body><div class="glow"></div>
<div class="hd"><div class="logo">Lanka<b>X</b>press</div><div class="dt">{day.strftime('%-d %b %Y').upper()}</div></div>
<div class="tag">CENTRAL BANK RATE CHECK</div>
<div class="t">Sri Lanka policy interest rate</div>
<div class="rate">{now[1]:.2f}%</div>
<div class="rl">Overnight Policy Rate (OPR)<br>set by the Central Bank of Sri Lanka</div>
<div class="mv">{move}</div>
{mid}
<div class="ft"><span>Source: <b>Central Bank of Sri Lanka</b></span><span>Educational only · Not financial advice</span></div>
</body></html>"""
open(os.path.join(H0, 'card.html'), 'w').write(page)
png = os.path.join(H0, 'card.png')
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1.8963',
                '--window-size=1080,1080', f'--screenshot={png}', 'file://' + os.path.join(H0, 'card.html')], check=True, capture_output=True)
Image.open(png).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(out, quality=100, subsampling=0)
print(out)
