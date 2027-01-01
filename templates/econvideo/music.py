"""Original background music for the X copy of an economy race video (Hiras, 30 Dec 2026).
Made entirely in code, so it is our own and safe to post anywhere.

Usage: python3 music.py IN.mp4 OUT.mp4 SEED [STYLE]
  SEED  = the day number. It picks the style (if STYLE is not given), key, tempo and pattern.
  STYLE = one of: pop, piano, cinematic, lofi, electro, marimba, guitar, ambient
  MUSIC_LUFS (env, optional) = loudness, default -16. Use -19 for mild, soft music
  (Hiras, 1 Jan 2027: "put a mild music"). Mild styles: piano, lofi, ambient, guitar, marimba.
Hiras asked for clearly different music for different videos: the style rotates with the
day number (8 styles), and key/tempo/chords also change, so no two days sound the same.
"""
import sys, subprocess, json, random, os, tempfile, wave
import numpy as np
from scipy.signal import lfilter, butter

SR = 44100
STYLES = ['pop', 'piano', 'cinematic', 'lofi', 'electro', 'marimba', 'guitar', 'ambient']


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def lp(x, fc):
    b, a = butter(2, min(0.99, fc / (SR / 2)), 'low')
    return lfilter(b, a, x)


def hp(x, fc):
    b, a = butter(2, min(0.99, fc / (SR / 2)), 'high')
    return lfilter(b, a, x)


class Mix:
    def __init__(self, dur):
        self.N = int(dur * SR)
        self.buf = np.zeros((self.N, 2))

    def add(self, sig, start, pan=0.0, gain=1.0):
        s = int(start * SR)
        if s >= self.N or s < 0:
            return
        e = min(self.N, s + len(sig))
        seg = sig[:e - s] * gain
        self.buf[s:e, 0] += seg * np.sqrt((1 - pan) / 2) * 1.414
        self.buf[s:e, 1] += seg * np.sqrt((1 + pan) / 2) * 1.414


def tvec(sec):
    return np.arange(int(sec * SR)) / SR


# ---------- instruments ----------
def sine_pad(notes, sec, gain=0.05):
    t = tvec(sec)
    s = sum(np.sin(2 * np.pi * hz(m) * t) + np.sin(2 * np.pi * hz(m) * 1.004 * t) for m in notes)
    a = min(0.5, sec / 3)
    e = np.minimum(1, np.minimum(t / a, (sec - t) / a))
    return s * e * gain


def string_pad(notes, sec, gain=0.03):
    t = tvec(sec)
    s = np.zeros_like(t)
    for m in notes:
        for det in (0.997, 1.0, 1.003):
            ph = (hz(m) * det * t) % 1.0
            s += 2 * ph - 1                      # saw
    s = lp(s, 1800)
    a = min(0.8, sec / 3)
    e = np.minimum(1, np.minimum(t / a, (sec - t) / a))
    return s * e * gain


def piano(m, sec=1.6, gain=0.16):
    t = tvec(sec)
    f = hz(m)
    s = sum((1 / k ** 1.4) * np.sin(2 * np.pi * f * k * 1.0005 ** k * t) * np.exp(-t * (1.8 + k * 0.9)) for k in range(1, 7))
    s *= np.minimum(1, t / 0.004)
    return s * gain


def pluck(m, sec=0.45, gain=0.09):
    t = tvec(sec)
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 9) * gain


def marimba(m, sec=0.6, gain=0.14):
    t = tvec(sec)
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 25)) * gain


_GC = {}


def guitar(m, sec=1.2, gain=0.12):
    """Karplus-Strong plucked string (cached per note)"""
    if (m, sec) in _GC:
        return _GC[(m, sec)] * gain
    f = hz(m)
    p = max(2, int(SR / f))
    n = int(sec * SR)
    buf = np.random.default_rng(int(m * 7)).uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    _GC[(m, sec)] = lp(out, 3500)
    return _GC[(m, sec)] * gain


def synth(m, sec=0.22, gain=0.06):
    t = tvec(sec)
    ph = (hz(m) * t) % 1.0
    sq = np.where(ph < 0.5, 1.0, -1.0)
    return lp(sq, 2600) * np.exp(-t * 6) * gain


def bass(m, sec, gain=0.22, soft=False):
    t = tvec(sec)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + (0.15 if soft else 0.3) * np.sin(4 * np.pi * f * t)
    return s * np.exp(-t * 2.0) * np.minimum(1, t / 0.01) * gain


