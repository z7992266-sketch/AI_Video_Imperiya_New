"""Taqqos LONG "Yoqilg'i: metan, propan, benzin" (23 Dec 2026) — Dada va o'g'il + B-variant, 1920x1080 30 fps.

Usage:
  python3 long_yoqilgi_20261223.py WORK --preview t1,t2,...   # writes WORK/prev_<t>.jpg
  python3 long_yoqilgi_20261223.py WORK --render              # writes WORK/video_noaudio.mp4 (2 procs)
Needs WORK/timeline.json (built by build_timeline in this file from media.json + script).
Reusable pieces: Dada/O'g'il sprites (cached), 4 ink-style locations (hovli, zapravka, taxi ichi, kapot),
B-scenes (stamp, counter, bars, sunburst NEGA, underground pan, taxi drive, queue, checklist, gauges, knock).
"""
import math, os, sys, json, random, subprocess
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), 'fonts')
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FB = os.path.join(FONTS, 'InterDisplay-Black.otf')
FX = os.path.join(FONTS, 'InterDisplay-ExtraBold.otf')
FI = os.path.join(FONTS, 'Inter-Bold.otf')
W, H, FPS = 1920, 1080, 30
INK = (40, 30, 28)
SKIN = (240, 200, 160)
YEL = (255, 214, 0)
RED = (230, 40, 45)
WHITE = (255, 255, 255)

_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ text sprites
_tc = {}
def tsp(txt, size, fill=WHITE, stroke=(15, 12, 20), fpath=ANTON, sw=None, shadow=True):
    k = (txt, size, fill, stroke, fpath, sw, shadow)
    if k in _tc: return _tc[k]
    f = font(fpath, size)
    sw = int(size * 0.08) if sw is None else sw
    bb = f.getbbox(txt, stroke_width=sw)
    w, h = bb[2] - bb[0] + 30, bb[3] - bb[1] + 34
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((15 - bb[0] + 6, 15 - bb[1] + 8), txt, font=f, fill=(0, 0, 0, 110), stroke_width=sw, stroke_fill=(0, 0, 0, 110))
    d.text((15 - bb[0], 15 - bb[1]), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    _tc[k] = im
    return im

def paste_c(dst, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if rot:
        spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    dst.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

def pop(dst, txt, cx, cy, size, lt, t0, fill=WHITE, stroke=(15, 12, 20), fpath=ANTON, start=0.6, rot=0, maxw=1700):
    if lt < t0: return
    k = (lt - t0) / 0.28
    sc = lerp(start, 1.0, back(k)) if k < 1 else 1.0
    spr = tsp(txt, size, fill, stroke, fpath)
    if spr.width * sc > maxw: sc *= maxw / (spr.width * sc)
    paste_c(dst, spr, cx, cy, sc, rot)

def stamp(dst, word, cx, cy, lt, t0, size=170, col=RED):
    """Red stamp word slamming in rotated -12 deg from 2.4x to 1x. Returns shake amount."""
    if lt < t0: return 0
    p = cl((lt - t0) / 0.18)
    sc = 2.4 - 1.4 * ease(p)
    f = font(ANTON, size)
    bb = f.getbbox(word)
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 70
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=18, outline=col + (255,), width=12)
    d.text((40 - bb[0], 35 - bb[1]), word, font=f, fill=col + (255,))
    paste_c(dst, im, cx, cy, sc, rot=12, alpha=0.95)
    return (1 - p) * 22 if p < 1 else 0

# ------------------------------------------------------------------ backgrounds helpers
def grad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), 'RGB').convert('RGBA')

NIGHT = ((20, 28, 66), (66, 86, 150))
rng = random.Random(7)
FLAKES = [(rng.random(), rng.random(), rng.uniform(2, 6), rng.uniform(50, 140), rng.uniform(0, 6.28)) for _ in range(160)]

def snow(img, t, density=1.0, ymax=None):
    d = ImageDraw.Draw(img, 'RGBA')
    ymax = ymax or img.height
    for (x0, y0, r, sp, ph) in FLAKES[:int(len(FLAKES) * density)]:
        y = (y0 * ymax + sp * t) % ymax
        x = (x0 * img.width + 30 * t + 16 * math.sin(t * 1.5 + ph)) % img.width
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 200))

_bc = {}
def cached(key, fn):
    if key not in _bc: _bc[key] = fn()
    return _bc[key]

def sunburst(ang, c1=(255, 214, 10), c2=(255, 186, 0), n=18):
    img = Image.new('RGBA', (W, H), c1 + (255,))
    d = ImageDraw.Draw(img)
    cx, cy, R = W / 2, H / 2, 2200
    for i in range(n):
        a0 = ang + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    return img

def panel_bg(t, top=(18, 24, 52), bot=(40, 56, 110)):
    """Dark gradient with slowly drifting light grid — B-style info background."""
    top, bot = tuple(top), tuple(bot)
    img = cached(('pbg', top, bot), lambda: grad(W, H, top, bot)).copy()
    d = ImageDraw.Draw(img, 'RGBA')
    off = (t * 40) % 80
    for x in range(-80, W + 80, 80):
        d.line([(x + off, 0), (x + off, H)], fill=(255, 255, 255, 14), width=2)
    for y in range(-80, H + 80, 80):
        d.line([(0, y + off * 0.5), (W, y + off * 0.5)], fill=(255, 255, 255, 14), width=2)
    return img

# ------------------------------------------------------------------ characters (ink style, cached sprites)
SS = 3            # draw scale: 720p-units * 3 = 2x of 1080p, then downscale /2
def _P(x, y, ox, oy): return ((x + ox) * SS, (y + oy) * SS)

class Ink:
    def __init__(self, d, ox, oy):
        self.d, self.ox, self.oy = d, ox, oy
        self.LW = 5 * SS
    def P(self, x, y): return ((x + self.ox) * SS, (y + self.oy) * SS)
    def poly(self, pts, fill, w=None):
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=INK, width=int(w or self.LW))
    def ell(self, x0, y0, x1, y1, fill, w=None):
        self.d.ellipse([(x0 + self.ox) * SS, (y0 + self.oy) * SS, (x1 + self.ox) * SS, (y1 + self.oy) * SS], fill=fill,
                       outline=INK if (w is None or w > 0) else None, width=int(self.LW if w is None else max(w, 1)))
    def rect(self, x0, y0, x1, y1, fill, r=0, w=None):
        self.d.rounded_rectangle([(x0 + self.ox) * SS, (y0 + self.oy) * SS, (x1 + self.ox) * SS, (y1 + self.oy) * SS],
                                 radius=r * SS, fill=fill, outline=INK, width=int(self.LW if w is None else w))
    def ln(self, pts, w=None, col=INK):
        self.d.line([self.P(*p) for p in pts], fill=col, width=int(w or self.LW), joint="curve")
    def chord(self, box, a0, a1, fill, w=None):
        x0, y0, x1, y1 = box
        self.d.chord([(x0 + self.ox) * SS, (y0 + self.oy) * SS, (x1 + self.ox) * SS, (y1 + self.oy) * SS], a0, a1,
                     fill=fill, outline=INK, width=int(self.LW if w is None else w))
    def arc(self, box, a0, a1, col, w):
        x0, y0, x1, y1 = box
        self.d.arc([(x0 + self.ox) * SS, (y0 + self.oy) * SS, (x1 + self.ox) * SS, (y1 + self.oy) * SS], a0, a1, fill=col, width=int(w))

# sprite canvas in 720p units: x in [-150, 230], y in [-450, 20]; feet at (0, 0)
CX0, CY0, CW, CH = 150, 450, 380, 470

def _dada_draw(k, talk, point, blink, mood):
    S = SS
    x, y = 0, 0
    for dx in (-18, 18):
        k.rect(x + dx - 12, y - 120, x + dx + 12, y - 8, (70, 70, 80), 6, 4 * S)
        k.ell(x + dx - 20, y - 16, x + dx + 18, y + 4, (50, 40, 35), 4 * S)
    k.rect(x - 48, y - 255, x + 48, y - 110, (120, 160, 90), 26)
    k.ln([(x, y - 245), (x, y - 120)], 3 * S, (80, 110, 60))
    k.ln([(x - 42, y - 235), (x - 60, y - 170), (x - 50, y - 125)], 22 * S, (120, 160, 90))
    k.ell(x - 62, y - 135, x - 38, y - 111, SKIN, 3 * S)
    a = math.radians(-20 - 25 * point) if point >= 0 else math.radians(70)
    sx, sy = x + 40, y - 230
    ex, ey = sx + math.cos(a) * 70, sy + math.sin(a) * 70 + 40
    hx, hy = ex + math.cos(a) * 65, ey + math.sin(a) * 65
    k.ln([(sx, sy), (ex, ey), (hx, hy)], 22 * S, (120, 160, 90))
    k.ell(hx - 14, hy - 12, hx + 14, hy + 12, SKIN, 3 * S)
    if point > 0.3:
        k.ln([(hx + 8, hy - 2), (hx + 34, hy - 10)], 7 * S, SKIN)
    h0x, h0y = x, y - 320
    k.ell(h0x - 62, h0y - 66, h0x + 62, h0y + 66, SKIN)
    k.ell(h0x + 50, h0y - 8, h0x + 70, h0y + 20, SKIN, 3 * S)
    k.chord((h0x - 60, h0y - 95, h0x + 60, h0y - 5), 180, 360, (30, 28, 30))
    for i in range(5):
        px = h0x - 40 + i * 20
        k.arc((px - 8, h0y - 70, px + 8, h0y - 54), 180, 360, (240, 240, 240), 3 * S)
    lift = 8 if mood == 'up' else 0
    for dx in (-22, 22):
        if blink:
            k.ln([(h0x + dx - 12, h0y + 2), (h0x + dx + 12, h0y + 2)], 4 * S)
        else:
            k.ell(h0x + dx - 14, h0y - 14, h0x + dx + 14, h0y + 16, (255, 255, 255), 4 * S)
            k.ell(h0x + dx - 4, h0y - 2, h0x + dx + 8, h0y + 10, INK, 0)
        k.ln([(h0x + dx - 14, h0y - 26 - lift), (h0x + dx + 14, h0y - 30 - lift)], 5 * S)
    k.ell(h0x - 12, h0y + 8, h0x + 14, h0y + 34, (230, 175, 135), 4 * S)
    k.chord((h0x - 38, h0y + 22, h0x + 38, h0y + 56), 180, 360, INK, 1)
    mo = 4 + 12 * talk
    k.ell(h0x - 12, h0y + 40, h0x + 12, h0y + 40 + mo, (140, 50, 50), 3 * S)

