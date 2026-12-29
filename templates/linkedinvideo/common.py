"""Shared parts of Mohamed Hiras's personal LinkedIn videos (started 29 Dec 2026).

4:5 canvas (1080 x 1350, 30 fps), a colour theme picked per video, the personal brand
(MOHAMED HIRAS (SR.QS), no LankaXpress logo) and the end card. Used by barrace.py,
chart.py and story.py.
"""
import json
import math
import os
import subprocess
import sys

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1350, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')


def _first(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return paths[-1]


F900 = _first(os.path.expanduser('~/.fonts/archivo-900.ttf'), os.path.join(FONTS, 'Inter-Bold.otf'))
F800 = _first(os.path.expanduser('~/.fonts/archivo-800.ttf'), os.path.join(FONTS, 'Inter-Bold.otf'))
INTER = os.path.join(FONTS, 'Inter-Regular.otf')
INTER_SB = os.path.join(FONTS, 'Inter-SemiBold.otf')
INTER_B = os.path.join(FONTS, 'Inter-Bold.otf')
SERIF_I = os.path.join(FONTS, 'CrimsonText-Italic.ttf')
SERIF_SBI = os.path.join(FONTS, 'CrimsonText-SemiBoldItalic.ttf')
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'

# ---- colour themes: pick the one that suits the topic (README has the guide).
# Any key can be overridden per video with "colors": {"accent": "#hex", ...}
THEMES = {
    # contracts, FIDIC, claims, QS knowledge (same feel as the 20 Days 20 Clauses cards)
    'navy':  dict(bg=(10, 24, 48), glow=(230, 57, 70), glow2=(90, 140, 220), accent=(230, 57, 70),
                  accent2=(168, 218, 220), text=(255, 255, 255), muted=(150, 166, 194), panel=(8, 19, 38)),
    # construction costs, materials, steel, cement, tenders
    'steel': dict(bg=(20, 23, 28), glow=(245, 158, 11), glow2=(100, 116, 139), accent=(245, 158, 11),
                  accent2=(148, 163, 184), text=(255, 255, 255), muted=(140, 150, 162), panel=(13, 15, 19)),
    # Saudi Arabia, GCC, Gulf projects and mega projects
    'gulf':  dict(bg=(5, 36, 30), glow=(212, 175, 55), glow2=(16, 120, 90), accent=(212, 175, 55),
                  accent2=(167, 243, 208), text=(255, 255, 255), muted=(140, 182, 166), panel=(4, 27, 22)),
    # Sri Lanka, travel, people, careers abroad
    'ocean': dict(bg=(4, 30, 44), glow=(255, 183, 3), glow2=(33, 158, 188), accent=(255, 183, 3),
                  accent2=(142, 202, 230), text=(255, 255, 255), muted=(130, 170, 190), panel=(3, 22, 33)),
    # money, salaries, economy, gold
    'gold':  dict(bg=(16, 13, 8), glow=(196, 140, 20), glow2=(150, 60, 90), accent=(245, 197, 24),
                  accent2=(244, 114, 182), text=(255, 255, 255), muted=(168, 156, 132), panel=(12, 10, 6)),
    # personal stories, family, life lessons, gratitude
    'warm':  dict(bg=(32, 21, 16), glow=(244, 162, 97), glow2=(190, 90, 70), accent=(244, 162, 97),
                  accent2=(233, 196, 106), text=(255, 250, 244), muted=(196, 168, 146), panel=(24, 15, 11)),
    # calm, clean quote cards (dark text on cream)
    'light': dict(bg=(247, 242, 232), glow=(185, 28, 28), glow2=(30, 64, 140), accent=(185, 28, 28),
                  accent2=(30, 64, 140), text=(28, 36, 50), muted=(110, 114, 124), panel=(255, 255, 255),
                  dark=False),
}


def hexrgb(h):
    if isinstance(h, (list, tuple)):
        return tuple(h)
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load_spec():
    path = sys.argv[1]
    spec = json.load(open(path))
    return path, spec


def theme_of(spec):
    t = dict(THEMES[spec.get('theme', 'navy')])
    t.setdefault('dark', True)
    for k, v in spec.get('colors', {}).items():
        t[k] = hexrgb(v)
    return t


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


_fc = {}


def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]


def text(d, xy, s, path, size, fill, anchor='la', alpha=1.0):
    if alpha <= 0.02 or not s:
        return
    d.text(xy, s, font=font(path, size), fill=tuple(fill[:3]) + (int(255 * min(1.0, alpha)),), anchor=anchor)


def fit_size(s, path, size, maxw, low=14):
    while size > low and font(path, size).getlength(s) > maxw:
        size -= 1
    return size


def wrap(s, path, size, maxw, balance=True):
    """Split text into lines that fit maxw, with lines of similar length (no lonely last word).
    A '\n' in the text forces a new line."""
    lines = _wrap(s, path, size, maxw)
    if not balance or len(lines) < 2:
        return lines
    lo, hi = maxw * 0.4, maxw
    for _ in range(14):
        mid = (lo + hi) / 2
        if len(_wrap(s, path, size, mid)) <= len(lines):
            hi = mid
        else:
            lo = mid
    return _wrap(s, path, size, hi)


