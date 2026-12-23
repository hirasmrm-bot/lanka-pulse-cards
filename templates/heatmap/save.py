import json,sys
r=json.load(open(sys.argv[1]))['records']
ids={str(x[0]):x[1].split('.')[0] for x in json.load(open('top50.json'))}
keys=[]
for x in r:
  k=x['key']
  if k.startswith('chart-'):
    s=ids.get(k[6:],k[6:])
    d=json.loads(x['data']['market_summary'])['chartData']
    json.dump([[p['t'],p['p']] for p in d],open(f'charts/{s}.json','w')); keys.append(k)
print(json.dumps(keys))
