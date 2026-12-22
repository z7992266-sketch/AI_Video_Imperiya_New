"""Taqqos YOQILG'I #1 METAN — B-variant cinematic flat-cartoon Short (1080x1920, 30 fps).
Usage: python3 short_metan_20261222.py OUTDIR [--preview t1,t2,...]
"""
import math, os, sys, json, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from odamcha import draw_odamcha, draw_taxi, draw_face_big, draw_head  # noqa

FONTS = os.path.join(os.path.dirname(HERE), 'fonts')
FB = os.path.join(FONTS, 'InterDisplay-Black.otf')
FX = os.path.join(FONTS, 'InterDisplay-ExtraBold.otf')
FI = os.path.join(FONTS, 'Inter-Bold.otf')
W, H, FPS = 1080, 1920, 30
ASSET = os.path.join(os.path.dirname(HERE), 'assets', 'taqqos_20261222_metan')
DUR = 37.45

_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

WORDS = json.load(open(os.path.join(ASSET, 'words.json')))

# ---------------- easing / helpers ----------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x

def back_out(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def lerp(a, b, k):
    return a + (b - a) * k

def paste_c(dst, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Paste RGBA sprite centred at (cx, cy)."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if rot:
        spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = spr.getchannel('A').point(lambda v: int(v * alpha))
        spr = spr.copy(); spr.putalpha(a)
    dst.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

def paste_feet(dst, spr, fx, fy):
    dst.alpha_composite(spr, (int(fx - spr.width / 2), int(fy - spr.height + 4)))

def text_sprite(txt, size, fill=(255, 255, 255), stroke=(20, 18, 30), sw=None, fpath=FB, shadow=True):
    f = font(fpath, size)
    sw = int(size * 0.09) if sw is None else sw
    bb = f.getbbox(txt, stroke_width=sw)
    w, h = bb[2] - bb[0] + 24, bb[3] - bb[1] + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((12 - bb[0] + 6, 12 - bb[1] + 9), txt, font=f, fill=(0, 0, 0, 120), stroke_width=sw, stroke_fill=(0, 0, 0, 120))
    d.text((12 - bb[0], 12 - bb[1]), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im

_tc = {}
def tsp(txt, size, fill=(255, 255, 255), stroke=(20, 18, 30), fpath=FB):
    k = (txt, size, fill, stroke, fpath)
    if k not in _tc:
        sp = text_sprite(txt, size, fill, stroke, fpath=fpath)
        if sp.width > 800:  # keep clear of the New Year tree (top-right corner)
            sp = sp.resize((800, int(sp.height * 800 / sp.width)), Image.LANCZOS)
        _tc[k] = sp
    return _tc[k]

def pop_text(img, txt, cx, cy, size, t, t0, fill=(255, 255, 255), stroke=(20, 18, 30), start=0.6, maxw=1000):
    """Text that starts at `start` scale and pops to 100 % (overshoot)."""
    if t < t0:
        return
    k = (t - t0) / 0.28
    sc = lerp(start, 1.0, back_out(k)) if k < 1 else 1.0
    spr = tsp(txt, size, fill, stroke)
    if spr.width > maxw:
        sc *= maxw / spr.width
    paste_c(img, spr, cx, cy, sc)

# ---------------- backgrounds ----------------
def grad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

NIGHT = ((22, 30, 70), (70, 90, 160))
rng = random.Random(7)
FLAKES = [(rng.random(), rng.random(), rng.uniform(3, 8), rng.uniform(60, 160), rng.uniform(0, 6.28)) for _ in range(140)]

def snow(img, t, density=1.0, wind=40):
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(len(FLAKES) * density)
    for (x0, y0, r, sp, ph) in FLAKES[:n]:
        y = (y0 * img.height + sp * t) % img.height
        x = (x0 * img.width + wind * t + 18 * math.sin(t * 1.7 + ph)) % img.width
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 210))

def sunburst(w, h, ang, c1=(255, 214, 10), c2=(255, 186, 0), n=18):
    img = Image.new('RGBA', (w, h), c1 + (255,))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    R = math.hypot(w, h)
    for i in range(n):
        a0 = ang + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2 + (255,))
    return img

# cached static scenery ------------------------------------------------------
_cache = {}
def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

def city_strip(w, h, seed=3, col=(35, 45, 95), win=(255, 220, 120)):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 0
    while x < w:
        bw = r.randint(90, 180); bh = r.randint(int(h * 0.35), h)
        d.rectangle([x, h - bh, x + bw, h], fill=col)
        for yy in range(h - bh + 20, h - 20, 44):
            for xx in range(x + 14, x + bw - 20, 34):
                if r.random() < 0.55:
                    d.rectangle([xx, yy, xx + 16, yy + 22], fill=win)
        x += bw + r.randint(6, 20)
    return im

def road_world():
    """Wide night road for tracking shot: 3600 x 1920."""
    ww = 3600
    im = grad(ww, H, *NIGHT)
    d = ImageDraw.Draw(im)
    d.ellipse([2900, 180, 3060, 340], fill=(250, 248, 220))
    im.alpha_composite(city_strip(ww, 700, 3, (40, 52, 110)), (0, 620))
    im.alpha_composite(city_strip(ww, 560, 9, (28, 36, 80), (255, 200, 90)), (0, 860))
    d.rectangle([0, 1380, ww, H], fill=(235, 240, 250))           # snow bank
    d.rectangle([0, 1540, ww, 1850], fill=(60, 64, 78))          # road
    for x in range(0, ww, 220):
        d.rectangle([x, 1712, x + 120, 1728], fill=(250, 250, 250))
    d.rectangle([0, 1850, ww, H], fill=(240, 244, 252))
    for x in range(80, ww, 420):                                  # street lamps
        d.rectangle([x, 1000, x + 12, 1400], fill=(30, 34, 50))
        d.rectangle([x - 40, 990, x + 52, 1004], fill=(30, 34, 50))
        d.ellipse([x - 60, 990, x - 20, 1020], fill=(255, 236, 160))
    return im

