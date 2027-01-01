#!/usr/bin/env python3
"""LankaXpress self-promotion cards (10 designs, English + Sinhala + Tamil on the picture).
Usage: python3 promo.py N out.jpg   (N = 1..10)   or   python3 promo.py all outdir"""
import json, sys, os, subprocess
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'promos.json')))

ICONS = {
 "bubbles": lambda c: f'<rect x="10" y="20" width="150" height="100" rx="24" fill="{c}"/><path d="M40 118 L30 160 L80 118Z" fill="{c}"/><rect x="100" y="90" width="150" height="100" rx="24" fill="#fff"/><path d="M220 188 L232 228 L180 188Z" fill="#fff"/><text x="85" y="88" font-family="A" font-weight="900" font-size="52" text-anchor="middle" fill="#111">EN</text><text x="175" y="158" font-family="S" font-weight="800" font-size="44" text-anchor="middle" fill="#111">සිං</text>',
 "gold": lambda c: f'<path d="M40 170 L80 110 L160 110 L200 170Z" fill="{c}"/><path d="M120 110 L160 50 L240 50 L280 110Z" fill="{c}" opacity=".8"/><path d="M-40 110 L0 50 L80 50 L120 110Z" fill="{c}" opacity=".6"/><path d="M60 162 L90 118 L150 118" stroke="#fff" stroke-opacity=".6" stroke-width="6" fill="none"/>',
 "candles": lambda c: ''.join(f'<line x1="{x}" x2="{x}" y1="{y-30}" y2="{y+h+30}" stroke="#fff" stroke-opacity=".5" stroke-width="5"/><rect x="{x-18}" y="{y}" width="36" height="{h}" rx="5" fill="{col}"/>' for x, y, h, col in [(30, 120, 60, '#EF4444'), (90, 100, 60, c), (150, 70, 70, c), (210, 30, 80, c)]),
 "rupee": lambda c: f'<circle cx="130" cy="110" r="100" fill="{c}"/><circle cx="130" cy="110" r="80" fill="none" stroke="#111" stroke-opacity=".25" stroke-width="6"/><text x="130" y="140" font-family="A" font-weight="900" font-size="84" text-anchor="middle" fill="#111">Rs</text>',
 "map": lambda c: f'<path d="M120 10 C170 10 200 60 205 110 C212 170 180 220 135 225 C95 228 70 190 62 140 C55 90 70 10 120 10Z" fill="{c}"/><circle cx="135" cy="95" r="26" fill="#111"/><circle cx="135" cy="95" r="10" fill="#fff"/>',
 "ten": lambda c: f'<rect x="20" y="10" width="220" height="210" rx="34" fill="{c}"/><text x="130" y="170" font-family="A" font-weight="900" font-size="150" text-anchor="middle" fill="#111">10</text>',
 "play": lambda c: f'<rect x="60" y="0" width="150" height="235" rx="22" fill="#fff"/><rect x="70" y="26" width="130" height="176" rx="6" fill="{c}"/><circle cx="135" cy="114" r="38" fill="#fff"/><path d="M124 94 L154 114 L124 134Z" fill="{c}"/><rect x="80" y="180" width="110" height="8" rx="4" fill="#fff" opacity=".5"/><rect x="80" y="180" width="60" height="8" rx="4" fill="#fff"/><circle cx="135" cy="218" r="7" fill="#ccc"/>',
 "growth": lambda c: f'<rect x="20" y="150" width="50" height="70" rx="8" fill="{c}" opacity=".55"/><rect x="95" y="110" width="50" height="110" rx="8" fill="{c}" opacity=".75"/><rect x="170" y="60" width="50" height="160" rx="8" fill="{c}"/><path d="M20 120 L100 70 L140 95 L230 20" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M200 18 L236 16 L232 52" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round"/>',
 "bulb": lambda c: f'<circle cx="130" cy="95" r="80" fill="{c}"/><rect x="100" y="165" width="60" height="26" rx="6" fill="#fff"/><rect x="108" y="196" width="44" height="18" rx="6" fill="#fff" opacity=".7"/><path d="M110 110 L130 70 L150 110" stroke="#111" stroke-width="9" fill="none" stroke-linecap="round"/>',
 "phone": lambda c: f'<rect x="70" y="0" width="130" height="230" rx="26" fill="{c}"/><rect x="82" y="22" width="106" height="170" rx="10" fill="#111"/><circle cx="135" cy="210" r="8" fill="#111"/><rect x="95" y="40" width="80" height="14" rx="7" fill="{c}"/><rect x="95" y="66" width="60" height="14" rx="7" fill="#fff" opacity=".6"/><rect x="95" y="92" width="70" height="14" rx="7" fill="#fff" opacity=".6"/><path d="M210 60 q30 50 0 100" stroke="{c}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M60 60 q-30 50 0 100" stroke="{c}" stroke-width="9" fill="none" stroke-linecap="round"/>',
}

