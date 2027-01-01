#!/usr/bin/env python3
"""Build the 5 'How far from the top?' cards + captions from data/prices/latest.json.
Usage (from repo root): python3 templates/ath/build.py YYYY-MM-DD   -> cards/ + queue/ath/YYYY-MM-DD.json"""
import json, sys, os, subprocess, datetime as dt
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
day = sys.argv[1]
d = json.load(open(os.path.join(R, 'data/prices/latest.json')))
ORDER = [("gold", "🪙", "#F5C518", "Gold", "රන්", "தங்கம்", "#Gold"),
         ("silver", "🥈", "#C9CED6", "Silver", "රිදී", "வெள்ளி", "#Silver"),
         ("bitcoin", "₿", "#F7931A", "Bitcoin", "Bitcoin", "Bitcoin", "#Bitcoin"),
         ("ethereum", "💎", "#8C8CF0", "Ethereum", "Ethereum", "Ethereum", "#Ethereum"),
         ("binancecoin", "🟡", "#F3BA2F", "BNB", "BNB", "BNB", "#BNB")]
SI_M = "ජනවාරි පෙබරවාරි මාර්තු අප්‍රේල් මැයි ජූනි ජූලි අගෝස්තු සැප්තැම්බර් ඔක්තෝබර් නොවැම්බර් දෙසැම්බර්".split()
TA_M = "ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்".split()
def money(v): return f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}"
def en(s): x = dt.date.fromisoformat(s); return x.strftime('%-d %b %Y')
def si(s): x = dt.date.fromisoformat(s); return f"{x.year} {SI_M[x.month-1]} {x.day}"
def ta(s): x = dt.date.fromisoformat(s); return f"{x.day} {TA_M[x.month-1]} {x.year}"
nice_day = dt.date.fromisoformat(day).strftime('%-d %b %Y')
posts = []
for key, emo, col, n_en, n_si, n_ta, tag in ORDER:
    a = d['assets'].get(key)
    if not a: print("MISSING", key); continue
    ath, today = a['ath'], a['today']
    pct = (today - ath) / ath * 100
    new_high = pct > -0.5
    spec = {"asset": n_en, "unit": a['unit'], "color": col, "date": nice_day, "ath": ath, "ath_date": a['ath_date'],
            "today": today, "today_date": a['today_date'], "series": a['series'], "source": a['source']}
    sp = f"/tmp/ath-{key}.json"; json.dump(spec, open(sp, 'w'))
    img = f"cards/{day}-ath-{key}.jpg"
    subprocess.run(["python3", os.path.join(R, "templates/ath/ath.py"), sp, os.path.join(R, img)], check=True)
    p = f"{abs(pct):.1f}%"
    if new_high:
        l_en, l_si, l_ta = "🚀 New all-time high today!", "🚀 අද අලුත්ම ඉහළම මිල!", "🚀 இன்று புதிய உச்சம்!"
    else:
        l_en = f"That is {p} below the high."
        l_si = f"ඒ ඉහළම මිලට වඩා {p}ක් අඩුයි."
        l_ta = f"அதாவது உச்சத்தை விட {p} குறைவு."
    cap = (f"{emo} {n_en} all-time high: {money(ath)} ({en(a['ath_date'])})\nToday: {money(today)} ({en(a['today_date'])})\n{l_en}\n\n"
           f"Source: {a['source']}\nFor educational purposes only · Not investment advice")
    cap_si = (f"{emo} {n_si} මෙතෙක් ඉහළම මිල: ඩොලර් {money(ath)[1:]} ({si(a['ath_date'])})\nඅද මිල: ඩොලර් {money(today)[1:]}\n{l_si}\n\n"
              "අධ්‍යාපනික අරමුණු සඳහා පමණි · ආයෝජන උපදෙස් නොවේ")
    cap_ta = (f"{emo} {n_ta} இதுவரை அதிகூடிய விலை: {money(ath)} ({ta(a['ath_date'])})\nஇன்றைய விலை: {money(today)}\n{l_ta}\n\n"
              f"கல்வி நோக்கத்திற்காக மட்டுமே · முதலீட்டு ஆலோசனை அல்ல\n\n#LankaXpress #SriLanka {tag} #HowFarFromTheTop")
    posts.append({"key": key, "image": img, "caption": cap, "caption_si": cap_si, "caption_ta": cap_ta,
                  "pct": round(pct, 1), "status": "ready"})
os.makedirs(os.path.join(R, "queue/ath"), exist_ok=True)
json.dump({"date": day, "fetched_at": d['fetched_at'], "posts": posts}, open(os.path.join(R, f"queue/ath/{day}.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps([(p['key'], p['pct']) for p in posts]))