def _ogil_draw(k, talk, point, blink, mood):
    S = SS
    x, y = 0, 0
    for dx in (-16, 16):
        k.rect(x + dx - 11, y - 115, x + dx + 11, y - 8, (45, 45, 55), 5, 4 * S)
        k.ell(x + dx - 18, y - 16, x + dx + 16, y + 4, (235, 235, 235), 4 * S)
    k.rect(x - 46, y - 250, x + 46, y - 105, (200, 200, 205), 24)
    k.rect(x - 40, y - 245, x + 40, y - 115, (50, 60, 90), 18)
    k.ln([(x, y - 240), (x, y - 118)], 3 * S, (200, 200, 205))
    for yy in range(-235, -120, 22):
        k.ln([(x - 38, y + yy), (x + 38, y + yy)], 2 * S, (35, 45, 70))
    k.ln([(x - 40, y - 230), (x - 55, y - 175), (x - 20, y - 165)], 20 * S, (200, 200, 205))
    k.rect(x - 30, y - 210, x - 2, y - 160, (30, 30, 35), 5, 3 * S)
    k.rect(x - 27, y - 206, x - 5, y - 166, (220, 230, 240), 3, 0)
    if point > 0.3:   # raised hand (asking)
        k.ln([(x + 40, y - 230), (x + 70, y - 290), (x + 66, y - 340)], 20 * S, (200, 200, 205))
        k.ell(x + 54, y - 362, x + 80, y - 336, SKIN, 3 * S)
    else:
        k.ln([(x + 40, y - 230), (x + 52, y - 170), (x + 44, y - 125)], 20 * S, (200, 200, 205))
    h0x, h0y = x, y - 312
    k.ell(h0x - 58, h0y - 62, h0x + 58, h0y + 62, SKIN)
    pts = [(h0x - 60, h0y - 10)]
    for i in range(9):
        pts += [(h0x - 55 + i * 14, h0y - 70 - (12 if i % 2 else 0)), (h0x - 48 + i * 14, h0y - 50)]
    pts += [(h0x + 62, h0y - 10), (h0x + 50, h0y - 40), (h0x - 50, h0y - 40)]
    k.poly(pts, (40, 35, 35), 3 * S)
    k.ell(h0x - 72, h0y - 6, h0x - 52, h0y + 22, SKIN, 3 * S)
    shock = mood == 'shock'
    for dx in (-20, 20):
        if blink and not shock:
            k.ln([(h0x + dx - 12, h0y + 2), (h0x + dx + 12, h0y + 2)], 4 * S)
            continue
        r = 17 if shock else 13
        k.ell(h0x + dx - r, h0y - r + 2, h0x + dx + r, h0y + r + 2, (255, 255, 255), 4 * S)
        k.ell(h0x + dx - 5, h0y - 3, h0x + dx + 5, h0y + 7, INK, 0)
        if not shock:
            k.chord((h0x + dx - 14, h0y - 12, h0x + dx + 14, h0y + 8), 180, 360, SKIN, 3 * S)
        else:
            k.ln([(h0x + dx - 14, h0y - 30), (h0x + dx + 14, h0y - 34)], 5 * S)
    k.ell(h0x - 10, h0y + 10, h0x + 12, h0y + 30, (230, 175, 135), 4 * S)
    if shock:
        mo = 14 + 10 * talk
        k.ell(h0x - 13, h0y + 34, h0x + 13, h0y + 34 + mo, (140, 50, 50), 3 * S)
    else:
        mo = 4 + 11 * talk
        k.ell(h0x - 10, h0y + 36, h0x + 10, h0y + 36 + mo, (140, 50, 50), 3 * S)

_spr = {}
def char_sprite(who, talk, point, blink, mood='n'):
    """Cached RGBA sprite at 1080p scale (720p units * 1.5). Anchor feet = (CX0*1.5, CY0*1.5)."""
    key = (who, round(talk * 4) / 4, round(point * 4) / 4, blink, mood)
    if key in _spr: return _spr[key]
    im = Image.new('RGBA', (CW * SS, CH * SS), (0, 0, 0, 0))
    k = Ink(ImageDraw.Draw(im), CX0, CY0)
    (_dada_draw if who == 'D' else _ogil_draw)(k, key[1], key[2], blink, mood)
    im = im.resize((int(CW * 1.5), int(CH * 1.5)), Image.LANCZOS)
    _spr[key] = im
    return im

def place_char(img, who, fx, fy, talk, point, blink, mood='n', scale=1.0, flip=False):
    spr = char_sprite(who, talk, point, blink, mood)
    if flip: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1.0:
        spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.BILINEAR)
    ax = (CW - CX0) * 1.5 * scale if flip else CX0 * 1.5 * scale
    img.alpha_composite(spr, (int(fx - ax), int(fy - CY0 * 1.5 * scale)))

# ------------------------------------------------------------------ locations (drawn once, 2x then downscaled)
def _loc_canvas():
    im = Image.new('RGB', (1280 * SS, 720 * SS), (238, 214, 190))
    return im, Ink(ImageDraw.Draw(im), 0, 0)

def _finish(im):
    return im.resize((W, H), Image.LANCZOS).convert('RGBA')

def loc_hovli():
    im, k = _loc_canvas(); d = k.d; S = SS
    d.rectangle([0, 430 * S, 1280 * S, 720 * S], fill=(225, 200, 180))
    for i in range(-10, 22):
        k.ln([(640 + i * 40, 430), (640 + i * 130, 720)], 2 * S, (190, 165, 150))
    for y in (470, 520, 585, 660):
        k.ln([(0, y), (1280, y)], 2 * S, (190, 165, 150))
    k.ln([(0, 430), (1280, 430)], 3 * S)
    k.rect(560, 120, 700, 430, (205, 160, 120))
    for x in (595, 630, 665):
        k.ln([(x, 130), (x, 425)], 3 * S, (150, 110, 80))
    k.poly([(150, 430), (140, 300), (170, 230), (230, 205), (290, 230), (320, 300), (310, 430)], (220, 175, 140))
    k.ell(195, 270, 265, 345, (255, 190, 60))
    k.ell(210, 285, 250, 340, (255, 225, 120), 0)
    k.rect(40, 520, 260, 600, (200, 175, 160), 16)
    k.ell(90, 560, 210, 610, (250, 120, 40), 0)
    d.polygon([k.P(115, 600), k.P(135, 560), k.P(150, 590), k.P(168, 552), k.P(185, 600)], fill=(255, 190, 40))
    k.ell(50, 475, 250, 515, (60, 55, 55))
    k.chord((50, 430, 250, 560), 0, 180, (55, 50, 50))
    k.ell(65, 480, 235, 510, (235, 175, 80))
    for i in range(9):
        x = 85 + i * 17
        k.ln([(x, 496), (x + 10, 490)], 4 * S, (230, 110, 40))
    def table(x0, y0, x1, y1):
        k.rect(x0, y0, x1, y1, (250, 240, 225), 6)
        by = y1 - 22
        d.rectangle([x0 * S + k.LW, by * S, x1 * S - k.LW, (y1 - 4) * S], fill=(70, 140, 90))
        for i in range(int((x1 - x0) / 22)):
            xx = x0 + 6 + i * 22
            d.polygon([k.P(xx, y1 - 6), k.P(xx + 11, by + 2), k.P(xx + 22, y1 - 6)], fill=(210, 80, 60))
        for xx in (x0 + 20, x1 - 30):
            k.rect(xx, y1, xx + 14, y1 + 50, (150, 110, 80), 2, 3 * S)
        k.ell((x0 + x1) / 2 - 60, y0 - 12, (x0 + x1) / 2 + 60, y0 + 12, (195, 150, 105), 3 * S)
    table(360, 380, 560, 440)
    table(760, 360, 1000, 420)
    k.ln([(1280, 40), (1150, 80), (1050, 60), (960, 90)], 9 * S, (120, 85, 55))
    k.ln([(1210, 60), (1220, 430)], 14 * S, (120, 85, 55))
    for gx, gy in ((1130, 110), (1030, 100), (1185, 130), (975, 120)):
        for r in range(4):
            for c in range(4 - r):
                cx, cy = gx - (3 - r) * 7 + c * 15, gy + r * 14
                k.ell(cx - 8, cy - 8, cx + 8, cy + 8, (150, 80, 140), 2 * S)
        k.poly([(gx - 25, gy - 25), (gx, gy - 45), (gx + 25, gy - 25), (gx, gy - 12)], (110, 160, 80), 3 * S)
    return _finish(im)

