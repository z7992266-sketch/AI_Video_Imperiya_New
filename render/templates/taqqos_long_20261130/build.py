"""Taqqos long 30 Nov 2026 — Dunyoni o'zgartirgan 5 ta allomamiz. 1920x1080 30fps (own graphics + CC photos).
Palette 'lapis & gold'. Usage: build.py timeline | render A B out.mp4 | still t1,t2"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = os.path.dirname(os.path.abspath(__file__)) + '/'
A = S + 'a/'
W, H, FPS = 1920, 1080, 30
F = '/usr/share/fonts/opentype/inter/'
BLK = F + 'InterDisplay-Black.otf'; XB = F + 'InterDisplay-ExtraBold.otf'; BD = F + 'Inter-Bold.otf'; SB = F + 'Inter-SemiBold.otf'; MD = F + 'Inter-Medium.otf'
BG = (6, 26, 36); BG2 = (14, 58, 72); GOLD = (236, 186, 74); WH = (250, 246, 236); TQ = (70, 205, 196); GR = (150, 175, 180)
DARK = (4, 14, 20)

_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(4, int(s)))
    return _fc[k]
def cl(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, t0, d=0.5): return cl((t - t0) / d)

CRED = {}
for e in json.load(open(S + 'credits.json')):
    a = e['artist'][:38]
    CRED[e['k']] = '%s / %s / Wikimedia Commons' % (a, e['license'])

_ic = {}
def img(k):
    if k not in _ic:
        if len(_ic) > 14: _ic.clear()
        _ic[k] = Image.open(A + 'lg_%s.jpg' % k).convert('RGB')
    return _ic[k]

def kb(k, p, move='in', amt=0.12, focus=(0.5, 0.5)):
    im = img(k); iw, ih = im.size
    base = min(iw / W, ih / H); e = ease(p) * 0.4 + p * 0.6
    if move == 'in': z0, z1, dx, dy = 1.0, 1 + amt, 0, 0
    elif move == 'out': z0, z1, dx, dy = 1 + amt, 1.0, 0, 0
    elif move == 'right': z0 = z1 = 1 + amt; dx, dy = 1, 0
    elif move == 'left': z0 = z1 = 1 + amt; dx, dy = -1, 0
    elif move == 'down': z0 = z1 = 1 + amt; dx, dy = 0, 1
    else: z0 = z1 = 1 + amt; dx, dy = 0, -1
    z = z0 + (z1 - z0) * e; cw, ch = W * base / z, H * base / z
    cx = focus[0] * iw + dx * (e - 0.5) * (iw - cw) * 0.9; cy = focus[1] * ih + dy * (e - 0.5) * (ih - ch) * 0.9
    cx = min(max(cx, cw / 2), iw - cw / 2); cy = min(max(cy, ch / 2), ih - ch / 2)
    return im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)

def darken(im, a): return Image.blend(im, Image.new('RGB', (W, H), DARK), a)

_bgc = {}
def grad_bg(t):
    """dark lapis background with slowly drifting girih-like star pattern"""
    if 'base' not in _bgc:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
        c0 = np.array(BG2, np.float32); c1 = np.array(BG, np.float32)
        r = np.sqrt(((x - 0.5) * 1.5) ** 2 + ((y - 0.42) * 1.2) ** 2).clip(0, 1)[..., None]
        arr = c0 * (1 - r) + c1 * r
        _bgc['base'] = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        # pattern tile (8-point stars) bigger than screen
        pt = Image.new('RGBA', (W + 240, H + 240), (0, 0, 0, 0)); d = ImageDraw.Draw(pt)
        for gy in range(0, H + 240, 120):
            for gx in range(0, W + 240, 120):
                cx, cy = gx + (60 if (gy // 120) % 2 else 0), gy
                for rot in (0, 45):
                    pts = [(cx + 34 * math.cos(math.radians(a + rot)), cy + 34 * math.sin(math.radians(a + rot))) for a in (0, 90, 180, 270)]
                    d.polygon(pts, outline=(236, 186, 74, 20))
        _bgc['pat'] = pt
    im = _bgc['base'].copy().convert('RGBA')
    off = int((t * 14) % 120)
    im.alpha_composite(_bgc['pat'].crop((off, off, off + W, off + H)))
    return im.convert('RGB')

# ---------- drawing helpers ----------
def txt(d, xy, s, f, fill=WH, anchor='mm', sh=4, alpha=255):
    alpha = int(cl(alpha, 0, 255))
    if alpha <= 0: return
    if sh: d.text((xy[0] + sh, xy[1] + sh), s, font=f, fill=(0, 0, 0, int(150 * alpha / 255)), anchor=anchor)
    fl = fill[:3] + (alpha,)
    d.text(xy, s, font=f, fill=fl, anchor=anchor)

def pill(d, xy, s, f, bg=GOLD, fg=BG, anchor='mm', pad=22, alpha=255):
    alpha = int(cl(alpha, 0, 255))
    if alpha <= 0: return
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    d.rounded_rectangle((bb[0] - pad, bb[1] - pad * 0.6, bb[2] + pad, bb[3] + pad * 0.6), 14, fill=bg[:3] + (int(alpha * (bg[3] / 255 if len(bg) == 4 else 1)),))
    d.text(xy, s, font=f, fill=fg + (alpha,), anchor=anchor)

def countnum(v0, v1, p, fmt='{:,.0f}'):
    v = v0 + (v1 - v0) * eout(p)
    return fmt.format(v).replace(',', ' ')

def lower3(d, t, name, sub):
    a = eout(ramp(t, 0.3, 0.6)); x = int(-700 + 770 * a)
    if a <= 0: return
    d.rounded_rectangle((x, 760, x + 900, 900), 18, fill=(4, 14, 20, 200))
    d.rectangle((x, 760, x + 12, 900), fill=GOLD + (255,))
    txt(d, (x + 40, 805), name, font(BLK, 54), anchor='lm', sh=0)
    txt(d, (x + 40, 862), sub, font(SB, 34), fill=GOLD, anchor='lm', sh=0)

def ornament(d, cx, cy, r, alpha=255, rot=0, col=GOLD):
    for k in (0, 45):
        pts = [(cx + r * math.cos(math.radians(a + k + rot)), cy + r * math.sin(math.radians(a + k + rot))) for a in (0, 90, 180, 270)]
        d.polygon(pts, outline=col + (int(alpha),), width=4)
    d.ellipse((cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), outline=col + (int(alpha),), width=3)

class Ctx:
    def __init__(self, t, D): self.t, self.D = t, D; self.p = t / max(D, 0.01)

# ---------- scene overlays ----------
def sc_none(c, P, d): pass

def sc_pill(c, P, d):
    t = c.t
    if P.get('l3'): lower3(d, t, *P['l3'])
    if P.get('top'):
        s = back(ramp(t, P.get('top_t', 0.4), 0.6))
        if s > 0.03: pill(d, (W // 2, 190), P['top'], font(BLK, int(64 * s)), alpha=255 * min(1, s * 2))
    if P.get('mid'):
        a = ramp(t, P.get('mid_t', 0.8), 0.6)
        txt(d, (W // 2, 480), P['mid'], font(BLK, P.get('mid_size', 130)), fill=P.get('mid_col', WH), alpha=255 * a, sh=6)
    if P.get('bottom'):
        a = ramp(t, P.get('bottom_t', 2.0), 0.6)
        pill(d, (W // 2, P.get('bottom_y', 640)), P['bottom'], font(XB, 46), bg=(4, 14, 20, 220), fg=GOLD, alpha=255 * a)
    if P.get('counter'):
        v0, v1, fmt, lab, t0 = P['counter']
        a = ramp(t, t0, 0.4)
        if a > 0:
            y = P.get('counter_y', 470)
            txt(d, (W // 2, y), countnum(v0, v1, ramp(t, t0, 2.0), fmt), font(BLK, 220), fill=GOLD, alpha=255 * a, sh=8)
            pill(d, (W // 2, y + 165), lab, font(XB, 48), bg=(4, 14, 20, 210), fg=WH, alpha=255 * ramp(t, t0 + 0.6, 0.5))

def sc_hook(c, P, d):
    t = c.t
    word = 'ALGORITM'; n = int(len(word) * cl(t / 1.4)) if t < 1.4 else len(word)
    sc = 1 + 0.03 * math.sin(t * 4)
    txt(d, (W // 2, 420), word[:max(1, n)], font(BLK, int(230 * sc)), fill=GOLD, sh=8)
    if t < 2.0 and int(t * 4) % 2 == 0:
        pass
    a = ramp(t, 1.4, 0.5)
    txt(d, (W // 2, 600), "bu so'z — bir allomamizning ismi", font(XB, 64), alpha=255 * a)
    s = back(ramp(t, 6.5, 0.6))
    if s > 0.03: pill(d, (W // 2, 170), '5 ALLOMA · 5 KASHFIYOT', font(BLK, int(70 * s)), alpha=255 * min(1, s * 2))

def sc_hook2(c, P, d):
    t = c.t
    parts = [('365', 'kun'), ('6', 'soat'), ('10', 'daqiqa'), ('8', 'soniya')]
    x0 = W // 2 - 690
    for i, (v, u) in enumerate(parts):
        a = ramp(t, 0.3 + i * 0.35, 0.4)
        x = x0 + i * 460 if i else x0
        x = [W // 2 - 600, W // 2 - 170, W // 2 + 200, W // 2 + 580][i]
        txt(d, (x, 420 - int(30 * (1 - eout(a)))), v, font(BLK, 170), fill=GOLD, alpha=255 * a, sh=6)
        txt(d, (x, 540), u, font(XB, 48), alpha=255 * a)
    a = ramp(t, 2.0, 0.5)
    txt(d, (W // 2, 660), 'Samarqand · qariyb 600 yil oldin', font(SB, 46), alpha=255 * a)
    s = back(ramp(t, 5.0, 0.6))
    if s > 0.03: pill(d, (W // 2, 180), 'ENG HAYRATLANARLISI — OXIRIDA', font(BLK, int(62 * s)), alpha=255 * min(1, s * 2))

PEOPLE = [('Xorazmiy', '~780', 780), ('Buxoriy', '810', 810), ('Beruniy', '973', 973), ('Ibn Sino', '980', 980), ("Ulug'bek", '1394', 1394)]
def sc_timeline(c, P, d):
    t = c.t; x0, x1, y = 200, W - 200, 520
    pr = eout(ramp(t, 0.2, 3.0)); xe = x0 + (x1 - x0) * pr
    d.line((x0, y, xe, y), fill=GOLD + (255,), width=8)
    txt(d, (x0, y + 70), '700', font(SB, 34), fill=GR); txt(d, (x1, y + 70), '1450', font(SB, 34), fill=GR)
    txt(d, (W // 2, 200), "1 ZAMIN · 5 ALLOMA · 700 YIL", font(BLK, 70), fill=WH, alpha=255 * ramp(t, 0.1, 0.5))
    for i, (nm, yr, v) in enumerate(PEOPLE):
        x = x0 + (x1 - x0) * (v - 700) / 750
        a = ramp(t, 0.6 + 0.55 * i, 0.4)
        if a <= 0 or x > xe + 5: continue
        up = i % 2 == 0; yy = y - 120 if up else y + 150
        if i == 3: yy = y + 230
        r = 18 * back(a)
        d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (255,), outline=WH + (255,), width=3)
        d.line((x, y + (-r if up else r), x, yy + (40 if up else -40)), fill=WH + (int(160 * a),), width=2)
        txt(d, (x, yy), nm, font(XB, 48), alpha=255 * a)
        txt(d, (x, yy + 44), yr, font(SB, 32), fill=GOLD, alpha=255 * a)
    a = ramp(t, 4.5, 0.6)
    pill(d, (W // 2, 905), 'Xorazm  ·  Buxoro  ·  Samarqand', font(XB, 48), bg=(4, 14, 20, 220), fg=TQ, alpha=255 * a)

def sc_title(c, P, d):
    t = c.t; a = eout(ramp(t, 0.1, 0.7))
    ornament(d, W // 2, 300, 70 * (0.6 + 0.4 * a), alpha=220 * a, rot=t * 20)
    txt(d, (W // 2, 420 - int(40 * (1 - a))), P['num'], font(XB, 56), fill=GOLD, alpha=255 * a)
    s = back(ramp(t, 0.35, 0.7))
    if s > 0.03: txt(d, (W // 2, 540), P['title'], font(BLK, int(110 * s)), sh=6)
    w = int(700 * eout(ramp(t, 0.6, 0.8)))
    if w: d.rectangle((W // 2 - w // 2, 630, W // 2 + w // 2, 637), fill=GOLD + (255,))
    txt(d, (W // 2, 700), P['sub'], font(SB, 44), alpha=255 * ramp(t, 0.9, 0.6))

def sc_algebra(c, P, d):
    t = c.t
    a = ramp(t, 0.2, 0.5)
    m = ramp(t, 10.5, 1.0)
    if m < 1: txt(d, (W // 2, 330), 'AL-JABR', font(BLK, 170), fill=WH, alpha=255 * a * (1 - m), sh=6)
    if m > 0: txt(d, (W // 2, 330), 'ALGEBRA', font(BLK, int(170 * (0.8 + 0.2 * back(m)))), fill=GOLD, alpha=255 * m, sh=6)
    a2 = ramp(t, 1.5, 0.6)
    pill(d, (W // 2, 520), '~820-yil  ·  Bag\'dod  ·  Baytul Hikma', font(XB, 44), bg=(4, 14, 20, 220), fg=TQ, alpha=255 * a2)
    a3 = ramp(t, 3.0, 0.7)
    txt(d, (W // 2, 680), 'x² + 10x = 39   →   x = 3', font(BLK, 76), fill=WH, alpha=255 * a3)
    txt(d, (W // 2, 760), "Xorazmiy kitobidagi mashhur masala", font(MD, 32), fill=GR, alpha=255 * a3)

def sc_algoritm(c, P, d):
    t = c.t
    a = ramp(t, 0.3, 0.5)
    txt(d, (W // 2, 260), 'Algoritmi de numero Indorum', font(SB, 54), fill=GR, alpha=255 * a)
    txt(d, (W // 2, 320), '(lotincha tarjima, XII asr)', font(MD, 34), fill=GR, alpha=255 * a)
    s1 = ramp(t, 1.2, 0.6); s2 = ramp(t, 11.5, 0.8)
    txt(d, (W // 2, 480), 'AL-XORAZMIY', font(BLK, 120), alpha=255 * s1 * (1 - s2 * 0.6), sh=6)
    ar = ramp(t, 6.8, 0.6)
    txt(d, (W // 2, 600), '↓', font(BLK, 90), fill=GOLD, alpha=255 * ar)
    txt(d, (W // 2, 730), 'ALGORITMI', font(BLK, 120), fill=WH, alpha=255 * ar * (1 - s2), sh=6)
    if s2 > 0: txt(d, (W // 2, 730), 'ALGORITM', font(BLK, int(140 * (0.8 + 0.2 * back(s2)))), fill=GOLD, alpha=255 * s2, sh=6)

def sc_phone(c, P, d):
    t = c.t; cx, cy = W // 2, 470
    a = eout(ramp(t, 0.0, 0.7)); yo = int(400 * (1 - a))
    d.rounded_rectangle((cx - 210, cy - 400 + yo, cx + 210, cy + 400 + yo), 48, fill=(20, 24, 30, 255), outline=(200, 200, 210, 255), width=6)
    d.rounded_rectangle((cx - 185, cy - 370 + yo, cx + 185, cy + 370 + yo), 34, fill=(240, 242, 245, 255))
    d.rounded_rectangle((cx - 50, cy - 362 + yo, cx + 50, cy - 340 + yo), 10, fill=(20, 24, 30, 255))
    items = [('', 'Qidiruv', 0.6), ('', 'Xarita', 2.2), ('', 'Video', 3.6)]
    for i, (ic, lab, t0) in enumerate(items):
        b = ramp(t, t0, 0.5)
        if b <= 0: continue
        y = cy - 260 + i * 190 + yo
        d.rounded_rectangle((cx - 160, y - 70, cx + 160, y + 70), 20, fill=(255, 255, 255, int(255 * b)), outline=(220, 224, 230, int(255 * b)), width=2)
        col = [TQ, (230, 90, 80), GOLD][i]
        d.ellipse((cx - 140, y - 40, cx - 60, y + 40), fill=col + (int(255 * b),))
        if i == 0:
            d.ellipse((cx - 118, y - 22, cx - 86, y + 10), outline=(255, 255, 255, int(255 * b)), width=6); d.line((cx - 90, y + 6, cx - 74, y + 24), fill=(255, 255, 255, int(255 * b)), width=7)
        elif i == 1:
            d.ellipse((cx - 115, y - 28, cx - 85, y + 2), fill=(255, 255, 255, int(255 * b))); d.polygon([(cx - 113, y - 6), (cx - 87, y - 6), (cx - 100, y + 26)], fill=(255, 255, 255, int(255 * b)))
        else:
            d.polygon([(cx - 112, y - 22), (cx - 112, y + 22), (cx - 80, y)], fill=(255, 255, 255, int(255 * b)))
        txt(d, (cx - 40, y), lab, font(BD, 34), fill=(30, 34, 40), anchor='lm', sh=0, alpha=255 * b)
    for i, t0 in enumerate((1.2, 2.8, 4.2)):
        b = ramp(t, t0, 0.5)
        y = cy - 260 + i * 190 + yo
        pill(d, (cx + 420, y), 'ALGORITM', font(BLK, 48), alpha=255 * b)
    b = ramp(t, 9.0, 0.6)
    pill(d, (cx - 560, 470), 'har kuni · milliardlab odam', font(XB, 44), bg=(4, 14, 20, 220), fg=GOLD, alpha=255 * b)

def sc_question(c, P, d):
    t = c.t; a = eout(ramp(t, 0.0, 0.5))
    d.rounded_rectangle((260, 230 - int(40 * (1 - a)), W - 260, 700), 30, fill=(4, 14, 20, int(215 * a)), outline=GOLD + (int(255 * a),), width=4)
    txt(d, (W // 2, 310), 'SIZNINGCHA?', font(BLK, 64), fill=GOLD, alpha=255 * a)
    y = 430
    for line in P['q'].split('\n'):
        txt(d, (W // 2, y), line, font(XB, 58), alpha=255 * ramp(t, 0.3, 0.5)); y += 76
    if P.get('opts'):
        n = len(P['opts']); xs = [W // 2 + (i - (n - 1) / 2) * 380 for i in range(n)]
        for i, (x, o) in enumerate(zip(xs, P['opts'])):
            b = back(ramp(t, 1.0 + i * 0.3, 0.5))
            if b > 0.03: pill(d, (int(x), 630), o, font(BLK, int(56 * b)), bg=(30, 80, 96), fg=WH)
    # countdown ring during the hold
    rem = c.D - t
    if rem < 2.4:
        k = cl(rem / 2.2); d.arc((W // 2 - 60, 760, W // 2 + 60, 880), -90, -90 + 360 * k, fill=GOLD + (255,), width=10)
        txt(d, (W // 2, 820), str(max(1, int(math.ceil(rem)))), font(BLK, 56))

def sc_funnel(c, P, d):
    t = c.t
    rows = [(600000, '~600 000', "o'rganilgan hadis (rivoyatlarga ko'ra)", 5.2, 1.0), (7563, '7 000+', 'kitobga kirgan (takrorlari bilan)', 11.0, 0.5), (2600, '~2 600', 'takrorsiz', 12.2, 0.28)]
    txt(d, (W // 2, 150), "«AL-JOME' AS-SAHIH»", font(BLK, 68), fill=GOLD, alpha=255 * ramp(t, 0.2, 0.5))
    for i, (v, s, lab, t0, wf) in enumerate(rows):
        a = ramp(t, t0, 0.5)
        if a <= 0: continue
        y = 300 + i * 215; w = int(1500 * wf * eout(a))
        col = [(40, 110, 128), (60, 160, 170), GOLD][i]
        d.rounded_rectangle((W // 2 - w // 2, y - 62, W // 2 + w // 2, y + 62), 20, fill=col + (230,))
        num = countnum(0, v, ramp(t, t0, 1.6)) if i == 0 and t < t0 + 1.6 else s
        txt(d, (W // 2, y - 8), num, font(BLK, 84), fill=WH if i < 2 else BG, alpha=255 * a, sh=0)
        txt(d, (W // 2, y + 100), lab, font(SB, 36), alpha=255 * a)

def sc_earth(c, P, d):
    t = c.t
    R = 330; ex, ey = W // 2 - 260, 600 + R  # earth centre (below)
    a = eout(ramp(t, 0.0, 0.8))
    d.ellipse((ex - R, ey - R, ex + R, ey + R), fill=(26, 96, 140, int(255 * a)), outline=TQ + (int(255 * a),), width=5)
    # mountain on top
    m = eout(ramp(t, 4.5, 0.8)); mh = 120 * m
    top = (ex, ey - R - mh)
    d.polygon([(ex - 90, ey - R + 12), top, (ex + 90, ey - R + 12)], fill=(150, 120, 80, int(255 * m)))
    if m > 0.5: txt(d, (ex - 150, ey - R - mh / 2), 'h', font(BLK, 54), fill=GOLD, alpha=255 * m)
    # tangent line from top to horizon
    g = ramp(t, 8.0, 1.5)
    if g > 0:
        Rt = R + mh; ang = math.acos(R / Rt)
        hx, hy = ex + R * math.sin(ang), ey - R * math.cos(ang)
        px = top[0] + (hx - top[0]) * g; py = top[1] + (hy - top[1]) * g
        d.line((top[0], top[1], px, py), fill=GOLD + (255,), width=5)
        d.line((top[0], top[1], top[0] + 420, top[1]), fill=WH + (int(160 * g),), width=3)
        if g >= 1:
            d.ellipse((hx - 10, hy - 10, hx + 10, hy + 10), fill=GOLD + (255,))
            txt(d, (top[0] + 200, top[1] + 34), 'θ', font(BLK, 54), fill=GOLD)
            txt(d, (hx + 40, hy - 20), 'ufq', font(SB, 36), anchor='lm')
    r = ramp(t, 12.0, 0.6)
    if r > 0:
        d.line((ex, ey, ex, ey - R), fill=WH + (int(255 * r),), width=4)
        txt(d, (ex + 40, ey - R / 2 + 60), 'R = ?', font(BLK, 60), fill=WH, anchor='lm', alpha=255 * r)
    f = ramp(t, 14.5, 0.7)
    d.rounded_rectangle((1180, 300, 1800, 560), 24, fill=(4, 14, 20, int(215 * f)), outline=GOLD + (int(255 * f),), width=3)
    txt(d, (1490, 370), 'Beruniy usuli', font(XB, 44), fill=GOLD, alpha=255 * f)
    txt(d, (1490, 470), 'R = h·cosθ / (1 − cosθ)', font(BLK, 48), alpha=255 * f)
    pill(d, (W // 2, 150), "1 TOG' + 1 BURCHAK = YER RADIUSI", font(BLK, 56), alpha=255 * ramp(t, 0.4, 0.6))

def sc_radius(c, P, d):
    t = c.t
    rows = [('Beruniy · ~1020-yillar', 6340, '~6 340 km', TQ, 0.6), ("Bugungi o'lchov", 6371, '6 371 km', GOLD, 3.5)]
    txt(d, (W // 2, 160), 'YERNING RADIUSI', font(BLK, 74), alpha=255 * ramp(t, 0.1, 0.5))
    for i, (lab, v, s, col, t0) in enumerate(rows):
        a = ramp(t, t0, 0.4)
        if a <= 0: continue
        y = 340 + i * 200; w = int(1300 * (v / 6371) * eout(ramp(t, t0, 1.6)))
        txt(d, (300, y - 70), lab, font(XB, 42), anchor='lm', alpha=255 * a)
        d.rounded_rectangle((300, y - 36, 300 + w, y + 46), 14, fill=col + (255,))
        txt(d, (300 + w - 20, y + 5), countnum(0, v, ramp(t, t0, 1.6)) + ' km', font(BLK, 50), fill=BG, anchor='rm', sh=0, alpha=255 * a)
    b = back(ramp(t, 8.8, 0.6))
    if b > 0.03: pill(d, (W // 2, 790), 'FARQ: 1% DAN HAM KAM', font(BLK, int(70 * b)), alpha=255 * min(1, b * 2))

def sc_years(c, P, d):
    t = c.t; x0, x1, y = 220, W - 220, 520
    txt(d, (W // 2, 170), P['title'], font(BLK, 70), alpha=255 * ramp(t, 0.1, 0.5))
    y0, y1 = P['range']
    d.line((x0, y, x1, y), fill=(80, 110, 120, 255), width=6)
    for yr in range(y0, y1 + 1, P.get('step', 100)):
        x = x0 + (x1 - x0) * (yr - y0) / (y1 - y0)
        d.line((x, y - 14, x, y + 14), fill=GR + (255,), width=3)
        txt(d, (x, y + 50), P.get('lab', lambda v: str(v))(yr), font(SB, 32), fill=GR)
    a0, a1, t0 = P['bar']
    pr = eout(ramp(t, t0, 3.0))
    xa = x0 + (x1 - x0) * (a0 - y0) / (y1 - y0); xb = xa + ((x0 + (x1 - x0) * (a1 - y0) / (y1 - y0)) - xa) * pr
    if pr > 0: d.rounded_rectangle((xa, y - 30, xb, y + 30), 14, fill=GOLD + (255,))
    for (yr, lab, tt, up) in P['marks']:
        a = ramp(t, tt, 0.5)
        if a <= 0: continue
        x = x0 + (x1 - x0) * (yr - y0) / (y1 - y0); yy = y - 150 if up else y + 170
        d.line((x, y + (-30 if up else 30), x, yy + (40 if up else -40)), fill=WH + (int(200 * a),), width=3)
        txt(d, (x, yy), lab, font(XB, 42), alpha=255 * a)
    b = back(ramp(t, P['big_t'], 0.6))
    if b > 0.03: pill(d, (W // 2, 860), P['big'], font(BLK, int(66 * b)), alpha=255 * min(1, b * 2))

def sc_yearclock(c, P, d):
    t = c.t
    txt(d, (W // 2, 140), 'BIR YIL UZUNLIGI', font(BLK, 70), alpha=255 * ramp(t, 0.1, 0.5))
    rows = [("Ulug'bek · 1437", ['365', '6', '10', '8'], TQ, 0.5), ("Bugungi o'lchov", ['365', '6', '9', '10'], GOLD, 6.0)]
    units = ['kun', 'soat', 'daqiqa', 'soniya']
    for r, (lab, vals, col, t0) in enumerate(rows):
        a = ramp(t, t0, 0.5)
        if a <= 0: continue
        y = 330 + r * 240
        txt(d, (230, y), lab, font(XB, 42), fill=col, anchor='lm', alpha=255 * a)
        for i, (v, u) in enumerate(zip(vals, units)):
            b = ramp(t, t0 + 0.6 + i * 0.6, 0.4)
            x = 800 + i * 280
            d.rounded_rectangle((x - 120, y - 70, x + 120, y + 60), 16, fill=(4, 14, 20, int(220 * b)), outline=col + (int(255 * b),), width=3)
            txt(d, (x, y - 10), v, font(BLK, 86), alpha=255 * b, sh=0)
            txt(d, (x, y + 90), u, font(SB, 30), fill=GR, alpha=255 * b)
    b = back(ramp(t, 8.0, 0.7))
    if b > 0.03: pill(d, (W // 2, 880), 'FARQ ≈ 58 SONIYA', font(BLK, int(84 * b)), alpha=255 * min(1, b * 2))

def sc_recap(c, P, d):
    t = c.t
    items = [('Xorazmiy', 'algebra · algoritm'), ('Buxoriy', "«Sahih» to'plami"), ('Beruniy', 'Yer radiusi'), ('Ibn Sino', '«Tib qonunlari»'), ("Ulug'bek", 'yil: ±58 soniya')]
    txt(d, (W // 2, 140), '5 ALLOMA · 5 MEROS', font(BLK, 70), fill=GOLD, alpha=255 * ramp(t, 0.1, 0.5))
    for i, (nm, s) in enumerate(items):
        a = ramp(t, [1.6, 3.6, 6.2, 8.0, 10.4][i], 0.5)
        if a <= 0: continue
        x = 220 + i * 370; y = 480 - int(40 * (1 - eout(a)))
        d.rounded_rectangle((x - 165, y - 190, x + 165, y + 190), 26, fill=(4, 14, 20, int(215 * a)), outline=GOLD + (int(255 * a),), width=3)
        ornament(d, x, y - 95, 44, alpha=230 * a)
        txt(d, (x, y + 30), nm, font(BLK, 46), alpha=255 * a)
        txt(d, (x, y + 100), s, font(SB, 27), fill=TQ, alpha=255 * a)
    b = ramp(t, 14.4, 0.6)
    pill(d, (W // 2, 800), "bir zamin — O'zbekiston", font(XB, 50), bg=(4, 14, 20, 220), fg=GOLD, alpha=255 * b)

def sc_vote(c, P, d):
    t = c.t
    txt(d, (W // 2, 150), 'KIM DUNYONI ENG KO\'P O\'ZGARTIRGAN?', font(BLK, 62), fill=GOLD, alpha=255 * ramp(t, 0.1, 0.5))
    names = ['Xorazmiy', 'Buxoriy', 'Beruniy', 'Ibn Sino', "Ulug'bek"]
    for i, nm in enumerate(names):
        a = ramp(t, 3.8 + i * 0.9, 0.4)
        if a <= 0: continue
        y = 290 + i * 112; x = 560 + int(60 * (1 - eout(a)))
        d.rounded_rectangle((x, y - 44, x + 800, y + 44), 16, fill=(255, 255, 255, int(30 * a)))
        d.ellipse((x + 20, y - 34, x + 88, y + 34), fill=GOLD + (int(255 * a),))
        txt(d, (x + 54, y), str(i + 1), font(BLK, 46), fill=BG, sh=0, alpha=255 * a)
        txt(d, (x + 120, y), nm, font(XB, 50), anchor='lm', alpha=255 * a)
    pill(d, (W // 2, 880), 'Raqamini izohlarda yozing 👇'.replace(' 👇', ''), font(XB, 50), bg=(4, 14, 20, 220), fg=GOLD, alpha=255 * ramp(t, 8.0, 0.6))

def sc_end(c, P, d):
    t = c.t
    ornament(d, W // 2, 330, 90, alpha=230 * ramp(t, 0.1, 0.6), rot=t * 15)
    txt(d, (W // 2, 500), 'TAQQOS', font(BLK, 150), fill=GOLD, alpha=255 * ramp(t, 0.2, 0.6), sh=6)
    s = back(ramp(t, 1.0, 0.6))
    if s > 0.03: pill(d, (W // 2, 660), "OBUNA BO'LING", font(BLK, int(70 * s)), bg=(220, 40, 40), fg=WH, alpha=255 * min(1, s * 2))
    txt(d, (W // 2, 790), 'Keyingi videoda yana bir taqqos — kanalda kuting', font(SB, 42), alpha=255 * ramp(t, 2.0, 0.6))

# scene table: type -> (photos [(key, move, dark)], overlay, params). photos=None -> pattern background
L3 = lambda a, b: {'l3': (a, b)}
SCENES = {
 'hook': ([('star1', 'in', 0.45), ('obs1', 'right', 0.5)], sc_hook, {}),
 'hook2': ([('reg1', 'out', 0.55), ('obs2', 'left', 0.55), ('star3', 'in', 0.5)], sc_hook2, {}),
 'timeline': (None, sc_timeline, {}),
 'title1': ([('khi1', 'in', 0.55)], sc_title, {'num': "1-BO'LIM", 'title': 'AL-XORAZMIY', 'sub': '~780 – ~850 · Xorazm'}),
 'khw_bio': ([('khw1', 'up', 0.35), ('khi4', 'right', 0.4), ('isl2', 'in', 0.4)], sc_pill, L3('Muhammad al-Xorazmiy', '~780–850 · Xorazm → Bag\'dod')),
 'khw_lib': ([('lib', 'down', 0.3), ('khi2', 'left', 0.45), ('isl1', 'in', 0.45)], sc_pill, {'top': 'BAYTUL HIKMA · DONISHMANDLIK UYI', 'counter': (0, 2400, '{:,.0f}+', "joy koordinatasi · «Yer surati»", 10.2), 'counter_y': 430}),
 'algebra': (None, sc_algebra, {}),
 'algoritm': (None, sc_algoritm, {}),
 'phone': (None, sc_phone, {}),
 'q1': (None, sc_question, {'q': "Xorazmiyning algebra kitobi\nYevropada qachon tarjima qilingan?", 'opts': ['1145', '1492', '1789']}),
 'a1': ([('khi5', 'in', 0.6), ('khi3', 'right', 0.6)], sc_pill, {'counter': (1000, 1145, '{:.0f}', 'Robert Chesterlik · lotincha tarjima', 0.3), 'bottom': "Yevropa algebrani shu kitobdan o'rgandi", 'bottom_t': 6.3, 'bottom_y': 820}),
 'crater': ([('khw2', 'in', 0.25)], sc_pill, {'top': "OYDA «AL-XORAZMIY» KRATERI BOR", 'top_t': 0.3}),
 'title2': ([('bukh1', 'in', 0.55)], sc_title, {'num': "2-BO'LIM", 'title': 'IMOM BUXORIY', 'sub': '810 – 870 · Buxoro'}),
 'bux_bio': ([('bukh2', 'right', 0.4), ('ark1', 'in', 0.4), ('kal1', 'up', 0.4), ('bukh3', 'left', 0.4)], sc_pill, dict(L3('Imom Buxoriy', '810–870 · Buxoro'), top="16 YOSHIDA ILM SAFARIGA", top_t=9.0)),
 'bux_count': (None, sc_funnel, {}),
 'bux_16': ([('imb1', 'in', 0.6), ('ark2', 'right', 0.6)], sc_pill, {'mid': '16 YIL', 'mid_size': 200, 'mid_col': GOLD, 'mid_t': 0.3, 'bottom': '~230 hadisdan atigi 1 tasi kitobga kirgan', 'bottom_t': 3.0}),
 'bux_complex': ([('imb2', 'in', 0.35), ('imb3', 'right', 0.35), ('imb4', 'out', 0.35)], sc_pill, {'top': 'IMOM BUXORIY MAJMUASI', 'bottom': "Xartang · Samarqand viloyati", 'bottom_t': 1.5, 'bottom_y': 820}),
 'bux_next': ([('star2', 'in', 0.45)], sc_pill, {'mid': "YERNI O'LCHAGAN ODAM", 'mid_size': 110, 'mid_t': 0.3}),
 'title3': ([('khi3', 'in', 0.55)], sc_title, {'num': "3-BO'LIM", 'title': 'ABU RAYHON BERUNIY', 'sub': "973 – ~1048 · Kat, Xorazm"}),
 'bir_bio': ([('bir3', 'up', 0.35), ('khi2', 'right', 0.45), ('ast1', 'in', 0.4)], sc_pill, dict(L3('Abu Rayhon Beruniy', '973–~1048 · Kat, Xorazm'), top='140+ ASAR', top_t=10.4)),
 'bir_india': ([('bir1', 'right', 0.3), ('ast2', 'in', 0.4)], sc_pill, {'top': '«HINDISTON» · ~1030-YIL', 'top_t': 0.5, 'bottom': "sanskrit tilini o'rgangan", 'bottom_t': 2.0, 'bottom_y': 820}),
 'earth': (None, sc_earth, {}),
 'radius': (None, sc_radius, {}),
 'q3': (None, sc_question, {'q': 'Beruniy yana nimani\noldindan taxmin qilgan?'}),
 'a3': ([('star3', 'in', 0.5), ('star1', 'right', 0.5)], sc_pill, {'top': 'OKEAN ORTIDA QURUQLIK?', 'top_t': 0.3, 'mid': '~1037  →  1492', 'mid_size': 120, 'mid_col': GOLD, 'mid_t': 6.2, 'bottom': "Kolumbdan 400+ yil oldin · ilmiy taxmin", 'bottom_t': 7.5}),
 'bir_next': ([('sam1', 'in', 0.5)], sc_pill, {'mid': 'BERUNIY ↔ IBN SINO', 'mid_size': 100, 'mid_t': 0.5, 'bottom': "bir-biriga xat yozishgan", 'bottom_t': 1.5}),
 'title4': ([('sam2', 'in', 0.55)], sc_title, {'num': "4-BO'LIM", 'title': 'ABU ALI IBN SINO', 'sub': '980 – 1037 · Afshona, Buxoro'}),
 'ibn_bio': ([('avst1', 'up', 0.35), ('ark2', 'right', 0.45), ('bukh3', 'in', 0.45)], sc_pill, dict(L3('Abu Ali ibn Sino', '980–1037 · Afshona, Buxoro'), top='10 YOSH · 16 YOSH', top_t=6.6)),
 'canon': ([('avs1', 'down', 0.35), ('avs2', 'up', 0.35), ('sam1', 'right', 0.5)], sc_pill, {'top': '«TIB QONUNLARI» · 5 KITOB', 'top_t': 0.4, 'bottom': 'yuqish  ·  karantin  ·  dori sinovi', 'bottom_t': 9.6, 'bottom_y': 820}),
 'canon_years': (None, sc_years, {'title': 'YEVROPADA DARSLIK', 'range': (1100, 1700), 'step': 100, 'bar': (1170, 1650, 1.0), 'lab': lambda v: '%s-asr' % ['XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII'][(v - 1100) // 100],
                  'marks': [(1170, 'lotincha tarjima', 1.0, True), (1650, 'XVII asr', 6.0, False)], 'big': "400+ YIL", 'big_t': 8.4}),
 'ibn_works': ([('ibs1', 'in', 0.5), ('ibs2', 'right', 0.5)], sc_pill, {'top': '«KITOB ASH-SHIFO»', 'counter': (0, 450, '~{:.0f}', 'asar nisbat beriladi · ~240 tasi saqlangan', 9.0), 'counter_y': 430}),
 'ibn_next': ([('star1', 'out', 0.45)], sc_pill, {'mid': "OSMONNI O'LCHAGAN HUKMDOR", 'mid_size': 96, 'mid_t': 0.3}),
 'title5': ([('ulm1', 'in', 0.55)], sc_title, {'num': "5-BO'LIM", 'title': "MIRZO ULUG'BEK", 'sub': '1394 – 1449 · Samarqand'}),
 'ulg_bio': ([('ulm2', 'right', 0.4), ('ulm3', 'in', 0.4), ('reg2', 'left', 0.4)], sc_pill, dict(L3("Mirzo Ulug'bek", 'Amir Temurning nabirasi · 1394–1449'), top="ULUG'BEK MADRASASI · REGISTON", top_t=8.0)),
 'observatory': ([('obs3', 'in', 0.4), ('obs4', 'right', 0.35)], sc_pill, {'top': "RASADXONA · 1420-YILLAR", 'top_t': 0.4, 'bottom': "uch qavatli bino · tepalik ustida", 'bottom_t': 6.5, 'bottom_y': 820}),
 'sextant': ([('sext1', 'in', 0.4), ('sext3', 'out', 0.35), ('sext2', 'up', 0.4)], sc_pill, {'counter': (0, 40, '~{:.0f} m', 'sekstant radiusi', 3.0), 'counter_y': 420}),
 'stars': ([('star2', 'in', 0.4), ('obs5', 'up', 0.4)], sc_pill, {'counter': (0, 1000, '{:,.0f}+', "yulduz · «Ziji Ko'ragoniy»", 0.5), 'counter_y': 400, 'bottom': "Ptolemeydan keyin ~13 asrda eng to'liq katalog", 'bottom_t': 6.5, 'bottom_y': 820}),
 'q5': (None, sc_question, {'q': "Ulug'bek bir yil uzunligini\nqanchalik aniq hisoblagan?"}),
 'year': (None, sc_yearclock, {}),
 'ulg_end': ([('obs2', 'in', 0.5), ('obs1', 'left', 0.5), ('shz1', 'in', 0.5)], sc_pill, {'top': '1449  →  1908', 'top_t': 0.5, 'bottom': 'Rasadxona qoldiqlari: arxeolog V. Vyatkin, 1908', 'bottom_t': 6.6, 'bottom_y': 820}),
 'recap': (None, sc_recap, {}),
 'vote': (None, sc_vote, {}),
 'outro': (None, sc_end, {}),
}
CHAP = {'hook': None, 'ch1': '1 · Al-Xorazmiy', 'ch2': '2 · Imom Buxoriy', 'ch3': '3 · Beruniy', 'ch4': '4 · Ibn Sino', 'ch5': "5 · Ulug'bek", 'ch6': 'Yakun'}
HOLD = {'q1': 2.2, 'q3': 2.2, 'q5': 2.4, 'title1': 0.4, 'title2': 0.4, 'title3': 0.4, 'title4': 0.4, 'title5': 0.4, 'vote': 1.0}
END_EXTRA = 8.0

def load_tl(): return json.load(open(S + 'timeline.json'))

def build_timeline():
    sys.path.insert(0, S); from script import SEG
    segs = json.load(open(S + 'segs.json')); assert len(segs) == len(SEG)
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', S + 'voice.mp3', '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'])
    v = np.frombuffer(raw, np.float32); sr = 48000
    out = [np.zeros(int(0.15 * sr), np.float32)]; scenes = []; words = []; t = 0.15
    for i, (seg, (ch, typ, text)) in enumerate(zip(segs, SEG)):
        a = int(seg['s'] * sr); b = int(segs[i + 1]['s'] * sr) if i + 1 < len(segs) else len(v)
        chunk = v[a:b]; extra = HOLD.get(typ, 0.0)
        if i + 1 == len(segs): extra += END_EXTRA
        out.append(chunk); out.append(np.zeros(int(extra * sr), np.float32))
        D = len(chunk) / sr + extra
        scenes.append({'i': i, 'type': typ, 'ch': ch, 't0': round(t, 3), 'dur': round(D, 3)})
        for w in seg['words']:
            words.append({'w': w['w'], 't0': round(t + w['t0'] - seg['s'], 3), 't1': round(t + w['t1'] - seg['s'], 3), 'scene': i})
        t += D
    audio = np.concatenate(out)
    import wave
    with wave.open(S + 'narr.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((audio.clip(-1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({'scenes': scenes, 'words': words, 'total': round(t, 3)}, open(S + 'timeline.json', 'w'), ensure_ascii=False, indent=0)
    print('total', round(t, 2), 'scenes', len(scenes))
    for s in scenes: print(s['type'], s['t0'], s['dur'])

def caption_chunks(words):
    chunks = []; cur = []
    for w in words:
        if cur and (len(cur) >= 7 or w['scene'] != cur[-1]['scene'] or w['t0'] - cur[-1]['t1'] > 0.5):
            chunks.append(cur); cur = []
        cur.append(w)
        if w['w'][-1:] in '.!?,' and len(cur) >= 3: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def draw_caption(d, chunk, t):
    f = font(BD, 42)
    ws = [w['w'] for w in chunk]
    total = sum(d.textlength(x + ' ', font=f) for x in ws)
    x = W // 2 - total / 2; y = 1010
    d.rounded_rectangle((x - 24, y - 36, x + total + 10, y + 32), 14, fill=(0, 0, 0, 165))
    act = None
    for j, w in enumerate(chunk):
        if w['t0'] - 0.05 <= t: act = j
    for j, w in enumerate(chunk):
        d.text((x, y), w['w'], font=f, fill=(GOLD if j == act else WH) + (255,), anchor='lm')
        x += d.textlength(w['w'] + ' ', font=f)

def bg_for(spec, k, D):
    """photo montage: each photo <= ~6 s, 0.5 s crossfade"""
    n = len(spec); seg = D / n
    i = min(n - 1, int(k / seg)); p = (k - i * seg) / seg
    key, mv, dk = spec[i]
    im = darken(kb(key, p, mv, 0.13), dk); cred = key
    if i + 1 < n and k > (i + 1) * seg - 0.5:
        key2, mv2, dk2 = spec[i + 1]
        im2 = darken(kb(key2, 0.0, mv2, 0.13), dk2)
        a = (k - ((i + 1) * seg - 0.5)) / 0.5
        im = Image.blend(im, im2, cl(a))
        if a > 0.5: cred = key2
    return im, cred

def frame(T, TL, CH):
    sc = None
    for s in TL['scenes']:
        if s['t0'] <= T < s['t0'] + s['dur']: sc = s; break
    if sc is None: sc = TL['scenes'][-1]
    spec, fn, P = SCENES[sc['type']]
    k = T - sc['t0']; c = Ctx(k, sc['dur']); credit = None
    if spec:
        im, ck = bg_for(spec, k, sc['dur']); credit = CRED.get(ck)
    else:
        im = grad_bg(T)
    im = im.convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fn(c, P, d)
    txt(d, (60, 58), 'TAQQOS', font(BLK, 40), fill=GOLD, anchor='lm', sh=2)
    if CHAP.get(sc['ch']): txt(d, (240, 58), '| ' + CHAP[sc['ch']], font(SB, 30), anchor='lm', sh=2)
    if credit: txt(d, (W - 40, 66), 'Foto: ' + credit, font(MD, 20), fill=(225, 225, 225), anchor='rs', sh=1)
    for ch in CH:
        if ch[0]['t0'] - 0.15 <= T < ch[-1]['t1'] + 0.25:
            draw_caption(d, ch, T); break
    im.alpha_composite(L)
    out = im.convert('RGB')
    if k < 0.2 and sc['i'] > 0:
        out = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), out, 0.45 + 0.55 * (k / 0.2))
    end = TL['total']
    if T > end - 0.8: out = Image.blend(out, Image.new('RGB', (W, H), (0, 0, 0)), cl((T - (end - 0.8)) / 0.8))
    return out

def render(a, b, path):
    TL = load_tl(); CH = caption_chunks(TL['words'])
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    n0, n1 = int(round(a * FPS)), int(round(min(b, TL['total']) * FPS))
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS, TL, CH).tobytes())
        if n % 600 == 0: print(path, n, '/', n1, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'timeline': build_timeline()
    elif cmd == 'render': render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif cmd == 'still':
        TL = load_tl(); CH = caption_chunks(TL['words']); os.makedirs(S + 'prev', exist_ok=True)
        for t in sys.argv[2].split(','):
            frame(float(t), TL, CH).save(S + 'prev/prev_%s.jpg' % t, quality=85)
