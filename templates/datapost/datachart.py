"""LankaXpress 5 PM data post: bar chart template.
Usage: python3 datachart.py spec.json out.jpg
spec: {"title","subtitle","bg","bg2","bar":[c0,c1],"accent",
       "groups":[{"name":"", "rows":[[icon,label,value,display],...]}],
       "facts":[[label,value],...], "lang":"en|ta"}
Canvas 1080x1350, logo only, no source on picture.
"""
import json, sys, os, subprocess
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(sys.argv[1])); out = sys.argv[2]
ta = s.get("lang") == "ta"
allv = [r[2] for g in s["groups"] for r in g["rows"]]; mx = max(allv)
b0, b1 = s["bar"]
body = ""
for g in s["groups"]:
    if g.get("name"): body += f'<div class="gh">{g["name"]}</div>'
    for i, (icon, label, v, disp) in enumerate(g["rows"]):
        w = max(4, 100 * v / mx)
        top = ' top' if i == 0 and g.get("hl_first", True) else ''
        body += (f'<div class="r{top}"><div class="lab"><span class="ic">{icon}</span>{label}</div>'
                 f'<div class="track"><div class="bar" style="width:{w:.1f}%"></div><div class="val">{disp}</div></div></div>')
facts = "".join(f'<div class="f"><div class="fv">{b}</div><div class="fl">{a}</div></div>' for a, b in s.get("facts", []))
rh = s.get("rowh", 64)
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({H}/archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url({H}/archivo-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:T;src:url({H}/ta800.woff2);font-weight:800 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:A,T,"Noto Color Emoji",sans-serif;color:#fff;
background:radial-gradient(circle at 70% 25%,{s.get("bg2",s["bg"])} 0%,{s["bg"]} 72%);padding:40px 48px;display:flex;flex-direction:column}}
.logo{{height:54px;align-self:flex-start}}
h1{{margin-top:34px;font-weight:900;font-size:{s.get("ts",64)}px;line-height:1.04;letter-spacing:-1px}}
h2{{margin-top:16px;font-weight:800;font-size:{30 if ta else 28}px;line-height:1.25;color:{s["accent"]}}}
.chart{{margin-top:30px;flex:1;display:flex;flex-direction:column;justify-content:center}}
.gh{{font-weight:900;font-size:{26 if ta else 24}px;letter-spacing:{0 if ta else 3}px;text-transform:uppercase;opacity:.7;margin:14px 0 8px}}
.r{{display:flex;align-items:center;height:{rh}px;gap:16px}}
.lab{{width:{s.get("labw",300)}px;font-weight:800;font-size:{s.get("labfs",28)}px;display:flex;align-items:center;gap:12px;white-space:nowrap}}
.ic{{font-size:34px;width:42px;text-align:center}}
.track{{flex:1;display:flex;align-items:center;gap:14px;height:100%}}
.bar{{height:{int(rh*0.62)}px;border-radius:0 10px 10px 0;background:linear-gradient(90deg,{b0},{b1});opacity:.85}}
.top .bar{{opacity:1;box-shadow:0 0 24px {b1}88}}
.val{{font-weight:900;font-size:{s.get("valfs",30)}px;white-space:nowrap}}
.top .val{{color:{s["accent"]}}}
.facts{{display:flex;gap:18px;margin-top:22px}}
.f{{flex:1;background:rgba(255,255,255,.08);border-top:6px solid {s["accent"]};border-radius:14px;padding:18px 20px}}
.fv{{font-weight:900;font-size:38px;color:{s["accent"]}}}
.fl{{font-weight:800;font-size:{21 if ta else 19}px;opacity:.85;margin-top:6px;line-height:1.25}}
</style></head><body>
<img class="logo" src="{H}/logo-white.png">
<h1>{s["title"]}</h1><h2>{s["subtitle"]}</h2>
<div class="chart">{body}</div><div class="facts">{facts}</div>
</body></html>'''
tmp = out + ".html"; open(tmp, "w").write(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                "--force-device-scale-factor=1.8963", "--window-size=1080,1350", f"--screenshot={out}.png", "file://"+os.path.abspath(tmp)], capture_output=True)
Image.open(out+".png").convert("RGB").resize((2048, 2560), Image.LANCZOS).save(out, quality=100)
os.remove(out+".png")