def kick(gain=0.35, big=False):
    t = tvec(0.45 if big else 0.25)
    f = (90 if big else 110) * np.exp(-t * (18 if big else 30)) + (40 if big else 45)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (6 if big else 12)) * gain


def snare(seed, gain=0.06, clap=False):
    nz = np.random.default_rng(seed).standard_normal(int(0.2 * SR))
    t = np.arange(len(nz)) / SR
    s = hp(nz, 1500 if clap else 800) * np.exp(-t * (30 if clap else 22))
    return s * gain


def hat(seed, gain=0.025, open_=False):
    nz = np.random.default_rng(seed).standard_normal(int((0.2 if open_ else 0.05) * SR))
    t = np.arange(len(nz)) / SR
    return hp(nz, 7000) * np.exp(-t * (18 if open_ else 80)) * gain


def tom(gain=0.3):
    t = tvec(0.6)
    f = 70 * np.exp(-t * 6) + 55
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * gain


def crash(seed, gain=0.05):
    nz = np.random.default_rng(seed).standard_normal(int(2.0 * SR))
    t = np.arange(len(nz)) / SR
    return hp(nz, 4000) * np.exp(-t * 2.2) * gain


# ---------- song ----------
def chord_of(root, deg, minor_degs):
    base = 48 + root + deg
    third = 3 if deg in minor_degs else 4
    return [base, base + third, base + 7]


