"""LankaXpress TOP 10 (daily 8 PM general knowledge series).
Usage: python3 top10.py spec.json out.jpg
spec: {"num":"001","title":"Largest districts<br>of Sri Lanka","unit":"By total area (km²)",
       "category":"GEOGRAPHY","items":[[name, sub, display, number_or_null], ... 10],
       "fact_label":"Did you know?","fact":"...","theme":{"bg":"#..","bg2":"#..","accent":"#..","bar":"#.."},
       "lang":"en|ta", "series":"GENERAL KNOWLEDGE", "footer":"New Top 10 every day at 8:30 PM"}
Canvas 1080x1350 (4:5) rendered to 2048x2560 JPG. Logo only, no source on the picture.
"""
import json, sys, os, subprocess
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(sys.argv[1])); out = sys.argv[2]
t = s["theme"]; ta = s.get("lang") == "ta"
items = s["items"][:10]
nums = [i[3] for i in items if i[3] is not None]
mx = max(nums) if nums else None
medal = ["#F5C518", "#D9DEE4", "#E0965A"]
rows = ""
for k, (name, sub, disp, val) in enumerate(items):
    w = (100 * val / mx) if (mx and val is not None) else 0
    badge = medal[k] if k < 3 else "rgba(255,255,255,.14)"
    bcol = "#141414" if k < 3 else "#fff"
    subh = f'<span class="sub">{sub}</span>' if sub else ""
    rows += (f'<div class="row{" top" if k < 3 else ""}"><div class="bar" style="width:{w:.1f}%"></div>'
             f'<div class="rk" style="background:{badge};color:{bcol}">{k+1}</div>'
             f'<div class="nm">{name}{subh}</div><div class="vl">{disp}</div></div>')
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({H}/archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url({H}/archivo-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:T;src:url({H}/ta800.woff2);font-weight:800 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:A,T,"Noto Color Emoji",sans-serif;color:#fff;
background:radial-gradient(circle at 85% 8%,{t["bg2"]} 0%,{t["bg"]} 60%);padding:38px 46px;display:flex;flex-direction:column;position:relative}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.logo{{height:52px}}
.tag{{font-weight:900;font-size:22px;letter-spacing:{0 if ta else 3}px;padding:10px 18px;border-radius:30px;border:2px solid {t["accent"]};color:{t["accent"]}}}
.head{{display:flex;align-items:center;gap:26px;margin-top:26px}}
.t10{{flex:none;width:170px;height:170px;border-radius:26px;background:{t["accent"]};color:#111;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-4deg);box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.t10 b{{font-weight:900;font-size:34px;letter-spacing:4px;line-height:1}}
.t10 i{{font-style:normal;font-weight:900;font-size:104px;line-height:.9;letter-spacing:-4px}}
.tt .ser{{font-weight:900;font-size:{20 if ta else 19}px;letter-spacing:{0 if ta else 4}px;color:{t["accent"]};text-transform:uppercase}}
.tt h1{{font-weight:900;font-size:{s.get("ts", 58)}px;line-height:1.05;letter-spacing:-1px;margin-top:6px}}
.tt .unit{{font-weight:800;font-size:{25 if ta else 24}px;opacity:.75;margin-top:8px}}
.list{{margin-top:28px;flex:1;display:flex;flex-direction:column;gap:9px}}
.row{{position:relative;flex:1;display:flex;align-items:center;gap:20px;padding:0 24px 0 14px;border-radius:16px;background:rgba(255,255,255,.07);overflow:hidden}}
.row.top{{background:rgba(255,255,255,.11)}}
.bar{{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,{t["bar"]}55,{t["bar"]}22);}}
.rk{{position:relative;flex:none;width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:28px}}
.nm{{position:relative;flex:1;font-weight:900;font-size:{s.get("nfs", 33)}px;line-height:1.1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.sub{{font-weight:800;font-size:{20 if ta else 19}px;opacity:.6;margin-left:12px}}
.vl{{position:relative;font-weight:900;font-size:{s.get("vfs", 32)}px;color:{t["accent"]};white-space:nowrap}}
.fact{{margin-top:16px;display:flex;gap:16px;align-items:center;background:{t["accent"]};color:#111;border-radius:18px;padding:16px 22px}}
.fact b{{flex:none;font-weight:900;font-size:{21 if ta else 20}px;letter-spacing:{0 if ta else 1}px;text-transform:uppercase;background:#111;color:{t["accent"]};padding:8px 12px;border-radius:10px}}
.fact span{{font-weight:800;font-size:{24 if ta else 23}px;line-height:1.25}}
.foot{{margin-top:12px;text-align:center;font-weight:800;font-size:{19 if ta else 18}px;opacity:.6;letter-spacing:{0 if ta else 1}px}}
</style></head><body>
<div class="top"><img class="logo" src="{H}/logo-white.png"></div>
<div class="head"><div class="t10"><b>TOP</b><i>10</i></div>
<div class="tt"><div class="ser">{s.get("series","GENERAL KNOWLEDGE")}</div><h1>{s["title"]}</h1>{("<div class=unit>"+s["unit"]+"</div>") if s.get("unit") else ""}</div></div>
<div class="list">{rows}</div>
<div class="fact"><b>{s.get("fact_label","Did you know?")}</b><span>{s["fact"]}</span></div>
<div class="foot">{s.get("footer","New Top 10 every day at 8:30 PM")}</div>
</body></html>'''
tmp = out + ".html"; open(tmp, "w").write(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                "--force-device-scale-factor=1.8963", "--window-size=1080,1350", f"--screenshot={out}.png", "file://"+os.path.abspath(tmp)], capture_output=True)
Image.open(out+".png").convert("RGB").resize((2048, 2560), Image.LANCZOS).save(out, quality=100)
os.remove(out+".png")
