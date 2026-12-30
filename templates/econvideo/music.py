"""Original background music for the X copy of an economy race video (Hiras, 30 Dec 2026).
Made entirely in code, so it is our own and safe to post anywhere.
Usage: python3 music.py IN.mp4 OUT.mp4 [seed]
Seed (e.g. the day number) changes key, tempo and pattern so each day sounds a little different."""
import sys, subprocess, json, numpy as np, random, os, tempfile
SR = 44100
inp, out = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rnd = random.Random(seed)
dur = float(json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',inp],capture_output=True,text=True).stdout)['format']['duration'])
N = int(dur * SR)
bpm = rnd.choice([96, 100, 104, 108])
beat = 60 / bpm
root = rnd.choice([0, 2, 3, 5, 7, -2])          # key shift in semitones from C
progs = [[0, 7, 9, 5], [9, 5, 0, 7], [0, 9, 5, 7], [5, 0, 7, 9]]
prog = rnd.choice(progs)                          # degrees as semitones: C G Am F etc.
minor = {9}                                       # A is minor
def hz(n): return 440 * 2 ** ((n - 69) / 12)
t = np.arange(N) / SR
mix = np.zeros((N, 2))
def add(sig, start, pan=0.0, gain=1.0):
    s = int(start * SR); e = min(N, s + len(sig))
    if s >= N: return
    seg = sig[:e - s] * gain
    mix[s:e, 0] += seg * (1 - pan) ** 0.5 * 0.7071 * 1.414 / 1.414
    mix[s:e, 1] += seg * (1 + pan) ** 0.5 * 0.7071 * 1.414 / 1.414
def env(n, a, r):
    e = np.ones(n); a = int(a * SR); r = int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
bar = 4 * beat
nbars = int(dur / bar) + 1
for b in range(nbars):
    deg = prog[b % 4]; base = 48 + root + deg
    third = 3 if deg in minor else 4
    chord = [base, base + third, base + 7, base + 12]
    # warm pad
    n = int(bar * SR); tt = np.arange(n) / SR
    pad = sum(np.sin(2*np.pi*hz(m)*tt) * 0.5 + np.sin(2*np.pi*hz(m)*1.003*tt) * 0.5 for m in chord[:3])
    pad *= env(n, 0.4, 0.4) * 0.05
    add(pad, b * bar, 0.0)
    # bass on beats 1 and 3
    for k in (0, 2):
        m = base - 12; nn = int(beat * 1.6 * SR); tb = np.arange(nn) / SR
        bs = (np.sin(2*np.pi*hz(m)*tb) + 0.3*np.sin(4*np.pi*hz(m)*tb)) * np.exp(-tb * 2.2) * 0.22
        add(bs, b * bar + k * beat)
    # pluck arpeggio in eighths (from bar 2 on)
    if b >= 1:
        pat = [0, 1, 2, 3, 2, 1, 2, 3] if seed % 2 else [0, 2, 1, 3, 2, 3, 1, 2]
        for i, p in enumerate(pat):
            m = chord[p] + 12; nn = int(0.45 * SR); tp = np.arange(nn) / SR
            pl = (np.sin(2*np.pi*hz(m)*tp) + 0.35*np.sin(4*np.pi*hz(m)*tp) + 0.12*np.sin(6*np.pi*hz(m)*tp)) * np.exp(-tp * 9) * 0.09
            add(pl, b * bar + i * beat / 2, -0.35 if i % 2 else 0.35)
    # soft drums from bar 2
    if b >= 2:
        for k in range(4):
            nk = int(0.25 * SR); tk = np.arange(nk) / SR
            if k in (0, 2):
                f = 110 * np.exp(-tk * 30) + 45
                kick = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-tk * 12) * 0.35
                add(kick, b * bar + k * beat)
            else:
                nz = np.random.default_rng(seed*100+b*4+k).standard_normal(int(0.18*SR))
                sn = np.diff(nz, prepend=0) * np.exp(-np.arange(len(nz))/SR * 22) * 0.05
                add(sn, b * bar + k * beat)
            hh = np.diff(np.random.default_rng(b*8+k).standard_normal(int(0.05*SR)), prepend=0)
            hh *= np.exp(-np.arange(len(hh))/SR*80) * 0.025
            add(hh, b * bar + k * beat + beat / 2, 0.3)
# fades and level
fi, fo = int(1.0 * SR), int(2.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= max(1e-9, np.abs(mix).max()); mix *= 0.7
wav = tempfile.mktemp(suffix='.wav')
import wave
with wave.open(wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
r = subprocess.run(['ffmpeg','-y','-loglevel','error','-i',inp,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy',
                    '-af','loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out])
os.remove(wav)
print('ok' if r.returncode == 0 else 'ffmpeg failed', out, f'{dur:.1f}s', bpm, 'bpm')
