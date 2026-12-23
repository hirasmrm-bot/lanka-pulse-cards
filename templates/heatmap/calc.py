import json,datetime as dt
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
top=json.load(open('top50.json')); ts={x['symbol']:x for x in json.load(open('ts.json'))['reqTradeSummery']}
def d(t): return dt.datetime.fromtimestamp(t/1000,tz).date()
def ref(c,day):
    b=[p for p in c if d(p[0])<=day]; return b[-1] if b else None
out=[]
for i,sym,name,mc in top:
    s=sym.split('.')[0]; c=json.load(open(f'charts/{s}.json'))
    now=ts[sym]['price']; last=c[-1]
    y=ref(c,dt.date(2025,12,31)); w=ref(c,dt.date(2026,12,19)); m=ref(c,dt.date(2026,11,28))
    out.append(dict(s=s,name=name,mc=mc,now=now,last=last[1],lastd=str(d(last[0])),
      ytd=(now/y[1]-1)*100,yd=str(d(y[0])),wk=(now/w[1]-1)*100,mo=(now/m[1]-1)*100))
json.dump(out,open('calc.json','w'))
for o in sorted(out,key=lambda o:-o['ytd']): print(f"{o['s']:5} now {o['now']:8} chartlast {o['last']:8} {o['lastd']} ytd {o['ytd']:7.1f} (base {o['yd']}) mo {o['mo']:6.1f}")
