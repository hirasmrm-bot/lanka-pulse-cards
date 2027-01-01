# Catch-up videos for Instagram and X (Hiras, 1 Jan 2027)
18 videos that went to Facebook before the X and Instagram copies started. One a day at 10:30 AM Sri Lanka time, 2 to 19 Jan 2027, on both Instagram (Reel) and X, through Buffer.
plan.json: date, key, title, video_url, x (Sinhala, Tamil, English), instagram (English, Sinhala, Tamil), status (ready, needs_video, posted), x_post_id, ig_post_id.
Never post these on Facebook: they are already there.
race-001 (World's largest economies) has no spec in the repo; it must be rebuilt as videos/catchup/race-day001.mp4, then set status to ready.

Music (Hiras, 1 Jan 2027): mild only. Race videos use piano, lofi, guitar, ambient or marimba from music.py, then ffmpeg -af volume=-5dB (about -21 LUFS). Do the same for race-001 (piano). Voice videos have the music about 15 dB under the voice.
