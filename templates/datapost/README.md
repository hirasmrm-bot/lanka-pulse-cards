# LankaXpress daily 5 PM data post

> **NEW RULE, 30 Dec 2026 (Hiras), overrides everything below about Tamil:** the Tamil page "LankaXpress தமிழ்" is CLOSED. Make ONLY the English picture and post it with ONE run of scenario 8317417: `caption` (English, no hashtags), `caption_si` (Sinhala, same full message), `caption_ta` (Tamil, same full message, then all hashtags once: #LankaXpress #SriLanka + topic tags). Make joins them English, Sinhala, Tamil. No second run, no `only_ta`, no Tamil picture. Limits: English 800, Sinhala 650, Tamil 650 characters. Full rule: project doc claude/lanka-pulse-source-rules.md, section 0, rule 0.


One data post every day at **5:00 PM Sri Lanka time (11:30 UTC)** on the English page (+ Instagram) and the Tamil page.
Approved by Hiras on 11 Dec 2026 (first 3 posts checked; from 15 Dec post automatically).

## What to post
- **Mostly district MAPS** (Hiras: the map "Who goes abroad for work?" is the ideal style). Aim for at least 5 maps a week; bar charts for the rest.
- Topic order: finance and economy first. When those run out: politics (neutral, facts only), sports, entertainment, religion, culture, education. Any topic is fine, always neutral and factual, no opinions.
- Every figure from an official source (Department of Census and Statistics, CBSL, ministries, SLBFE, Election Commission, World Bank/IMF) or two sources that agree. Never guess. If you can't confirm a dataset, skip it and take the next topic.
- Use the latest year available and say the year on the picture.

## Picture rules
- Size 1080x1350 (4:5), saved 2048x2560 JPG. Templates: `datamap.py` (district map) and `datachart.py` (bar chart). Examples: `example-*.json`.
- Logo only at the top. **No source on the picture** (source goes in the caption).
- Pick a colour that fits the topic (money green, gold yellow, silver grey, migration orange, income purple/gold, water blue, farming green, etc.). Change colours every day.
- Tamil picture: everything in Tamil (district names via the `names` map in example-map-ta.json), numbers and technical terms in English.
- Always look at the rendered picture before posting: labels inside districts, nothing cut off, no overlap with the subtitle.
- District names in the map file: Colombo, Gampaha, Kalutara, Kandy, Matale, Nuwara Eliya, Galle, Matara, Hambantota, Jaffna, Kilinochchi, Mannar, Vavuniya, Mullaitivu, Batticaloa, Ampara, Trincomalee, Kurunegala, Puttalam, Anuradhapura, Polonnaruwa, Badulla, Moneragala, Ratnapura, Kegalle.
- Province data: give every district its province value.

## Caption rules
- Simple English, no long dash characters. Hook question first line, 3 to 5 short lines of key facts, end with a question asking people to comment, then `📊 Source: ...`, then hashtags.
- Map posts must include the line `Map: svg-maps (CC BY 4.0)` (licence requirement).
- Tamil caption: friendly Sri Lankan Tamil, same facts, technical words in English.

## Posting (Make scenario 8317417)
English and Tamil pictures are different, so run the scenario **twice**:
1. `image_url` = English picture, `caption` = English caption (no caption_ta) → English page + Instagram.
2. `image_url` = Tamil picture, `caption` = Tamil caption, `caption_ta` = Tamil caption, `only_ta` = "yes" → Tamil page only.
Check both executions succeeded (executions_list) before retrying anything. Check Make operations first (organization 9492884); skip and tell Hiras if fewer than 30 left.

## Files
- Pictures: `cards/YYYY-MM-DD-data-<slug>-en.jpg` and `-ta.jpg`
- Captions and status: `queue/datapost/YYYY-MM-DD.json`
- Topic plan and done list: `queue/datapost/plan.md`
- Idea bank (500 titles, Hiras 11 Dec 2026): `queue/datapost/ideas.md`. When plan.md "Next" has fewer than 15 topics, move titles from ideas.md (finance first, maps preferred) and mark used ones ✅ with the date.
