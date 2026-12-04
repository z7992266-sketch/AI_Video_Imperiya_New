#!/usr/bin/env python3
"""Taqqos 'Kim kuchli?' 04.12.2026 — O'zbekiston vs Qozog'iston. Own motion graphics, 1080x1920 30fps.
Usage: python3 make.py out.mp4 [preview times comma-separated -> writes prev_<t>.jpg only]"""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = '/home/claude/rw/render/fonts/'
def F(sz, w='black'):
    return ImageFont.truetype(FD + {'black': 'InterDisplay-Black.otf', 'xb': 'InterDisplay-ExtraBold.otf', 'b': 'Inter-Bold.otf'}[w], sz)
segs = json.load(open('segs.json'))
def wt(s, i): return segs[s]['words'][i]['t0']
VOICE_LEN = 30.22
DUR = 31.6
CX = 500            # content centre (right 140 px kept free)
LX, RX = 268, 700   # column centres (a = O'zbekiston left, b = Qozog'iston right)
GOLD = (255, 205, 60); WHITE = (255, 255, 255)
A_COL = (120, 235, 150); S_COL = (110, 205, 255)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

# ---------- categories ----------
def cm(x, d=1): return (('%.' + str(d) + 'f') % x).replace('.', ',')
CATS = [
    dict(t0=0.0, title='MAYDON', sub='million kvadrat kilometr', a=0.45, b=2.7, fmt=(lambda v: cm(v, 2), lambda v: cm(v, 1)), unit=('mln km²', 'mln km²'),
         bars=(0.45, 2.7), win='b', win_t=wt(1, 9), a_t=(0, 0), b_t=(0, 0), count=False, note='6 baravar katta', note_t=wt(1, 0)),
    dict(t0=wt(2, 0) - 0.15, title='AHOLI', sub='2026-yil 1-aprel holatiga', a=38, b=20.5, fmt=(lambda v: '%d' % round(v), lambda v: cm(v, 1)), unit=('mln kishi', 'mln kishi'),
         bars=(38, 20.5), win='a', win_t=wt(2, 8), a_t=(wt(2, 1), wt(2, 4) + 0.3), b_t=(wt(2, 5), wt(2, 7) + 0.3), count=True),
    dict(t0=wt(3, 0) - 0.15, title='IQTISODIYOT (YaIM)', sub='2025-yil, milliard dollar', a=169, b=306, fmt=lambda v: '$%d' % round(v), unit=('mlrd $', 'mlrd $'),
         bars=(169, 306), win='b', win_t=wt(3, 12), a_t=(wt(3, 7), wt(3, 11) + 0.3), b_t=(wt(3, 1), wt(3, 6) + 0.3), count=True),
    dict(t0=wt(4, 0) - 0.15, title="IQTISODIY O'SISH", sub="2025-yil, YaIM o'sishi", a=7.7, b=6.5, fmt=lambda v: cm(v, 1) + '%', unit=('foiz', 'foiz'),
         bars=(7.7, 6.5), win='a', win_t=wt(4, 9), a_t=(wt(4, 1), wt(4, 5) + 0.3), b_t=(wt(4, 6), wt(4, 8) + 0.3), count=True),
    dict(t0=wt(5, 0) - 0.15, title="JAHON CHEMPIONATI", sub="eng qizig'i: futbol, 2026-yil", a=1, b=0, txt=('BOR', "YO'Q"), unit=('qatnashdi', "qatnashmadi"),
         bars=None, win='a', win_t=wt(5, 8), a_t=(wt(5, 4), 0), b_t=(wt(5, 6), 0), count=False, note="Markaziy Osiyodan birinchi!", note_t=wt(5, 5)),
]
FINAL_T = wt(6, 0) - 0.15
LOOP_T = DUR - 0.75  # crossfade back to frame-1 look

def score_at(t):
    a = b = 0
    for c in CATS:
        if t >= c['win_t'] + 0.05:
            if c['win'] == 'a': a += 1
            else: b += 1
    if t >= LOOP_T + 0.4: a = b = 0
    return a, b

# ---------- static background layers ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def make_bg(shift):
    # diagonal split: x_div = CX + (H/2 - y)*0.09
    xdiv = CX + (H / 2 - yy) * 0.09 + shift
    left = xx < xdiv
    g = yy / H
    img = np.zeros((H, W, 3), np.float32)
    # Apple side graphite
    for k, (c0, c1) in enumerate(zip((4, 22, 14), (20, 120, 70))):
        img[..., k] = np.where(left, c0 + (c1 - c0) * (1 - g), 0)
    # Samsung side deep blue
    for k, (c0, c1) in enumerate(zip((4, 18, 40), (20, 110, 170))):
        img[..., k] = np.where(left, img[..., k], c0 + (c1 - c0) * (1 - g) * 0.85)
    return img