def loc_zapravka():
    im, k = _loc_canvas(); d = k.d; S = SS
    d.rectangle([0, 0, 1280 * S, 430 * S], fill=(205, 220, 235))       # winter sky
    for i in range(7):                                                  # far houses
        x = 40 + i * 190
        k.rect(x, 300, x + 120, 430, (225, 205, 185), 4, 3 * S)
        k.poly([(x - 10, 300), (x + 60, 250), (x + 130, 300)], (180, 90, 70), 3 * S)
    d.rectangle([0, 430 * S, 1280 * S, 720 * S], fill=(200, 200, 205))
    k.ln([(0, 430), (1280, 430)], 3 * S)
    for x in range(0, 1280, 160):
        k.ln([(x, 560), (x + 90, 560)], 6 * S, (245, 245, 245))
    k.rect(120, 90, 1160, 150, (40, 150, 110), 8)                       # canopy
    k.rect(120, 140, 1160, 160, (30, 110, 80), 0, 3 * S)
    for x in (220, 1040):
        k.rect(x, 160, x + 26, 430, (210, 210, 215), 0, 4 * S)
    labels = [("METAN", 300, (60, 120, 200)), ("PROPAN", 600, (230, 120, 40)), ("AI-92", 900, (200, 50, 50))]
    for name, x, col in labels:
        k.rect(x, 280, x + 90, 430, col, 10)
        k.rect(x + 12, 300, x + 78, 345, (25, 30, 40), 4, 3 * S)
        k.ln([(x + 90, 330), (x + 115, 360), (x + 112, 420)], 6 * S)
    f = font(ANTON, 34 * S)
    for name, x, col in labels:
        d.text(((x + 45) * S, 255 * S), name, font=f, fill=INK, anchor='mm')
    d.text((640 * S, 120 * S), "YOQILG'I", font=font(ANTON, 40 * S), fill=WHITE, anchor='mm')
    # yellow taxi parked on the right (ink style)
    tx, ty = 1050, 640
    k.rect(tx - 160, ty - 80, tx + 160, ty - 10, (255, 200, 30), 24)
    k.rect(tx - 95, ty - 140, tx + 75, ty - 70, (255, 200, 30), 26)
    k.rect(tx - 82, ty - 130, tx + 62, ty - 80, (170, 215, 245), 14, 3 * S)
    for i in range(8):
        if i % 2 == 0:
            d.rectangle([(tx - 160 + i * 40) * S, (ty - 45) * S, (tx - 120 + i * 40) * S, (ty - 33) * S], fill=INK)
    k.rect(tx - 34, ty - 168, tx + 26, ty - 140, WHITE, 6, 3 * S)
    d.text(((tx - 4) * S, (ty - 154) * S), "TAXI", font=font(ANTON, 18 * S), fill=INK, anchor='mm')
    for wx in (tx - 100, tx + 100):
        k.ell(wx - 34, ty - 44, wx + 34, ty + 24, (40, 40, 45))
        k.ell(wx - 15, ty - 25, wx + 15, ty + 5, (190, 190, 200), 3 * S)
    return _finish(im)

def loc_taxi():
    """Inside the taxi: windshield (road drawn per frame behind), dashboard in front."""
    im = Image.new('RGBA', (1280 * SS, 720 * SS), (0, 0, 0, 0))
    k = Ink(ImageDraw.Draw(im), 0, 0); d = k.d; S = SS
    # roof + pillars (frame around windshield), window area left transparent
    d.rectangle([0, 0, 1280 * S, 70 * S], fill=(70, 70, 78))
    d.polygon([k.P(0, 0), k.P(130, 0), k.P(40, 470), k.P(0, 470)], fill=(70, 70, 78))
    d.polygon([k.P(1280, 0), k.P(1150, 0), k.P(1240, 470), k.P(1280, 470)], fill=(70, 70, 78))
    k.ln([(130, 70), (40, 470)], 6 * S); k.ln([(1150, 70), (1240, 470)], 6 * S); k.ln([(130, 70), (1150, 70)], 6 * S)
    # rear-view mirror
    k.rect(590, 70, 690, 105, (60, 60, 66), 10, 4 * S)
    return im.resize((W, H), Image.LANCZOS)

def taxi_dash():
    im = Image.new('RGBA', (1280 * SS, 720 * SS), (0, 0, 0, 0))
    k = Ink(ImageDraw.Draw(im), 0, 0); d = k.d; S = SS
    k.poly([(0, 520), (300, 470), (980, 470), (1280, 520), (1280, 720), (0, 720)], (60, 58, 64))
    k.ell(190, 455, 430, 695, (40, 40, 44), 8 * S)                  # steering wheel (driver = Dada, left)
    k.ell(270, 535, 350, 615, (70, 70, 76), 5 * S)
    k.rect(560, 520, 720, 600, (25, 30, 40), 10)                     # small screen
    d.text((640 * S, 560 * S), "TAXI", font=font(ANTON, 30 * S), fill=YEL, anchor='mm')
    return im.resize((W, H), Image.LANCZOS)

def loc_kapot():
    im, k = _loc_canvas(); d = k.d; S = SS
    d.rectangle([0, 0, 1280 * S, 430 * S], fill=(222, 210, 196))      # garage wall
    for y in range(40, 430, 60):
        k.ln([(0, y), (1280, y)], 2 * S, (200, 186, 170))
    k.rect(60, 80, 330, 330, (150, 160, 170), 8)                       # tool board
    for i, (x, y) in enumerate([(100, 120), (170, 120), (240, 120), (100, 220), (170, 220), (240, 220)]):
        k.rect(x, y, x + 50, y + 70, (200, 70, 60) if i % 2 else (80, 110, 160), 6, 3 * S)
    d.rectangle([0, 430 * S, 1280 * S, 720 * S], fill=(170, 170, 176))
    k.ln([(0, 430), (1280, 430)], 3 * S)
    # taxi front with open hood (center-right)
    cx, cy = 820, 610
    k.poly([(cx - 260, cy - 160), (cx - 200, cy - 360), (cx + 200, cy - 360), (cx + 260, cy - 160)], (255, 200, 30))  # open hood
    k.rect(cx - 280, cy - 170, cx + 280, cy - 20, (255, 200, 30), 26)
    k.rect(cx - 240, cy - 160, cx + 240, cy - 90, (90, 90, 96), 10)    # engine bay
    k.rect(cx - 170, cy - 150, cx + 40, cy - 100, (130, 130, 140), 6, 3 * S)   # engine block
    for i in range(4):
        k.ell(cx - 150 + i * 48, cy - 140, cx - 120 + i * 48, cy - 110, (60, 60, 66), 3 * S)
    k.ell(cx + 90, cy - 150, cx + 160, cy - 100, (50, 50, 56), 4 * S)  # air filter box
    k.ell(cx - 250, cy - 90, cx - 190, cy - 50, (255, 250, 210), 4 * S)
    k.ell(cx + 190, cy - 90, cx + 250, cy - 50, (255, 250, 210), 4 * S)
    for wx in (cx - 190, cx + 190):
        k.ell(wx - 44, cy - 50, wx + 44, cy + 38, (40, 40, 45))
    return _finish(im)

LOCS = {'hovli': loc_hovli, 'zapravka': loc_zapravka, 'taxi': None, 'kapot': loc_kapot}
# character feet positions per location (1080p)
POS = {'hovli': ((705, 900), (1290, 915)), 'zapravka': ((380, 1010), (1170, 1015)), 'kapot': ((330, 960), (1500, 975)),
       'taxi': ((520, 1010), (1350, 1020))}

def road_layer(t):
    """Moving winter road seen through the windshield."""
    img = cached('roadbg', lambda: grad(W, H, (120, 150, 200), (210, 225, 240))).copy()
    d = ImageDraw.Draw(img, 'RGBA')
    hy = 470
    d.rectangle([0, hy, W, H], fill=(236, 240, 248))
    d.polygon([(W / 2 - 60, hy), (W / 2 + 60, hy), (W / 2 + 900, H), (W / 2 - 900, H)], fill=(90, 94, 106))
    for i in range(8):
        p = ((t * 0.9 + i / 8) % 1)
        z = p ** 2
        y0 = hy + (H - hy) * z; y1 = hy + (H - hy) * min(1, z + 0.04 + 0.05 * p)
        w0 = 4 + 30 * z
        d.polygon([(W / 2 - w0, y0), (W / 2 + w0, y0), (W / 2 + w0 * 1.3, y1), (W / 2 - w0 * 1.3, y1)], fill=(245, 245, 245))
    for i in range(6):   # poles passing by
        p = ((t * 0.5 + i / 6) % 1); z = p ** 2
        for side in (-1, 1):
            x = W / 2 + side * (120 + 1400 * z); y = hy + (H - hy) * z * 0.5
            hgt = 40 + 500 * z
            d.rectangle([x - 2 - 6 * z, y - hgt, x + 2 + 6 * z, y + 20 * z], fill=(60, 64, 80))
    snow(img, t, 0.8)
    return img