def _wrap(s, path, size, maxw):
    out = []
    for para in s.split('\n'):
        line = ''
        for w in para.split():
            t = (line + ' ' + w).strip()
            if font(path, size).getlength(t) <= maxw or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def rrect(c, x, y, w, h, r):
    r = max(0.1, min(r, h / 2, w / 2))
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def rgbf(col, a=1.0):
    return (col[0] / 255, col[1] / 255, col[2] / 255, a)


def make_bg(T):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(*rgbf(T['bg'])[:3]); c.paint()
    k = 1.0 if T['dark'] else 0.35
    g = cairo.RadialGradient(140, 160, 0, 140, 160, 1100)
    g.add_color_stop_rgba(0, *rgbf(T['glow'], 0.30 * k))
    g.add_color_stop_rgba(0.55, *rgbf(T['glow'], 0.10 * k))
    g.add_color_stop_rgba(1, *rgbf(T['glow'], 0))
    c.set_source(g); c.paint()
    g2 = cairo.RadialGradient(1000, 1250, 0, 1000, 1250, 800)
    g2.add_color_stop_rgba(0, *rgbf(T['glow2'], 0.22 * k))
    g2.add_color_stop_rgba(1, *rgbf(T['glow2'], 0))
    c.set_source(g2); c.paint()
    return s


def surface_to_image(s):
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


# ---- personal brand ----------------------------------------------------------
BRAND_NAME = 'MOHAMED HIRAS'
BRAND_TAG = 'SR.QS'
BRAND_ROLE = 'Senior Quantity Surveyor'


def brand_of(spec):
    b = spec.get('brand', {})
    return (b.get('name', BRAND_NAME), b.get('tag', BRAND_TAG), b.get('role', BRAND_ROLE))


def monogram(T, size, letters='MH'):
    im = Image.new('RGBA', (size * 3, size * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, im.width - 1, im.height - 1), fill=T['accent'] + (255,))
    ink = T['bg'] if T['dark'] else (255, 255, 255)
    d.text((im.width // 2, im.height // 2 + size * 0.06), letters, font=font(F900, int(size * 1.25)),
           fill=ink + (255,), anchor='mm')
    return im.resize((size, size), Image.LANCZOS)


def round_photo(path, size, T):
    im = Image.open(path).convert('RGBA')
    s = min(im.size)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2))
    im = im.resize((size * 2, size * 2), Image.LANCZOS)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    im.putalpha(mask)
    ring = Image.new('RGBA', (size * 2 + 24, size * 2 + 24), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, ring.width - 1, ring.height - 1), fill=T['accent'] + (255,))
    ring.paste(im, (12, 12), im)
    return ring.resize((size + 12, size + 12), Image.LANCZOS)


