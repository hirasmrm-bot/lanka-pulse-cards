"""Bar chart race for Mohamed Hiras's LinkedIn, 4:5 (1080 x 1350).

Same idea and spec keys as templates/econvideo/render.py (LankaXpress), with the personal
brand and a colour theme.   python3 barrace.py spec.json stills 40 500 ...
                            python3 barrace.py spec.json video "out.mp4"
Spec keys: theme, colors, kicker, title1, title2, pill, years [y0, y1], fmt, items
{id: {name, flag ISO2 | emoji | initials, color}}, data {id: {year: value}}, top (default 10),
highlight [ids], hook [lines], moments [{year, kicker, lines}], did_you_know [lines], source,
end_note, outro_line, timing (intro_seconds 1.5, race_seconds 30, hold_seconds 1.5,
end_seconds 4, outro_seconds 3), layout (callout_x1, callout_y, callout_w, dyk_x1, dyk_y,
dyk_w, year_size, bar_scale).
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from common import (FPS, F800, F900, INTER_B, INTER_SB, EMOJI, W, H, Brand, callout, cairo, ease_out, fit_size,
                    hexrgb, load_spec, make_bg, make_fmt, nice_step, rgbf, rrect, run, smooth, surface_to_image,
                    text, theme_of, title_block, font)

SPEC_PATH, S = load_spec()
OUTDIR = os.path.dirname(os.path.abspath(SPEC_PATH))
T = theme_of(S)
Y0, Y1 = S['years']
YEARS = list(range(Y0, Y1 + 1))
ITEMS = S['items']
DATA = S['data']
TOP = S.get('top', 10)
HL = set(S.get('highlight', []))
fmt, grid_label = make_fmt(S.get('fmt', {'kind': 'plain'}))
PALETTE = ['#F59E0B', '#60A5FA', '#F87171', '#4ADE80', '#A78BFA', '#2DD4BF', '#F472B6', '#FACC15', '#FB923C',
           '#93C5FD', '#C4B5FD', '#86EFAC', '#FDA4AF', '#67E8F9', '#FDE68A', '#D97757']
for i, k in enumerate(ITEMS):
    ITEMS[k].setdefault('color', PALETTE[i % len(PALETTE)])

# ---- timing: LinkedIn videos are shorter; the length depends on the idea (spec keys override)
N_INTRO = round(S.get('intro_seconds', 1.5) * FPS)
HOLD = round(S.get('hold_seconds', 1.5) * FPS)
MOMENT_YEARS = sorted({int(m['year']) for m in S.get('moments', [])})
nseg = len(YEARS) - 1
SEG = max(12, min(120, round((S.get('race_seconds', 30) - HOLD / FPS * len(MOMENT_YEARS)) * FPS / max(1, nseg))))
TL = []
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
N_END = round(S.get('end_seconds', 4.0) * FPS)
N_OUT = round(S.get('outro_seconds', 3.0) * FPS)
XF = 15
TOTAL = N_INTRO + N_RACE + N_END + N_OUT
END0 = N_INTRO + N_RACE

LAY = S.get('layout', {})
X_RANK, X_FLAG, X_BAR = 30, 64, 142
BAR_L = int(700 * LAY.get('bar_scale', 1.0))
CHART_TOP = 352
NROWS = max(1, min(TOP, len(ITEMS)))
PITCH = min(100, 780 // NROWS)
NAME_SIZE = 23 if PITCH < 90 else 26
BAR_DY = NAME_SIZE + 6
BAR_H = max(26, min(44, PITCH - BAR_DY - 12))
FLAG = (60, 45)


def val(k, y):
    v = DATA.get(k, {}).get(str(y))
    return float(v) if v is not None else 0.0


def year_state(f):
    if f < N_INTRO:
        return float(Y0), {k: val(k, Y0) for k in ITEMS}, ease_out(f / 24)
    if f < END0:
        a, u = TL[f - N_INTRO]
        u2 = 0.45 * u + 0.55 * smooth(u)
        return a + u2, {c: val(c, a) + (val(c, a + 1) - val(c, a)) * u2 for c in ITEMS}, 1.0
    return float(Y1), {k: val(k, Y1) for k in ITEMS}, 1.0


POS = []
pos = None
for f in range(END0 + N_END):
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


def emoji_img(s, box=FLAG):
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
    return im.resize(FLAG, Image.LANCZOS)


def badge_img(txt, color):
    im = Image.new('RGBA', (FLAG[0] * 3, FLAG[1] * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=30, fill=hexrgb(color) + (255,))
    d.text((im.width // 2, im.height // 2 + 4), txt[:3].upper(), font=font(F900, 60), fill=(20, 17, 11), anchor='mm')
    return im.resize(FLAG, Image.LANCZOS)


ICONS = {}
for k, it in ITEMS.items():
    if it.get('flag'):
        ICONS[k] = flag_img(it['flag'])
    elif it.get('emoji'):
        ICONS[k] = emoji_img(it['emoji'])
    else:
        ICONS[k] = badge_img(it.get('initials') or it['name'][:2], it['color'])

BG = make_bg(T)
BG_IMG = surface_to_image(BG)
BRAND = Brand(S, T)
STEP_BY_YEAR = {y: nice_step(max([val(k, y) for k in ITEMS] + [1e-9])) for y in YEARS}
PILL = S.get('pill', f'{Y0} to {Y1}')

MOMENTS = []
if S.get('hook'):
    MOMENTS.append((2, max(40, N_INTRO + 20), None, S['hook']))
for m in S.get('moments', []):
    f0 = MOMENT_FRAME.get(int(m['year']))
    if f0 is not None:
        MOMENTS.append((f0 - 6, f0 + HOLD + 8, m.get('kicker', str(m['year'])), m['lines']))


def chart_frame(f):
    yf, vals, grow = year_state(f)
    pos, target = POS[f]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    maxv = max(max(vals.values()), 1e-9)
    scale = BAR_L / maxv
    yr = min(max(int(yf + 0.5), Y0), Y1)
    step = S.get('grid_unit') or STEP_BY_YEAR[yr]
    nrows = min(TOP, sum(1 for k in ITEMS if vals[k] > 0) or TOP)

    ticks, t = [], step
    while X_BAR + t * scale <= X_BAR + BAR_L + 10 and len(ticks) < 12:
        ticks.append(t); t += step
    for t in ticks:
        x = X_BAR + t * scale
        c.move_to(x + 0.5, CHART_TOP - 6); c.line_to(x + 0.5, CHART_TOP + PITCH * nrows - 6)
        c.set_source_rgba(*rgbf(T['text'], 0.08)); c.set_line_width(2); c.stroke()

    rows = []
    for k in sorted(ITEMS, key=lambda k: -pos[k]):
        p = pos[k]
        if p >= TOP or vals[k] <= 0:
            continue
        a = max(0.0, min(1.0, TOP - p)) if p > TOP - 1 else 1.0
        y0 = CHART_TOP + p * PITCH
        bl = max(6.0, vals[k] * scale * grow)
        col = hexrgb(ITEMS[k]['color'])
        rrect(c, X_BAR, y0 + BAR_DY, bl, BAR_H, 9)
        gr = cairo.LinearGradient(X_BAR, 0, X_BAR + bl, 0)
        gr.add_color_stop_rgba(0, col[0] / 255 * 0.62, col[1] / 255 * 0.62, col[2] / 255 * 0.62, a)
        gr.add_color_stop_rgba(1, col[0] / 255, col[1] / 255, col[2] / 255, a)
        c.set_source(gr); c.fill()
        if k in HL or (target[k] == 0 and f >= END0 and not HL):
            ga = a if k in HL else min(1.0, (f - END0) / 12)
            rrect(c, X_BAR - 4, y0 + BAR_DY - 4, bl + 8, BAR_H + 8, 12)
            c.set_source_rgba(*rgbf(T['text'], 0.85 * ga)); c.set_line_width(3); c.stroke()
        rows.append((k, p, a, y0, bl))

    prog = (yf - Y0) / max(1, Y1 - Y0)
    tx0, tx1, ty = 70, 1010, 1196
    c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(tx0, ty); c.line_to(tx1, ty); c.set_source_rgba(*rgbf(T['text'], 0.15)); c.stroke()
    c.move_to(tx0, ty); c.line_to(tx0 + (tx1 - tx0) * prog, ty); c.set_source_rgba(*rgbf(T['accent'])); c.stroke()
    c.arc(tx0 + (tx1 - tx0) * prog, ty, 12, 0, 2 * math.pi); c.set_source_rgba(*rgbf(T['accent'])); c.fill()

    writers = []
    for (f0, f1, kick, lines) in MOMENTS:
        if f0 <= f <= f1:
            a = min(1.0, (f - f0) / 8, (f1 - f) / 8)
            writers.append(callout(c, None, T, LAY.get('callout_x1', 1010), LAY.get('callout_y', 700),
                                   LAY.get('callout_w', 400), lines, a, kick))
    if f >= END0 and S.get('did_you_know'):
        a = min(1.0, (f - END0 - 10) / 10)
        if a > 0:
            writers.append(callout(c, None, T, LAY.get('dyk_x1', 1010), LAY.get('dyk_y', 700),
                                   LAY.get('dyk_w', 420), S['did_you_know'], a, S.get('dyk_kicker', 'DID YOU KNOW?')))

    im = surface_to_image(s)
    d = ImageDraw.Draw(im, 'RGBA')
    BRAND.header(im, d)
    title_block(d, T, S, PILL)
    for t in ticks:
        text(d, (X_BAR + t * scale, CHART_TOP - 12), grid_label(t), INTER_SB, 19, T['muted'], anchor='md')
    for (k, p, a, y0, bl) in rows:
        rank = target[k] + 1
        text(d, (X_RANK + 12, y0 + BAR_DY + BAR_H / 2), str(rank), F900, 25, T['muted'], anchor='mm', alpha=a)
        fl = ICONS[k]
        if a < 1:
            fl = fl.copy(); fl.putalpha(fl.getchannel('A').point(lambda v: int(v * a)))
        im.paste(fl, (X_FLAG, int(y0 + BAR_DY + BAR_H / 2 - FLAG[1] / 2)), fl)
        nm = ITEMS[k]['name']
        text(d, (X_BAR + 2, y0), nm, F800, fit_size(nm, F800, NAME_SIZE, 600),
             T['accent'] if k in HL else T['text'], alpha=a)
        text(d, (X_BAR + bl + 12, y0 + BAR_DY + BAR_H / 2), fmt(vals[k] * grow), F900, 27,
             T['accent'] if rank == 1 else T['text'], anchor='lm', alpha=a)
    text(d, (1012, LAY.get('year_y', 1150)), str(yr), F900, LAY.get('year_size', 118), T['accent'], anchor='rs', alpha=0.95)
    text(d, (70, 1216), str(Y0), INTER_SB, 20, T['muted'])
    text(d, (1010, 1216), str(Y1), INTER_SB, 20, T['muted'], anchor='ra')
    src = S['source'] + (f"  ({S['end_note']})" if f >= END0 and S.get('end_note') else '')
    text(d, (70, 1262), src, INTER_SB, fit_size(src, INTER_SB, 20, 940), T['muted'])
    for w in writers:
        if w:
            w(d)
    return im


LAST = None


def frame(f):
    global LAST
    if f < END0 + N_END:
        return chart_frame(f)
    if LAST is None:
        LAST = chart_frame(END0 + N_END - 1)
    k = f - (END0 + N_END)
    im = BRAND.outro(BG_IMG, k, S.get('source'))
    if k < XF:
        im = Image.blend(LAST, im, smooth(k / XF))
    return im


if __name__ == '__main__':
    if sys.argv[2] == 'stills':
        print('moments at', MOMENT_FRAME, 'race ends', END0)
    run(frame, TOTAL, OUTDIR, sys.argv)