# ------------------------------------------------------------------ B-style objects (1080p direct)
def taxi(d, x, y, sc, t, wheel_rot, color=(255, 196, 0), cough=0.0, shock=0.0):
    u = sc
    y += math.sin(t * 30) * 2 * u
    d.rounded_rectangle([x - 150 * u, y - 70 * u, x + 150 * u, y], radius=22 * u, fill=color, outline=INK, width=int(5 * u))
    d.rounded_rectangle([x - 90 * u, y - 125 * u, x + 70 * u, y - 60 * u], radius=24 * u, fill=color, outline=INK, width=int(5 * u))
    d.rounded_rectangle([x - 78 * u, y - 115 * u, x + 58 * u, y - 68 * u], radius=14 * u, fill=(170, 215, 245))
    hr = 20 * u; hx, hy = x - 10 * u, y - 88 * u
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=SKIN)
    d.chord([hx - hr, hy - hr * 1.2, hx + hr, hy], 180, 360, fill=(30, 28, 30))
    er = (4 + 4 * shock) * u
    for s in (-1, 1):
        d.ellipse([hx + s * 7 * u - er, hy - er + 2 * u, hx + s * 7 * u + er, hy + er + 2 * u], fill=WHITE, outline=INK)
    d.rounded_rectangle([x - 78 * u, y - 115 * u, x + 58 * u, y - 68 * u], radius=14 * u, outline=INK, width=int(4 * u))
    d.rounded_rectangle([x - 34 * u, y - 150 * u, x + 26 * u, y - 125 * u], radius=6 * u, fill=WHITE, outline=INK, width=int(3 * u))
    d.text((x - 4 * u, y - 138 * u), "TAXI", font=font(ANTON, int(16 * sc)), fill=INK, anchor="mm")
    for i in range(8):
        if i % 2 == 0:
            d.rectangle([x - 150 * u + i * 37 * u, y - 38 * u, x - 150 * u + (i + 1) * 37 * u, y - 26 * u], fill=INK)
    d.ellipse([x + 132 * u, y - 55 * u, x + 150 * u, y - 37 * u], fill=(255, 250, 200))
    for wx in (x - 95 * u, x + 95 * u):
        r = 34 * u
        d.ellipse([wx - r, y - r, wx + r, y + r], fill=(35, 30, 40))
        d.ellipse([wx - r * 0.5, y - r * 0.5, wx + r * 0.5, y + r * 0.5], fill=(190, 190, 200))
        for s in range(3):
            a = wheel_rot + s * 2 * math.pi / 3
            d.line([(wx, y), (wx + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5)], fill=(35, 30, 40), width=int(4 * u))
    if cough > 0:
        for i in range(3):
            ph = (t * 2 + i / 3) % 1
            px, py = x - 160 * u - ph * 80 * u, y - 15 * u - ph * 30 * u
            pr = (10 + ph * 26) * u
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(90, 90, 100, int(200 * (1 - ph) * cough)))

def gauge(img, cx, cy, r, val, label, t):
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(25, 28, 40), outline=WHITE, width=8)
    for i in range(11):
        a = math.radians(210 - i * 24)
        d.line([(cx + math.cos(a) * r * 0.78, cy - math.sin(a) * r * 0.78), (cx + math.cos(a) * r * 0.92, cy - math.sin(a) * r * 0.92)],
               fill=RED if i < 2 else WHITE, width=6)
    d.text((cx - r * 0.55, cy + r * 0.45), "E", font=font(ANTON, int(r * 0.28)), fill=RED, anchor='mm')
    d.text((cx + r * 0.55, cy + r * 0.45), "F", font=font(ANTON, int(r * 0.28)), fill=WHITE, anchor='mm')
    a = math.radians(210 - 240 * cl(val) + math.sin(t * 20) * 1.5)
    d.line([(cx, cy), (cx + math.cos(a) * r * 0.75, cy - math.sin(a) * r * 0.75)], fill=(255, 80, 60), width=10)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=WHITE)
    if label:
        paste_c(img, tsp(label, int(r * 0.32)), cx, cy + r + 50)

def bar_chart(img, items, lt, x0=200, y0=300, w=1300, h=78, gap=40, vmax=None, unit=''):
    """items: [(label, value, color, valtext, t_on)] — horizontal bars that grow."""
    d = ImageDraw.Draw(img, 'RGBA')
    vmax = vmax or max(v for _, v, _, _, _ in items)
    for i, (lab, v, col, vt, ton) in enumerate(items):
        y = y0 + i * (h + gap)
        if lt < ton: continue
        k = eout((lt - ton) / 0.8)
        paste_c(img, tsp(lab, 54, fpath=ANTON), x0 + 170, y + h / 2, 1.0)
        bx = x0 + 360
        bw = (w - 360) * v / vmax * k
        d.rounded_rectangle([bx, y, bx + max(bw, 12), y + h], radius=14, fill=col, outline=(10, 10, 15), width=5)
        txt = vt if k > 0.95 else ''
        if txt:
            spr = tsp(txt, 52, YEL)
            paste_c(img, spr, min(bx + bw + spr.width / 2 + 20, W - 140 - spr.width / 2), y + h / 2)

def counter(img, cx, cy, lt, t0, v0, v1, fmt, size=170, col=YEL, dur=1.2):
    if lt < t0: return
    k = eout((lt - t0) / dur)
    v = v0 + (v1 - v0) * k
    paste_c(img, tsp(fmt(v), size, col), cx, cy, lerp(0.7, 1.0, back((lt - t0) / 0.3)))

def fmt_int(v):
    return f"{int(round(v)):,}".replace(',', ' ')

def checklist(img, items, lt, x0=300, y0=230, dy=120, size=60):
    d = ImageDraw.Draw(img, 'RGBA')
    for i, (txt, ton, ok) in enumerate(items):
        if lt < ton: continue
        k = back((lt - ton) / 0.3)
        y = y0 + i * dy
        r = 38 * k
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(40, 190, 90) if ok else RED, outline=(10, 10, 15), width=5)
        if k > 0.6:
            if ok:
                d.line([(x0 - 18, y), (x0 - 4, y + 16), (x0 + 22, y - 16)], fill=WHITE, width=9)
            else:
                d.text((x0, y), "!", font=font(ANTON, 52), fill=WHITE, anchor='mm')
        spr = tsp(txt, size, WHITE, fpath=FB, sw=6)
        img.alpha_composite(spr, (int(x0 + 70 - 15 + (1 - eout((lt - ton) / 0.3)) * 60), int(y - spr.height / 2)))

def house_icon(d, x, y, s, col=(214, 120, 70), flame=0.0, t=0):
    d.polygon([(x - 70 * s, y - 60 * s), (x, y - 120 * s), (x + 70 * s, y - 60 * s)], fill=(170, 40, 40), outline=INK, width=4)
    d.rectangle([x - 55 * s, y - 62 * s, x + 55 * s, y + 30 * s], fill=col, outline=INK, width=4)
    d.rectangle([x - 15 * s, y - 10 * s, x + 15 * s, y + 30 * s], fill=(110, 60, 30), outline=INK, width=3)
    if flame > 0:
        fl(d, x + 90 * s, y + 10 * s, 40 * s * flame, t)

def fl(d, x, y, r, t):
    wob = math.sin(t * 18) * r * 0.08
    d.polygon([(x - r * 0.6, y), (x - r * 0.2 + wob, y - r * 1.5), (x + r * 0.1, y - r * 0.8), (x + r * 0.4 - wob, y - r * 1.8), (x + r * 0.6, y)],
              fill=(60, 140, 255), outline=(20, 60, 160), width=3)
    d.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.3], fill=(110, 190, 255))

# ------------------------------------------------------------------ the scene catalogue
# every scene: fn(img, t_global, lt_local, dur, args) -> shake amount ; img is RGBA 1920x1080 to draw on

def sc_hook_station(img, t, lt, dur, a):
    d = ImageDraw.Draw(img, 'RGBA')
    img.alpha_composite(cached('night', lambda: grad(W, H, *NIGHT)))
    snow(img, t, 1.0, int(H * 0.68))
    d.rectangle([0, H * 0.68, W, H], fill=(62, 66, 80))
    speed = 1 - ease((lt - 0.7) / 0.7)
    for i in range(10):
        xx = (i * 260 - lt * 1100 * (0.25 + 0.75 * speed)) % (W + 260) - 130
        d.rectangle([xx, H * 0.83, xx + 130, H * 0.845], fill=(240, 240, 240))
    sx = W * 0.72
    d.rectangle([sx - 22, H * 0.28, sx + 22, H * 0.68], fill=(170, 170, 180), outline=INK, width=4)
    d.rounded_rectangle([sx - 230, H * 0.2, sx + 230, H * 0.31], radius=16, fill=(30, 140, 90), outline=INK, width=5)
    d.text((sx, H * 0.255), "METAN", font=font(ANTON, 86), fill=WHITE, anchor='mm')
    cx = W * (0.02 + 0.38 * eout(lt / 1.3))
    stop = lt > 1.3
    taxi(d, cx, H * 0.80, 1.5, t, -lt * 18 * (0 if stop else 1), cough=1.0 if stop else 0, shock=ease((lt - 1.4) / 0.3))
    if not stop:
        for i in range(6):
            yy = H * (0.62 + i * 0.03); x0 = cx - 300 - i * 30
            d.line([(x0, yy), (x0 - 200, yy)], fill=(255, 255, 255, 120), width=5)
    pop(img, a.get('hook', "GAZ BOR — METAN YOPIQ?!"), W * 0.40, H * 0.12, 120, lt, 0.0, YEL)
    return stamp(img, "YOPIQ!", sx, H * 0.47, lt, a.get('st', 1.5), 160)

