# LankaXpress daily economy video (bar chart race)

> **CAPTION RULE, 30 Dec 2026 08:46 Riyadh (Hiras, in the economy video chat). This replaces the trilingual rule he set at 08:40 the same day, for the economy video only, and overrides the caption steps below and the words "English and Tamil" or "both captions" in the scheduled message:** give ONLY English. No Tamil and no Sinhala captions. Per video Hiras gets: the Facebook caption (English, as in step 6, with source line and hashtags #LankaXpress #SriLanka + 2 or 3 topic tags) and the YouTube title, description and tags. The Tamil page is closed; Sunday stats use the English page only. Save in captions.md as "## Facebook caption (English)" plus the YouTube sections. (Picture posts in templates/datapost, heatmap and top10 keep their own trilingual rule unless Hiras changes it.)


Approved by Hiras on 18 Dec 2026. One video a day from `plan.json` (100 topics, 50 world and 50 Sri Lanka and South Asia, in posting order).
Claude makes the video and sends it to Hiras with an English caption (Facebook) and the YouTube title, description and tags. Hiras uploads it himself (the Make free plan posts pictures only).
Upload time (decided 18 Dec 2026 from the page's own numbers): 7:00 PM Sri Lanka time (4:30 PM Riyadh), Facebook Reels, Instagram Reels and YouTube Shorts. Hiras can schedule the Reel in Meta Business Suite in the morning.
Posting dates: Day 1 was posted on 18 Dec 2026, so Day N is posted on 17 Dec 2026 + N days (Day 2 on 19 Dec, Day 3 on 20 Dec).
When value labels run under the note boxes (bars of similar length), set `layout.bar_scale` (e.g. 0.62) and a smaller `year_size` (e.g. 140), as Day 7 does.
YouTube (Hiras asked 28 Dec 2026): with every video also give (1) a YouTube title under 100 characters ending in #Shorts, (2) a YouTube description: the English caption, then one line "New economy video every day at 7 PM Sri Lanka time. Subscribe for more!", then the hashtags plus #Shorts, and (3) YouTube tags: 12 to 18 comma separated tags, under 500 characters in total. Save all three in captions.md.
Early runs: a scheduled run can fire early or twice. Each `progress.json` entry has `post_date` (17 Dec 2026 + N days). If the video for today's post date (or a later one) is already made, do not make another; just tell Hiras it is ready and schedule the next run. Day 4 was re-cut to 50 s on 21 Dec at Hiras's request (same content); other days stay 1 minute unless he asks.

## Files
- `render.py` draws the video from a `spec.json` (style approved: dark warm background, LankaXpress logo, yellow and rose, flags, big yellow year, timeline, pop up notes, "Did you know?" box, outro).
  Length: 1 minute (Hiras, 20 Dec 2026, from Day 3: the first 42 s version was too fast). 2 s intro, race about 50.7 s with a 1.5 s pause on each moment, 4.3 s "Did you know?" hold, 3 s outro. These are the render.py defaults, so a normal spec needs no timing keys.
  Optional spec `layout` (box positions, year size) for races where the leader is far ahead and short bars put value labels under the boxes (see Day 3).
- `data.py` turns IMF DataMapper or World Bank API JSON into the `items` and `data` parts of a spec.
- `plan.json` the 100 topics in order (`data`: Ready, Check or Done) plus 20 `reserve` topics.
- `progress.json` which days are made and the next day.
- `videos/dayNNN/spec.json` and `videos/dayNNN/captions.md` for each video made (Day 2 is the example to copy).
- `setup.sh` run once per session (packages and fonts).

## Daily steps
1. `sh setup.sh`. Read `progress.json` (`next_day`) and that day's entry in `plan.json`.
2. Get the data. The shell has no internet, so fetch with the Firecrawl scrape tool (`formats: ["rawHtml"]`, `_save_result_to_file: true`) and pass the saved file to `data.py`:
   - IMF DataMapper: `https://www.imf.org/external/datamapper/api/v1/<INDICATOR>`. NGDPD (GDP, US$ billions), NGDPDPC (GDP per person, US$), PPPGDP (GDP PPP, billions), GGXWDG_NGDP (government debt, % of GDP), PCPIPCH (inflation %), NGDP_RPCH (growth %), LP (population, millions). Example: `python3 data.py imf saved.json NGDPD 1980 2026 SOUTH_ASIA > part.json`.
   - World Bank: `https://api.worldbank.org/v2/country/all/indicator/<CODE>?format=json&per_page=20000&date=1990:2025`. BX.TRF.PWKR.CD.DT (remittances received), BM.TRF.PWKR.CD.DT (sent), FI.RES.TOTL.CD (reserves incl. gold), ST.INT.ARVL (tourist arrivals), ST.INT.RCPT.CD (tourism receipts), SP.POP.TOTL, BX.KLT.DINV.CD.WD (FDI), TX.VAL.MRCH.CD.WT (goods exports), TM.VAL.MRCH.CD.WT (imports), BX.GSR.NFSV.CD (services exports), IT.NET.USER.ZS, IT.CEL.SETS, SP.DYN.LE00.IN, EG.ELC.ACCS.ZS, SL.UEM.TOTL.ZS, DT.DOD.DECT.CD, BX.TRF.PWKR.DT.GD.ZS. Use `python3 data.py wb saved.json 1990 2025 ALL 1e-9` for US$ billions.
   - Crops, energy, metals: FAOSTAT, Energy Institute, USGS, OICA, worldsteel. Our World in Data publishes the same FAO and Energy Institute series as CSV (`https://ourworldindata.org/grapher/<chart>.csv`); credit as "FAO via Our World in Data" or "Energy Institute via Our World in Data".
   - Sri Lanka series: CBSL Economic and Social Statistics, SLTDA annual reports, SLBFE annual reports, UN Comtrade.
   - Rankings of companies and people (Forbes, Interbrand, Fortune): build the yearly top 10 from the official yearly lists; check two sources.
3. Accuracy first (Hiras's rule): never guess a number. Check 3 values against a second source. Leave out a country with many missing years and say so in the caption. Shorten the year range if early years are thin. If a "Check" topic cannot be confirmed, swap in the first unused `reserve` topic, record it in `progress.json` (`swaps`) and tell Hiras in one line.
4. Write `videos/dayNNN/spec.json` (copy Day 2):
   - `kicker` (yellow caps, what and unit), `title1` (white line), `title2` (yellow line, short), `years`, `fmt` (`usd_bn`, `usd_mn`, `usd`, `count` with `suffix` like " t" or " people", `pct`, or `plain` with `prefix`, `suffix`, `decimals`).
   - `items`: id -> `name` (short, e.g. USA, UK), `flag` (ISO2) for countries, or `emoji` for products, or `initials` for companies and people. Never use photos of people or company logos.
   - `highlight: ["LKA"]` when Sri Lanka is in the race. `top` defaults to 10.
   - `hook`: 2 short lines (a question). `moments`: 2 or 3 `{year, kicker, lines}` for real turning points (one country passes another, a record, a crash), checked against the data. The race pauses 1.2 s on each.
   - A year moves in 4 s at most, so a race with about 10 years runs short of 1 minute: raise `hold_seconds` and `end_seconds` in the spec (Day 4 uses 2.5 and 6.5). `plain` numbers get commas on the grid (20,000).
   - `did_you_know`: 3 short lines, a true fact, ideally a Sri Lanka comparison. `source` and `end_note` (for example "2026 = IMF projection").
5. `python3 render.py videos/dayNNN/spec.json stills <frames>` and LOOK at 4 frames (start, a moment, last year, outro): nothing cut off, numbers right. Then `python3 render.py videos/dayNNN/spec.json video "/home/claude/Day NNN <Title>.mp4"` (1 minute, 1080x1920).
6. Captions (no dash characters anywhere; very simple English):
   - English: title with one emoji; 2 to 3 short lines with the story and real numbers; the "Did you know" fact; "Which country surprised you the most? Tell us in the comments 👇"; "📊 Source: ... (site). <projection note>"; hashtags #LankaXpress #SriLanka + 2 or 3 topic tags.
7. Save the English caption and the YouTube parts in `videos/dayNNN/captions.md`. Send Hiras the video file (SendUserFile, status proactive) and one message with "Post today at 7:00 PM Sri Lanka time (4:30 PM Riyadh)", the YouTube title, description and tags, and the English Facebook caption. No Tamil, no Sinhala.
7b. X (Twitter), from 1 Jan 2027 (Hiras, 30 Dec 2026): the X copy gets our own background music (Facebook copy stays silent, Hiras adds trending music there). Run `python3 music.py "/home/claude/Day NNN <Title>.mp4" videos/YYYY-MM-DD-dayNNN.mp4 NNN` from templates/econvideo and pass a 4th argument STYLE that suits the topic (Hiras, 30 Dec 2026: "use the correct sound in a correct video"): growth, records, rankings rising = pop, electro or marimba; falls, crises, debt = cinematic or ambient; calm comparisons and explainers = piano, lofi or guitar. Never the same style two days in a row (note the style in progress.json as "music") with the output path at the repo root (`../../videos/...`), YYYY-MM-DD = the post date (17 Dec 2026 + N days). Commit and push it with the other files. The hourly task "LankaXpress – Mirror Facebook posts to X" finds it there after Hiras posts on Facebook and puts it on X (Sinhala, Tamil, English text). Hiras does not post to X himself. Keep it under 100 MB and 2 min 20 s.
8. Update `progress.json` (add the day, `next_day` + 1), commit `videos/dayNNN/` and `progress.json`, `git pull --rebase`, push.
9. On Sundays only: if the Composio Facebook tools are connected, compare the views of the last 7 videos on the English page (1397967303405291; the Tamil page is closed) and tell Hiras in 2 or 3 lines how they did and whether the upload time should change.
