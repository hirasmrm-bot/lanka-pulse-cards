# LinkedIn videos for Mohamed Hiras (personal account)

Started 29 Dec 2026. This kit is for Hiras's **personal LinkedIn**, not for LankaXpress. No
LankaXpress logo, name or page links in these videos or posts unless he asks.

## Who the videos are for
- Hiras: Senior Quantity Surveyor (contractor side), 8+ years, based in Riyadh, Saudi Arabia.
  Works on FIDIC contracts, façade and cladding projects, cost planning, variations, claims.
  From Sri Lanka, studying towards MRICS. Name on screen: **MOHAMED HIRAS (SR.QS)**.
- Audience: QS and construction professionals, engineers, project managers, recruiters, in
  the Gulf and Sri Lanka. They watch on phones, often without sound, so every word is on screen.

## The three video types (all 4:5, 1080 x 1350, 30 fps, H.264 mp4)
| Type | File | Use it for |
|---|---|---|
| Bar chart race | `barrace.py` | Rankings that change over years: construction output by country, GDP, cement production, tourists, remittances |
| Animated chart | `chart.py` (`"style": "line"` or `"bars"`) | One to four numbers over time: steel or cement prices, Saudi construction spending, inflation, salaries |
| Story or quote | `story.py` | Lessons, tips, career stories, FIDIC clause points, quotes, short lists |

Length depends on the idea: charts 20 to 40 s, bar races 30 to 45 s, story videos 25 to 60 s.
The first 2 seconds must say what the video is about (title on screen, or a hook box).

## Colour themes (pick the one that suits the topic)
| Theme | Look | Good for |
|---|---|---|
| `navy` | navy and red | FIDIC, contracts, claims, QS knowledge (same feel as his "20 Days 20 Clauses" cards) |
| `steel` | charcoal and orange | construction costs, materials, steel, cement, tenders |
| `gulf` | deep green and gold | Saudi Arabia, GCC, Gulf projects |
| `ocean` | deep blue and yellow | Sri Lanka, travel, careers abroad |
| `gold` | black and gold | money, salaries, economy, gold |
| `warm` | brown and orange | personal stories, life lessons, family, gratitude |
| `light` | cream with dark text | calm quote cards, clean tips |

Any colour can be changed per video: `"colors": {"accent": "#E63946", "accent2": "#A8DADC"}`
(keys: bg, glow, glow2, accent, accent2, text, muted, panel).

## Setup (once per session)
1. Attach the repo with push access: `add_repo` owner `hirasmrm-bot`, repo `lanka-pulse-cards`,
   then clone to `/home/claude/lanka-pulse-cards` (or `git pull --rebase origin main` if it is there).
2. `sh /home/claude/lanka-pulse-cards/templates/econvideo/setup.sh` (Archivo fonts, cairocffi).
   Inter and Crimson Text are in `fonts/` here.
3. Work in `templates/linkedinvideo/`. Commands:
   ```
   python3 barrace.py videos/NNN-slug/spec.json stills 30 400 900     # writes still_N.png next to the spec
   python3 chart.py   videos/NNN-slug/spec.json video "/home/claude/LinkedIn NNN Title.mp4"
   python3 story.py   videos/NNN-slug/spec.json stills 0             # prints scene timing
   python3 -c "from common import sheet; sheet([...pngs...], '/home/claude/sheet.png', cols=3)"
   ```
   `stills` also prints the total frames and the moment frames, so you can pick frames to check.

## How every video is made
1. **Hiras gives an idea in the chat.**
2. **Ask your doubts first** (he wants this every time). Use AskUserQuestion, at most 4 short
   questions, only what you really need: the main message, which data or which of his own
   experiences, the years, who it is for, any colour wish. Skip questions the idea already answers.
3. **Choose the type and theme** (tables above). Say in one line which you chose.
4. **Get the facts right.**
   - Public numbers only, from official sources first (IMF, World Bank, GASTAT, SAMA, Saudi
     ministries, CBSL, DCS, SLTDA, RICS, FIDIC). Never guess or post a number you could not confirm.
   - Check at least 3 numbers against a second source and write the checks in `captions.md`.
   - FIDIC: say which book and edition (1999 and 2017 clause numbers and days differ) and check
     the clause text.
   - Personal stories: use only what Hiras told you. Never invent his experiences, years,
     employers, people or quotes. A famous quote must have a confirmed author, otherwise leave it out.
5. **Write `videos/NNN-slug/spec.json`** (NNN = `next` in `log.json`). Start from an example
   in `examples/`.
6. **Look before rendering:** make stills at the busiest moments (start, each moment box, the end
   box, the end card), put them in one sheet and look at it. Fix overlaps with the `layout` keys.
