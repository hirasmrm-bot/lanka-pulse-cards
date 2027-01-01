#!/usr/bin/env python3
"""Fetch prices for the 'How far from the top?' series (runs on GitHub Actions).
Gold/silver: Stooq daily spot XAUUSD/XAGUSD (full history -> all-time high from daily highs).
Crypto: CoinGecko public API (ath, ath_date, current price, 365-day daily chart).
Writes data/prices/latest.json and data/prices/YYYY-MM-DD.json"""
import csv, io, json, time, datetime as dt, urllib.request, os
UA = {"User-Agent": "Mozilla/5.0 (LankaXpress data bot)"}
def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode()
        except Exception as e:
            print("retry", url, e); time.sleep(15 * (i + 1))
    raise SystemExit("failed " + url)
out = {"fetched_at": dt.datetime.utcnow().isoformat() + "Z", "assets": {}}
for key, sym, name in (("gold", "xauusd", "Gold"), ("silver", "xagusd", "Silver")):
    rows = list(csv.DictReader(io.StringIO(get(f"https://stooq.com/q/d/l/?s={sym}&i=d"))))
    rows = [r for r in rows if r.get("Close") not in (None, "", "N/D")]
    hi = max(rows, key=lambda r: float(r["High"]))
    last = rows[-1]
    cut = (dt.date.fromisoformat(last["Date"]) - dt.timedelta(days=366)).isoformat()
    out["assets"][key] = {"name": name, "source": "Stooq (XAU/USD spot)" if key == "gold" else "Stooq (XAG/USD spot)",
        "unit": "1 ounce · US dollars", "ath": float(hi["High"]), "ath_date": hi["Date"],
        "today": float(last["Close"]), "today_date": last["Date"],
        "series": [[r["Date"], float(r["Close"])] for r in rows if r["Date"] >= cut]}
ids = {"bitcoin": ("Bitcoin", "1 BTC"), "ethereum": ("Ethereum", "1 ETH"), "binancecoin": ("BNB", "1 BNB")}
mk = json.loads(get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(ids)))
for m in mk:
    time.sleep(8)
    ch = json.loads(get(f"https://api.coingecko.com/api/v3/coins/{m['id']}/market_chart?vs_currency=usd&days=365&interval=daily"))
    ser = [[dt.datetime.utcfromtimestamp(t / 1000).date().isoformat(), round(p, 4)] for t, p in ch["prices"]]
    nm, unit = ids[m["id"]]
    out["assets"][m["id"]] = {"name": nm, "source": "CoinGecko", "unit": unit + " · US dollars",
        "ath": m["ath"], "ath_date": m["ath_date"][:10], "today": m["current_price"],
        "today_date": m["last_updated"][:10], "series": ser}
os.makedirs("data/prices", exist_ok=True)
s = json.dumps(out, separators=(",", ":"))
open("data/prices/latest.json", "w").write(s)
open(f"data/prices/{dt.date.today().isoformat()}.json", "w").write(s)
for k, a in out["assets"].items():
    print(k, a["ath"], a["ath_date"], a["today"], a["today_date"], len(a["series"]))
