#!/usr/bin/env python3
"""LankaXpress 'How far from the top?' card.
Usage: python3 ath.py spec.json out.jpg
spec: {asset, unit, color, date, ath, ath_date, today, series:[[YYYY-MM-DD, price],...], source, sample:bool}
"""
import json, sys, os, subprocess, datetime as dt, html
from PIL import Image

spec = json.load(open(sys.argv[1])); out = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
C = spec['color']
ath, today = spec['ath'], spec['today']
pct = (today - ath) / ath * 100
at_high = abs(pct) < 0.5

def money(v):
    if v >= 1000: return f"${v:,.0f}"
    if v >= 1: return f"${v:,.2f}"
    return f"${v:.4f}"

def nice_date(s):
    d = dt.date.fromisoformat(s); return d.strftime('%-d %b %Y')

# chart
ser = spec['series']
W, H, PL, PR, PT, PB = 988, 320, 8, 8, 22, 30
xs = [dt.date.fromisoformat(d) for d, _ in ser]; ys = [v for _, v in ser]
ymax = max(max(ys), ath if spec.get('ath_in_chart', True) else max(ys)); ymin = min(ys)
pad = (ymax - ymin) * 0.12 or 1; ymax += pad; ymin -= pad
t0, t1 = xs[0].toordinal(), xs[-1].toordinal()
X = lambda d: PL + (d.toordinal() - t0) / (t1 - t0) * (W - PL - PR)
Y = lambda v: PT + (ymax - v) / (ymax - ymin) * (H - PT - PB)
pts = ' '.join(f"{X(d):.1f},{Y(v):.1f}" for d, v in zip(xs, ys))
area = f"{X(xs[0]):.1f},{H-PB} " + pts + f" {X(xs[-1]):.1f},{H-PB}"
athd = dt.date.fromisoformat(spec['ath_date'])
svg = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">',
       f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C}" stop-opacity=".35"/><stop offset="1" stop-color="{C}" stop-opacity="0"/></linearGradient></defs>',
       f'<line x1="{PL}" x2="{W-PR}" y1="{Y(ath):.1f}" y2="{Y(ath):.1f}" stroke="#ffffff" stroke-opacity=".35" stroke-dasharray="6 6" stroke-width="2"/>',
       f'<polygon points="{area}" fill="url(#g)"/>',
       f'<polyline points="{pts}" fill="none" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>']
if xs[0] <= athd <= xs[-1]:
    svg.append(f'<circle cx="{X(athd):.1f}" cy="{Y(ath):.1f}" r="9" fill="#fff" stroke="{C}" stroke-width="4"/>')
svg.append(f'<circle cx="{X(xs[-1]):.1f}" cy="{Y(ys[-1]):.1f}" r="9" fill="{C}" stroke="#111" stroke-width="3"/>')
for d in (xs[0], xs[len(xs)//2], xs[-1]):
    anchor = 'start' if d == xs[0] else ('end' if d == xs[-1] else 'middle')
    svg.append(f'<text x="{X(d):.1f}" y="{H-6}" fill="#9aa0ab" font-family="Inter" font-size="19" text-anchor="{anchor}">{d.strftime("%b %Y")}</text>')
svg.append('</svg>')

if at_high:
    big = f'<span style="color:#22C55E">▲ AT A NEW ALL-TIME HIGH</span>'
else:
    big = f'<span style="color:#EF4444">▼ {abs(pct):.1f}% below the high</span>'

page = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url(archivo-latin-900-normal.woff2);font-weight:900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1080px;background:#111214;color:#fff;font-family:Inter,sans-serif;position:relative;overflow:hidden}}
.glow{{position:absolute;right:-220px;top:-220px;width:700px;height:700px;border-radius:50%;background:radial-gradient({C}55,transparent 65%)}}
.hd{{position:absolute;top:46px;left:46px;right:46px;display:flex;justify-content:space-between;align-items:center}}
.logo{{font:900 40px A}} .logo b{{color:#E85A86}}
.dt{{font:800 22px A;letter-spacing:2px;color:#cfd3da}}
.tag{{position:absolute;top:122px;left:46px;background:{C};color:#111;font:800 22px A;letter-spacing:2px;padding:9px 18px;border-radius:8px}}
.t{{position:absolute;top:178px;left:46px;font:900 104px/1 A;color:{C}}}
.u{{position:absolute;top:296px;left:48px;font-size:26px;color:#cfd3da}}
.box{{position:absolute;top:350px;width:482px;height:176px;background:#1c1d21;border-radius:18px;padding:24px 28px;border-left:6px solid {C}}}
.l{{font:800 20px A;letter-spacing:2px;color:{C}}} .v{{font:900 60px A;margin-top:8px}} .s{{font-size:22px;color:#aeb3bc;margin-top:6px}}
.big{{position:absolute;top:548px;left:46px;right:46px;text-align:center;font:900 46px A}}
.ch{{position:absolute;top:640px;left:46px}} .cl{{position:absolute;top:614px;left:48px;font:800 18px A;letter-spacing:2px;color:#9aa0ab}}
.ft{{position:absolute;bottom:40px;left:46px;right:46px;display:flex;justify-content:space-between;font-size:20px;color:#aeb3bc;border-top:1px solid #2a2c31;padding-top:18px}}
.ft b{{color:#fff}}
.smp{{position:absolute;top:470px;left:-60px;width:1200px;text-align:center;transform:rotate(-24deg);font:900 190px A;color:rgba(255,255,255,.07);letter-spacing:20px}}
</style></head><body><div class="glow"></div>
<div class="hd"><div class="logo">Lanka<b>X</b>press</div><div class="dt">{spec['date'].upper()}</div></div>
<div class="tag">HOW FAR FROM THE TOP?</div>
<div class="t">{html.escape(spec['asset'].upper())}</div>
<div class="u">{html.escape(spec['unit'])}</div>
<div class="box" style="left:46px"><div class="l">ALL-TIME HIGH</div><div class="v">{money(ath)}</div><div class="s">{nice_date(spec['ath_date'])}</div></div>
<div class="box" style="left:552px"><div class="l">TODAY</div><div class="v">{money(today)}</div><div class="s">{nice_date(spec['today_date']) if spec.get('today_date') else spec['date']}</div></div>
<div class="big">{big}</div>
<div class="cl">LAST 1 YEAR · DASHED LINE = ALL-TIME HIGH</div>
<div class="ch">{''.join(svg)}</div>
<div class="ft"><span>Source: <b>{html.escape(spec['source'])}</b></span><span>Educational only · Not investment advice</span></div>
{'<div class="smp">SAMPLE</div>' if spec.get('sample') else ''}
</body></html>"""
open(os.path.join(here, 'card.html'), 'w').write(page)
png = os.path.join(here, 'card.png')
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                '--force-device-scale-factor=1.8963', '--window-size=1080,1080', f'--screenshot={png}',
                'file://' + os.path.join(here, 'card.html')], check=True, capture_output=True)
Image.open(png).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(out, quality=100, subsampling=0)
print(out, f"{pct:.1f}%")
