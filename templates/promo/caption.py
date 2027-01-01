"""Self-advertisement captions (approved by Hiras 1 Jan 2027).
usage: python3 templates/promo/caption.py YYYY-MM-DD  -> prints JSON plan for that Sri Lanka date
Day n = days since 2027-01-02. Design = n%10+1. Slot hour (SL) = 8 + n%13.
Language order rotates daily: n%3==0 SI,TA,EN ; 1 EN,SI,TA ; 2 TA,EN,SI.
Follow line depends on platform (facebook / instagram / x).
"""
import json, sys, datetime, os
from twitter_text import parse_tweet
HERE=os.path.dirname(os.path.abspath(__file__))
START=datetime.date(2027,1,2)
FOLLOW={
 'facebook':{'en':"Follow our Facebook page to see our news in 3 languages 👉",
             'si':"භාෂා තුනෙන්ම අපේ පුවත් බලන්න අපේ Facebook පිටුව Follow කරන්න 👉",
             'ta':"மூன்று மொழிகளிலும் எங்கள் செய்திகளைக் காண எங்கள் Facebook பக்கத்தை பின்தொடருங்கள் 👉"},
 'instagram':{'en':"Follow our Instagram to see our news in 3 languages 👉",
             'si':"භාෂා තුනෙන්ම අපේ පුවත් බලන්න අපේ Instagram ගිණුම Follow කරන්න 👉",
             'ta':"மூன்று மொழிகளிலும் எங்கள் செய்திகளைக் காண எங்கள் Instagram கணக்கை பின்தொடருங்கள் 👉"},
 'x':{'en':"Follow our X page to see our news in 3 languages 👉",
      'si':"භාෂා තුනෙන්ම අපේ පුවත් බලන්න අපේ X ගිණුම Follow කරන්න 👉",
      'ta':"மூன்று மொழிகளிலும் எங்கள் செய்திகளைக் காண எங்கள் X தளத்தை பின்தொடருங்கள் 👉"},
}
ORDERS=[['si','ta','en'],['en','si','ta'],['ta','en','si']]
def plan(day):
    n=(day-START).days
    if n<0: return None
    d=json.load(open(os.path.join(HERE,'promos.json')))
    i=n%10; p=d[i]; order=ORDERS[n%3]
    blocks={}
    for plat in FOLLOW:
        parts=[]
        for k,lang in enumerate(order):
            line=p['cap_'+lang]+((' '+p['cap_emoji']) if k==0 else '')
            parts.append(line+'\n'+FOLLOW[plat][lang])
        blocks[plat]=parts
    tags='#LankaXpress #SriLanka '+p['cap_tags']
    fb='\n\n'.join(blocks['facebook'])+'\n\n'+tags
    ig='\n\n'.join(blocks['instagram'])+'\n\n'+tags
    # X: as few thread items as fit 280 (weighted), order kept
    items=[]; cur=''
    for b in blocks['x']:
        cand=(cur+'\n\n'+b) if cur else b
        if parse_tweet(cand+'\n\n'+tags).valid: cur=cand
        else:
            items.append(cur); cur=b
    items.append(cur)
    items=[t for t in items if t]
    items[0]=items[0]+'\n\n'+tags if parse_tweet(items[0]+'\n\n'+tags).valid else items[0]
    for t in items: assert parse_tweet(t).valid, t
    img=f"cards/promo/promo-{i+1:02d}.jpg"
    return {'date':str(day),'n':n,'design':i+1,'key':p['key'],'slot_hour_sl':8+n%13,
            'order':order,'image':img,
            'image_url':'https://raw.githubusercontent.com/hirasmrm-bot/lanka-pulse-cards/main/'+img,
            'facebook':fb,'instagram':ig,'x_thread':items}
if __name__=='__main__':
    day=datetime.date.fromisoformat(sys.argv[1])
    print(json.dumps(plan(day),ensure_ascii=False,indent=1))