def station_bg():
    im = grad(W, H, *NIGHT)
    d = ImageDraw.Draw(im)
    im.alpha_composite(city_strip(W, 520, 5, (36, 46, 100)), (0, 760))
    d.rectangle([0, 1280, W, H], fill=(232, 238, 248))
    d.rectangle([0, 1430, W, 1700], fill=(62, 66, 80))
    # canopy
    d.rectangle([90, 560, 990, 660], fill=(16, 120, 90))
    d.rectangle([90, 640, 990, 660], fill=(10, 90, 66))
    d.rectangle([160, 660, 190, 1300], fill=(200, 205, 215))
    d.rectangle([890, 660, 920, 1300], fill=(200, 205, 215))
    f = font(FB, 92)
    d.text((540, 610), "METAN", font=f, fill=(255, 255, 255), anchor='mm')
    # booth with shutter
    d.rectangle([330, 860, 750, 1300], fill=(225, 230, 238))
    d.rectangle([350, 900, 730, 1290], fill=(150, 156, 170))
    for y in range(906, 1290, 22):
        d.line([(350, y), (730, y)], fill=(118, 124, 140), width=6)
    # dispensers
    for x in (230, 790):
        d.rounded_rectangle([x, 1050, x + 70, 1300], radius=10, fill=(30, 140, 110))
        d.rectangle([x + 12, 1080, x + 58, 1130], fill=(20, 30, 40))
    return im

# ---------------- icons ----------------
def icon_house(sz=260, col=(214, 120, 70)):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.polygon([(u * 1, u * 4.6), (u * 5, u * 1), (u * 9, u * 4.6)], fill=(170, 40, 40))
    d.rectangle([u * 2, u * 4.4, u * 8, u * 9.4], fill=col)
    d.rectangle([u * 4.2, u * 6.4, u * 5.8, u * 9.4], fill=(110, 60, 30))
    for x in (u * 2.6, u * 6.2):
        d.rectangle([x, u * 5.2, x + u * 1.3, u * 6.4], fill=(255, 222, 120))
    d.rectangle([u * 6.6, u * 1.8, u * 7.6, u * 3.6], fill=(120, 60, 40))
    return im.resize((sz, sz), Image.LANCZOS)

def icon_school(sz=300):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.rectangle([u * 0.6, u * 3.8, u * 9.4, u * 9.4], fill=(245, 196, 80))
    d.polygon([(u * 0.2, u * 4), (u * 5, u * 1.2), (u * 9.8, u * 4)], fill=(60, 110, 200))
    d.ellipse([u * 4.2, u * 2.2, u * 5.8, u * 3.8], fill=(255, 255, 255))
    d.line([(u * 5, u * 3), (u * 5, u * 2.5)], fill=(30, 30, 30), width=int(u * 0.18))
    d.line([(u * 5, u * 3), (u * 5.4, u * 3)], fill=(30, 30, 30), width=int(u * 0.18))
    for x in (u * 1.2, u * 3, u * 6.2, u * 8):
        d.rectangle([x, u * 5, x + u * 1.1, u * 6.3], fill=(255, 236, 160))
    d.rectangle([u * 4.3, u * 6.6, u * 5.7, u * 9.4], fill=(120, 70, 30))
    return im.resize((sz, sz), Image.LANCZOS)

def icon_hospital(sz=300):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.rectangle([u * 1, u * 2, u * 9, u * 9.4], fill=(240, 244, 250))
    d.rectangle([u * 1, u * 2, u * 9, u * 3], fill=(40, 140, 220))
    d.rounded_rectangle([u * 4, u * 3.6, u * 6, u * 5.6], radius=u * 0.2, fill=(40, 140, 220))
    d.rectangle([u * 4.65, u * 3.85, u * 5.35, u * 5.35], fill=(255, 255, 255))
    d.rectangle([u * 4.25, u * 4.25, u * 5.75, u * 4.95], fill=(255, 255, 255))
    for x in (u * 1.6, u * 7):
        for y in (u * 4, u * 6.2):
            d.rectangle([x, y, x + u * 1.3, y + u * 1.4], fill=(255, 236, 160))
    d.rectangle([u * 4.2, u * 7, u * 5.8, u * 9.4], fill=(90, 120, 150))
    return im.resize((sz, sz), Image.LANCZOS)

def icon_flame(sz=120, ph=0.0):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10; wob = math.sin(ph) * u * 0.5
    d.polygon([(u * 5 + wob, u * 0.5), (u * 8.5, u * 6), (u * 7.5, u * 9), (u * 2.5, u * 9), (u * 1.5, u * 6)], fill=(40, 120, 255))
    d.polygon([(u * 5 - wob, u * 3), (u * 7, u * 7), (u * 6.3, u * 9), (u * 3.7, u * 9), (u * 3, u * 7)], fill=(140, 210, 255))
    return im.resize((sz, sz), Image.LANCZOS)

