# How far from the top? (Hiras, approved 1 Jan 2027)

Every 2nd Friday from 8 Jan 2027 (8 Jan, 22 Jan, 5 Feb ...), 5 posts, Saudi time:
Gold 1:00 PM, Silver 1:05, Bitcoin 1:10, Ethereum 1:15, BNB 1:20. English page + Instagram via Make 8317417
(caption, caption_si, caption_ta). X copies are made by the mirror task automatically.

1. Fresh prices: write the UTC time into data/prices/request.txt, commit and push. This starts the GitHub
   Action "Fetch prices" (templates/ath/fetch_prices.py): gold/silver from Yahoo Finance futures (Stooq blocked),
   crypto from CoinGecko. Wait until data/prices/latest.json has fetched_at from the last 30 minutes and errors is [].
2. python3 templates/ath/build.py YYYY-MM-DD  -> cards/YYYY-MM-DD-ath-<key>.jpg + queue/ath/YYYY-MM-DD.json
3. Look at every card. Check 2 numbers against a second source (web search) before posting. Never post a guessed number.
Picture: square, US$ only, all-time high + date, today + date, % below the high, 1-year chart, one colour per asset, no coin logos.
Caption (English, Sinhala, Tamil; first line starts with the high, e.g. "🪙 Gold all-time high: $5,586 (29 Jan 2026)").
New high (less than 0.5% below): "🚀 New all-time high today!"
