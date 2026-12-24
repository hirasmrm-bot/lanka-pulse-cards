"""LankaXpress economy bar race video (approved style, 18 Dec 2026).

Usage:
  python3 render.py spec.json stills 40 300 900   -> still_<frame>.png next to spec.json
  python3 render.py spec.json video out.mp4

spec.json keys (see README.md):
  kicker, title1, title2, years: [first, last], fmt, items, data, top (default 10),
  hook: [line, line], moments: [{year, kicker, lines}], did_you_know: [lines],
  source, end_note, highlight: [ids], grid_unit (optional number), outro_line
  layout (optional): callout_x1, callout_y, callout_w, dyk_x1, dyk_y, dyk_w, year_size, bar_scale (e.g. 0.62 for shorter bars)
    (move the boxes and shrink the year when short bars put value labels under them)
"""
import json, sys, math, os, subprocess
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
F800 = os.path.expanduser('~/.fonts/archivo-800.ttf')
F900 = os.path.expanduser('~/.fonts/archivo-900.ttf')
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'

SPEC_PATH = sys.argv[1]
OUTDIR = os.path.dirname(os.path.abspath(SPEC_PATH))
S = json.load(open(SPEC_PATH))
Y0, Y1 = S['years']
YEARS = list(range(Y0, Y1 + 1))
ITEMS = S['items']            # id -> {name, flag (ISO2) | emoji | initials, color}
DATA = S['data']              # id -> {year: value}
TOP = S.get('top', 10)
FMT = S.get('fmt', {'kind': 'usd_bn'})
HL = set(S.get('highlight', []))

PALETTE = ['#F5C518', '#E5484D', '#F9A8D4', '#F7923A', '#A78BFA', '#2DD4BF', '#A3E635', '#4ADE80',
           '#E879F9', '#D97757', '#D6B98C', '#FF8F6B', '#CBD5E1', '#FDA4AF', '#FCD34D', '#86EFAC',
           '#F0ABFC', '#FDBA74', '#C4B5FD', '#5EEAD4']
for i, k in enumerate(ITEMS):
    ITEMS[k].setdefault('color', PALETTE[i % len(PALETTE)])

YEL = (245, 197, 24)
ROSE = (232, 90, 138)
CREAM = (255, 244, 214)

# ---- timing: 1 minute video (Hiras, 20 Dec 2026: slower than the first 42 s version).
# 2 s intro, race about 50.7 s whatever the number of years (pauses 1.5 s on each moment),
# 4.3 s end hold with the Did you know box, 3 s outro. Spec keys can override:
# intro_seconds, race_seconds, hold_seconds, end_seconds, outro_seconds
N_INTRO = round(S.get('intro_seconds', 2.0) * FPS)
HOLD = round(S.get('hold_seconds', 1.5) * FPS)   # pause on a moment year
MOMENT_YEARS = sorted({int(m['year']) for m in S.get('moments', [])})
nseg = len(YEARS) - 1
SEG = max(12, min(120, round((S.get('race_seconds', 50.7) - HOLD / FPS * len(MOMENT_YEARS)) * FPS / max(1, nseg))))
TL = []                       # per race frame: (year_a, u) with u in [0,1]
for i in range(nseg):
    a = Y0 + i
    for j in range(SEG):
        TL.append((a, (j + 1) / SEG))
    if a + 1 in MOMENT_YEARS:
        TL += [(a, 1.0)] * HOLD
MOMENT_FRAME = {}
for idx, (a, u) in enumerate(TL):
    if u == 1.0 and a + 1 in MOMENT_YEARS and a + 1 not in MOMENT_FRAME:
        MOMENT_FRAME[a + 1] = N_INTRO + idx
N_RACE = len(TL)
N_END = round(S.get('end_seconds', 4.3) * FPS)
N_OUT = round(S.get('outro_seconds', 3) * FPS)
XF = 15
TOTAL = N_INTRO + N_RACE + N_END + N_OUT
END0 = N_INTRO + N_RACE