def icon_car(sz=300, col=(90, 160, 230)):
    s = 2; im = Image.new('RGBA', (sz * s, int(sz * s * 0.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.polygon([(u * 2.2, u * 2.6), (u * 3.2, u * 1), (u * 6.8, u * 1), (u * 8, u * 2.6)], fill=col)
    d.polygon([(u * 3, u * 2.5), (u * 3.6, u * 1.4), (u * 6.4, u * 1.4), (u * 7.2, u * 2.5)], fill=(180, 220, 245))
    d.rounded_rectangle([u * 0.6, u * 2.4, u * 9.4, u * 4.6], radius=u * 0.7, fill=col)
    for x in (u * 2.4, u * 7.6):
        d.ellipse([x - u * 0.9, u * 3.8, x + u * 0.9, u * 5.6], fill=(25, 25, 30))
        d.ellipse([x - u * 0.4, u * 4.3, x + u * 0.4, u * 5.1], fill=(180, 185, 195))
    d.rounded_rectangle([u * 3.8, u * 2.8, u * 6.2, u * 3.7], radius=u * 0.2, fill=(255, 255, 255))
    f = font(FB, int(u * 0.75))
    d.text((u * 5, u * 3.25), "GAZ", font=f, fill=(20, 120, 80), anchor='mm')
    return im.resize((sz, int(sz * 0.6)), Image.LANCZOS)

def icon_phone(sz=420):
    s = 2; im = Image.new('RGBA', (int(sz * 0.6 * s), sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w_, h_ = im.size
    d.rounded_rectangle([0, 0, w_, h_], radius=w_ * 0.16, fill=(30, 32, 44))
    d.rounded_rectangle([w_ * 0.07, h_ * 0.06, w_ * 0.93, h_ * 0.94], radius=w_ * 0.1, fill=(236, 242, 252))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def icon_bell(sz=150, col=(250, 190, 20)):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.chord([u * 2, u * 1.4, u * 8, u * 8], 180, 360, fill=col)
    d.rectangle([u * 2, u * 4.6, u * 8, u * 7.4], fill=col)
    d.rounded_rectangle([u * 1.2, u * 7, u * 8.8, u * 8], radius=u * 0.4, fill=col)
    d.ellipse([u * 4.2, u * 7.8, u * 5.8, u * 9.4], fill=col)
    d.ellipse([u * 4.4, u * 0.6, u * 5.6, u * 1.8], fill=col)
    return im.resize((sz, sz), Image.LANCZOS)

def icon_can(sz=320):
    s = 2; im = Image.new('RGBA', (sz * s, int(sz * 1.2 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.rounded_rectangle([u * 1, u * 2.2, u * 9, u * 11.6], radius=u * 0.8, fill=(214, 40, 40))
    d.rounded_rectangle([u * 2.6, u * 0.6, u * 6, u * 2.6], radius=u * 0.4, fill=(170, 25, 25))
    d.rectangle([u * 3.4, u * 1.2, u * 5.2, u * 2], fill=(214, 40, 40, 0))
    d.rounded_rectangle([u * 7, u * 0.8, u * 8.2, u * 2.6], radius=u * 0.3, fill=(60, 60, 70))
    d.line([(u * 2, u * 4), (u * 8, u * 10)], fill=(240, 90, 90), width=int(u * 0.5))
    d.line([(u * 8, u * 4), (u * 2, u * 10)], fill=(240, 90, 90), width=int(u * 0.5))
    d.rounded_rectangle([u * 1.6, u * 6, u * 8.4, u * 8], radius=u * 0.3, fill=(255, 255, 255))
    f = font(FB, int(u * 1.25))
    d.text((u * 5, u * 7), "BENZIN", font=f, fill=(180, 20, 20), anchor='mm')
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def check_mark(sz=150, k=1.0):
    s = 2; im = Image.new('RGBA', (sz * s, sz * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = sz * s / 10
    d.ellipse([0, 0, sz * s, sz * s], fill=(34, 197, 94))
    pts = [(u * 2.6, u * 5.2), (u * 4.4, u * 7), (u * 7.6, u * 3.4)]
    if k < 0.5:
        e = (lerp(pts[0][0], pts[1][0], k * 2), lerp(pts[0][1], pts[1][1], k * 2)); seg = [pts[0], e]
    else:
        e = (lerp(pts[1][0], pts[2][0], (k - 0.5) * 2), lerp(pts[1][1], pts[2][1], (k - 0.5) * 2)); seg = [pts[0], pts[1], e]
    d.line(seg, fill=(255, 255, 255), width=int(u * 1.1), joint='curve')
    return im.resize((sz, sz), Image.LANCZOS)

def gauge(sz, val, label=None):
    """Fuel gauge: val 0..1 (E..F)."""
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, int(S * 0.75)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, R = S / 2, S * 0.6, S * 0.46
    d.pieslice([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=(30, 32, 44))
    d.pieslice([cx - R * 0.88, cy - R * 0.88, cx + R * 0.88, cy + R * 0.88], 180, 360, fill=(245, 247, 252))
    d.arc([cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78], 180, 216, fill=(230, 40, 40), width=int(S * 0.05))
    for i in range(9):
        a = math.pi + i * math.pi / 8
        d.line([(cx + math.cos(a) * R * 0.62, cy + math.sin(a) * R * 0.62), (cx + math.cos(a) * R * 0.78, cy + math.sin(a) * R * 0.78)], fill=(30, 32, 44), width=int(S * 0.015))
    f = font(FB, int(S * 0.09))
    d.text((cx - R * 0.6, cy - S * 0.07), "E", font=f, fill=(220, 40, 40), anchor='mm')
    d.text((cx + R * 0.6, cy - S * 0.07), "F", font=f, fill=(30, 32, 44), anchor='mm')
    a = math.pi + clamp(val) * math.pi
    d.line([(cx, cy), (cx + math.cos(a) * R * 0.7, cy + math.sin(a) * R * 0.7)], fill=(230, 40, 40), width=int(S * 0.03))
    d.ellipse([cx - S * 0.04, cy - S * 0.04, cx + S * 0.04, cy + S * 0.04], fill=(30, 32, 44))
    return im.resize((sz, int(sz * 0.75)), Image.LANCZOS)

# ---------------- signature beats ----------------
def stamp_sprite(word, col=(225, 29, 42)):
    f = font(FB, 150)
    bb = f.getbbox(word)
    w, h = bb[2] - bb[0] + 110, bb[3] - bb[1] + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=26, outline=col, width=16, fill=(255, 255, 255, 40))
    d.text((w / 2, h / 2), word, font=f, fill=col, anchor='mm')
    # grunge holes
    r = random.Random(hash(word) & 0xffff)
    for _ in range(60):
        x, y = r.randint(10, w - 10), r.randint(10, h - 10); rr = r.randint(2, 6)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(0, 0, 0, 0))
    return im

def draw_stamp(img, word, t, t0, cx=540, cy=980):
    if t < t0:
        return 0
    k = (t - t0) / 0.18
    sc = lerp(2.4, 1.0, ease_out(k)) if k < 1 else 1.0
    al = clamp(k * 1.6)
    paste_c(img, cached(('stamp', word), lambda: stamp_sprite(word)), cx, cy, sc, rot=12, alpha=al)
    return 1

def shake_amt(t, t0, amp=26):
    dt = t - t0
    if dt < 0 or dt > 0.35:
        return (0, 0)
    a = amp * (1 - dt / 0.35)
    return (int(a * math.sin(dt * 90)), int(a * math.cos(dt * 70)))

def counter_text(v, fmt):
    return fmt(v)

def fmt_thousands(n):
    s = f"{int(round(n)):,}".replace(',', ' ')
    return s

# ---------------- subtitle pill ----------------
def build_chunks():
    toks = [w for w in WORDS if w['text'] not in ('—',)]
    chunks, cur = [], []
    for w in toks:
        cur.append(w)
        end_punct = w['text'][-1] in '.!?,'
        if len(cur) >= 3 or end_punct:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks
CHUNKS = build_chunks()

def subtitle(img, t):
    ch = None
    for c in CHUNKS:
        if c[0]['start'] - 0.05 <= t <= c[-1]['end'] + 0.12:
            ch = c
    if ch is None:
        # hold previous chunk through tiny gaps
        prev = [c for c in CHUNKS if c[-1]['end'] < t and t - c[-1]['end'] < 0.25]
        if not prev:
            return
        ch = prev[-1]
    f = font(FB, 64)
    words = [w['text'].upper() for w in ch]
    sp = f.getlength(' ')
    widths = [f.getlength(w) for w in words]
    tw = sum(widths) + sp * (len(words) - 1)
    pad = 40
    bw = tw + pad * 2
    scale = min(1.0, 980 / bw)
    cy = 1440
    ov = Image.new('RGBA', (int(bw), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([0, 0, bw - 1, 119], radius=40, fill=(14, 16, 28, 215))
    x = pad
    for w_, wd, ww in zip(ch, widths, words):
        active = w_['start'] - 0.03 <= t <= w_['end'] + 0.05
        col = (255, 214, 10) if active else (255, 255, 255)
        d.text((x, 62), ww, font=f, fill=col, anchor='lm')
        x += wd + sp
    paste_c(img, ov, 540, cy, scale)

# ---------------- scenes ----------------
def sc_drive(t, lt, dur):
    """S1: taxi racing on night road, camera tracking."""
    world = cached('road', road_world).copy()
    camx = 300 + lt * 900
    carx = camx + 540 + 30 * math.sin(lt * 3)
    taxi = draw_taxi(1.05, -lt * 22, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'flat'})
    d = ImageDraw.Draw(world, 'RGBA')
    for i in range(14):                                   # speed lines
        yy = 1520 + (i * 37) % 260
        xx = carx - 380 - ((lt * 1800 + i * 140) % 700)
        d.rounded_rectangle([xx, yy, xx + 160 + (i % 3) * 60, yy + 7], radius=3, fill=(255, 255, 255, 150))
    paste_c(world, taxi, carx, 1690 - 6 * abs(math.sin(lt * 18)))
    frame = world.crop((int(camx), 0, int(camx) + W, H))
    snow(frame, t, 0.8, wind=-260)
    return frame

def sc_station(t, lt, dur):
    """S2: closed METAN station, shocked odamcha, YOPIQ! stamp."""
    img = cached('station', station_bg).copy()
    d = ImageDraw.Draw(img, 'RGBA')
    # padlock + chain
    d.line([(350, 1060), (730, 1120)], fill=(90, 90, 100), width=14)
    d.rounded_rectangle([505, 1080, 575, 1150], radius=10, fill=(240, 180, 30))
    d.arc([515, 1040, 565, 1100], 180, 360, fill=(120, 120, 130), width=12)
    taxi = draw_taxi(0.8, 0, None)
    paste_c(img, taxi, 830, 1640)
    k = ease_out(lt / 0.4)
    pose = {'arm_l': lerp(20, 165, k), 'arm_r': lerp(20, 165, k), 'eyes': 'wide', 'brows': 'up', 'mouth': 'o',
            'sweat': clamp((lt - 0.5) / 0.8), 'bob': -10 * abs(math.sin(lt * 9)) * (1 - k * 0.6)}
    od = draw_odamcha(1.15, pose)
    paste_feet(img, od, 300, 1370)
    snow(img, t, 0.7)
    return img

def sc_cold(t, lt, dur):
    """S3: Sovuq tushdi — shivering odamcha, breath puffs, thermometer dropping."""
    img = grad(W, H, (12, 20, 52), (40, 70, 140))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1500, W, H], fill=(236, 242, 252))
    for i, x in enumerate(range(-40, W, 230)):
        d.polygon([(x, 1500), (x + 115, 1200 + (i % 2) * 60), (x + 230, 1500)], fill=(28, 50, 90))
    # thermometer
    tx, ty = 820, 520
    d.rounded_rectangle([tx - 38, ty, tx + 38, ty + 600], radius=38, fill=(245, 248, 255), outline=(30, 32, 44), width=8)
    d.ellipse([tx - 70, ty + 560, tx + 70, ty + 700], fill=(230, 40, 50), outline=(30, 32, 44), width=8)
    lvl = lerp(0.85, 0.12, ease_io(lt / dur))
    top = ty + 580 - lvl * 540
    d.rounded_rectangle([tx - 18, top, tx + 18, ty + 600], radius=18, fill=(230, 40, 50))
    for i in range(7):
        yy = ty + 60 + i * 75
        d.line([(tx + 46, yy), (tx + 76, yy)], fill=(255, 255, 255), width=6)
    pose = {'arm_l': 38, 'arm_r': 38, 'elbow_l': 115, 'elbow_r': 115, 'mouth': 'shiver', 'brows': 'worried',
            'eyes': 'closed' if (lt % 0.9) < 0.12 else 'normal', 'shake': 6 * math.sin(lt * 70),
            'breath': (lt * 1.4) % 1.0}
    od = draw_odamcha(1.45, pose)
    s = 1.0 + 0.06 * ease_io(lt / dur)
    paste_feet(img, od, 380, 1540)
    snow(img, t, 1.0, wind=120)
    return push(img, s)

def push(img, s, cx=540, cy=960):
    if abs(s - 1) < 1e-3:
        return img
    w, h = W / s, H / s
    box = (int(cx - w / 2), int(cy - h / 2), int(cx - w / 2 + w), int(cy - h / 2 + h))
    return img.crop(box).resize((W, H), Image.BILINEAR)

def underground_world():
    """3000 tall: surface at y=1100 with houses; gas pipe from y=2900 up."""
    hh = 3200
    im = Image.new('RGBA', (W, hh), (0, 0, 0, 255))
    sky = grad(W, 1100, *NIGHT); im.alpha_composite(sky, (0, 0))
    soil = grad(W, hh - 1100, (120, 80, 50), (60, 38, 26)); im.alpha_composite(soil, (0, 1100))
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for _ in range(120):
        x, y = r.randint(0, W), r.randint(1150, hh); rr = r.randint(6, 22)
        d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(95, 62, 40))
    d.rectangle([0, 1080, W, 1120], fill=(240, 244, 252))
    # gas reservoir
    d.ellipse([140, 2700, 940, 3100], fill=(40, 30, 24))
    d.ellipse([170, 2730, 910, 3070], fill=(60, 140, 230))
    # main pipe up + branches
    pipe = (150, 160, 175)
    d.rectangle([515, 1300, 565, 2760], fill=pipe)
    d.rectangle([180, 1280, 900, 1330], fill=pipe)
    for x in (200, 515, 840):
        d.rectangle([x, 900, x + 50, 1310], fill=pipe)
    return im

def sc_underground(t, lt, dur):
    """S4a: pan from underground gas up to the surface, flow dots in the pipe, buildings pop."""
    world = cached('ug', underground_world).copy()
    d = ImageDraw.Draw(world, 'RGBA')
    for i in range(18):                                     # gas flow dots
        y = 2760 - ((lt * 900 + i * 90) % 1460)
        d.ellipse([528, y - 12, 552, y + 12], fill=(90, 190, 255))
    pops = [(225, 0.55, icon_house(250)), (540, 0.95, icon_school(270)), (865, 1.35, icon_hospital(270))]
    for x, at, ic in pops:
        if lt >= at:
            paste_c(world, ic, x, 860 - 40, back_out((lt - at) / 0.3))
            paste_c(world, icon_flame(80, t * 12 + x), x, 1000, back_out((lt - at - 0.1) / 0.3))
    cy = lerp(2400, 960, ease_io(lt / (dur * 0.8)))
    frame = world.crop((0, int(cy - 960), W, int(cy + 960)))
    return frame

def sc_priority(t, lt, dur):
    """S4b: three buildings warm, labels pop, 'GAZ AVVAL ISSIQLIKKA'."""
    img = grad(W, H, (18, 28, 66), (60, 86, 160))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1380, W, H], fill=(236, 242, 252))
    paste_c(img, tsp("GAZ AVVAL ISSIQLIKKA", 82, (255, 214, 10)), 540, 360)
    items = [(250, 1140, icon_house(300), "UY", 0.0), (540, 760, icon_school(320), "MAKTAB", 0.25), (830, 1140, icon_hospital(320), "SHIFOXONA", 0.6)]
    for x, y, ic, lab, at in items:
        k = back_out((lt - at) / 0.3) if lt >= at else 0
        glow = Image.new('RGBA', (420, 420), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([20, 20, 400, 400], fill=(255, 190, 60, 120))
        paste_c(img, glow, x, y, k * (1 + 0.05 * math.sin(t * 8)))
        paste_c(img, ic, x, y, k)
        paste_c(img, icon_flame(90, t * 11 + x), x + 110, y + 110, k)
        if k > 0:
            paste_c(img, tsp(lab, 58), x, y + 205, k)
    # odamcha peeking bottom-left, warm smile
    od = draw_odamcha(0.9, {'arm_r': 130, 'elbow_r': -30, 'mouth': 'smile', 'look': (1, -0.5)})
    paste_feet(img, od, 130, 1760)
    return push(img, 1.0 + 0.07 * ease_io(lt / dur), 540, 960)

def tank(img, cx, cy, lvl, t):
    d = ImageDraw.Draw(img, 'RGBA')
    w_, h_ = 420, 640
    d.rounded_rectangle([cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2], radius=80, fill=(226, 232, 242), outline=(30, 32, 44), width=12)
    top = cy + h_ / 2 - 20 - lvl * (h_ - 40)
    pts = [(cx - w_ / 2 + 16, cy + h_ / 2 - 20)]
    for i in range(0, 41):
        x = cx - w_ / 2 + 16 + i * (w_ - 32) / 40
        pts.append((x, top + 8 * math.sin(i / 4 + t * 8)))
    pts.append((cx + w_ / 2 - 16, cy + h_ / 2 - 20))
    d.polygon(pts, fill=(60, 150, 240))
    f = font(FB, 66)
    d.text((cx, cy - h_ / 2 - 60), "GAZ", font=f, fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(20, 18, 30))

def sc_tank(t, lt, dur):
    """S5a: domestic gas tank level dropping."""
    img = grad(W, H, (16, 40, 80), (30, 90, 150))
    lvl = lerp(0.95, 0.83, ease_io(lt / dur))
    tank(img, 540, 960, lvl, t)
    od = draw_odamcha(0.95, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'flat', 'look': (1, 0.6), 'arm_l': 25, 'arm_r': 25})
    paste_feet(img, od, 180, 1560)
    return push(img, 1.0 + 0.08 * ease_io(lt / dur))

def sc_minus12(t, lt, dur):
    """S5b: big -12% rolling counter + gauge + KAM! stamp."""
    img = grad(W, H, (16, 40, 80), (30, 90, 150))
    g = gauge(500, lerp(0.85, 0.2, ease_out((lt - 0.1) / 0.9)))
    paste_c(img, g, 540, 1220)
    v = int(round(12 * ease_out(lt / 0.7)))
    paste_c(img, tsp(f"-{v}%", 280, (255, 80, 80)), 540, 700, back_out(lt / 0.25) if lt < 0.25 else 1)
    paste_c(img, tsp("ICHKI BOZOR UCHUN GAZ", 70), 540, 960, 1.0)
    return img

def sc_queue(t, lt, dur):
    """S6a: tracking along a long queue of gas cars."""
    ww = 4200
    def mk():
        im = grad(ww, H, *NIGHT)
        d = ImageDraw.Draw(im)
        im.alpha_composite(city_strip(ww, 600, 11, (36, 46, 100)), (0, 760))
        d.rectangle([0, 1380, ww, H], fill=(236, 242, 252))
        d.rectangle([0, 1540, ww, 1850], fill=(62, 66, 80))
        cols = [(90, 160, 230), (230, 90, 90), (120, 200, 120), (240, 240, 245), (170, 120, 220), (90, 160, 230)]
        for i, x in enumerate(range(200, ww - 200, 330)):
            paste_c(im, icon_car(320, cols[i % len(cols)]), x, 1660)
        return im
    world = cached('queue', mk).copy()
    camx = 100 + ease_io(lt / dur) * 2200
    frame = world.crop((int(camx), 0, int(camx) + W, H))
    snow(frame, t, 0.6)
    return frame

def sc_180k(t, lt, dur):
    """S6b: +180 000 counter, taxi stuck at end of queue sweating."""
    frame = sc_queue(t, dur * 0.999, dur)
    ov = Image.new('RGBA', (W, H), (10, 12, 30, 110)); frame.alpha_composite(ov)
    k = ease_out((lt - 0.15) / 1.2)
    v = 180000 * k
    paste_c(frame, tsp("+" + fmt_thousands(round(v / 1000) * 1000), 190, (120, 255, 150)), 540, 680, back_out(lt / 0.25) if lt < 0.25 else 1)
    paste_c(frame, tsp("GAZLI MASHINA", 78), 540, 850)
    paste_c(frame, tsp("1 YILDA", 66, (255, 214, 10)), 540, 950)
    taxi = draw_taxi(0.95, 0, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'o', 'sweat': (lt * 1.2) % 1})
    paste_c(frame, taxi, 540, 1200 + 4 * math.sin(lt * 30))
    return frame

def sc_nega(t, lt, dur):
    """S7: face punch-in, yellow sunburst, NEGA?!"""
    img = sunburst(W, H, t * 0.9)
    k = back_out(lt / 0.25)
    face = draw_face_big(1.6, {'eyes': 'wide', 'brows': 'up', 'mouth': 'o', 'sweat': clamp(lt / 1.2)})
    paste_c(img, face, 540, 1000, lerp(1.35, 1.0, ease_out(lt / 0.3)))
    paste_c(img, tsp("NEGA?!", 230, (230, 30, 40), (255, 255, 255)), 540, 400, k)
    r = random.Random(5)
    for i in range(6):
        at = 0.12 + i * 0.16
        if lt > at:
            x, y = [(120, 760), (960, 720), (110, 1180), (970, 1210), (150, 600), (930, 560)][i]
            paste_c(img, tsp("?", 120, (255, 255, 255), (230, 30, 40)), x, y, back_out((lt - at) / 0.2), rot=r.randint(-25, 25))
    return img

def pie(sz, frac_total, slice_frac, slice_out):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S + 200, S + 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 100
    end = -90 + 360 * frac_total
    d.pieslice([o, o, o + S, o + S], -90, end, fill=(60, 150, 240))
    if slice_frac > 0:
        a0 = -90; a1 = -90 + 360 * slice_frac
        am = math.radians((a0 + a1) / 2)
        dx, dy = math.cos(am) * slice_out * s, math.sin(am) * slice_out * s
        d.pieslice([o + dx, o + dy, o + S + dx, o + S + dy], a0, a1, fill=(255, 196, 0), outline=(30, 32, 44), width=10)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def sc_pie(t, lt, dur, part=0):
    """S8: daily gas pie; METAN zapravkalar slice 11-12 % pops out."""
    img = grad(W, H, (14, 30, 70), (40, 70, 140))
    paste_c(img, tsp("QISHDA KUNLIK GAZ", 82), 540, 400)
    if part == 0:
        p = pie(700, ease_out(lt / 1.0), 0, 0)
        paste_c(img, p, 540, 1000, lerp(0.8, 1.0, ease_out(lt / 0.6)))
        v = int(round(100 * ease_out(lt / 1.0)))
        paste_c(img, tsp(f"{v}%", 170), 540, 1000)
        return img
    k = back_out(lt / 0.35)
    p = pie(700, 1.0, 0.115, 70 * k)
    paste_c(img, p, 540, 1000, 1.0 + 0.04 * ease_io(lt / dur))
    v = 11 + int(ease_out((lt - 0.2) / 0.8) * 1)
    paste_c(img, tsp("11–12%", 190, (255, 214, 10)), 540, 1000, k)
    paste_c(img, tsp("METAN ZAPRAVKALAR", 70), 540, 510, back_out((lt - 0.2) / 0.3) if lt > 0.2 else 0)
    return img

def sc_clock(t, lt, dur):
    """S9a: JADVAL? spinning clock."""
    img = sunburst(W, H, -t * 0.5, (60, 110, 220), (45, 90, 200))
    s = 2; S = 640 * s
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse([0, 0, S, S], fill=(30, 32, 44)); d.ellipse([30, 30, S - 30, S - 30], fill=(250, 250, 252))
    for i in range(12):
        a = i * math.pi / 6
        d.line([(S / 2 + math.cos(a) * S * 0.38, S / 2 + math.sin(a) * S * 0.38), (S / 2 + math.cos(a) * S * 0.44, S / 2 + math.sin(a) * S * 0.44)], fill=(30, 32, 44), width=16)
    ah = lt * 9; am = lt * 30
    d.line([(S / 2, S / 2), (S / 2 + math.cos(ah) * S * 0.22, S / 2 + math.sin(ah) * S * 0.22)], fill=(30, 32, 44), width=30)
    d.line([(S / 2, S / 2), (S / 2 + math.cos(am) * S * 0.34, S / 2 + math.sin(am) * S * 0.34)], fill=(230, 40, 40), width=18)
    d.ellipse([S / 2 - 26, S / 2 - 26, S / 2 + 26, S / 2 + 26], fill=(30, 32, 44))
    c = c.resize((640, 640), Image.LANCZOS)
    paste_c(img, c, 540, 1000, back_out(lt / 0.3) * (1 + 0.03 * math.sin(lt * 20)))
    paste_c(img, tsp("ISH JADVALI?", 120, (255, 214, 10)), 540, 470, back_out(lt / 0.25))
    return img

def sc_hokim(t, lt, dur):
    """S9b: clipboard with region rows checked — VILOYAT HOKIMLIGI BELGILAYDI."""
    img = grad(W, H, (20, 50, 110), (50, 100, 180))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([170, 600, 910, 1360], radius=40, fill=(150, 100, 60))
    d.rounded_rectangle([200, 640, 880, 1330], radius=24, fill=(252, 252, 250))
    d.rounded_rectangle([420, 570, 660, 660], radius=20, fill=(120, 124, 140))
    for i in range(5):
        y = 760 + i * 115
        d.rounded_rectangle([290, y - 14, 770, y + 14], radius=14, fill=(210, 216, 228))
        at = 0.2 + i * 0.28
        if lt > at:
            paste_c(img, check_mark(80, clamp((lt - at) / 0.25)), 250, y, back_out((lt - at) / 0.2))
    paste_c(img, tsp("VILOYAT HOKIMLIGI", 92, (255, 214, 10)), 540, 360, back_out(lt / 0.25))
    paste_c(img, tsp("BELGILAYDI", 80), 540, 470, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    return push(img, 1.0 + 0.06 * ease_io(lt / dur))

def sc_think(t, lt, dur):
    """S10: Nima qilish kerak? odamcha thinking with popping ?"""
    img = sunburst(W, H, t * 0.6, (255, 214, 10), (255, 190, 0))
    pose = {'arm_r': 150, 'elbow_r': 140, 'look': (0.7, -1), 'brows': 'worried', 'mouth': 'flat', 'tilt': 8 * math.sin(lt * 5)}
    od = draw_odamcha(1.6, pose)
    paste_feet(img, od, 540, 1720)
    paste_c(img, tsp("NIMA QILISH KERAK?", 92, (255, 255, 255), (30, 30, 40)), 540, 420, back_out(lt / 0.25))
    for i in range(3):
        at = 0.15 + i * 0.22
        if lt > at:
            paste_c(img, tsp("?", 140, (230, 30, 40), (255, 255, 255)), [800, 880, 260][i], [700, 920, 820][i], back_out((lt - at) / 0.2))
    return img

def sc_phone(t, lt, dur):
    """S11: phone with bell notifications — kanalni kuzating."""
    img = grad(W, H, (30, 60, 130), (60, 120, 210))
    ph = cached('phone', lambda: icon_phone(820))
    y = lerp(1500, 1010, ease_out(lt / 0.4))
    paste_c(img, ph, 540, y)
    d = ImageDraw.Draw(img, 'RGBA')
    rows = [("ISH VAQTI", 0.45), ("OCHIQ / YOPIQ", 0.85), ("YANGILIK", 1.25)]
    for i, (lab, at) in enumerate(rows):
        if lt > at:
            k = back_out((lt - at) / 0.25)
            card = Image.new('RGBA', (400, 120), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
            cd.rounded_rectangle([0, 0, 399, 119], radius=26, fill=(255, 255, 255), outline=(200, 210, 225), width=4)
            card.alpha_composite(icon_bell(80), (20, 20))
            cd.text((115, 60), lab, font=font(FB, 40), fill=(30, 32, 44), anchor='lm')
            paste_c(img, card, 540, y - 200 + i * 150, k)
    bell = icon_bell(200)
    paste_c(img, bell, 860, 560, back_out(lt / 0.3), rot=18 * math.sin(lt * 25))
    paste_c(img, tsp("KANALNI KUZATING", 92, (255, 214, 10)), 540, 360, back_out(lt / 0.25))
    return img

def sc_benzin(t, lt, dur):
    """S12: ehtiyot uchun benzin — jerrycan + gauge rising + check."""
    img = grad(W, H, (40, 30, 70), (110, 60, 120))
    paste_c(img, icon_can(360), 330, 1000, back_out(lt / 0.3))
    g = gauge(430, lerp(0.1, 0.9, ease_out((lt - 0.2) / 1.0)))
    paste_c(img, g, 760, 980, back_out((lt - 0.1) / 0.3) if lt > 0.1 else 0)
    if lt > 1.0:
        paste_c(img, check_mark(170, clamp((lt - 1.0) / 0.3)), 760, 1300, back_out((lt - 1.0) / 0.2))
    paste_c(img, tsp("EHTIYOT UCHUN", 92, (255, 214, 10)), 540, 380, back_out(lt / 0.25))
    paste_c(img, tsp("BENZIN HAM BO'LSIN", 78), 540, 500, back_out((lt - 0.15) / 0.25) if lt > 0.15 else 0)
    return img

def sc_end(t, lt, dur, part=0):
    """S13: odamcha waving from taxi; question + to'liq video."""
    img = cached('road', road_world).crop((1400, 0, 1400 + W, H)).copy()
    snow(img, t, 0.7)
    taxi = draw_taxi(1.1, -lt * 6, {'mouth': 'grin', 'eyes': 'happy'})
    paste_c(img, taxi, 600, 1700)
    od = draw_odamcha(1.0, {'arm_r': 150 + 20 * math.sin(lt * 12), 'elbow_r': -20, 'mouth': 'grin', 'eyes': 'normal', 'look': (0, 0)})
    paste_feet(img, od, 150, 1600)
    if part == 0:
        paste_c(img, tsp("SIZDA QANDAY?", 120, (255, 214, 10)), 540, 470, back_out(lt / 0.25))
        if lt > 0.9:
            paste_c(img, tsp("IZOHDA YOZING", 92), 540, 620, back_out((lt - 0.9) / 0.25))
            k = (lt - 0.9) * 3
            d = ImageDraw.Draw(img)
            ay = 720 + 20 * math.sin(k * 3)
            d.polygon([(500, ay), (580, ay), (580, ay + 50), (620, ay + 50), (540, ay + 120), (460, ay + 50), (500, ay + 50)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    else:
        paste_c(img, tsp("TO'LIQ VIDEO", 120, (255, 214, 10)), 540, 560, back_out(lt / 0.25))
        paste_c(img, tsp("KANALDA", 100), 540, 700, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
        d = ImageDraw.Draw(img)
        ay = 360 - 20 * abs(math.sin(lt * 6))
        d.polygon([(500, ay + 120), (580, ay + 120), (580, ay + 70), (620, ay + 70), (540, ay), (460, ay + 70), (500, ay + 70)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    return img

# timeline: (t0, t1, fn, kwargs)
SCENES = [
    (0.00, 1.90, sc_drive, {}),
    (1.90, 4.05, sc_station, {}),
    (4.05, 5.40, sc_cold, {}),
    (5.40, 7.20, sc_underground, {}),
    (7.20, 9.15, sc_priority, {}),
    (9.15, 10.80, sc_tank, {}),
    (10.80, 12.62, sc_minus12, {}),
    (12.62, 14.70, sc_queue, {}),
    (14.70, 17.12, sc_180k, {}),
    (17.12, 18.70, sc_nega, {}),
    (18.70, 20.40, sc_pie, {'part': 0}),
    (20.40, 22.62, sc_pie, {'part': 1}),
    (22.62, 24.80, sc_clock, {}),
    (24.80, 26.98, sc_hokim, {}),
    (26.98, 28.12, sc_think, {}),
    (28.12, 31.22, sc_phone, {}),
    (31.22, 33.40, sc_benzin, {}),
    (33.40, 35.68, sc_end, {'part': 0}),
    (35.68, DUR, sc_end, {'part': 1}),
]
STAMPS = [(3.08, 'YOPIQ!', 680, 1060), (12.08, 'KAM!', 540, 1250)]
HOOK_T1 = 4.05

def frame_at(t):
    for (t0, t1, fn, kw) in SCENES:
        if t0 <= t < t1 or (t >= t1 and (t0, t1) == SCENES[-1][:2]):
            lt = t - t0
            img = fn(t, lt, t1 - t0, **kw)
            break
    img = img.convert('RGBA')
    # hook text (frame 0 readable, 60 % -> 100 %)
    if t < HOOK_T1:
        k = clamp(t / 0.22)
        sc = lerp(0.62, 1.0, back_out(k))
        l1 = tsp("GAZ BOR —", 112, (255, 255, 255))
        l2 = tsp("METAN YOPIQ?!", 128, (255, 214, 10))
        wob = 1 + 0.02 * math.sin(t * 6)
        paste_c(img, l1, 540, 330, sc * wob)
        paste_c(img, l2, 540, 465, sc * wob)
    # stamps + shake
    sh = (0, 0)
    for (ts, word, cx, cy) in STAMPS:
        hold_end = ts + 0.95
        if ts <= t <= hold_end:
            draw_stamp(img, word, t, ts, cx, cy)
        a = shake_amt(t, ts)
        sh = (sh[0] + a[0], sh[1] + a[1])
    subtitle(img, t)
    if sh != (0, 0):
        img = img.transform((W, H), Image.AFFINE, (1, 0, -sh[0], 0, 1, -sh[1]), resample=Image.BILINEAR)
    # white flash at scene cuts
    for (t0, _, _, _) in SCENES[1:]:
        dt = t - t0
        if 0 <= dt < 0.12:
            a = int(255 * (1 - dt / 0.12) * 0.9)
            img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, a)))
    return img.convert('RGB')

def render_range(args):
    i0, i1, outdir = args
    for i in range(i0, i1):
        frame_at(i / FPS).save(os.path.join(outdir, f"f{i:05d}.jpg"), quality=93)
    return i1 - i0

if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == '--preview':
        for ts in sys.argv[3].split(','):
            frame_at(float(ts)).save(os.path.join(outdir, f"p_{float(ts):05.2f}.jpg"), quality=88)
        sys.exit(0)
    n = int(DUR * FPS)
    step = 40
    jobs = [(i, min(n, i + step), outdir) for i in range(0, n, step)]
    with Pool(int(os.environ.get('NPROC', '2'))) as p:
        done = sum(p.map(render_range, jobs))
    print('frames', done)