BG0 = make_bg(0)
# stripes
STR = ((np.sin((yy + xx * 0.6) / 26.0) > 0.9).astype(np.float32) * 9.0)[..., None]

rng = np.random.default_rng(7)
PART = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(20, 60), rng.uniform(0, 6.28)) for _ in range(70)]

def background(t):
    img = BG0.copy()
    # moving stripes (roll)
    off = int((t * 40) % 52)
    img += np.roll(STR, off, axis=0)
    # light sweep
    sx = (t * 0.45 % 1.6 - 0.3) * W
    sweep = np.exp(-((xx + (yy - H / 2) * 0.35 - sx) / 120.0) ** 2) * 18
    img += sweep[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for (px, py, r, sp, ph) in PART:
        y = (py - t * sp) % H; x = px + 14 * math.sin(t * 0.8 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 60))
    # divider glow line
    x0 = CX + (H / 2) * 0.09; x1 = CX - (H / 2) * 0.09
    d.line([(x0, 0), (x1, H)], fill=(255, 230, 140, 90), width=6)
    return im

# ---------- text helpers ----------
def text_c(d, xy, s, font, fill, anchor='mm', stroke=0, sfill=(0, 0, 0)):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def fit_font(s, maxw, start, w='black'):
    sz = start
    while sz > 30:
        f = F(sz, w)
        if f.getlength(s) <= maxw: return f
        sz -= 4
    return F(30, w)