class Brand:
    """Top left name line on every frame, and the end card."""

    def __init__(self, spec, T):
        self.T = T
        self.name, self.tag, self.role = brand_of(spec)
        self.mono = monogram(T, 54)
        self.big = None
        photo = spec.get('photo')
        if photo and os.path.exists(photo):
            self.big = round_photo(photo, 250, T)
        else:
            self.big = monogram(T, 250)
        self.outro_line = spec.get('outro_line', 'for more construction and QS insights')

    def header(self, im, d, alpha=1.0):
        T = self.T
        im.paste(self.mono, (64, 40), self.mono)
        text(d, (132, 49), f'{self.name} ({self.tag})', F900, 27, T['text'], alpha=alpha)
        text(d, (132, 82), self.role, INTER_SB, 20, T['muted'], alpha=alpha)

    def outro(self, bg_img, k, source=None):
        """k = frame number inside the end card."""
        T = self.T
        im = bg_img.copy()
        d = ImageDraw.Draw(im, 'RGBA')
        u = ease_out(k / 18)
        y = int(300 + (1 - u) * 50)
        im.paste(self.big, ((W - self.big.width) // 2, y), self.big)
        y2 = y + self.big.height + 60
        text(d, (W // 2, y2), self.name, F900, 72, T['text'], anchor='mm', alpha=u)
        text(d, (W // 2, y2 + 62), f'{self.role} ({self.tag})', INTER_SB, 30, T['muted'], anchor='mm', alpha=u)
        c = T['accent']
        d.rounded_rectangle((W // 2 - 230, y2 + 120, W // 2 + 230, y2 + 196), radius=38, fill=c + (int(255 * u),))
        ink = T['bg'] if T['dark'] else (255, 255, 255)
        text(d, (W // 2, y2 + 158), 'Follow for more', F900, 38, ink, anchor='mm', alpha=u)
        text(d, (W // 2, y2 + 246), self.outro_line, INTER_SB, 28, T['text'], anchor='mm', alpha=u)
        if source:
            text(d, (W // 2, H - 70), source, INTER, fit_size(source, INTER, 22, 960), T['muted'], anchor='mm', alpha=u)
        return im


# ---- note boxes --------------------------------------------------------------
def callout(c, d_later, T, x1, y, w, lines, alpha, kicker=None, size=29):
    """Draw the box now on the cairo context; return a function that writes the text on the image."""
    if alpha <= 0:
        return None
    lh = int(size * 1.3)
    hgt = 34 + lh * len(lines) + (40 if kicker else 0)
    x = x1 - w
    rrect(c, x, y, w, hgt, 18)
    c.set_source_rgba(*rgbf(T['panel'], 0.93 * alpha)); c.fill_preserve()
    c.set_source_rgba(*rgbf(T['accent'], alpha)); c.set_line_width(3); c.stroke()

    def write(d):
        ty = y + 22
        if kicker:
            text(d, (x + 26, ty), kicker, F900, 23, T['accent'], alpha=alpha); ty += 40
        for ln in lines:
            sz = fit_size(ln, INTER_B, size, w - 48)
            text(d, (x + 26, ty), ln, INTER_B, sz, T['text'], alpha=alpha); ty += lh
    return write


# ---- number formats (same kinds as the LankaXpress videos) ----------------------
def big(v, units):
    for th, div, suf, dec in units:
        if abs(v) >= th:
            return f'{v / div:,.{dec}f}{suf}'
    th, div, suf, dec = units[-1]
    return f'{v / div:,.{dec}f}{suf}'


def make_fmt(F):
    k = F.get('kind', 'plain')
    pre, suf = F.get('prefix', ''), F.get('suffix', '')
    dec = F.get('decimals', 1 if k in ('count', 'pct') else 0)

    def fmt(v):
        if k == 'usd_bn':
            if v >= 1000: return f'${v / 1000:.2f}T'
            if v >= 10: return f'${v:,.0f}B'
            if v >= 1: return f'${v:.1f}B'
            return f'${v * 1000:,.0f}M'
        if k == 'usd_mn':
            if v >= 1000: return f'${v / 1000:,.1f}B'
            return f'${v:,.0f}M'
        if k == 'count':
            return pre + big(v, [(1e9, 1e9, 'B', dec), (1e6, 1e6, 'M', dec), (1e3, 1e3, 'K', dec), (0, 1, '', 0)]) + suf
        if k == 'pct':
            return f'{v:.{dec}f}%'
        return f'{pre}{v:,.{dec}f}{suf}'

    def grid(t):
        if k == 'usd_bn':
            return f'${t / 1000:g}T' if t >= 1000 else f'${t:g}B'
        if k == 'usd_mn':
            return f'${t / 1000:g}B' if t >= 1000 else f'${t:g}M'
        if k == 'pct':
            return f'{t:g}%'
        if k == 'count':
            return pre + big(t, [(1e9, 1e9, 'B', 0), (1e6, 1e6, 'M', 0), (1e3, 1e3, 'K', 0), (0, 1, '', 0)]).replace('.0', '') + suf
        return f'{pre}{t:,g}{suf}'
    return fmt, grid


def nice_step(span, n=4.0):
    raw = span / n
    if raw <= 0:
        return 1
    e = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if m * e >= raw:
            return m * e
    return 10 * e


def title_block(d, T, spec, pill=None, y=118):
    """Kicker, two title lines and the year pill. Returns the y below the block."""
    t1, t2 = spec.get('title1', ''), spec.get('title2', '')
    size = min(fit_size(t1, F900, 64, 950), fit_size(t2, F900, 64, 950 - (0 if not pill else 0)), 64)
    text(d, (66, y), spec.get('kicker', ''), F900, 23, T['accent'])
    text(d, (64, y + 32), t1, F900, size, T['text'])
    text(d, (64, y + 32 + size + 6), t2, F900, size, T['accent'])
    if pill:
        t2w = font(F900, size).getlength(t2)
        pw = font(F900, 27).getlength(pill) + 40
        px = 64 + t2w + 22
        py = y + 32 + size + 6 + size * 0.12
        if px + pw <= 1030:
            d.rounded_rectangle((px, py, px + pw, py + 48), radius=24, fill=T['accent2'] + (255,))
            text(d, (px + pw / 2, py + 25), pill, F900, 27, T['bg'] if T['dark'] else (255, 255, 255), anchor='mm')
    return y + 32 + 2 * size + 6


# ---- output ---------------------------------------------------------------------
def run(frame, total, outdir, argv):
    mode = argv[2]
    if mode == 'stills':
        for a in argv[3:]:
            frame(int(a)).save(os.path.join(outdir, f'still_{a}.png'))
        print('frames total', total, f'({total / FPS:.1f} s)')
        return
    out = argv[3]
    tmp = out[:-4] + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for f in range(total):
        p.stdin.write(frame(f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
        print('ok', out, round(total / FPS, 1), 's')
    else:
        print('ffmpeg failed')


def sheet(paths, out, cols=3, w=360):
    """Small contact sheet of stills, to look at several frames in one image."""
    ims = [Image.open(p) for p in paths]
    h = int(w * H / W)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * rows), (0, 0, 0))
    for i, im in enumerate(ims):
        S.paste(im.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
    S.save(out)