def sc_nega(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.4))
    sc = lerp(1.3, 1.75, back(lt / 0.35))
    who = a.get('who', 'O')
    place_char(img, who, W / 2, H * 0.98 + 520 * (sc - 1.3), a.get('talk', 0), 0, False, 'shock' if who == 'O' else 'up', scale=sc)
    pop(img, a.get('txt', "NEGA?!"), W / 2, H * 0.14, 150, lt, 0.05, RED)
    for i in range(5):
        st = 0.25 + i * 0.18
        if lt > st:
            ang = i * 1.3
            paste_c(img, tsp("?", 100), W / 2 + math.cos(ang) * 620, H * 0.48 + math.sin(ang) * 300,
                    back((lt - st) / 0.25), rot=math.degrees(math.sin(t * 5 + i)) * 0.3)
    return (0.25 - lt) / 0.25 * 20 if lt < 0.25 else 0

def sc_three(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t))
    d = ImageDraw.Draw(img, 'RGBA')
    items = [("METAN", (60, 120, 220), "YOPIQ"), ("PROPAN", (230, 120, 40), "KAM"), ("BENZIN", (200, 50, 50), "HAR XIL")]
    for i, (nm, col, sub) in enumerate(items):
        ton = 0.15 + i * 0.45
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = W * (0.2 + i * 0.3); cy = H * 0.45
        w, h = 460 * k, 520 * k
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=30, fill=col, outline=(10, 10, 15), width=8)
        if k > 0.8:
            paste_c(img, tsp(nm, 90), cx, cy - 120)
            d.ellipse([cx - 70, cy - 30, cx + 70, cy + 110], fill=(255, 255, 255, 60))
            paste_c(img, tsp("?", 120, YEL), cx, cy + 40)
            pop(img, sub, cx, cy + 190, 60, lt, ton + 0.6, YEL)
    return 0

def sc_teaser(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (40, 12, 18), (90, 30, 30)))
    pop(img, a.get('top', "OXIRIDA:"), W / 2, H * 0.2, 90, lt, 0.05, WHITE)
    s = "".join(random.Random(int(t * 12)).choice("0123456789") for _ in range(7))
    s = f"{s[0]} {s[1:4]} {s[4:7]}"
    paste_c(img, tsp(s + " so'm / oy", 140, YEL), W / 2, H * 0.47, lerp(0.7, 1, back((lt - 0.2) / 0.3)) if lt > 0.2 else 0.01)
    pop(img, a.get('bot', "SIFATSIZ BENZIN NARXI"), W / 2, H * 0.7, 80, lt, 0.8, WHITE)
    return 0

def sc_chapter(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.3, a.get('c1', (30, 40, 90)), a.get('c2', (45, 60, 130))))
    pop(img, a['n'], W / 2, H * 0.32, 90, lt, 0.0, YEL)
    pop(img, a['title'], W / 2, H * 0.5, 190, lt, 0.12, WHITE)
    pop(img, a.get('q', ''), W / 2, H * 0.7, 64, lt, 0.4, WHITE, fpath=FB) if a.get('q') else None
    return (0.2 - lt) / 0.2 * 14 if lt < 0.2 else 0

def sc_underground(img, t, lt, dur, a):
    d = ImageDraw.Draw(img, 'RGBA')
    cam = (1 - ease((lt - 0.2) / 1.6)) * H * 0.7
    ground = H * 0.45 + cam
    img.alpha_composite(cached('night', lambda: grad(W, H, *NIGHT)))
    snow(img, t, 0.7, int(max(1, min(H, ground))))
    cols = [(120, 85, 55), (100, 70, 45), (85, 58, 38), (70, 48, 32)]
    for i, c in enumerate(cols):
        d.rectangle([0, ground + i * H * 0.3, W, ground + (i + 1) * H * 0.3], fill=c)
    d.rectangle([0, ground - 10, W, ground + 8], fill=(235, 240, 250))
    gy = ground + H * 0.62; pr = 1 + 0.05 * math.sin(t * 8)
    d.ellipse([W * 0.25, gy - 200 * pr, W * 0.75, gy + 200 * pr], fill=(40, 140, 255), outline=INK, width=6)
    d.ellipse([W * 0.32, gy - 130 * pr, W * 0.68, gy + 70 * pr], fill=(110, 190, 255))
    d.text((W / 2, gy), "GAZ", font=font(ANTON, 140), fill=WHITE, anchor='mm', stroke_width=6, stroke_fill=(20, 60, 140))
    d.rectangle([W * 0.5 - 16, ground + 8, W * 0.5 + 16, gy - 195], fill=(150, 150, 160), outline=INK, width=3)
    for i in range(10):
        span = max(1, gy - ground - 210)
        yy = gy - 200 - ((lt * 380 + i * 70) % span)
        d.ellipse([W / 2 - 8, yy - 8, W / 2 + 8, yy + 8], fill=(110, 190, 255))
    hx, hy = W * 0.74, ground - 10
    house_icon(d, hx, hy - 30, 1.6, flame=1.0, t=t)
    pop(img, a.get('top', "YER OSTIDA GAZ BOR"), W / 2, H * 0.1, 96, lt, 0.05, WHITE)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.3, H * 0.3, lt, a.get('st', 1.8), 140)
    return 0

def sc_counter(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, *a.get('bg', ((18, 24, 52), (40, 56, 110)))))
    pop(img, a['top'], W / 2, H * 0.17, 80, lt, 0.0, WHITE)
    fm = a['fmt']
    if isinstance(fm, dict):
        pat, cm = fm['pat'], fm.get('comma')
        fm = (lambda v: pat.format(v).replace('.', ',')) if cm else (lambda v: pat.format(v))
    counter(img, W / 2, H * 0.45, lt, 0.2, a.get('v0', 0), a['v1'], fm, a.get('size', 200))
    if a.get('sub'):
        pop(img, a['sub'], W / 2, H * 0.66, 64, lt, 0.9, WHITE, fpath=FB)
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], W * a.get('sx', 0.78), H * a.get('sy', 0.33), lt, a.get('st', 1.6), a.get('ssize', 120))
    if a.get('src'):
        paste_c(img, tsp(a['src'], 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.79)
    return sh

def sc_bars(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, *a.get('bg', ((18, 24, 52), (40, 56, 110)))))
    pop(img, a['top'], W / 2, H * 0.13, 76, lt, 0.0, WHITE)
    n = len(a['items'])
    step = a.get('step', min(1.4, max(0.5, (dur - 1.5) / max(1, n))))
    items = [(lab, v, tuple(col), vt, 0.3 + i * step) for i, (lab, v, col, vt) in enumerate(a['items'])]
    bar_chart(img, items, lt, y0=a.get('y0', 300), h=a.get('h', 90), gap=a.get('gap', 50), vmax=a.get('vmax'))
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], W * a.get('sx', 0.8), H * a.get('sy', 0.78), lt, a.get('st', 0.3 + n * step), a.get('ssize', 120))
    if a.get('src'):
        paste_c(img, tsp(a['src'], 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.84)
    return sh

def sc_check(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, *a.get('bg', ((16, 40, 34), (30, 80, 70)))))
    pop(img, a['top'], W / 2, H * 0.11, 80, lt, 0.0, YEL)
    n = len(a['items'])
    step = min(1.6, max(0.45, (dur - 1.0) / max(1, n)))
    dy = min(130, 640 / max(1, n))
    checklist(img, [(txt, 0.3 + i * step, ok) for i, (txt, ok) in enumerate(a['items'])], lt, x0=a.get('x0', 340),
              y0=a.get('y0', 250), dy=dy, size=a.get('size', 58))
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.8, H * 0.72, lt, a.get('st', dur * 0.6), 120)
    return 0

def sc_priority(img, t, lt, dur, a):
    img.alpha_composite(cached('night', lambda: grad(W, H, *NIGHT)))
    snow(img, t, 0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, H * 0.72, W, H], fill=(235, 240, 250))
    d.rectangle([0, H * 0.70, W, H * 0.72], fill=(150, 150, 160))      # pipe
    labs = [("UY", 0.3), ("MAKTAB", 0.9), ("KASALXONA", 1.5)]
    for i, (lab, ton) in enumerate(labs):
        x = W * (0.16 + i * 0.24)
        house_icon(d, x, H * 0.62, 1.4, col=[(214, 120, 70), (220, 190, 90), (235, 235, 240)][i], flame=ease((lt - ton) / 0.4), t=t)
        if i == 2: d.rectangle([x - 12, H * 0.62 - 70, x + 12, H * 0.62 - 20], fill=RED); d.rectangle([x - 25, H * 0.62 - 57, x + 25, H * 0.62 - 33], fill=RED)
        pop(img, lab, x, H * 0.80, 54, lt, ton, INK if False else WHITE)
    taxi(d, W * 0.86, H * 0.69, 1.1, t, 0, shock=1.0)
    pop(img, "1", W * 0.16, H * 0.2, 110, lt, 0.3, YEL)
    pop(img, "2", W * 0.40, H * 0.2, 110, lt, 0.9, YEL)
    pop(img, "3", W * 0.64, H * 0.2, 110, lt, 1.5, YEL)
    pop(img, "KEYIN", W * 0.86, H * 0.2, 90, lt, 2.1, WHITE)
    return stamp(img, "AVVAL UY!", W * 0.5, H * 0.42, lt, a.get('st', 2.6), 130)

