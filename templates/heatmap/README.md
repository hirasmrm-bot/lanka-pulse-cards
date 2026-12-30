# CSE heatmap posts (approved by Hiras on 23 Dec 2026)

> **NEW RULE, 30 Dec 2026 (Hiras), overrides everything below about Tamil:** the Tamil page "LankaXpress தமிழ்" is CLOSED. Make ONLY the English picture and post it with ONE run of scenario 8317417: `caption` (English, no hashtags), `caption_si` (Sinhala, same full message), `caption_ta` (Tamil, same full message, then all hashtags once: #LankaXpress #SriLanka + topic tags). Make joins them English, Sinhala, Tamil. No second run, no `only_ta`, no Tamil picture. Limits: English 800, Sinhala 650, Tamil 650 characters. Full rule: project doc claude/lanka-pulse-source-rules.md, section 0, rule 0.


Treemap of the **50 biggest CSE companies** (by market value, ordinary .N0000 shares). Box size = market value, colour = share price change (green up, red down). Ticker + % in each box. **No company logos.** 7:00 PM Sri Lanka time, English page (+ Instagram) and Tamil page (separate Tamil picture).

## Which post, which day (Sri Lanka date)
| Day | Mode | Shows |
|---|---|---|
| 1 Jan | `year` | Full previous year (31 Dec base) |
| 1st of other months | `monthly` | The month that just ended |
| 2nd of month (not January) | `ytd` | Since 31 Dec of last year |
| Every Saturday (skip if it is the 1st or 2nd) | `weekly` | This week, vs last Friday close |

## Data (Make, free plan: be careful with operations)
- Make scenario **8317484** (CSE live data) also saves the CSE `tradeSummary` (all shares: price, previousClose, marketCap, lastTradedTime) into data store **241932**, key **`trades-latest`**, field `market_summary`.
- Read the store with `data_store_record_list` (dataStoreId 241932, `_save_result_to_file: true`, use `offset` = total-50 to reach the newest records) and extract with jq:
  `jq -r '.records[]|select(.key=="trades-latest")|.data.market_summary' FILE > ts.json`
- If `trades-latest` `fetched_at` is not today (Sri Lanka), run scenario 8317484 once first (about 8 operations). The Saturday foreign-flow task already runs it at 4:43 PM.
- Base prices: `data/cse/close-YYYY-MM-DD.json`. `build.py` saves a new close file every run, so later weeks and months have a base. Bootstrap files (top 50 only) were made from CSE `companyChartDataByStock` on 23 Dec 2026.
- `data/cse/exclude.json`: companies left out because of a likely split or other corporate action (with the date). Add any new ones you confirm.
- Helper scenario 9375577 ("CSE API fetch", inactive: free plan allows only 2 active scenarios) can fetch one-year price history (`ids` = comma separated CSE stock ids). Only use it if Hiras agrees; it needs swapping with 8317484.

## Build
```
python3 templates/heatmap/build.py MODE ts.json OUTDIR
```
Writes `MODE-en.jpg`, `MODE-ta.jpg`, `spec-*.json`, `summary.json` (counts, total value change, top 3 / bottom 3, left_out list). LOOK at both pictures (Read tool) before posting. If `left_out` has a company because of a big weekly move, say so in the caption is NOT needed, but tell Hiras in the final message.

## Captions
Simple English, no "–"/"—", no buy/sell advice, no share picks, numbers from summary.json only.
```
CSE Top 50 this week: who is up, who is down? 📊

✅ 19 companies up, 🔻 20 down
💰 Total value of these 50 companies: up Rs 7.5 billion (+0.1%)

📈 Biggest gains: GREG +8.2%, CTHR +4.2%, CARG +2.6%
📉 Biggest falls: BIL -2.1%, RICH -1.9%, RCL -1.8%

Box size shows how big each company is. Green is up, red is down.
Which company surprised you this week? Tell us in the comments 👇

Source: CSE
For educational purposes only. Not investment advice.

#LankaXpress #SriLanka #CSE #StockMarket
```
Tamil: friendly Sri Lankan Tamil, same facts, CSE/ASPI/market value in English, end with "கல்வி நோக்கத்திற்காக மட்டுமே · முதலீட்டு ஆலோசனை அல்ல", hashtags #LankaXpress #LankaXpressதமிழ் #CSE #பங்குச்சந்தை.

## Files and posting
- cards/YYYY-MM-DD-heatmap-MODE-en.jpg and -ta.jpg; queue/heatmap/YYYY-MM-DD.json {mode, image_en, image_ta, caption, caption_ta, status}.
- Make scenario 8317417 twice: EN {image_url, caption}; TA {image_url, caption, caption_ta, only_ta:"yes"}.
