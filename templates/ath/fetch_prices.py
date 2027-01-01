#!/usr/bin/env python3
"""Fetch prices for the 'How far from the top?' series (runs on GitHub Actions).
Gold/silver: Stooq daily spot XAUUSD/XAGUSD (full history -> all-time high from daily highs).
Crypto: CoinGecko public API (ath, ath_date, current price, 365-day daily chart).
Writes data/prices/latest.json and data/prices/YYYY-MM-DD.json"""
import csv, io, json, time, datetime as dt, urllib.request, os
UA = {"User-Agent": "Mozilla/5.0 (LankaXpress data bot)"}
ERR = []
def get(url):
    last = None
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode()
        except Exception as e:
            last = e; print("retry", url, e); time.sleep(10 * (i + 1))
    raise RuntimeError(f"{url}: {last}")
out = {"fetched_at": dt.datetime.utcnow().isoformat() + "Z", "assets": {}, "errors": ERR}
def yahoo(sym, key, name):
    d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=max&interval=1d"))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]; ts = d["timestamp"]
    rows = [(dt.datetime.utcfromtimestamp(t).date().isoformat(), h, c) for t, h, c in zip(ts, q["high"], q["close"]) if h and c]
    hi = max(rows, key=lambda r: r[1]); last = rows[-1]
    cut = (dt.date.fromisoformat(last[0]) - dt.timedelta(days=366)).isoformat()
    return {"name": name, "source": f"Yahoo Finance ({sym} futures)", "unit": "1 ounce · US dollars", "ath": hi[1], "ath_date": hi[0],
            "today": last[2], "today_date": last[0], "series": [[r[0], r[2]] for r in rows if r[0] >= cut]}
for key, sym, name in (("gold", "xauusd", "Gold"), ("silver", "xagusd", "Silver")):
  try:
    txt = get(f"https://stooq.com/q/d/l/?s={sym}&i=d")
    if not txt.startswith("Date"): raise RuntimeError("stooq: " + txt[:120])
    rows = list(csv.DictReader(io.StringIO(txt)))
    rows = [r for r in rows if r.get("Close") not in (None, "", "N/D")]
    hi = max(rows, key=lambda r: float(r["High"]))
    last = rows[-1]
    cut = (dt.date.fromisoformat(last["Date"]) - dt.timedelta(days=366)).isoformat()
    out["assets"][key] = {"name": name, "source": "Stooq (XAU/USD spot)" if key == "gold" else "Stooq (XAG/USD spot)",
        "unit": "1 ounce · US dollars", "ath": float(hi["High"]), "ath_date": hi["Date"],
        "today": float(last["Close"]), "today_date": last["Date"],
        "series": [[r["Date"], float(r["Close"])] for r in rows if r["Date"] >= cut]}
  except Exception as e:
    ERR.append(f"{key} stooq: {e}")
    try: out["assets"][key] = yahoo("GC=F" if key == "gold" else "SI=F", key, name)
    except Exception as e2: ERR.append(f"{key} yahoo: {e2}")
ids = {"bitcoin": ("Bitcoin", "1 BTC"), "ethereum": ("Ethereum", "1 ETH"), "binancecoin": ("BNB", "1 BNB")}
try: mk = json.loads(get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(ids)))
except Exception as e: ERR.append(f"coingecko markets: {e}"); mk = []
for m in mk:
  try:
    time.sleep(8)
    ch = json.loads(get(f"https://api.coingecko.com/api/v3/coins/{m['id']}/market_chart?vs_currency=usd&days=365&interval=daily"))
    ser = [[dt.datetime.utcfromtimestamp(t / 1000).date().isoformat(), round(p, 4)] for t, p in ch["prices"]]
    nm, unit = ids[m["id"]]
    out["assets"][m["id"]] = {"name": nm, "source": "CoinGecko", "unit": unit + " · US dollars",
        "ath": m["ath"], "ath_date": m["ath_date"][:10], "today": m["current_price"],
        "today_date": m["last_updated"][:10], "series": ser}
  except Exception as e: ERR.append(f"{m.get('id')} chart: {e}")
os.makedirs("data/prices", exist_ok=True)
s = json.dumps(out, separators=(",", ":"))
open("data/prices/latest.json", "w").write(s)
open(f"data/prices/{dt.date.today().isoformat()}.json", "w").write(s)
for k, a in out["assets"].items():
    print(k, a["ath"], a["ath_date"], a["today"], a["today_date"], len(a["series"]))
print("errors", ERR)