7. **Render**, then pull 2 or 3 frames from the finished mp4 with ffmpeg to check it.
8. **Deliver in the chat:** send the mp4 with SendUserFile, plus a cover image (the best still,
   saved as PNG, for LinkedIn's custom thumbnail), then in the reply: the post text, the first
   comment, and the best time to post.
9. **Save:** `captions.md` (post text, first comment, data notes and checks), add the video to
   `log.json`, commit as "LankaXpress Bot" <hirasmrm-bot@users.noreply.github.com>,
   `git pull --rebase origin main`, `git -c push.negotiate=true push origin HEAD:main`.

## Spec keys
Shared: `theme`, `colors`, `kicker` (small line above the title), `title1`, `title2`, `pill`
(small label next to title2, e.g. "2015 to 2025"), `source`, `end_note`, `outro_line` (line on
the end card under "Follow for more", e.g. "for more QS and contract tips"), `outro_seconds`,
`photo` (path to Hiras's own photo for the end card, only if he sends one), `brand`
(`{"name", "tag", "role"}`, default MOHAMED HIRAS, SR.QS, Senior Quantity Surveyor).

**barrace.py** (same keys as the LankaXpress videos in `templates/econvideo`): `years` [y0, y1],
`fmt` {kind: usd_bn | usd_mn | count | pct | plain, decimals, prefix, suffix}, `items`
{id: {name, flag ISO2 | emoji | initials, color}}, `data` {id: {"year": value}}, `top` (default 10),
`highlight` [ids], `hook` [2 lines], `moments` [{year, kicker, lines}], `did_you_know` [lines],
timing `intro_seconds` 1.5, `race_seconds` 30, `hold_seconds` 1.5, `end_seconds` 4,
`layout` {callout_x1 1010, callout_y 700, callout_w 400, dyk_x1, dyk_y, dyk_w, year_size 118, bar_scale}.
A missing value counts as 0. When one bar is far ahead, short bars put labels under the boxes:
move the boxes with `callout_y` or use `bar_scale` 0.6.

**chart.py**: `style` line | bars, `x` [labels], `series` [{name, color, values}] (line: up to 4,
bars: the first only), `fmt`, `y_min` (0, a number, or "auto"), `y_max`, `hook`, `moments`
[{x, kicker, lines}], `did_you_know`, `dyk_kicker`, `draw_seconds` 20, `hold_seconds`,
`end_seconds`, `layout` {callout_x1 590, callout_y, callout_w 420, dyk_x1, dyk_y, dyk_w}. The note
boxes sit top left of the plot by default (good for rising lines); move them for falling lines.

**story.py**: `kicker` (shown top right on every scene) and `scenes`, each with optional
`seconds` and `emoji`:
`title` {kicker, title, sub} · `point` {num "01", head, body} · `quote` {text, by} ·
`stat` {value, label, note} · `list` {head, items, shown one by one} · `text` {head, body}.
Keep each scene to one idea and about 25 words; 4 to 7 scenes is a good video.

## LinkedIn post text (give it with every video)
- The first 2 lines are the hook: LinkedIn shows about 200 characters before "see more".
- Very simple English, short lines with white space, 120 to 220 words.
- Say what it means for the reader (QS, contractors, Sri Lankans in the Gulf), and when it fits,
  one line from Hiras's own work experience that he gave you.
- End with one question to start comments.
- 3 to 5 hashtags at the end, e.g. #QuantitySurveying #Construction #FIDIC #SaudiArabia #SriLanka.
- Sources: name them in the post; put links in a **first comment** (posts with links get less reach).
- Best time to post (start here, then adjust from his results): Sunday to Thursday, 8:00 to
  10:00 AM Riyadh time, which reaches the Gulf work morning and Sri Lanka before lunch.

## Rules (from Hiras)
- Accuracy first. Never post unconfirmed numbers.
- No politics, religion or war topics.
- No photos of other people and no company logos (use flags, emoji or initials). His own photo
  only when he sends it.
- Nothing from his job without his clear OK: no employer, client or project names, contract
  values, payment figures or internal documents. Public data only.
- Very simple English. No dash characters ("–" or "—") anywhere in the video or the post.
- Hiras uploads the videos himself. Never post for him.
- Ask him your doubts before you start, and give your best quality.

## Prompt to start a new chat
```
I want you to make videos for my personal LinkedIn account (not for LankaXpress).

Setup: attach my GitHub repo hirasmrm-bot/lanka-pulse-cards with push access (add_repo),
clone it to /home/claude/lanka-pulse-cards, run templates/econvideo/setup.sh, then read
templates/linkedinvideo/README.md and follow it exactly. It has the video kit (bar chart race,
animated line or bar chart, story or quote video, all 4:5 with my name MOHAMED HIRAS (SR.QS)),
the colour themes, my rules and the LinkedIn post format.

Every time I give you an idea:
1. Ask me your doubts first (short questions with choices).
2. Choose the video type and a colour theme that suits the topic.
3. Use only confirmed public data or what I tell you about my own experience. Check numbers
   with a second source.
4. Look at the stills before the final render, then make the video.
5. Give me here in this chat: the video file, a cover image, the LinkedIn post text,
   the first comment with sources, and the best time to post.
6. Save everything in the repo and push.

My first idea: [write your idea here]
```

## Log
`log.json` lists every video (number, date, title, type, theme, folder) and `next`. Examples
in `examples/` are layout tests, not posts.
