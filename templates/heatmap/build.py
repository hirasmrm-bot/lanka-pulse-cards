"""Build a CSE heatmap post. See README.md.
python3 build.py MODE TRADES_JSON OUTDIR
MODE: weekly | monthly | ytd | year
TRADES_JSON: file with {"reqTradeSummery":[...]} (CSE tradeSummary, from Make data store key trades-latest)"""
import json,sys,os,glob,datetime as dt,subprocess
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); D=f'{R}/data/cse'
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
mode,tsf,outdir=sys.argv[1],sys.argv[2],sys.argv[3]; os.makedirs(outdir,exist_ok=True)
ts=json.load(open(tsf))['reqTradeSummery']
tdate=max(dt.datetime.fromtimestamp(x['lastTradedTime']/1000,tz).date() for x in ts if x.get('lastTradedTime'))
today=dt.datetime.now(tz).date()
# end-of-period close: on the 1st, if the snapshot is already from the new month, the period's last close is previousClose
use_prev = mode in('monthly','year','ytd') and tdate.month==today.month and tdate.year==today.year and today.day<=7
if use_prev:
    end={x['symbol']:x['previousClose'] for x in ts}; edate=None
    prevs=sorted(f for f in glob.glob(f'{D}/close-*.json'))
    edate_s=f'{today.year}-{today.month:02d}-01 (previous close)'
else:
    end={x['symbol']:x['price'] for x in ts}; edate_s=str(tdate)
    json.dump({'date':str(tdate),'source':'CSE tradeSummary','close':end,'mcap':{x['symbol']:x['marketCap'] for x in ts}},open(f'{D}/close-{tdate}.json','w'))
mc={x['symbol']:x['marketCap'] for x in ts}
closes=sorted((json.load(open(f))['date'],f) for f in glob.glob(f'{D}/close-*.json'))
ed=tdate if not use_prev else today-dt.timedelta(days=1)
if mode=='weekly': lim=ed-dt.timedelta(days=ed.weekday())          # Monday of that week
elif mode=='monthly': lim=ed.replace(day=1)
else: lim=dt.date(ed.year,1,1)
cand=[c for c in closes if dt.date.fromisoformat(c[0])<lim]
if not cand: sys.exit(f'No base close file before {lim}')
bdate,bf=cand[-1]; base=json.load(open(bf))['close']
exc=json.load(open(f'{D}/exclude.json'))
rows=[];left=[]
pool=sorted([s for s in end if s.endswith('.N0000') and mc.get(s)],key=lambda s:-mc[s])[:50]
for s in pool:
    if s in exc and dt.date.fromisoformat(exc[s].split('|')[1])>dt.date.fromisoformat(bdate): left.append((s,exc[s].split('|')[0])); continue
    if s not in base or not base[s]: left.append((s,'no base price')); continue
    p=(end[s]/base[s]-1)*100
    if mode=='weekly' and abs(p)>35: left.append((s,f'weekly move {p:.0f}% looks like a corporate action, check')); continue
    rows.append([s.split('.')[0],mc[s],round(p,1)])
up=sum(r[2]>=0.05 for r in rows); dn=sum(r[2]<=-0.05 for r in rows); n=len(rows)
nowv=sum(r[1] for r in rows); thenv=sum(r[1]/(1+r[2]/100) for r in rows)
def fd(s): x=dt.date.fromisoformat(s); return f'{x.day} {x.strftime("%b")} {x.year}'
edl=fd(str(ed)) if not use_prev else 'month end'
if use_prev:
    # last trading day before today = latest close file date not needed; describe as previous close
    edl=fd(str(today-dt.timedelta(days=1)))+' close'
M={'weekly':('THIS WEEK','இந்த வாரம்','CSE Top 50 this week: who is up, who is down?','CSE Top 50 இந்த வாரம்: ஏறியது எது, இறங்கியது எது?'),
   'monthly':(ed.strftime('%B').upper(),'%s மாதம்'%ed.strftime('%B'),f'CSE Top 50 in {ed.strftime("%B")}: who is up, who is down?',f'CSE Top 50 {ed.strftime("%B")} மாதம்: ஏறியது எது, இறங்கியது எது?'),
   'ytd':(f'{ed.year} SO FAR',f'{ed.year} இதுவரை',f'CSE Top 50 in {ed.year}: who is up, who is down?',f'CSE Top 50: {ed.year}-ல் ஏறியது எது, இறங்கியது எது?'),
   'year':(f'FULL YEAR {ed.year}',f'{ed.year} முழு ஆண்டு',f'CSE Top 50 in {ed.year}: the full year',f'CSE Top 50: {ed.year} முழு ஆண்டு கணக்கு')}[mode]
common=dict(items=rows,source='Source: CSE')
en=dict(common,lang='en',period_label=M[0],title=M[2],sub=f'Share price change from {fd(bdate)} close to {edl} · box size = company market value',
  up=f'{up} up',down=f'{dn} down',flat=f'{n} companies',footer='For educational purposes only · Not investment advice')
ta=dict(common,lang='ta',period_label=M[1],title=M[3],sub=f'{fd(bdate)} முதல் {edl} வரை பங்கு விலை மாற்றம் · பெட்டி அளவு = நிறுவன market value',
  up=f'{up} ஏற்றம்',down=f'{dn} இறக்கம்',flat=f'{n} நிறுவனங்கள்',footer='கல்வி நோக்கத்திற்காக மட்டுமே · முதலீட்டு ஆலோசனை அல்ல')
for l,s in (('en',en),('ta',ta)):
    json.dump(s,open(f'{outdir}/spec-{l}.json','w'),ensure_ascii=False)
    subprocess.run(['python3',f'{R}/templates/heatmap/heatmap.py',f'{outdir}/spec-{l}.json',f'{outdir}/{mode}-{l}.jpg'],capture_output=True)
srt=sorted(rows,key=lambda r:-r[2])
summary=dict(mode=mode,base_date=bdate,end=edl,companies=n,up=up,down=dn,value_change_bn=round((nowv-thenv)/1e9,1),value_change_pct=round((nowv/thenv-1)*100,1),
  top=srt[:3],bottom=srt[-3:][::-1],left_out=left)
json.dump(summary,open(f'{outdir}/summary.json','w'),indent=1); print(json.dumps(summary,indent=1))
