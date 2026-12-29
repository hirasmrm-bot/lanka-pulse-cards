"""Animated line chart or bar chart for Mohamed Hiras's LinkedIn, 4:5 (1080 x 1350).

The line (or the bars) grows from left to right, pauses on "moments" with a note box, ends
with a Did you know box and the end card.
    python3 chart.py spec.json stills 40 400 ...      python3 chart.py spec.json video "out.mp4"
Spec keys: style "line" (default, 1 to 4 series) or "bars" (first series only), theme, colors,
kicker, title1, title2, pill, x [labels], series [{name, color, values [numbers, same length as x]}],
fmt, y_min (default 0, or "auto"), y_max (optional), hook [lines], moments [{x, kicker, lines}],
did_you_know [lines], dyk_kicker, source, end_note, outro_line, intro_seconds 1.5, draw_seconds 20,
hold_seconds 1.5, end_seconds 4, outro_seconds 3, layout {callout_x1 560, callout_y 420,
callout_w 420, dyk_x1, dyk_y, dyk_w}.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

from common import (FPS, F900, INTER_B, INTER_SB, W, H, Brand, callout, cairo, ease_out, fit_size, font, hexrgb,
                    load_spec, make_bg, make_fmt, nice_step, rgbf, rrect, run, smooth, surface_to_image, text,
                    theme_of, title_block)

SPEC_PATH, S = load_spec()
OUTDIR = os.path.dirname(os.path.abspath(SPEC_PATH))
T = theme_of(S)
STYLE = S.get('style', 'line')
XL = [str(x) for x in S['x']]
N = len(XL)
SER = S['series'] if STYLE == 'line' else S['series'][:1]
DEF_COL = [T['accent'], T['accent2'], (244, 114, 182), (134, 239, 172)]
for i, se in enumerate(SER):
    se['rgb'] = hexrgb(se['color']) if se.get('color') else DEF_COL[i % 4]
    assert len(se['values']) == N, f"series {se['name']} has {len(se['values'])} values for {N} x labels"
fmt, grid_label = make_fmt(S.get('fmt', {'kind': 'plain'}))
LAY = S.get('layout', {})

# ---- y range, fixed for the whole video so the line never jumps
allv = [v for se in SER for v in se['values']]
vmax = S.get('y_max') or max(allv)
if S.get('y_min', 0) == 'auto':
    lo = min(allv)
    st = nice_step(vmax - lo)
    YMIN = math.floor(lo / st) * st - (st if lo - math.floor(lo / st) * st < st * 0.3 else 0)
else:
    YMIN = float(S.get('y_min', 0))
STEP = nice_step(vmax - YMIN)
YMAX = YMIN + STEP * math.ceil((vmax - YMIN) * 1.08 / STEP)

PX0, PX1 = 168, 1000
PY0 = 420 if len(SER) > 1 else 395
PY1 = 1130


def X(i):
    return PX0 + (PX1 - PX0) * (i / max(1, N - 1)) if STYLE == 'line' else PX0 + (PX1 - PX0) * ((i + 0.5) / N)


def Y(v):
    return PY1 - (PY1 - PY0) * (v - YMIN) / (YMAX - YMIN)


# ---- timing
N_INTRO = round(S.get('intro_seconds', 1.5) * FPS)
HOLD = round(S.get('hold_seconds', 1.5) * FPS)
MOM = {XL.index(str(m['x'])): m for m in S.get('moments', []) if str(m['x']) in XL}
nseg = N - 1 if STYLE == 'line' else N
SEG = max(8, min(150, round((S.get('draw_seconds', 20) - HOLD / FPS * len(MOM)) * FPS / max(1, nseg))))
TL = []          # progress p: line style 0..N-1 ; bars style 0..N (bar i grows while p goes i to i+1)
MOMENT_FRAME = {}
for i in range(nseg):
    for j in range(SEG):
        TL.append(i + smooth((j + 1) / SEG))
    done = i + 1 if STYLE == 'line' else i     # index that just finished
    if done in MOM:
        MOMENT_FRAME[done] = N_INTRO + len(TL) - 1
        TL += [float(i + 1)] * HOLD
N_DRAW = len(TL)
N_END = round(S.get('end_seconds', 4.0) * FPS)
N_OUT = round(S.get('outro_seconds', 3.0) * FPS)
XF = 15
TOTAL = N_INTRO + N_DRAW + N_END + N_OUT
END0 = N_INTRO + N_DRAW

BG = make_bg(T)
BG_IMG = surface_to_image(BG)
BRAND = Brand(S, T)
NOTES = []
if S.get('hook'):
    NOTES.append((2, max(40, N_INTRO + 24), None, S['hook']))
for i, m in MOM.items():
    f0 = MOMENT_FRAME[i]
    NOTES.append((f0 - 6, f0 + HOLD + 8, m.get('kicker', XL[i]), m['lines']))

# x labels: all when few, else about 7 evenly spaced plus the last
if N <= 12:
    SHOW = set(range(N))
else:
    k = math.ceil(N / 7)
    SHOW = set(range(0, N, k)) | {N - 1}
    if (N - 1) - max(i for i in SHOW if i != N - 1) < k * 0.6:
        SHOW.discard(max(i for i in SHOW if i != N - 1))


def progress(f):
    if f < N_INTRO:
        return 0.0
    if f < END0:
        return TL[f - N_INTRO]
    return float(nseg)


def value_at(se, p):
    i = min(int(p), N - 2)
    u = p - i
    v = se['values']
    return v[i] + (v[i + 1] - v[i]) * u


def label_pill(c, d_list, x, y, s, col, alpha=1.0):
    w = font(F900, 26).getlength(s) + 26
    x = max(PX0 - 10, min(x - w / 2, 1040 - w))
    rrect(c, x, y - 21, w, 42, 21)
    c.set_source_rgba(*rgbf(col, alpha)); c.fill()
    d_list.append((x + w / 2, y, s, alpha))


def chart_frame(f):
    p = progress(f)
    grow = ease_out(f / 20) if f < N_INTRO else 1.0
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()

    # grid
    gl = []
    t = YMIN
    while t <= YMAX + 1e-9:
        y = Y(t)
        c.move_to(PX0 - 10, y + 0.5); c.line_to(PX1 + 20, y + 0.5)
        c.set_source_rgba(*rgbf(T['text'], 0.16 if t == YMIN else 0.08)); c.set_line_width(2); c.stroke()
        gl.append((t, y)); t += STEP

    pills = []
    heads = []
    if STYLE == 'line':
        for si, se in enumerate(SER):
            col = se['rgb']
            pts = [(X(i), Y(se['values'][i])) for i in range(int(p) + 1)]
            if p < N - 1 and p > int(p):
                pts.append((X(p), Y(value_at(se, p))))
            if len(pts) >= 2 or p == 0:
                if len(SER) == 1 and len(pts) >= 2:      # soft area under a single line
                    c.move_to(pts[0][0], PY1)
                    for (x, y) in pts:
                        c.line_to(x, y)
                    c.line_to(pts[-1][0], PY1); c.close_path()
                    g = cairo.LinearGradient(0, PY0, 0, PY1)
                    g.add_color_stop_rgba(0, *rgbf(col, 0.30 * grow)); g.add_color_stop_rgba(1, *rgbf(col, 0.0))
                    c.set_source(g); c.fill()
                for wdt, al in ((16, 0.18), (7, 1.0)):
                    c.move_to(*pts[0])
                    for (x, y) in pts[1:]:
                        c.line_to(x, y)
                    c.set_source_rgba(*rgbf(col, al * grow)); c.set_line_width(wdt)
                    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            hx, hy = pts[-1]
            c.arc(hx, hy, 15, 0, 2 * math.pi); c.set_source_rgba(*rgbf(col, 0.35 * grow)); c.fill()
            c.arc(hx, hy, 9, 0, 2 * math.pi); c.set_source_rgba(*rgbf(T['text'], grow)); c.fill()
            cur = se['values'][0] if p == 0 else value_at(se, min(p, N - 1 - 1e-9)) if p < N - 1 else se['values'][-1]
            heads.append([hy - 44 if hy - 44 > PY0 - 10 else hy + 44, hx, fmt(cur), col])
        # keep the value pills of close lines apart
        heads.sort(key=lambda h: h[0])
        for j in range(1, len(heads)):
            if heads[j][0] - heads[j - 1][0] < 46:
                heads[j][0] = heads[j - 1][0] + 46
        for (py, hx, sv, col) in heads:
            label_pill(c, pills, hx, py, sv, col, grow)
    else:
        se = SER[0]
        bw = (PX1 - PX0) / N * 0.68
        for i in range(N):
            u = max(0.0, min(1.0, p - i)) if f >= N_INTRO else 0.0
            if u <= 0:
                continue
            v = YMIN + (se['values'][i] - YMIN) * ease_out(u)
            x = X(i) - bw / 2
            h = PY1 - Y(v)
            cur = i == min(int(p), N - 1) and f < END0
            col = se['rgb']
            rrect(c, x, PY1 - h, bw, h + 0.1, min(10, bw / 3))
            g = cairo.LinearGradient(0, PY1 - h, 0, PY1)
            g.add_color_stop_rgba(0, *rgbf(col, 1.0 if cur or f >= END0 else 0.85))
            g.add_color_stop_rgba(1, *rgbf(col, 0.45))
            c.set_source(g); c.fill()
            if u > 0.6:
                sv = fmt(se['values'][i])
                fs = fit_size(sv, F900, 24, bw + 30)
                pills.append((X(i), PY1 - h - 22, sv, min(1.0, (u - 0.6) / 0.3), fs))

    writers = []
    for (f0, f1, kick, lines) in NOTES:
        if f0 <= f <= f1:
            a = min(1.0, (f - f0) / 8, (f1 - f) / 8)
            writers.append(callout(c, None, T, LAY.get('callout_x1', 590), LAY.get('callout_y', PY0 + 10),
                                   LAY.get('callout_w', 420), lines, a, kick))
    if f >= END0 and S.get('did_you_know'):
        a = min(1.0, (f - END0 - 10) / 10)
        if a > 0:
            writers.append(callout(c, None, T, LAY.get('dyk_x1', LAY.get('callout_x1', 590)),
                                   LAY.get('dyk_y', LAY.get('callout_y', PY0 + 10)), LAY.get('dyk_w', 440),
                                   S['did_you_know'], a, S.get('dyk_kicker', 'DID YOU KNOW?')))

    im = surface_to_image(s)
    d = ImageDraw.Draw(im, 'RGBA')
    BRAND.header(im, d)
    title_block(d, T, S, S.get('pill'))
    if len(SER) > 1:
        lx = 70
        for se in SER:
            d.ellipse((lx, 352, lx + 22, 374), fill=se['rgb'] + (255,))
            text(d, (lx + 32, 363), se['name'], INTER_B, 24, T['text'], anchor='lm')
            lx += 32 + font(INTER_B, 24).getlength(se['name']) + 38
    for (t, y) in gl:
        text(d, (PX0 - 22, y), grid_label(t), INTER_SB, 20, T['muted'], anchor='rm')
    for i in sorted(SHOW):
        reached = (p >= i) if STYLE == 'line' else (p > i)
        a = 1.0 if reached or f >= END0 else 0.35
        text(d, (X(i), PY1 + 30), XL[i], INTER_SB, 21 if N > 12 else 22, T['text'] if reached else T['muted'], anchor='mm', alpha=a)
    for item in pills:
        if STYLE == 'line':
            x, y, sv, a = item
            text(d, (x, y + 1), sv, F900, 26, T['bg'] if T['dark'] else (255, 255, 255), anchor='mm', alpha=a)
        else:
            x, y, sv, a, fs = item
            text(d, (x, y), sv, F900, fs, T['text'], anchor='mm', alpha=a)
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
        print('moments at', MOMENT_FRAME, 'drawing ends', END0)
    run(frame, TOTAL, OUTDIR, sys.argv)
