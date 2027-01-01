# LankaXpress self-promotion (Hiras, 1 Jan 2027)
10 designs (English + Sinhala + Tamil on the picture), files cards/promo/promo-01.jpg ... promo-10.jpg (python3 templates/promo/promo.py all cards/promo).
One post a day from 2 Jan 2027 on the English Facebook page + Instagram (Make 8317417) and X (mirror task).
Caption: hashtags only: "#LankaXpress #SriLanka #SriLankaEconomy #Finance #CSE #GoldRate" (caption only, no caption_si / caption_ta).
Time (Sri Lanka): day n = days since 2027-01-02 (n = 0 on 2 Jan). Hour = 8 + (n mod 13), so 8:00 AM, 9:00 AM ... 8:00 PM, then back to 8:00 AM.
Design = promo-((n mod 10) + 1).


## APPROVED 1 Jan 2027 (replaces "hashtags only")
Hiras approved: short text in all 3 languages + a follow line in every language, worded per platform
(Facebook page / Instagram / X), and the LANGUAGE ORDER ROTATES DAILY (yesterday's last language comes first).
Only these self-ad posts rotate; all other posts keep their normal order.

- Texts: promos.json fields cap_emoji, cap_en, cap_si, cap_ta, cap_tags.
- `python3 templates/promo/caption.py YYYY-MM-DD` prints the day's plan: design, slot_hour_sl, order,
  image_url, facebook text, instagram text, x_thread (list, fits 280 each).
- Day n = days since 2027-01-02. Design = n%10+1. Slot = 8 + n%13 o'clock Sri Lanka (8 AM ... 8 PM, then 8 AM).
- Order: n%3 = 0 Sinhala, Tamil, English; 1 English, Sinhala, Tamil; 2 Tamil, English, Sinhala.
- Runs every day until Hiras says stop.
- Facebook: Composio FACEBOOK photo post (page 1397967303405291). Instagram + X: Buffer.
  The mirror task skips these posts (ids in queue/promo/*.json and queue/x/state.json done + ig_done).