def make_song(dur, seed, style):
    rnd = random.Random(seed * 31 + STYLES.index(style))
    mx = Mix(dur)
    root = rnd.choice([0, 2, 3, 5, 7, -2, -4])
    major = [[0, 7, 9, 5], [9, 5, 0, 7], [0, 9, 5, 7], [5, 0, 7, 9], [0, 5, 9, 7]]
    minor_p = [[9, 5, 0, 7], [9, 7, 5, 7], [9, 2, 7, 0]]
    prog = rnd.choice(minor_p if style in ('cinematic', 'ambient') else major)
    mdeg = {9, 2, 4}
    bpm = {'pop': (96, 110), 'piano': (72, 84), 'cinematic': (80, 92), 'lofi': (78, 88),
           'electro': (116, 124), 'marimba': (100, 112), 'guitar': (88, 100), 'ambient': (64, 72)}[style]
    bpm = rnd.randint(*bpm)
    beat = 60 / bpm
    bar = 4 * beat
    nb = int(dur / bar) + 1
    swing = 0.06 if style == 'lofi' else 0.0
    arp_pat = rnd.choice([[0, 1, 2, 1, 0, 1, 2, 1], [0, 2, 1, 2, 0, 2, 1, 2], [0, 1, 2, 3, 2, 1, 2, 3]])
    for b in range(nb):
        T = b * bar
        ch = chord_of(root, prog[b % 4], mdeg)
        full = ch + [ch[0] + 12]
        if style in ('pop', 'marimba', 'guitar'):
            mx.add(sine_pad(ch, bar, 0.035), T)
        if style in ('cinematic', 'ambient'):
            mx.add(string_pad(ch + [ch[0] - 12], bar, 0.028 if style == 'cinematic' else 0.022), T)
        if style == 'lofi':
            mx.add(lp(sine_pad(ch, bar, 0.05), 1200), T)
        if style == 'electro':
            mx.add(string_pad(ch, bar, 0.015), T)

        # bass
        if style in ('pop', 'marimba', 'guitar', 'lofi'):
            for k in (0, 2):
                mx.add(bass(ch[0] - 12, beat * 1.6, 0.2, soft=style == 'lofi'), T + k * beat)
        elif style == 'electro':
            for k in range(8):
                if k % 2 == 1:
                    mx.add(bass(ch[0] - 12, beat * 0.45, 0.2), T + k * beat / 2)
        elif style == 'cinematic':
            mx.add(bass(ch[0] - 24, bar, 0.3, soft=True), T)
        elif style == 'piano':
            mx.add(piano(ch[0] - 12, bar, 0.14), T)

        # melody / arp
        if b >= 1 or style in ('piano', 'ambient'):
            if style == 'pop':
                for i, p in enumerate(arp_pat):
                    mx.add(pluck(full[p] + 12), T + i * beat / 2, -0.35 if i % 2 else 0.35)
            elif style == 'piano':
                for i, p in enumerate(arp_pat):
                    mx.add(piano(full[p] + 12, 1.4, 0.11), T + i * beat / 2, -0.2 if i % 2 else 0.2)
            elif style == 'marimba':
                for i, p in enumerate(arp_pat):
                    if rnd.random() < 0.85:
                        mx.add(marimba(full[p] + 12), T + i * beat / 2, -0.3 if i % 2 else 0.3)
            elif style == 'guitar':
                strum = [0, 1, 2, 3]
                for k in (0, 1.5, 2, 3):
                    for j, p in enumerate(strum):
                        mx.add(guitar(full[p] + 12, 1.2, 0.07), T + k * beat + j * 0.018, -0.2)
            elif style == 'electro':
                for i in range(16):
                    p = arp_pat[i % 8]
                    mx.add(synth(full[p] + 12 + (12 if i % 4 == 3 else 0)), T + i * beat / 4, 0.25 if i % 2 else -0.25)
            elif style == 'lofi':
                for i, p in enumerate([0, None, 1, None, 2, 1, None, 0]):
                    if p is not None:
                        d = (beat / 2) * i + (swing if i % 2 else 0)
                        mx.add(lp(piano(full[p] + 12, 1.0, 0.09), 2000), T + d, 0.15)
            elif style == 'cinematic':
                if b % 2 == 0:
                    for j, p in enumerate([2, 1, 0]):
                        mx.add(piano(full[p] + 24, 2.0, 0.07), T + j * beat, 0.2)
            elif style == 'ambient':
                for j in range(2):
                    mx.add(piano(full[rnd.randint(0, 3)] + 24, 3.0, 0.06), T + j * 2 * beat, rnd.uniform(-0.4, 0.4))

        # drums
        if style == 'pop' and b >= 2:
            for k in range(4):
                mx.add(kick() if k in (0, 2) else snare(seed * 100 + b * 4 + k), T + k * beat)
                mx.add(hat(b * 8 + k), T + k * beat + beat / 2, 0.3)
        elif style == 'marimba' and b >= 2:
            for k in range(4):
                if k in (0, 2):
                    mx.add(kick(0.25), T + k * beat)
                mx.add(snare(b * 4 + k, 0.03, clap=True), T + k * beat + beat / 2) if k == 3 else None
                mx.add(hat(b * 8 + k, 0.02), T + k * beat + beat / 2, 0.3)
        elif style == 'guitar' and b >= 2:
            for k in range(4):
                if k in (0, 2):
                    mx.add(kick(0.22), T + k * beat)
                else:
                    mx.add(snare(b * 4 + k, 0.035), T + k * beat)
        elif style == 'lofi' and b >= 1:
            for k in range(4):
                if k in (0, 2):
                    mx.add(lp(kick(0.3), 900), T + k * beat + (0.03 if k == 2 else 0))
                else:
                    mx.add(lp(snare(b * 4 + k, 0.05), 3000), T + k * beat)
                mx.add(hat(b * 8 + k, 0.015), T + k * beat + beat / 2 + swing, 0.3)
        elif style == 'electro' and b >= 1:
            for k in range(4):
                mx.add(kick(0.33), T + k * beat)
                if k in (1, 3):
                    mx.add(snare(b * 4 + k, 0.06, clap=True), T + k * beat)
                mx.add(hat(b * 8 + k, 0.03, open_=True), T + k * beat + beat / 2, 0.3)
        elif style == 'cinematic' and b >= 1:
            mx.add(kick(0.35, big=True), T)
            mx.add(tom(0.25), T + 2 * beat)
            mx.add(tom(0.18), T + 3 * beat + beat / 2)
            if b % 4 == 0:
                mx.add(crash(b, 0.04), T)

    out = mx.buf
    if style == 'lofi':                       # vinyl crackle
        nz = np.random.default_rng(seed).standard_normal(mx.N)
        cr = (np.abs(nz) > 3.3) * nz * 0.02
        out[:, 0] += lp(cr, 6000)
        out[:, 1] += lp(cr, 6000)
    return out


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    style = sys.argv[4] if len(sys.argv) > 4 else STYLES[seed % len(STYLES)]
    dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', inp],
                                          capture_output=True, text=True).stdout)['format']['duration'])
    mix = make_song(dur, seed, style)
    fi, fo = int(1.0 * SR), int(2.5 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix /= max(1e-9, np.abs(mix).max())
    mix *= 0.7
    wav = tempfile.mktemp(suffix='.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', f"loudnorm=I={os.environ.get('MUSIC_LUFS', '-16')}:TP=-1.5:LRA=11", '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', outp])
    os.remove(wav)
    print('ok' if r.returncode == 0 else 'ffmpeg failed', outp, f'{dur:.1f}s', style)


if __name__ == '__main__':
    main()