def render(n, out):
    p = D[n - 1]; c = p['color']
    chips = ''.join(f'<span class="chip">{x}</span>' for x in p['chips'])
    page = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url(archivo-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:S;src:url(noto-sans-sinhala-sinhala-800-normal.woff2);font-weight:800}}
@font-face{{font-family:S;src:url(noto-sans-sinhala-sinhala-700-normal.woff2);font-weight:700}}
@font-face{{font-family:T;src:url(noto-sans-tamil-tamil-800-normal.woff2);font-weight:800}}
@font-face{{font-family:T;src:url(noto-sans-tamil-tamil-700-normal.woff2);font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1080px;background:#0f1012;color:#fff;font-family:Inter,sans-serif;position:relative;overflow:hidden}}
.g1{{position:absolute;right:-260px;top:-260px;width:820px;height:820px;border-radius:50%;background:radial-gradient({c}66,transparent 62%)}}
.g2{{position:absolute;left:-300px;bottom:-360px;width:760px;height:760px;border-radius:50%;background:radial-gradient({c}22,transparent 65%)}}
.hd{{position:absolute;top:50px;left:56px;font:900 46px A}} .hd b{{color:#E85A86}}
.tag{{position:absolute;top:122px;left:56px;background:{c};color:#111;font:800 22px A;letter-spacing:2px;padding:9px 18px;border-radius:8px}}
.ic{{position:absolute;top:60px;right:70px}}
.body{{position:absolute;top:290px;left:56px;right:56px;bottom:180px;display:flex;flex-direction:column;justify-content:center;gap:22px}}
.en{{font:900 {p.get('ensize',80)}px/1.04 A}}
.en i{{font-style:normal;color:{c}}}
.si{{font:800 40px/1.35 Inter,S;color:#f1f1f1}}
.ta{{font:800 34px/1.4 Inter,T;color:#d9dce2}}
.chips{{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}}
.chip{{border:3px solid {c};color:#fff;border-radius:40px;padding:10px 22px;font:800 26px Inter,S,T}}
.ft{{position:absolute;left:0;right:0;bottom:0;height:150px;background:{c};color:#111;padding:26px 56px}}
.ft .a{{font:900 34px A}} .ft .b{{font:700 24px Inter,S,T;margin-top:10px}}
</style></head><body><div class="g1"></div><div class="g2"></div>
<div class="hd">Lanka<b>X</b>press</div><div class="tag">{p['tag']}</div>
<svg class="ic" width="300" height="240" viewBox="-50 0 320 240">{ICONS[p['icon']](c)}</svg>
<div class="body"><div class="en">{p['en']}</div><div class="si">{p['si']}</div><div class="ta">{p['ta']}</div>
<div class="chips">{chips}</div></div>
<div class="ft"><div class="a">{p.get('cta','Follow LankaXpress')}</div><div class="b">Facebook: LankaXpress  ·  Instagram: @lankaxpress  ·  X: @LankaxpressEco</div></div>
</body></html>"""
    html = os.path.join(H, f'_promo.html'); open(html, 'w').write(page)
    png = os.path.join(H, '_promo.png')
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1.8963',
                    '--window-size=1080,1080', f'--screenshot={png}', 'file://' + html], check=True, capture_output=True)
    Image.open(png).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(out, quality=100, subsampling=0)
    os.remove(html); os.remove(png)

if sys.argv[1] == 'all':
    os.makedirs(sys.argv[2], exist_ok=True)
    for i in range(1, len(D) + 1): render(i, os.path.join(sys.argv[2], f'promo-{i:02d}.jpg')); print(i)
else:
    render(int(sys.argv[1]), sys.argv[2])
