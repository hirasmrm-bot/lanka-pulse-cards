# LankaXpress TOP 10 · General Knowledge · daily 8:30 PM Sri Lanka time

> **NEW RULE, 30 Dec 2026 (Hiras), overrides everything below about Tamil:** the Tamil page "LankaXpress தமிழ்" is CLOSED. Make ONLY the English picture and post it with ONE run of scenario 8317417: `caption` (English, no hashtags), `caption_si` (Sinhala, same full message), `caption_ta` (Tamil, same full message, then all hashtags once: #LankaXpress #SriLanka + topic tags). Make joins them English, Sinhala, Tamil. No second run, no `only_ta`, no Tamil picture. Limits: English 800, Sinhala 650, Tamil 650 characters. Full rule: project doc claude/lanka-pulse-source-rules.md, section 0, rule 0.


Approved by Hiras 12 Dec 2026. English picture + caption to English page and Instagram; Tamil picture + Tamil caption to the Tamil page.

## Picture (python3 top10.py spec.json out.jpg; see example-en.json / example-ta.json)
- 1080x1350 (4:5) saved 2048x2560. Logo top left. NO category tag, NO post number, NO unit line on the picture (Hiras 12 Dec).
- Every row shows its value WITH the unit, e.g. "7,179 km²", "Rs. 1.2 tn", "1,250 m", "45 %" (Hiras 12 Dec). Rows without numbers: put a short fact in "sub" and leave display "" and value null.
- Top 3 rank badges gold/silver/bronze. Bars only when the rows have numbers.
- "Did you know?" box with one surprising true fact. Footer "New Top 10 every day at 8:30 PM".
- Colour per topic group: geography green, money/banking gold, sport blue, history brown, world purple, nature teal, culture/religion maroon, science navy. Change colours so two days in a row never look the same.
- Tamil picture: all Tamil (title, names, fact, footer "தினமும் இரவு 8:30 மணிக்கு புதிய Top 10"); numbers and technical terms in English.
- LOOK at both pictures; nothing cut off (shorten names, lower "nfs"/"ts" if needed).

## Caption
- First line: just the title with one emoji, e.g. "Largest countries in the world 🌍". Do NOT write "🏆 LankaXpress TOP 10 #NNN:" in the caption (Hiras, 15 Dec 2026). Then the hook question, e.g. "Which country is the biggest? 🤔". The 10 items as a numbered list with values. 💡 fact. No extra "Note:" lines. Question asking for comments. "📊 Source: ...". "New Top 10 every day at 8:30 PM. Follow LankaXpress so you don't miss it!" Hashtags #LankaXpress #Top10 #SriLanka #GeneralKnowledge + 1 topic tag.
- Tamil caption: friendly Sri Lankan Tamil, same facts, same start (title first, no "TOP 10 #NNN"); hashtags #LankaXpress #Top10 #SriLanka #LankaXpressTamil #பொதுஅறிவு.
- No dash characters (– or —). Accuracy first: official source or two agreeing reliable sources; never guess. Neutral on politics, religion and ethnicity.

## Posting: Make scenario 8317417 twice (like the 5 PM data post)
1) {"image_url": EN link, "caption": EN caption} 2) {"image_url": TA link, "caption": TA caption, "caption_ta": TA caption, "only_ta": "yes"}
Files: cards/YYYY-MM-DD-top10-NNN-<slug>-en.jpg / -ta.jpg; queue/top10/YYYY-MM-DD.json; plan.md (Last day used, Last post number, Done, Skipped).
