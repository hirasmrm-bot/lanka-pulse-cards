"""CSE heatmap card. Usage: python3 heatmap.py spec.json out.jpg
spec: {lang, title, sub, period_label, items:[[ticker, marketcap, pct]], up, down, flat, footer, source}"""
import json,sys,subprocess,os,squarify
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
sp=json.load(open(sys.argv[1])); out=sys.argv[2]; ta=sp.get('lang')=='ta'
W,Hh=1080,1350; X0,Y0,MW,MH=36,330,1008,840
items=sorted(sp['items'],key=lambda x:-x[1])
vals=squarify.normalize_sizes([i[1] for i in items],MW,MH)
rects=squarify.squarify(vals,0,0,MW,MH)
def col(p):
    a=min(abs(p),25)/25
    if abs(p)<0.05: return '#3a3f4b'
    if p>0: base=(22,101,52); top=(34,197,94)
    else: base=(127,29,29); top=(239,68,68)
    c=[int(base[k]+(top[k]-base[k])*a) for k in range(3)]
    return '#%02x%02x%02x'%tuple(c)
boxes=''
for (t,mc,p),r in zip(items,rects):
    w,h=r['dx'],r['dy']; s=min(w,h)
    fs=max(11,min(46,int(s*0.26),int(w/ (len(t)*0.62+0.5))))
    ps=max(10,int(fs*0.72))
    sign='+' if p>0 else ''
    txt=f'<b style="font-size:{fs}px">{t}</b><i style="font-size:{ps}px">{sign}{p:.1f}%</i>' if s>=34 else (f'<b style="font-size:{max(9,fs-2)}px">{t}</b>' if s>=22 else '')
    boxes+=f'<div class="bx" style="left:{r["x"]:.1f}px;top:{r["y"]:.1f}px;width:{w:.1f}px;height:{h:.1f}px;background:{col(p)}">{txt}</div>'
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({H}/archivo-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:A;src:url({H}/archivo-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:T;src:url({H}/ta800.woff2);font-weight:800 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{Hh}px;overflow:hidden;background:#0d1117;color:#fff;font-family:A,T,sans-serif;position:relative}}
.top{{position:absolute;top:34px;left:36px;right:36px;display:flex;justify-content:space-between;align-items:center}}
.logo{{height:52px}} .pill{{background:#F5C518;color:#111;font-weight:900;font-size:22px;padding:9px 18px;border-radius:30px}}
.hd{{position:absolute;top:112px;left:36px;right:36px;height:{Y0-112-14}px;display:flex;flex-direction:column;justify-content:center;gap:10px}}
h1{{font-weight:900;font-size:{46 if ta else 52}px;line-height:1.1;letter-spacing:-.5px}}
.sub{{font-weight:800;font-size:{21 if ta else 23}px;opacity:.78;line-height:1.3}}
.map{{position:absolute;left:{X0}px;top:{Y0}px;width:{MW}px;height:{MH}px}}
.bx{{position:absolute;border:2px solid #0d1117;border-radius:6px;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;text-align:center;line-height:1.05}}
.bx b{{font-weight:900;font-family:A}} .bx i{{font-style:normal;font-weight:800;font-family:A;opacity:.95;margin-top:3px}}
.leg{{position:absolute;left:36px;right:36px;top:{Y0+MH+22}px;display:flex;gap:14px;font-weight:800;font-size:{21 if ta else 23}px}}
.leg span{{flex:1;background:#161b22;border-radius:12px;padding:14px 10px;text-align:center}}
.ft{{position:absolute;left:0;right:0;bottom:26px;text-align:center;font-weight:800;font-size:{17 if ta else 18}px;opacity:.62}}
</style></head><body>
<div class="top"><img class="logo" src="{H}/logo-white.png"><div class="pill">{sp["period_label"]}</div></div>
<div class="hd"><h1>{sp["title"]}</h1><div class="sub">{sp["sub"]}</div></div>
<div class="map">{boxes}</div>
<div class="leg"><span style="color:#4ade80">▲ {sp["up"]}</span><span style="color:#f87171">▼ {sp["down"]}</span><span style="color:#cbd5e1">● {sp["flat"]}</span></div>
<div class="ft">{sp["source"]} · {sp["footer"]}</div>
</body></html>'''
open(out+'.html','w').write(html)
subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1.8963',f'--window-size={W},{Hh}',f'--screenshot={out}.png','file://'+os.path.abspath(out+'.html')],capture_output=True)
Image.open(out+'.png').convert('RGB').resize((2048,2560),Image.LANCZOS).save(out,quality=95)
os.remove(out+'.png'); os.remove(out+'.html')