def sc_queue(img, t, lt, dur, a):
    img.alpha_composite(cached('night', lambda: grad(W, H, *NIGHT)))
    snow(img, t, 1.0, int(H * 0.68))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, H * 0.68, W, H], fill=(62, 66, 80))
    cam = lt * 380
    cols = [(255, 196, 0), (230, 230, 235), (80, 140, 230), (200, 60, 60), (255, 196, 0), (60, 170, 110)]
    for i in range(14):
        taxi(d, W * 0.15 + i * 420 - cam, H * 0.82 + (i % 2) * 5, 1.15, t + i, 0, color=cols[i % len(cols)])
    pop(img, a.get('top', "NAVBAT..."), W / 2, H * 0.14, 110, lt, 0.05, WHITE)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.75, H * 0.38, lt, a.get('st', 1.2), 140)
    return 0

def sc_regions(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t))
    pop(img, "DEKABR 2026: METAN SHOXOBCHALARI", W / 2, H * 0.11, 70, lt, 0.0, YEL)
    rows = [("FARG'ONA", "CHEKLOV", (255, 170, 40)), ("XORAZM", "VAQTINCHA TO'XTATILDI", RED),
            ("QASHQADARYO", "KERAK BO'LSA CHEKLOV", (255, 170, 40)), ("SAMARQAND", "KERAK BO'LSA CHEKLOV", (255, 170, 40)),
            ("ISH VAQTI", "HOKIMLIK BELGILAYDI", (90, 200, 120))]
    d = ImageDraw.Draw(img, 'RGBA')
    step = min(1.5, (dur - 1.5) / len(rows))
    for i, (r, s, col) in enumerate(rows):
        ton = 0.3 + i * step
        if lt < ton: continue
        k = eout((lt - ton) / 0.35)
        y = 250 + i * 135
        x0 = 220 - (1 - k) * 300
        d.rounded_rectangle([x0, y - 52, x0 + 1480, y + 52], radius=20, fill=(10, 12, 24, 170), outline=col + (255,), width=5)
        paste_c(img, tsp(r, 60), x0 + 260, y)
        paste_c(img, tsp(s, 56, col), x0 + 1000, y)
    paste_c(img, tsp("Manba: gazeta.uz (06.12), kun.uz (19.12.2026)", 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.86)
    return 0

def phone_card(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (30, 20, 50), (70, 40, 100)))
    d = ImageDraw.Draw(img, 'RGBA')
    k = back(lt / 0.35)
    cx, cy = W / 2, H * 0.52
    w, h = 520 * k, 860 * k
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=50, fill=(20, 20, 26), outline=WHITE, width=6)
    d.rounded_rectangle([cx - w / 2 + 24, cy - h / 2 + 60, cx + w / 2 - 24, cy + h / 2 - 60], radius=20, fill=(235, 240, 248))
    if k > 0.9:
        d.rounded_rectangle([cx - 220, cy - 300, cx + 220, cy - 40], radius=16, fill=(40, 44, 60))
        d.polygon([(cx - 40, cy - 220), (cx + 50, cy - 170), (cx - 40, cy - 120)], fill=WHITE)
        paste_c(img, tsp("22-DEKABRDAN", 54, INK, WHITE, sw=4, shadow=False), cx, cy + 40)
        paste_c(img, tsp("METAN OCHILADI?", 54, INK, WHITE, sw=4, shadow=False), cx, cy + 110)
        for i in range(3):
            d.rounded_rectangle([cx - 200, cy + 180 + i * 50, cx + 200 - i * 60, cy + 205 + i * 50], radius=8, fill=(190, 195, 210))
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], cx, cy, lt, a.get('st', 0.8), 120)
    if a.get('side'):
        pop(img, a['side'], W * 0.18, H * 0.5, 64, lt, a.get('st', 0.8) + 0.5, YEL)
    return sh

def sc_thermo(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (14, 30, 60), (40, 80, 130)))
    snow(img, t, 0.5)
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "PROPAN + BUTAN = BALLONDAGI GAZ", W / 2, H * 0.11, 70, lt, 0.0, YEL)
    for i, (nm, bp, col, ton) in enumerate([("BUTAN", "-0,5 °C", (230, 150, 60), 0.4), ("PROPAN", "-42 °C", (90, 170, 255), 1.8)]):
        if lt < ton: continue
        cx = W * (0.3 + i * 0.4)
        k = back((lt - ton) / 0.35)
        d.rounded_rectangle([cx - 60 * k, 300, cx + 60 * k, 720], radius=60, fill=(240, 240, 250), outline=INK, width=6)
        lvl = eout((lt - ton) / 1.2)
        top = 700 - 360 * (0.35 if i == 0 else 0.95) * lvl
        d.rounded_rectangle([cx - 36 * k, top, cx + 36 * k, 700], radius=36, fill=col)
        d.ellipse([cx - 80 * k, 680, cx + 80 * k, 840], fill=col, outline=INK, width=6)
        paste_c(img, tsp(nm, 70), cx, 230)
        pop(img, bp, cx + 250, 560, 70, lt, ton + 0.5, YEL)
        pop(img, "bug'lanish", cx + 250, 640, 40, lt, ton + 0.6, WHITE, fpath=FB)
    return 0

def sc_mix(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "AVTOMOBIL GAZI ARALASHMASI (STANDART)", W / 2, H * 0.11, 64, lt, 0.0, YEL)
    rows = [("YOZ", 0.5, 0.4), ("QISH", 0.85, 1.6)]
    for i, (nm, prop, ton) in enumerate(rows):
        if lt < ton: continue
        k = eout((lt - ton) / 0.8)
        y = 330 + i * 260
        x0, x1 = 420, 1720
        d.rounded_rectangle([x0, y, x1, y + 140], radius=24, fill=(230, 150, 60), outline=INK, width=6)
        xp = x0 + (x1 - x0) * prop * k
        d.rounded_rectangle([x0, y, max(x0 + 40, xp), y + 140], radius=24, fill=(90, 170, 255), outline=INK, width=6)
        paste_c(img, tsp(nm, 80), 260, y + 70)
        if k > 0.9:
            paste_c(img, tsp(f"PROPAN ~{int(prop * 100)}%", 50), (x0 + xp) / 2, y + 70)
            if prop < 0.8:
                paste_c(img, tsp("BUTAN ~50%", 50), (xp + x1) / 2, y + 70)
    paste_c(img, tsp("GOST 27578: PBA — propan 50±10%, PA (qishki) — propan 85±10%", 32, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.85)
    return 0

def sc_spark(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (40, 30, 10), (90, 70, 20)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "SPARK, 2013 — BENZIN, 100 KM", W / 2, H * 0.1, 76, lt, 0.0, YEL)
    for i, (v, lab, ton, col) in enumerate([(8, "SIFATLI", 0.4, (40, 190, 90)), (10, "SIFATSIZ", 1.4, RED)]):
        if lt < ton: continue
        cx = W * (0.3 + i * 0.4)
        val = eout((lt - ton) / 1.0) * v
        gauge(img, cx, H * 0.46, 220, 1 - val / 12, None, t)
        paste_c(img, tsp(f"{val:.1f} L".replace('.', ','), 110, col), cx, H * 0.46 + 290)
        pop(img, lab, cx, H * 0.2, 64, lt, ton, col)
    paste_c(img, tsp("TAKSICHILAR TAJRIBASI (rasmiy o'lchov emas)", 34, WHITE, fpath=FB, sw=3), W / 2, H * 0.86)
    if lt > 2.4:
        return stamp(img, a.get('stamp', "+2 LITR!"), W / 2, H * 0.47, lt, 2.4, 130)
    return 0

def sc_octane(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "OKTAN SONI = PORTLASHGA CHIDAMLILIK", W / 2, H * 0.12, 72, lt, 0.0, YEL)
    labs = ["AI-80", "AI-92", "AI-95", "AI-98"]
    cols = [(150, 150, 160), (240, 180, 40), (230, 90, 40), (190, 40, 60)]
    step = min(0.9, (dur - 1.5) / 4)
    for i, (lb, col) in enumerate(zip(labs, cols)):
        ton = 0.4 + i * step
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = W * (0.17 + i * 0.22); cy = H * 0.52
        hgt = (200 + i * 70) * k
        d.rounded_rectangle([cx - 130, cy + 200 - hgt, cx + 130, cy + 200], radius=20, fill=col, outline=INK, width=6)
        paste_c(img, tsp(lb, 80), cx, cy + 270)
    pop(img, "RAQAM KATTA = CHIDAMLIROQ", W / 2, H * 0.23, 52, lt, 0.4 + 4 * step, WHITE, fpath=FB)
    return 0

def sc_knock(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (30, 16, 16), (70, 30, 30)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "DETONATSIYA = \"MOTOR CHIRILLAYAPTI\"", W / 2, H * 0.1, 68, lt, 0.0, YEL)
    for i, (lab, bad) in enumerate([("TO'G'RI YONISH", False), ("ERTA YONIB KETDI", True)]):
        cx = W * (0.3 + i * 0.4)
        cyc = (lt * 1.6 + i * 0.3) % 1
        pst = 520 + 160 * math.cos(cyc * 2 * math.pi)
        d.rectangle([cx - 170, 240, cx + 170, 820], fill=(70, 70, 80), outline=INK, width=8)
        d.rectangle([cx - 150, 250, cx + 150, pst], fill=(255, 220, 160) if (bad and cyc > 0.8) else (40, 44, 56))
        d.rectangle([cx - 150, pst, cx + 150, pst + 90], fill=(180, 180, 190), outline=INK, width=6)
        d.line([(cx, pst + 90), (cx, 830)], fill=(150, 150, 160), width=24)
        d.rectangle([cx - 14, 210, cx + 14, 260], fill=(230, 230, 230), outline=INK, width=3)
        fire = (cyc < 0.15) if not bad else (cyc > 0.82 or cyc < 0.15)
        if fire:
            r = 110 if bad else 80
            d.ellipse([cx - r, 300 - r * 0.3, cx + r, 300 + r * 1.2], fill=(255, 140, 30, 220))
        paste_c(img, tsp(lab, 52, RED if bad else (90, 220, 120)), cx, 880)
    sh = 0
    if lt > 1.5:
        sh = stamp(img, "CHIRR!", W * 0.7, H * 0.4, lt, 1.5 + (int((lt - 1.5) / 1.6) * 1.6), 110)
    return sh

def sc_inspect(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (20, 30, 40), (40, 60, 80)))
    pop(img, "NOYABR 2026: DAVLAT INSPEKSIYASI", W / 2, H * 0.12, 72, lt, 0.0, YEL)
    xs = [0.2, 0.5, 0.8]
    steps = [(50, "SHOXOBCHA TEKSHIRILDI", 0.4, WHITE, fmt_int), (9, "TALABGA JAVOB BERMADI", 1.6, RED, fmt_int),
             (65700, "LITR SOTUVDAN OLINDI", 2.8, YEL, fmt_int)]
    for x, (v, lab, ton, col, f) in zip(xs, steps):
        counter(img, W * x, H * 0.45, lt, ton, 0, v, f, 150, col, 1.0)
        pop(img, lab, W * x, H * 0.62, 40, lt, ton + 0.3, WHITE, fpath=FB)
    paste_c(img, tsp("Manba: anhor.uz, daryo.uz (06–07.12.2026)", 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.84)
    return 0

def sc_price(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (14, 40, 30), (30, 80, 60)))
    pop(img, a['top'], W / 2, H * 0.11, 70, lt, 0.0, YEL)
    d = ImageDraw.Draw(img, 'RGBA')
    rows = a['rows']
    step = min(1.4, (dur - 1.3) / len(rows))
    for i, (nm, val, col) in enumerate(rows):
        ton = 0.4 + i * step
        if lt < ton: continue
        k = eout((lt - ton) / 0.35)
        y = 300 + i * 160
        x0 = 200 + (1 - k) * 200
        d.rounded_rectangle([x0, y - 60, x0 + 1520, y + 60], radius=24, fill=(10, 12, 24, 170), outline=tuple(col) + (255,), width=6)
        paste_c(img, tsp(nm, 64), x0 + 330, y)
        paste_c(img, tsp(val, 64, YEL), x0 + 1080, y)
    if a.get('src'):
        paste_c(img, tsp(a['src'], 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.86)
    return 0

def sc_sensor(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (30, 30, 36), (60, 60, 72)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "VAL DATCHIGI (val holati datchigi)", W / 2, H * 0.1, 66, lt, 0.0, YEL)
    cx, cy = W * 0.35, H * 0.52
    d.ellipse([cx - 220, cy - 220, cx + 220, cy + 220], fill=(120, 120, 130), outline=INK, width=8)
    for i in range(36):
        if i % 12 == 0: continue
        ang = i * 10 + lt * 200
        a1 = math.radians(ang)
        d.line([(cx + math.cos(a1) * 220, cy + math.sin(a1) * 220), (cx + math.cos(a1) * 260, cy + math.sin(a1) * 260)], fill=(90, 90, 100), width=16)
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(60, 60, 66))
    bad = lt < a.get('fix', 3.0)
    sx = cx + 330
    d.rounded_rectangle([sx - 40, cy - 70, sx + 120, cy + 70], radius=14, fill=RED if bad else (40, 190, 90), outline=INK, width=6)
    if bad and int(lt * 4) % 2 == 0:
        d.text((sx + 40, cy), "!", font=font(ANTON, 100), fill=WHITE, anchor='mm')
    gauge(img, W * 0.8, H * 0.5, 170, 0.25 if bad else 0.75, "SARF OSHDI" if bad else "SARF JOYIDA", t)
    if not bad:
        return stamp(img, "ALMASHTIRILDI", W * 0.55, H * 0.74, lt, a.get('fix', 3.0), 90, (40, 190, 90))
    return 0

