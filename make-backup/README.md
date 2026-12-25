# Make backup (25 Dec 2026)
Module configs of the two live scenarios, for rebuilding them in a second Make account (hiraslinkedin@gmail.com) if the main account runs out of credits.
- 8317417 "Post to Facebook": router with 4 routes (EN photo + Instagram, TA photo, EN text, TA text); filters and interface are in scenario_get output (inputs image_url, caption, caption_ta, only_ta, publish_date). Needs new Facebook Pages connection (both pages) and Instagram connection in the new account; page ids 1397967303405291 (EN), 1477827788748623 (TA), IG 17841479832232925.
- 8317484 "CSE live data": 4 CSE API calls + data store records latest, daily-YYYY-MM-DD, trades-latest. Needs a new data store with fields aspi, snp, market_summary, fetched_at (all text).
After rebuilding: update scenario ids / data store id in scheduled task prompts and READMEs.

Status: backup Make account created by Hiras on 25 Dec 2026 (Google sign-in, hiraslinkedin@gmail.com). Empty for now. To switch: Hiras reconnects Claude's Make connector with that login, then rebuild from these files.
