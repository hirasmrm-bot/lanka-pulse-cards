"""Story, lesson or quote video for Mohamed Hiras's LinkedIn, 4:5 (1080 x 1350).

A row of scenes, each with text that slides in, then the end card. LinkedIn plays videos
without sound, so everything is on screen.
    python3 story.py spec.json stills 40 200 ...      python3 story.py spec.json video "out.mp4"
Spec keys: theme, colors, kicker (small line on every scene), scenes [...], outro_line, source,
outro_seconds 3. Scene kinds (every scene may have "seconds" and "emoji"):
  {"kind": "title", "kicker", "title", "sub"}
  {"kind": "point", "num": "01", "head", "body"}
  {"kind": "quote", "text", "by"}
  {"kind": "stat",  "value", "label", "note"}
  {"kind": "list",  "head", "items": [..]}          items appear one by one
  {"kind": "text",  "head" (optional), "body"}
Without "seconds" a scene stays about 1.6 s + 0.32 s per word (at least 3 s).
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from common import (FPS, F900, INTER, INTER_B, INTER_SB, SERIF_SBI, EMOJI, W, H, Brand, cairo, ease_out, fit_size,
                    font, load_spec, make_bg, rgbf, rrect, run, smooth, surface_to_image, text, theme_of, wrap)

SPEC_PATH, S = load_spec()
OUTDIR = os.path.dirname(os.path.abspath(SPEC_PATH))
T = theme_of(S)
BG = make_bg(T)
BG_IMG = surface_to_image(BG)
BRAND = Brand(S, T)
SCENES = S['scenes']
X0, MAXW = 84, 912


def words(sc):
    n = 0
    for k in ('title', 'sub', 'head', 'body', 'text', 'label', 'note', 'by'):
        n += len(str(sc.get(k, '')).split())
    for it in sc.get('items', []):
        n += len(it.split()) + 1
    return n


LENS = [round(sc.get('seconds', max(3.0, 1.6 + 0.32 * words(sc))) * FPS) for sc in SCENES]
STARTS = [sum(LENS[:i]) for i in range(len(LENS))]
N_SC = sum(LENS)
N_OUT = round(S.get('outro_seconds', 3.0) * FPS)
XF = 15
TOTAL = N_SC + N_OUT
IN = 14       # frames for each element to slide in
GAP = 7       # frames between elements

_emo = {}


def emoji_img(s, size):
    k = (s, size)
    if k not in _emo:
        f = ImageFont.truetype(EMOJI, 109)
        im = Image.new('RGBA', (300, 200), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), s, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        im.thumbnail((size, size), Image.LANCZOS)
        _emo[k] = im
    return _emo[k]


def appear(k, i, start=0):
    """alpha and y shift for element number i, k frames into the scene."""
    u = ease_out((k - start - i * GAP) / IN)
    return u, (1 - u) * 34


def layout(sc):
    """Returns a list of elements (kind, data, height) laid out top to bottom."""
    els = []
    kind = sc.get('kind', 'text')
    if sc.get('emoji'):
        els.append(('emoji', sc['emoji'], 150))
    if kind == 'title':
        if sc.get('kicker'):
            els.append(('kick', sc['kicker'], 50))
        size = 92
        while size > 50:
            lines = wrap(sc['title'], F900, size, MAXW)
            if len(lines) <= 4:
                break
            size -= 4
        els.append(('lines', (lines, F900, size, T['text'], 'accentbar'), int(size * 1.12) * len(lines) + 20))
        if sc.get('sub'):
            ls = wrap(sc['sub'], INTER_SB, 36, MAXW)
            els.append(('lines', (ls, INTER_SB, 36, T['muted'], None), 50 * len(ls) + 10))
    elif kind == 'point':
        els.append(('num', sc.get('num', ''), 190))
        ls = wrap(sc['head'], F900, 66, MAXW)
        els.append(('lines', (ls, F900, 66, T['text'], None), 76 * len(ls) + 24))
        if sc.get('body'):
            ls = wrap(sc['body'], INTER_SB, 42, MAXW)
            els.append(('lines', (ls, INTER_SB, 42, T['muted'] if T['dark'] else T['text'], None), 58 * len(ls)))
    elif kind == 'quote':
        els.append(('qmark', None, 120))
        size = 70
        while size > 40:
            ls = wrap(sc['text'], SERIF_SBI, size, MAXW)
            if len(ls) <= 7:
                break
            size -= 4
        els.append(('lines', (ls, SERIF_SBI, size, T['text'], None), int(size * 1.22) * len(ls) + 34))
        if sc.get('by'):
            els.append(('by', sc['by'], 50))
    elif kind == 'stat':
        vs = fit_size(sc['value'], F900, 230, MAXW)
        els.append(('lines', ([sc['value']], F900, vs, T['accent'], None), int(vs * 1.05)))
        ls = wrap(sc.get('label', ''), F900, 56, MAXW)
        els.append(('lines', (ls, F900, 56, T['text'], None), 66 * len(ls) + 18))
        if sc.get('note'):
            ls = wrap(sc['note'], INTER_SB, 34, MAXW)
            els.append(('lines', (ls, INTER_SB, 34, T['muted'], None), 48 * len(ls)))
    elif kind == 'list':
        ls = wrap(sc['head'], F900, 60, MAXW)
        els.append(('lines', (ls, F900, 60, T['text'], None), 70 * len(ls) + 26))
        for i, it in enumerate(sc['items']):
            il = wrap(it, INTER_SB, 42, MAXW - 90)
            els.append(('item', (i + 1, il), max(84, 56 * len(il) + 28)))
    else:
        if sc.get('head'):
            ls = wrap(sc['head'], F900, 62, MAXW)
            els.append(('lines', (ls, F900, 62, T['accent'], None), 72 * len(ls) + 24))
        ls = wrap(sc['body'], INTER_SB, 44, MAXW)
        els.append(('lines', (ls, INTER_SB, 44, T['text'], None), 62 * len(ls)))
    return els


LAYOUTS = [layout(sc) for sc in SCENES]


def scene_frame(si, k):
    sc = SCENES[si]
    els = LAYOUTS[si]
    n = LENS[si]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    # story progress segments at the bottom
    seg_w = (W - 140 - 10 * (len(SCENES) - 1)) / len(SCENES)
    for i in range(len(SCENES)):
        x = 70 + i * (seg_w + 10)
        rrect(c, x, 1262, seg_w, 8, 4); c.set_source_rgba(*rgbf(T['text'], 0.16)); c.fill()
        fill = 1.0 if i < si else (k / n if i == si else 0)
        if fill > 0:
            rrect(c, x, 1262, seg_w * fill, 8, 4); c.set_source_rgba(*rgbf(T['accent'])); c.fill()

    # time between elements in a list: spread the items over the scene
    item_ix = [i for i, e in enumerate(els) if e[0] == 'item']
    spread = 0
    if item_ix:
        spread = max(GAP, int((n * 0.62 - item_ix[0] * GAP) / max(1, len(item_ix))))

    total_h = sum(e[2] for e in els)
    top = max(200, 170 + (1180 - 170 - total_h) // 2)
    out_a = 1.0 - smooth((k - (n - 10)) / 10) if si < len(SCENES) - 1 else 1.0

    im = surface_to_image(s)
    d = ImageDraw.Draw(im, 'RGBA')
    BRAND.header(im, d)
    if S.get('kicker'):
        text(d, (W - 64, 66), S['kicker'], F900, 22, T['accent'], anchor='rm')
    y = top
    for i, (kind, data, h) in enumerate(els):
        if kind == 'item':
            j = item_ix.index(i)
            u = ease_out((k - item_ix[0] * GAP - j * spread) / IN)
            dy = (1 - u) * 34
        else:
            u, dy = appear(k, i)
        a = u * out_a
        yy = y + dy
        if a > 0.01:
            if kind == 'emoji':
                e = emoji_img(data, 120)
                if a < 1:
                    e = e.copy(); e.putalpha(e.getchannel('A').point(lambda v: int(v * a)))
                im.paste(e, (X0, int(yy)), e)
            elif kind == 'kick':
                text(d, (X0, yy), data, F900, 30, T['accent'], alpha=a)
            elif kind == 'num':
                text(d, (X0 - 6, yy - 20), data, F900, 190, T['accent'], alpha=a * 0.95)
            elif kind == 'qmark':
                text(d, (X0 - 8, yy - 40), '\u201c', SERIF_SBI, 260, T['accent'], alpha=a)
            elif kind == 'by':
                d.rectangle((X0, yy + 22, X0 + 46, yy + 27), fill=T['accent'] + (int(255 * a),))
                text(d, (X0 + 64, yy + 24), data, INTER_B, 32, T['accent'], anchor='lm', alpha=a)
            elif kind == 'item':
                num, il = data
                d.ellipse((X0, yy + 2, X0 + 56, yy + 58), fill=T['accent'] + (int(255 * a),))
                ink = T['bg'] if T['dark'] else (255, 255, 255)
                text(d, (X0 + 28, yy + 31), str(num), F900, 30, ink, anchor='mm', alpha=a)
                for li, ln in enumerate(il):
                    text(d, (X0 + 84, yy + 6 + li * 56), ln, INTER_SB, 42, T['text'], alpha=a)
            elif kind == 'lines':
                lines, path, size, col, deco = data
                lh = int(size * (1.22 if path == SERIF_SBI else 1.12 if path == F900 else 1.38))
                if deco == 'accentbar':
                    d.rectangle((X0 - 34, yy + 10, X0 - 24, yy + lh * len(lines) - 14), fill=T['accent'] + (int(255 * a),))
                for li, ln in enumerate(lines):
                    text(d, (X0, yy + li * lh), ln, path, size, col, alpha=a)
        y += h
    return im


LAST = None


def frame(f):
    global LAST
    if f < N_SC:
        si = max(i for i in range(len(STARTS)) if STARTS[i] <= f)
        return scene_frame(si, f - STARTS[si])
    if LAST is None:
        LAST = scene_frame(len(SCENES) - 1, LENS[-1] - 1)
    k = f - N_SC
    im = BRAND.outro(BG_IMG, k, S.get('source'))
    if k < XF:
        im = Image.blend(LAST, im, smooth(k / XF))
    return im


if __name__ == '__main__':
    if sys.argv[2] == 'stills':
        print('scene starts', STARTS, 'lengths', LENS)
    run(frame, TOTAL, OUTDIR, sys.argv)