def sc_ekonom(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (30, 20, 10), (80, 50, 20)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "\"EKONOM\" = SUYUQ ARALASHMA", W / 2, H * 0.1, 76, lt, 0.0, YEL)
    k = eout((lt - 0.4) / 1.5)
    air = 0.5 + 0.25 * k
    x0, x1, y = 260, 1660, 330
    d.rounded_rectangle([x0, y, x1, y + 150], radius=26, fill=(230, 90, 40), outline=INK, width=6)
    d.rounded_rectangle([x0, y, x0 + (x1 - x0) * air, y + 150], radius=26, fill=(120, 190, 255), outline=INK, width=6)
    paste_c(img, tsp("HAVO", 60), x0 + (x1 - x0) * air / 2, y + 75)
    paste_c(img, tsp("BENZIN", 54), x0 + (x1 - x0) * (air + 1) / 2, y + 75)
    pop(img, "HARORAT OSHADI", W * 0.22, H * 0.68, 70, lt, a.get('w1', 2.0), RED)
    pop(img, "DETONATSIYA", W * 0.5, H * 0.68, 70, lt, a.get('w1', 2.0) + 0.6, RED)
    pop(img, "KLAPAN, PORSHEN", W * 0.79, H * 0.68, 70, lt, a.get('w1', 2.0) + 1.2, RED)
    if lt > a.get('w1', 2.0) + 1.8:
        return stamp(img, "XAVF!", W / 2, H * 0.86, lt, a.get('w1', 2.0) + 1.8, 110)
    return 0

def sc_cost(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (16, 20, 44), (36, 48, 100)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "1 KM QANCHA TURADI? (SPARK, TAXMIN)", W / 2, H * 0.09, 68, lt, 0.0, YEL)
    rows = a['rows']
    vmax = 1350
    step = a.get('step', min(2.2, (dur - 1.0) / len(rows)))
    tons = a.get('tons')
    for i, (nm, note, v, col) in enumerate(rows):
        ton = tons[i] if tons else 0.3 + i * step
        if lt < ton: continue
        k = eout((lt - ton) / 0.9)
        y = 230 + i * 150
        paste_c(img, tsp(nm, 56), 240, y + 45)
        paste_c(img, tsp(note, 28, (220, 220, 230), fpath=FI, sw=3, shadow=False), 240, y + 100)
        bx = 460; bw = 1100 * v / vmax * k
        d.rounded_rectangle([bx, y + 5, bx + max(10, bw), y + 85], radius=16, fill=tuple(col), outline=INK, width=5)
        if k > 0.95:
            paste_c(img, tsp(f"{fmt_int(v)} so'm", 52, YEL), bx + bw + 170, y + 45)
    if a.get('foot'):
        paste_c(img, tsp(a['foot'], 30, (220, 220, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.865)
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], W * 0.78, H * 0.8, lt, a.get('st', dur - 1.5), 110)
    return sh

def sc_month(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (40, 10, 14), (100, 24, 30)))
    pop(img, "260 so'm/km x 200 km x 26 kun", W / 2, H * 0.14, 76, lt, 0.0, WHITE)
    counter(img, W / 2, H * 0.36, lt, 0.4, 0, 52000, lambda v: f"{fmt_int(v)} so'm / kun", 110, YEL, 1.0)
    counter(img, W / 2, H * 0.6, lt, 2.4, 0, 1352000, lambda v: f"{fmt_int(v)} so'm / oy", 150, YEL, 1.6)
    paste_c(img, tsp("Taxmin: AI-92 ≈ 13 000 so'm/l, Spark 8 va 10 l/100 km", 32, (230, 230, 230), fpath=FI, sw=3, shadow=False), W / 2, H * 0.8)
    if lt > 4.6:
        return stamp(img, "QIMMAT!", W * 0.8, H * 0.7, lt, 4.6, 120)
    return 0

def sc_future(img, t, lt, dur, a):
    img.alpha_composite(panel_bg(t, (14, 34, 50), (30, 70, 100)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "10 YILDAN KEYIN?", W / 2, H * 0.12, 110, lt, 0.0, YEL)
    items = [("YANGI KONLAR", "rejada", (60, 140, 255)), ("AHOLI VA ISTE'MOL", "o'smoqda", (230, 120, 40)), ("ELEKTROMOBIL", "ko'paymoqda", (60, 190, 110))]
    step = min(2.0, (dur - 2.0) / 3)
    for i, (nm, sub, col) in enumerate(items):
        ton = 0.5 + i * step
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = W * (0.2 + i * 0.3)
        d.rounded_rectangle([cx - 250 * k, 330, cx + 250 * k, 760], radius=30, fill=col, outline=INK, width=7)
        if k > 0.8:
            paste_c(img, tsp(nm, 56), cx, 470)
            paste_c(img, tsp(sub, 50, YEL, fpath=FB, sw=4), cx, 600)
    pop(img, "ANIQ: SOZ MASHINA = TEJASH", W / 2, H * 0.86, 70, lt, 0.5 + 3 * step, WHITE)
    return 0

def sc_endscreen(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.25, (30, 40, 90), (45, 60, 130)))
    place_char(img, 'D', W * 0.2, H * 0.98, 0, 1 if int(lt * 2) % 2 else 0.5, (lt % 3) < 0.12)
    place_char(img, 'O', W * 0.8, H * 0.98, 0, 1, (lt % 2.7) < 0.12, flip=True)
    pop(img, "IZOHDA YOZING:", W / 2, H * 0.2, 90, lt, 0.1, YEL)
    pop(img, "MASHINANGIZ + 100 KM SARFI", W / 2, H * 0.33, 70, lt, 0.4, WHITE)
    d = ImageDraw.Draw(img, 'RGBA')
    k = back((lt - 0.8) / 0.4)
    if lt > 0.8:
        d.rounded_rectangle([W / 2 - 420 * k, H * 0.45, W / 2 + 420 * k, H * 0.45 + 300 * k], radius=24, fill=(10, 10, 20, 200), outline=YEL, width=6)
        if k > 0.9:
            paste_c(img, tsp("KEYINGI VIDEO:", 50, WHITE, fpath=FB, sw=4), W / 2, H * 0.52)
            paste_c(img, tsp("O'ZBEKISTON VA ...", 70, YEL), W / 2, H * 0.62)
            paste_c(img, tsp("RAQAMLARDA", 60, WHITE), W / 2, H * 0.71)
    pop(img, "OBUNA BO'LING!", W / 2, H * 0.9, 70, lt, 1.4, RED)
    return 0

