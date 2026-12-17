"""LankaXpress 5 PM data post: district map template.
Usage: python3 datamap.py spec.json out.jpg
spec: {"title","subtitle","unit_fmt","values":{district:value},"colors":[low,high],"bg":"#..",
       "accent":"#..","callouts":{district:[dx,dy]},"facts":[[label,value],...],"lang":"en|ta"}
Canvas 1080x1350 (4:5), rendered to 2048x2560 JPG. Logo only, no source on picture.
"""
import json, sys, os, subprocess
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
geo = json.load(open(f"{H}/geo/m.json")); cen = json.load(open(f"{H}/geo/centroids.json"))
vals = spec["values"]; lo, hi = min(vals.values()), max(vals.values())

def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def mix(a, b, t): a, b = hx(a), hx(b); return "#%02x%02x%02x" % tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def lum(c): r, g, b = hx(c); return 0.299*r+0.587*g+0.114*b

c0, c1 = spec["colors"]
fmt = spec.get("fmt", "{:,.0f}")
paths, labels = [], []
S = 1.2  # map scale (viewBox 450x793)
for l in geo["locations"]:
    n = l["name"]; v = vals[n]; t = (v-lo)/(hi-lo) if hi > lo else 0.5
    fill = mix(c0, c1, t ** spec.get("gamma", 0.85))
    paths.append(f'<path d="{l["path"]}" fill="{fill}" stroke="{spec["bg"]}" stroke-width="1.6"/>')
    x, y, area = cen[n]
    name = spec.get("names", {}).get(n, n)
    txt = "#0b0b0b" if lum(fill) > 150 else "#ffffff"
    big = area > 9000
    ns, vs = (15, 22) if big else (12, 17)
    if n in spec.get("callouts", {}):
        dx, dy = spec["callouts"][n]; lx, ly = x+dx, y+dy
        anchor = "end" if dx < 0 else "start"
        labels.append(f'<line x1="{x}" y1="{y}" x2="{lx}" y2="{ly}" stroke="#fff" stroke-width="1.2" opacity=".8"/>'
                      f'<circle cx="{x}" cy="{y}" r="2.6" fill="#fff"/>'
                      f'<text x="{lx+(-6 if dx<0 else 6)}" y="{ly-4}" text-anchor="{anchor}" class="n" font-size="15" fill="#fff">{name}</text>'
                      f'<text x="{lx+(-6 if dx<0 else 6)}" y="{ly+18}" text-anchor="{anchor}" class="v" font-size="21" fill="{spec["accent"]}">{fmt.format(v)}</text>')
    else:
        dy = spec.get("nudge", {}).get(n, [0, 0])
        labels.append(f'<text x="{x+dy[0]}" y="{y+dy[1]-3}" text-anchor="middle" class="n {'dk' if txt!='#ffffff' else 'lt'}" font-size="{ns}" fill="{txt}">{name}</text>'
                      f'<text x="{x+dy[0]}" y="{y+dy[1]+vs-2}" text-anchor="middle" class="v {'dk' if txt!='#ffffff' else 'lt'}" font-size="{vs}" fill="{txt}">{fmt.format(v)}</text>')

facts = "".join(f'<div class="f"><div class="fl">{a}</div><div class="fv">{b}</div></div>' for a, b in spec.get("facts", []))
legend = f'<div class="leg"><span>{spec.get("leg_lo","Low")}</span><i style="background:linear-gradient(90deg,{c0},{c1})"></i><span>{spec.get("leg_hi","High")}</span></div>'
ta = spec.get("lang") == "ta"
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({H}/archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url({H}/archivo-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:T;src:url({H}/ta800.woff2);font-weight:800 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:A,T,sans-serif;color:#fff;
background:radial-gradient(circle at 50% 35%,{spec.get("bg2",spec["bg"])} 0%,{spec["bg"]} 70%);position:relative}}
.logo{{position:absolute;top:40px;left:48px;height:54px}}
h1{{position:absolute;top:118px;left:48px;right:48px;font-weight:900;font-size:{spec.get("ts",66)}px;line-height:1.02;letter-spacing:-1px}}
h2{{position:absolute;top:{spec.get("subtop",270)}px;left:48px;right:48px;font-weight:800;font-size:{30 if ta else 28}px;line-height:1.25;color:{spec["accent"]}}}
svg{{overflow:visible;position:absolute;left:{spec.get("mapx",40)}px;top:{spec.get("mapy",318)}px}}
.n{{font-family:A,T;font-weight:800}} .v{{font-family:A;font-weight:900}}
text{{paint-order:stroke;stroke-linejoin:round}} .dk{{stroke:rgba(255,255,255,.55);stroke-width:3px}} .lt{{stroke:rgba(0,0,0,.45);stroke-width:3px}}
.side{{position:absolute;right:48px;top:{spec.get("sidetop",360)}px;width:330px}}
.f{{background:rgba(255,255,255,.08);border-left:6px solid {spec["accent"]};border-radius:14px;padding:18px 20px;margin-bottom:18px}}
.fl{{font-weight:800;font-size:{22 if ta else 20}px;opacity:.85;line-height:1.25}}
.fv{{font-weight:900;font-size:40px;margin-top:6px;color:{spec["accent"]}}}
.leg{{margin-top:26px;display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;opacity:.9}}
.leg i{{flex:1;height:14px;border-radius:7px;display:block}}
</style></head><body>
<img class="logo" src="{H}/logo-white.png">
<h1>{spec["title"]}</h1><h2>{spec["subtitle"]}</h2>
<svg width="{450*S}" height="{793*S}" viewBox="0 0 450 793">{"".join(paths)}{"".join(labels)}</svg>
<div class="side">{facts}{legend}</div>
</body></html>'''
tmp = out + ".html"; open(tmp, "w").write(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                "--force-device-scale-factor=1.8963", "--window-size=1080,1350", f"--screenshot={out}.png", "file://"+os.path.abspath(tmp)], capture_output=True)
Image.open(out+".png").convert("RGB").resize((2048, 2560), Image.LANCZOS).save(out, quality=100)
os.remove(out+".png")