def paste_scaled(base, layer, cx, cy, sc, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    w, h = layer.size
    L = layer.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BICUBIC)
    if alpha < 1:
        a = L.split()[3].point(lambda v: int(v * alpha)); L.putalpha(a)
    base.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def rounded(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

# ---------- header + names + score ----------
F_HDR = F(66, 'black'); F_NAME_A = fit_font("O'ZBEKISTON", 400, 110); F_NAME_B = fit_font("QOZOG'ISTON", 400, 110)
F_SUB = F(48, 'b'); F_SCORE = F(190, 'black'); F_COLON = F(150, 'black')

def draw_top(im, t, score, pop):
    d = ImageDraw.Draw(im, 'RGBA')
    # header pill
    wob = 1 + 0.03 * math.sin(t * 4)
    hdr = Image.new('RGBA', (560, 110), (0, 0, 0, 0)); hd = ImageDraw.Draw(hdr)
    rounded(hd, (0, 0, 559, 109), 55, (255, 205, 60, 255))
    text_c(hd, (280, 56), 'KIM KUCHLI?', F_HDR, (20, 20, 30))
    paste_scaled(im, hdr, CX, 290, wob)
    # names
    bob = 6 * math.sin(t * 2.2)
    text_c(d, (LX, 440 + bob), "O'ZBEKISTON", F_NAME_A, A_COL, stroke=4, sfill=(2, 24, 10))
    text_c(d, (RX, 440 - bob), "QOZOG'ISTON", F_NAME_B, S_COL, stroke=4, sfill=(2, 14, 30))
    text_c(d, (LX, 530), 'Toshkent', F_SUB, (200, 240, 210))
    text_c(d, (RX, 530), 'Astana', F_SUB, (200, 225, 250))
    # score box
    rounded(d, (110, 590, 890, 790), 40, (0, 0, 0, 120), outline=(255, 205, 60, 210), width=5)
    a, b = score
    for val, x, key in ((a, LX, 'a'), (b, RX, 'b')):
        p = pop.get(key, -1)
        sc = 1 + 0.45 * math.exp(-p * 6) if p >= 0 else 1
        lay = Image.new('RGBA', (260, 240), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        col = GOLD if p >= 0 and p < 1.2 else WHITE
        text_c(ld, (130, 120), str(val), F_SCORE, col, stroke=3, sfill=(0, 0, 0))
        paste_scaled(im, lay, x, 690, sc)
    text_c(d, (CX, 678), ':', F_COLON, WHITE)

# ---------- category card ----------
F_CT = F(68, 'black'); F_CS = F(48, 'b'); F_UNIT = F(50, 'xb'); F_NOTE = F(48, 'b')
def card_layer(c, t):
    L = Image.new('RGBA', (W, 530), (0, 0, 0, 0)); d = ImageDraw.Draw(L, 'RGBA')
    rounded(d, (70, 0, 930, 520), 46, (8, 10, 24, 175), outline=(255, 255, 255, 50), width=3)
    tf = fit_font(c['title'], 800, 68)
    text_c(d, (CX, 56), c['title'], tf, GOLD)
    text_c(d, (CX, 116), c['sub'], F_CS, (215, 220, 235))
    base_y = 505; maxh = 85
    mx = max(c['bars']) if c['bars'] else 1
    won = t >= c['win_t']
    for side, x, col in (('a', LX, A_COL), ('b', RX, S_COL)):
        val = c[side]
        if c['count']:
            t0, t1 = c[side + '_t']
            k = ease((t - t0) / max(0.3, t1 - t0)) if t >= t0 else 0.0
        else:
            k = ease((t - c['t0'] + 0.0) / 0.5) if t > 0.0 else 1.0
            k = max(k, 1.0 if t >= 0 else 0)  # frame 1 already shows the years
        shown = val * k if c['count'] else val
        if c.get('txt'):
            s = c['txt'][0 if side == 'a' else 1] if t >= c[side + '_t'][0] - 0.05 else '?'
            k = 1.0
        else:
            fm = c['fmt'][0 if side == 'a' else 1] if isinstance(c['fmt'], tuple) else c['fmt']
            s = fm(shown) if (k > 0 or not c['count']) else '—'
        winner = won and c['win'] == side
        loser = won and c['win'] != side
        vcol = GOLD if winner else (col if not loser else tuple(int(v * 0.65) for v in col))
        vf = fit_font(s, 380, 118)
        text_c(d, (x, 228), s, vf, vcol, stroke=4, sfill=(0, 0, 0))
        if not c.get('txt') or t >= c[side + '_t'][0] - 0.05:
            text_c(d, (x, 318), c['unit'][0 if side == 'a' else 1], F_UNIT, (230, 232, 240))
        bh = 0 if not c['bars'] else maxh * (c['bars'][0 if side == 'a' else 1] / mx) * (k if c['count'] else ease((t + 0.6) / 0.6))
        bw = 170
        bc = (255, 205, 60, 255) if winner else ((*col, 220) if not loser else (*[int(v * 0.6) for v in col], 200))
        if bh > 2:
            d.rounded_rectangle((x - bw / 2, base_y - bh, x + bw / 2, base_y), 18, fill=bc)
        if winner:
            fl = max(0, 1 - (t - c['win_t']) / 0.6)
            if fl > 0:
                d.rounded_rectangle((x - 205, 160, x + 205, 342), 30, outline=(255, 230, 120, int(255 * fl)), width=8)
            text_c(d, (x + 165, 170), '+1', F(60, 'black'), GOLD, stroke=3, sfill=(0, 0, 0))
    if c.get('note') and t >= c.get('note_t', -1):
        text_c(d, (CX, 382), c['note'], F_NOTE, (190, 200, 225))

    return L

def badge_layer(t):
    """hook badge"""
    txt = '6 BARAVAR KATTA' if t < wt(0, 4) - 0.05 else 'KIM YUTADI?'
    f = F(90, 'black'); w = int(f.getlength(txt)) + 80
    L = Image.new('RGBA', (w, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rounded(d, (0, 0, w - 1, 159), 36, (255, 60, 70, 245) if t < wt(0, 4) - 0.05 else (255, 205, 60, 250))
    text_c(d, (w // 2, 82), txt, f, WHITE if t < wt(0, 4) - 0.05 else (20, 20, 30))
    return L
BADGE = None

# ---------- final card ----------
F_FIN = F(200, 'black'); F_FIN2 = F(86, 'black'); F_FIN3 = F(60, 'xb')
def final_layer(t):
    L = Image.new('RGBA', (W, 530), (0, 0, 0, 0)); d = ImageDraw.Draw(L, 'RGBA')
    rounded(d, (70, 0, 930, 520), 46, (8, 10, 24, 190), outline=(255, 205, 60, 220), width=5)
    k = ease((t - FINAL_T) / 0.45)
    text_c(d, (CX, 125), '3 : 2', F_FIN, GOLD, stroke=5, sfill=(0, 0, 0))
    text_c(d, (CX, 262), "O'ZBEKISTON!", F_FIN2, WHITE)
    if t > wt(6, 0) - 0.1:
        text_c(d, (CX, 345), 'Rozimisiz?', F_FIN3, (230, 235, 250))
    if t > wt(6, 1) - 0.2:
        pul = 1 + 0.06 * math.sin((t - wt(6, 1)) * 9)
        bt = Image.new('RGBA', (700, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(bt)
        rounded(bd, (0, 0, 699, 119), 60, (255, 60, 70, 255))
        text_c(bd, (330, 60), 'IZOHDA YOZING', F(66, 'black'), WHITE)
        # small down arrow
        bd.polygon([(625, 42), (665, 42), (645, 78)], fill=WHITE)
        paste_scaled(L, bt, CX, 445, pul)
    return L

# ---------- captions ----------
F_CAP = F(64, 'black')
ALLW = [(w['w'], w['t0'], w['t1'], si) for si, g in enumerate(segs) for w in g['words']]
def draw_captions(im, t):
    if t > VOICE_LEN + 0.2: return
    # current segment, show words of that segment in chunks of <= 4 words (by chunk containing active word)
    cur = None
    for i, (w, t0, t1, si) in enumerate(ALLW):
        if t0 - 0.05 <= t: cur = i
    if cur is None: return
    si = ALLW[cur][3]
    seg_idx = [i for i, x in enumerate(ALLW) if x[3] == si]
    pos = seg_idx.index(cur)
    # build chunks greedily by width
    chunks = []; ch = []
    for i in seg_idx:
        test = ' '.join(ALLW[j][0] for j in ch + [i])
        if ch and (F_CAP.getlength(test) > 780 or len(ch) >= 4): chunks.append(ch); ch = []
        ch.append(i)
    if ch: chunks.append(ch)
    chunk = next(c for c in chunks if cur in c)
    if t > ALLW[chunk[-1]][2] + 0.5 and chunk[-1] == seg_idx[-1]: return
    words = [ALLW[j][0] for j in chunk]
    txt = ' '.join(words); tw = F_CAP.getlength(txt)
    d = ImageDraw.Draw(im, 'RGBA')
    y = 1445
    rounded(d, (CX - tw / 2 - 30, y - 52, CX + tw / 2 + 30, y + 52), 26, (0, 0, 0, 150))
    x = CX - tw / 2
    for j in chunk:
        w = ALLW[j][0]
        active = ALLW[j][1] - 0.05 <= t
        col = (255, 225, 77) if j == cur else (WHITE if active else (200, 200, 210))
        d.text((x, y), w, font=F_CAP, fill=col, anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
        x += F_CAP.getlength(w + ' ')

# ---------- frame ----------
def frame(t, loopback=False):
    im = background(t).convert('RGBA')
    sc = score_at(t)
    pop = {}
    for c in CATS:
        if t >= c['win_t']: pop[c['win']] = t - c['win_t']
    if t >= LOOP_T + 0.4: pop = {}
    draw_top(im, t, sc, pop)
    # card selection & slide transition
    idx = 0
    for i, c in enumerate(CATS):
        if t >= c['t0']: idx = i
    final = t >= FINAL_T
    def card_at(i, tt):
        return final_layer(tt) if i == len(CATS) else card_layer(CATS[i], tt)
    cur_i = len(CATS) if final else idx
    start = FINAL_T if final else CATS[idx]['t0']
    p = (t - start) / 0.4 if cur_i > 0 else 1.0
    cy = 820 + 265
    if p < 1:
        e = ease_io(p)
        prev = card_at(cur_i - 1, t)
        paste_scaled(im, prev, W / 2 - e * 1100, cy, 1 - 0.1 * e, 1 - e)
        paste_scaled(im, card_at(cur_i, t), W / 2 + (1 - e) * 1100, cy, 0.9 + 0.1 * e, e)
    else:
        paste_scaled(im, card_at(cur_i, t), W / 2, cy, 1.0)
    # hook badge during cat0 (0 .. cat1 start)
    if t < wt(1, 0) - 0.1:
        ang = 6 * math.sin(t * 5)
        b = badge_layer(t).rotate(ang, expand=True, resample=Image.BICUBIC)
        paste_scaled(im, b, CX, 1290, 1 + 0.05 * math.sin(t * 8))
    draw_captions(im, t)
    out = im.convert('RGB')
    if t >= LOOP_T:
        # crossfade to frame-1 composition for seamless loop
        k = ease_io((t - LOOP_T) / (DUR - LOOP_T))
        f1 = FRAME1 if FRAME1 is not None else frame(0.0)
        out = Image.blend(out, f1, k)
    return out

FRAME1 = None

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:
        FRAME1 = frame(0.0)
        for s in sys.argv[2].split(','):
            frame(float(s)).save('prev_%s.jpg' % s, quality=88)
        sys.exit()
    FRAME1 = frame(0.0)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', 'video_only.mp4'], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print('frame', i, '/', n, flush=True)
    p.stdin.close(); p.wait()
    print('video done')