SCENES = {k[3:]: v for k, v in globals().items() if k.startswith('sc_')}
SCENES['phone'] = phone_card

# ------------------------------------------------------------------ dialogue renderer
def dialogue(img, t, lt, dur, a, TL):
    loc = a['loc']
    if loc == 'taxi':
        img.alpha_composite(road_layer(t))
        img.alpha_composite(cached('loc_taxi', loc_taxi))
    else:
        img.alpha_composite(cached('loc_' + loc, LOCS[loc]))
    d = ImageDraw.Draw(img, 'RGBA')
    if loc == 'hovli':   # rising kazan steam
        for k_, (sx, ph) in enumerate([(120 + i * 55, i * 0.9) for i in range(4)]):
            for j in range(4):
                p = (t * 0.6 + ph + j * 0.25) % 1
                yy = 705 - p * 330; xx = sx + math.sin(p * 9 + ph) * 22
                r = 18 + p * 33
                d.ellipse([xx - r * 0.7, yy - r * 0.7, xx + r * 0.7, yy + r * 0.7], fill=(255, 255, 255, int(22 * (1 - p))))
    elif loc in ('zapravka', 'kapot'):
        snow(img, t, 0.35, 640) if loc == 'zapravka' else None
    spk = a.get('spk')
    talk = TL.mouth(t) if spk else 0
    (dx, dy), (ox, oy) = POS[loc]
    bob_d = math.sin(t * 2.5) * 3; bob_o = math.sin(t * 2.0 + 1) * 3
    point_d = a.get('point', 1.0 if spk == 'D' else 0.0)
    pt = ease(cl(lt / 0.4)) * point_d
    place_char(img, 'D', dx, dy + bob_d, talk if spk == 'D' else 0, pt, (t % 3.2) < 0.12, a.get('dmood', 'n'))
    place_char(img, 'O', ox + math.sin(t * 2.0 + 1) * 3, oy + bob_o, talk if spk == 'O' else 0,
               1.0 if (spk == 'O' and a.get('raise', False)) else 0.0, (t % 2.9) < 0.12, a.get('omood', 'n'))
    if loc == 'taxi':
        img.alpha_composite(cached('dash', taxi_dash))
    if a.get('sign'):
        sc = min(1.0, 0.6 + 0.4 * back(lt / 0.3))
        spr = tsp(a['sign'], 64, INK, WHITE, sw=0, shadow=False)
        w_, h_ = spr.width + 40, spr.height + 10
        box = Image.new('RGBA', (w_, h_), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle([0, 0, w_ - 1, h_ - 1], radius=16, fill=WHITE, outline=INK, width=6)
        box.alpha_composite(spr, (20, 5))
        paste_c(img, box, W / 2, 90, sc)
    return 0

# ------------------------------------------------------------------ timeline
class Timeline:
    def __init__(self, path):
        j = json.load(open(path))
        self.shots = j['shots']; self.words = j['words']; self.dur = j['dur']; self.chapters = j['chapters']
        self.lines = j['lines']
        self._wt = [w['t0'] for w in self.words]
    def mouth(self, t):
        import bisect
        i = bisect.bisect_right(self._wt, t) - 1
        if i >= 0 and self.words[i]['t0'] <= t <= self.words[i]['t1'] + 0.03:
            return 0.35 + 0.65 * abs(math.sin(t * 15))
        return 0.0
    def shot_at(self, t):
        for s in self.shots:
            if s['t0'] <= t < s['t1']:
                return s
        return self.shots[-1]
    def chapter_at(self, t):
        c = None
        for ch in self.chapters:
            if ch['t'] <= t: c = ch
        return c

def subtitle(img, t, TL):
    import bisect
    lines = TL.lines
    li = None
    for L in lines:
        if L['t0'] - 0.05 <= t <= L['t1'] + 0.25:
            li = L
    if li is None: return
    ws = li['words']
    if not ws: return
    # chunks of <= 6 words / 34 chars
    chunks, cur = [], []
    for w in ws:
        if cur and (len(cur) >= 6 or sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 34):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    ch = chunks[0]
    for c in chunks:
        if c[0]['t0'] - 0.05 <= t: ch = c
    f = font(FB, 50)
    d = ImageDraw.Draw(img, 'RGBA')
    parts = [w['w'] for w in ch]
    txt = " ".join(parts)
    tw = d.textlength(txt, font=f)
    pw = tw + 70
    y0 = 968
    d.rounded_rectangle([W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + 78], radius=22, fill=(12, 12, 20, 215))
    x = W / 2 - tw / 2
    act = None
    for w in ch:
        if w['t0'] - 0.03 <= t: act = w
    for w in ch:
        col = YEL if (w is act and t <= w['t1'] + 0.25) else WHITE
        d.text((x, y0 + 39), w['w'], font=f, fill=col, anchor='lm')
        x += d.textlength(w['w'] + " ", font=f)

def chapter_tag(img, t, TL):
    ch = TL.chapter_at(t)
    if not ch or not ch.get('tag'): return
    spr = tsp(ch['tag'], 38, WHITE, (15, 12, 20), FB, sw=4)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([30, 26, 30 + spr.width + 10, 26 + spr.height], radius=14, fill=(200, 40, 45, 230))
    img.alpha_composite(spr, (35, 26))

_TL = None
def frame_at(t, TL):
    s = TL.shot_at(t)
    lt = t - s['t0'] + s.get('lt0', 0.0); dur = s.get('dur0', s['t1'] - s['t0'])
    slt = t - s['t0']; sdur = s['t1'] - s['t0']
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if s['kind'] == 'dlg':
        shake = dialogue(img, t, lt, dur, s['a'], TL)
    else:
        shake = SCENES[s['kind']](img, t, lt, dur, s['a']) or 0
    if slt < 0.12 and s.get('flash', True) and s['t0'] > 0.05:      # white flash cut
        img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - slt / 0.12) * 0.85))))
    frame = np.asarray(img.convert('RGB'))
    # camera: slow drift zoom + optional punch on speaker + shake
    dz, dfoc = ((1.0, 1.06), (W / 2, H / 2)) if s['kind'] == 'dlg' else ((1.0, 1.03), (W / 2, 820))
    z0, z1 = s.get('z', dz)
    z = lerp(z0, z1, ease(slt / max(sdur, 0.1)))
    fx, fy = s.get('focus', dfoc)
    dx = math.sin(t * 90) * shake; dy = math.cos(t * 70) * shake
    M = np.float32([[z, 0, (1 - z) * fx + dx], [0, z, (1 - z) * fy + dy]])
    if abs(z - 1) > 1e-3 or shake:
        frame = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img2 = Image.fromarray(frame).convert('RGBA')
    chapter_tag(img2, t, TL)
    subtitle(img2, t, TL)
    return np.asarray(img2.convert('RGB'))

def render_range(args):
    work, i0, i1, idx = args
    TL = Timeline(os.path.join(work, 'timeline.json'))
    out = os.path.join(work, f'part_{idx:02d}.mp4')
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame_at(i / FPS, TL).tobytes())
    p.stdin.close(); p.wait()
    return out

if __name__ == '__main__':
    work = sys.argv[1]
    if '--preview' in sys.argv:
        TL = Timeline(os.path.join(work, 'timeline.json'))
        ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
        for t in ts:
            Image.fromarray(frame_at(t, TL)).save(os.path.join(work, f'prev_{t:07.2f}.jpg'), quality=85)
        print('ok')
    elif '--render' in sys.argv:
        from multiprocessing import Pool
        TL = Timeline(os.path.join(work, 'timeline.json'))
        n = int(math.ceil(TL.dur * FPS))
        k = int(sys.argv[sys.argv.index('--render') + 1]) if len(sys.argv) > sys.argv.index('--render') + 1 else 8
        b = [int(n * i / k) for i in range(k + 1)]
        with Pool(2) as pool:
            parts = pool.map(render_range, [(work, b[i], b[i + 1], i) for i in range(k)])
        with open(os.path.join(work, 'parts.txt'), 'w') as f:
            for p in parts: f.write(f"file '{os.path.abspath(p)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, 'parts.txt'),
                        "-c", "copy", os.path.join(work, 'video_noaudio.mp4')], check=True)
        print('rendered', n)