X_RANK, X_FLAG, X_BAR = 34, 78, 168
BAR_L = 640
CHART_TOP = 530
PITCH = min(120, 940 // max(1, min(TOP, len(ITEMS))))
BAR_DY, BAR_H = 38, 46


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def smooth(u):
    return u * u * (3 - 2 * u)


def ease_out(u):
    return 1 - (1 - u) ** 3


def val(k, y):
    v = DATA.get(k, {}).get(str(y))
    return float(v) if v is not None else 0.0


def year_state(f):
    if f < N_INTRO:
        g = ease_out(min(1.0, f / 24))
        return float(Y0), {k: val(k, Y0) for k in ITEMS}, g
    if f < END0:
        a, u = TL[f - N_INTRO]
        b = a + 1
        u2 = 0.45 * u + 0.55 * smooth(u)
        return a + u2, {c: val(c, a) + (val(c, b) - val(c, a)) * u2 for c in ITEMS}, 1.0
    return float(Y1), {k: val(k, Y1) for k in ITEMS}, 1.0


POS = []
pos = None
for f in range(TOTAL):
    yf, vals, g = year_state(f)
    order = sorted(ITEMS, key=lambda c: -vals[c])
    target = {c: i for i, c in enumerate(order)}
    if pos is None:
        pos = {c: float(target[c]) for c in ITEMS}
    else:
        for c in ITEMS:
            pos[c] += (target[c] - pos[c]) * 0.2
            if abs(target[c] - pos[c]) < 0.02:
                pos[c] = float(target[c])
    POS.append((dict(pos), target))

_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def emoji_img(s, box=(72, 54)):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (220, 170), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), s, font=f, embedded_color=True)
    bb = im.getbbox()
    im = im.crop(bb) if bb else im
    im.thumbnail(box, Image.LANCZOS)
    out = Image.new('RGBA', box, (0, 0, 0, 0))
    out.paste(im, ((box[0] - im.width) // 2, (box[1] - im.height) // 2), im)
    return out


def flag_img(iso2):
    s = ''.join(chr(0x1F1E6 + ord(c) - 65) for c in iso2.upper())
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (220, 170), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), s, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((72, 54), Image.LANCZOS)


def badge_img(text, color):
    im = Image.new('RGBA', (72 * 3, 54 * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=36, fill=hexrgb(color) + (255,))
    d.text((im.width // 2, im.height // 2 + 4), text[:3].upper(), font=font(F900, 70), fill=(20, 17, 11), anchor='mm')
    return im.resize((72, 54), Image.LANCZOS)


ICONS = {}
for k, it in ITEMS.items():
    if it.get('flag'):
        ICONS[k] = flag_img(it['flag'])
    elif it.get('emoji'):
        ICONS[k] = emoji_img(it['emoji'])
    else:
        ICONS[k] = badge_img(it.get('initials') or it['name'][:2], it['color'])

LOGO = Image.open(f'{REPO}/brand/video/lankaxpress-full-white.png').convert('RGBA')
LOGO = LOGO.resize((int(LOGO.width * 66 / LOGO.height), 66), Image.LANCZOS)
ICON = Image.open(f'{REPO}/brand/video/lankaxpress-icon.png').convert('RGBA').resize((330, 330), Image.LANCZOS)
WORD = Image.open(f'{REPO}/brand/video/lankaxpress-wordmark-white.png').convert('RGBA')
WORD = WORD.resize((640, int(WORD.height * 640 / WORD.width)), Image.LANCZOS)


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(14 / 255, 12 / 255, 8 / 255); c.paint()
    g = cairo.RadialGradient(120, 200, 0, 120, 200, 1300)
    g.add_color_stop_rgba(0, 0.42, 0.30, 0.04, 0.55)
    g.add_color_stop_rgba(0.55, 0.20, 0.14, 0.03, 0.25)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    g2 = cairo.RadialGradient(1000, 1800, 0, 1000, 1800, 900)
    g2.add_color_stop_rgba(0, 0.55, 0.18, 0.30, 0.18)
    g2.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g2); c.paint()
    return s


BG = make_bg()


def rrect(c, x, y, w, h, r):
    r = min(r, h / 2, w / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def big(v, units):
    """units: list of (threshold, divisor, suffix, decimals) from big to small"""
    for th, div, suf, dec in units:
        if abs(v) >= th:
            return f'{v / div:,.{dec}f}{suf}'
    th, div, suf, dec = units[-1]
    return f'{v / div:,.{dec}f}{suf}'


def fmt(v):
    k = FMT.get('kind', 'usd_bn')
    pre, suf = FMT.get('prefix', ''), FMT.get('suffix', '')
    if k == 'usd_bn':      # value in US$ billions
        if v >= 1000: return f'${v / 1000:.2f}T'
        if v >= 10: return f'${v:,.0f}B'
        if v >= 1: return f'${v:.1f}B'
        return f'${v * 1000:,.0f}M'
    if k == 'usd_mn':      # value in US$ millions
        if v >= 1000: return f'${v / 1000:,.1f}B'
        return f'${v:,.0f}M'
    if k == 'usd':         # plain dollars, e.g. per person or a price
        d = FMT.get('decimals', 0)
        return f'${v:,.{d}f}'
    if k == 'count':       # people, tonnes, cars ... with K / M / B
        d = FMT.get('decimals', 1)
        return pre + big(v, [(1e9, 1e9, 'B', d), (1e6, 1e6, 'M', d), (1e3, 1e3, 'K', d), (0, 1, '', 0)]) + suf
    if k == 'pct':
        return f"{v:.{FMT.get('decimals', 1)}f}%"
    d = FMT.get('decimals', 0)
    return f'{pre}{v:,.{d}f}{suf}'


def grid_label(t):
    k = FMT.get('kind', 'usd_bn')
    if k == 'usd_bn':
        return f'${t / 1000:g}T' if t >= 1000 else f'${t:g}B'
    if k == 'usd_mn':
        return f'${t / 1000:g}B' if t >= 1000 else f'${t:g}M'
    if k == 'usd':
        return f'${t / 1000:g}K' if t >= 1000 else f'${t:g}'
    if k == 'pct':
        return f'{t:g}%'
    if k == 'count':
        return big(t, [(1e9, 1e9, 'B', 0), (1e6, 1e6, 'M', 0), (1e3, 1e3, 'K', 0), (0, 1, '', 0)]).replace('.0', '')
    if k == 'plain':       # plain numbers get thousands commas, e.g. 20,000
        return f"{FMT.get('prefix', '')}{t:,g}"
    return f'{t:g}'


def nice_step(maxv):
    raw = maxv / 4.0
    if raw <= 0:
        return 1
    e = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if m * e >= raw:
            return m * e
    return 10 * e


# grid step chosen per year from the leader's value, so lines stay readable
STEP_BY_YEAR = {y: nice_step(max([val(k, y) for k in ITEMS] + [1e-9])) for y in YEARS}


def text(d, xy, s, path, size, fill, anchor='la', alpha=1.0, bg=(20, 17, 11)):
    if alpha <= 0.02:
        return
    col = tuple(int(fill[i] * alpha + bg[i] * (1 - alpha)) for i in range(3))
    d.text(xy, s, font=font(path, size), fill=col, anchor=anchor)


def fit_size(s, path, size, maxw):
    while size > 16 and font(path, size).getlength(s) > maxw:
        size -= 1
    return size


def callout(c, x1, y, w, lines, alpha, kicker=None):
    if alpha <= 0:
        return None
    hgt = 34 + 38 * len(lines) + (40 if kicker else 0)
    x = x1 - w
    rrect(c, x, y, w, hgt, 18)
    c.set_source_rgba(0.09, 0.08, 0.06, 0.92 * alpha); c.fill_preserve()
    c.set_source_rgba(YEL[0] / 255, YEL[1] / 255, YEL[2] / 255, alpha); c.set_line_width(3); c.stroke()
    return (x, y, w, lines, kicker, alpha)


def draw_callout_text(d, info):
    if not info:
        return
    x, y, w, lines, kicker, alpha = info
    ty = y + 22
    if kicker:
        text(d, (x + 26, ty), kicker, F900, 24, ROSE, alpha=alpha); ty += 40
    for ln in lines:
        sz = fit_size(ln, F800, 30, w - 48)
        text(d, (x + 26, ty), ln, F800, sz, (255, 255, 255), alpha=alpha); ty += 38


MOMENTS = []
if S.get('hook'):
    MOMENTS.append((2, 62, None, S['hook']))
for m in S.get('moments', []):
    f0 = MOMENT_FRAME.get(int(m['year']))
    if f0 is None:
        continue
    MOMENTS.append((f0 - 6, f0 + HOLD + 8, m.get('kicker', str(m['year'])), m['lines']))

# optional per video layout (when the leader is far ahead, short bars put labels under the boxes and the year)
LAY = S.get('layout', {})
BAR_L = int(BAR_L * LAY.get('bar_scale', 1.0))   # shorter bars leave room for the note boxes

T1, T2 = S['title1'], S['title2']
T_SIZE = min(fit_size(T1, F900, 82, 960), 82)
PILL = S.get('pill', f'{Y0} to {Y1}')


def chart_frame(f):
    yf, vals, grow = year_state(f)
    pos, target = POS[f]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    maxv = max(max(vals.values()), 1e-9)
    scale = BAR_L / maxv
    yr = int(yf + 0.5)
    step = S.get('grid_unit') or STEP_BY_YEAR[min(max(yr, Y0), Y1)]
    nrows = min(TOP, sum(1 for k in ITEMS if vals[k] > 0) or TOP)

    ticks = []
    t = step
    while X_BAR + t * scale <= X_BAR + BAR_L + 10 and len(ticks) < 12:
        ticks.append(t); t += step
    for t in ticks:
        x = X_BAR + t * scale
        c.move_to(x + 0.5, CHART_TOP - 8); c.line_to(x + 0.5, CHART_TOP + PITCH * nrows - 6)
        c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(2); c.stroke()

    rows = []
    for k in sorted(ITEMS, key=lambda k: -pos[k]):
        p = pos[k]
        if p >= TOP or vals[k] <= 0:
            continue
        a = max(0.0, min(1.0, TOP - p)) if p > TOP - 1 else 1.0
        y0 = CHART_TOP + p * PITCH
        bl = max(6.0, vals[k] * scale * grow)
        r, g, b = hexrgb(ITEMS[k]['color'])
        rrect(c, X_BAR, y0 + BAR_DY, bl, BAR_H, 10)
        gr = cairo.LinearGradient(X_BAR, 0, X_BAR + bl, 0)
        gr.add_color_stop_rgba(0, r / 255 * 0.62, g / 255 * 0.62, b / 255 * 0.62, a)
        gr.add_color_stop_rgba(1, r / 255, g / 255, b / 255, a)
        c.set_source(gr); c.fill()
        if k in HL:
            rrect(c, X_BAR - 4, y0 + BAR_DY - 4, bl + 8, BAR_H + 8, 13)
            c.set_source_rgba(1, 1, 1, 0.9 * a); c.set_line_width(3); c.stroke()
        elif target[k] == 0 and f >= END0 and not HL:
            ga = min(1.0, (f - END0) / 12)
            rrect(c, X_BAR - 4, y0 + BAR_DY - 4, bl + 8, BAR_H + 8, 13)
            c.set_source_rgba(1, 1, 1, 0.85 * ga); c.set_line_width(3); c.stroke()
        rows.append((k, p, a, y0, bl))

    prog = (yf - Y0) / max(1, Y1 - Y0)
    tx0, tx1, ty = 80, 900, 1566
    c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(tx0, ty); c.line_to(tx1, ty); c.set_source_rgba(1, 1, 1, 0.15); c.stroke()
    c.move_to(tx0, ty); c.line_to(tx0 + (tx1 - tx0) * prog, ty); c.set_source_rgb(*[v / 255 for v in YEL]); c.stroke()
    c.arc(tx0 + (tx1 - tx0) * prog, ty, 13, 0, 2 * math.pi); c.set_source_rgb(*[v / 255 for v in YEL]); c.fill()

    t2w = font(F900, T_SIZE).getlength(T2)
    pill_w = font(F900, 32).getlength(PILL) + 48
    pill_x = 66 + t2w + 28
    if pill_x + pill_w > 1040:
        pill_x = None
    else:
        rrect(c, pill_x, 370, pill_w, 62, 31)
        c.set_source_rgb(*[v / 255 for v in ROSE]); c.fill()

    infos = []
    for (f0, f1, kick, lines) in MOMENTS:
        if f0 <= f <= f1:
            a = min(1.0, (f - f0) / 8, (f1 - f) / 8)
            infos.append(callout(c, LAY.get('callout_x1', 930), LAY.get('callout_y', 1150), LAY.get('callout_w', 470), lines, a, kick))
    if f >= END0 and S.get('did_you_know'):
        a = min(1.0, (f - END0 - 10) / 10)
        if a > 0:
            infos.append(callout(c, LAY.get('dyk_x1', 940), LAY.get('dyk_y', 1030), LAY.get('dyk_w', 520), S['did_you_know'], a, 'DID YOU KNOW?'))

    im = Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    im.paste(LOGO, (66, 118), LOGO)
    text(d, (70, 222), S.get('kicker', ''), F900, 26, YEL)
    text(d, (66, 258), T1, F900, T_SIZE, (255, 255, 255))
    text(d, (66, 348), T2, F900, T_SIZE, YEL)
    if pill_x is not None:
        text(d, (pill_x + pill_w / 2, 401), PILL, F900, 32, (255, 255, 255), anchor='mm')

    for t in ticks:
        x = X_BAR + t * scale
        text(d, (x, CHART_TOP - 14), grid_label(t), F800, 22, (150, 140, 120), anchor='md')

    for (k, p, a, y0, bl) in rows:
        rank = target[k] + 1
        text(d, (X_RANK + 14, y0 + BAR_DY + BAR_H / 2), str(rank), F900, 28, (170, 160, 140), anchor='mm', alpha=a)
        fl = ICONS[k]
        if a < 1:
            fl = fl.copy(); fl.putalpha(fl.getchannel('A').point(lambda v: int(v * a)))
        im.paste(fl, (X_FLAG, int(y0 + BAR_DY + BAR_H / 2 - 27)), fl)
        nm = ITEMS[k]['name']
        ncol = YEL if k in HL else (255, 255, 255)
        text(d, (X_BAR + 2, y0 + 2), nm, F800, fit_size(nm, F800, 29, 560), ncol, alpha=a)
        vcol = YEL if rank == 1 else CREAM
        text(d, (X_BAR + bl + 14, y0 + BAR_DY + BAR_H / 2), fmt(vals[k] * grow), F900, 31, vcol, anchor='lm', alpha=a)

    text(d, (930, 1468), str(min(max(yr, Y0), Y1)), F900, LAY.get('year_size', 176), YEL, anchor='rs', alpha=0.95)
    text(d, (80, 1598), str(Y0), F800, 24, (150, 140, 120))
    text(d, (900, 1598), str(Y1), F800, 24, (150, 140, 120), anchor='ra')
    src = S['source']
    if f >= END0 and S.get('end_note'):
        src += '  (' + S['end_note'] + ')'
    text(d, (80, 1650), src, F800, fit_size(src, F800, 22, 920), (135, 126, 108))
    for info in infos:
        draw_callout_text(d, info)
    return im


def outro_frame(f):
    k = f - (END0 + N_END)
    im = Image.frombuffer('RGBA', (W, H), bytes(BG.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    u = ease_out(min(1.0, k / 18))
    y = int(470 + (1 - u) * 60)
    im.paste(ICON, ((W - ICON.width) // 2, y), ICON)
    im.paste(WORD, ((W - WORD.width) // 2, y + 370), WORD)
    text(d, (W // 2, y + 560), 'Follow LankaXpress', F900, 56, YEL, anchor='mm')
    text(d, (W // 2, y + 632), S.get('outro_line', 'for more economy videos'), F800, 40, (255, 255, 255), anchor='mm')
    text(d, (W // 2, y + 760), S['source'], F800, fit_size(S['source'], F800, 24, 960), (150, 140, 120), anchor='mm')
    if k < XF:
        im = Image.blend(LAST, im, smooth(k / XF))
    return im


LAST = None


def frame(f):
    global LAST
    if f < END0 + N_END:
        return chart_frame(f)
    if LAST is None:
        LAST = chart_frame(END0 + N_END - 1)
    return outro_frame(f)


if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'stills':
        for a in sys.argv[3:]:
            frame(int(a)).save(os.path.join(OUTDIR, f'still_{a}.png'))
        print('frames total', TOTAL, 'end of race', END0, 'per year', SEG)
    else:
        out = sys.argv[3]
        tmp = out[:-4] + '.part.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for f in range(TOTAL):
            p.stdin.write(frame(f).tobytes())
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, out)
            print('ok', out, round(TOTAL / FPS, 1), 's')
        else:
            print('ffmpeg failed')
