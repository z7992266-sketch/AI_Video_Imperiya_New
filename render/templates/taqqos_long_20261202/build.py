"""Taqqos long 2 Dec 2026 — Makka 10 ta raqamda. 1920x1080 30fps (own graphics + CC/PD photos).
Palette 'desert night' (charcoal + emerald + sand). No music (sacred-places rule): voice + very soft ambient pad.
Usage: build.py timeline | render A B out.mp4 | still t1,t2 | audio"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = os.path.dirname(os.path.abspath(__file__)) + '/'
A = S + 'a/'
W, H, FPS = 1920, 1080, 30
F = '/usr/share/fonts/opentype/inter/'
BLK = F + 'InterDisplay-Black.otf'; XB = F + 'InterDisplay-ExtraBold.otf'; BD = F + 'Inter-Bold.otf'; SB = F + 'Inter-SemiBold.otf'; MD = F + 'Inter-Medium.otf'
BG = (12, 16, 18); BG2 = (20, 44, 36); EM = (46, 200, 132); SAND = (238, 214, 160); WH = (248, 246, 240); GR = (150, 162, 156)
DARK = (6, 9, 10); RED = (226, 72, 60)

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

TRANSLIT = {'kb6': 'Maryam M. Al-Ghalban', 'night1': 'Abbad Diraniyah'}
CRED = {}
for e in json.load(open(S + 'credits.json')):
    a = e['artist'][:34] or 'unknown author'
    if a.lower().startswith('unknown'): a = 'unknown author'
    import re as _re
    a = _re.sub(r'[^\x00-\u024f]', '', a); a = _re.sub(r'\(\s*\)', '', a).strip(' ()')
    a = {'': TRANSLIT.get(e['k'], 'Wikimedia user')}.get(a, a)
    CRED[e['k']] = '%s / %s / Wikimedia Commons' % (a, e['license'])

_ic = {}
def img(k):
    if k not in _ic:
        if len(_ic) > 14: _ic.clear()
        im = Image.open(A + 'mk2_%s.jpg' % k).convert('RGB')
        if k in ('old1910a', 'old1910c'):  # cut the white print border
            w, h = im.size; im = im.crop((int(w * 0.07), int(h * 0.08), int(w * 0.93), int(h * 0.9)))
        _ic[k] = im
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
    """charcoal-to-green radial background with slowly drifting dune lines and dust"""
    if 'base' not in _bgc:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
        c0 = np.array(BG2, np.float32); c1 = np.array(BG, np.float32)
        r = np.sqrt(((x - 0.5) * 1.4) ** 2 + ((y - 0.55) * 1.3) ** 2).clip(0, 1)[..., None]
        _bgc['base'] = Image.fromarray((c0 * (1 - r) + c1 * r).clip(0, 255).astype(np.uint8))
        pt = Image.new('RGBA', (W + 400, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pt)
        for j in range(14):
            y0 = 120 + j * 72; pts = []
            for xx in range(0, W + 401, 20):
                pts.append((xx, y0 + 18 * math.sin(xx / 210 + j * 0.9) + 9 * math.sin(xx / 77 + j)))
            d.line(pts, fill=SAND + (16,), width=2)
        _bgc['pat'] = pt
        rng = np.random.default_rng(7); _bgc['dust'] = rng.random((60, 3))
    im = _bgc['base'].copy().convert('RGBA')
    off = int((t * 18) % 400)
    im.alpha_composite(_bgc['pat'].crop((off, 0, off + W, H)))
    d = ImageDraw.Draw(im)
    for (a, b, c) in _bgc['dust']:
        x = (a * W + t * (8 + 20 * c)) % W; y = (b * H - t * (4 + 10 * c)) % H; r = 1.5 + 2 * c
        d.ellipse((x - r, y - r, x + r, y + r), fill=SAND + (int(40 + 50 * c),))
    return im.convert('RGB')

# ---------- drawing helpers ----------
def txt(d, xy, s, f, fill=WH, anchor='mm', sh=4, alpha=255):
    alpha = int(cl(alpha, 0, 255))
    if alpha <= 0: return
    if sh: d.text((xy[0] + sh, xy[1] + sh), s, font=f, fill=(0, 0, 0, int(150 * alpha / 255)), anchor=anchor)
    d.text(xy, s, font=f, fill=fill[:3] + (alpha,), anchor=anchor)

def pill(d, xy, s, f, bg=EM, fg=DARK, anchor='mm', pad=22, alpha=255):
    alpha = int(cl(alpha, 0, 255))
    if alpha <= 0: return
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    d.rounded_rectangle((bb[0] - pad, bb[1] - pad * 0.6, bb[2] + pad, bb[3] + pad * 0.6), 14, fill=bg[:3] + (int(alpha * (bg[3] / 255 if len(bg) == 4 else 1)),))
    d.text(xy, s, font=f, fill=fg + (alpha,), anchor=anchor)

def fmt_sp(v, f='{:,.0f}'): return f.format(v).replace(',', ' ')
def countnum(v0, v1, p, f='{:,.0f}'): return fmt_sp(v0 + (v1 - v0) * eout(p), f)

def lower3(d, t, name, sub):
    a = eout(ramp(t, 0.3, 0.6)); x = int(-700 + 770 * a)
    if a <= 0: return
    d.rounded_rectangle((x, 760, x + 920, 900), 18, fill=(6, 9, 10, 205))
    d.rectangle((x, 760, x + 12, 900), fill=EM + (255,))
    txt(d, (x + 40, 805), name, font(BLK, 54), anchor='lm', sh=0)
    txt(d, (x + 40, 862), sub, font(SB, 34), fill=SAND, anchor='lm', sh=0)

def rank_badge(d, t, n, x=170, y=200, t0=0.1):
    s = back(ramp(t, t0, 0.6))
    if s <= 0.02: return
    r = 86 * s
    d.ellipse((x - r, y - r, x + r, y + r), fill=EM + (235,), outline=SAND + (255,), width=5)
    txt(d, (x, y + 2), str(n), font(BLK, int(92 * s)), fill=DARK, sh=0)
    txt(d, (x, y + r + 34), 'RAQAM', font(XB, 30), fill=SAND, alpha=255 * ramp(t, t0 + 0.4, 0.4), sh=2)

class Ctx:
    def __init__(self, t, D): self.t, self.D = t, D; self.p = t / max(D, 0.01)

# ---------- scene overlays ----------
def sc_none(c, P, d): pass

def sc_pill(c, P, d):
    t = c.t
    if P.get('rank'): rank_badge(d, t, P['rank'])
    if P.get('l3'): lower3(d, t, *P['l3'])
    if P.get('top'):
        s = back(ramp(t, P.get('top_t', 0.4), 0.6))
        if s > 0.03: pill(d, (W // 2, 190), P['top'], font(BLK, int(60 * s)), alpha=255 * min(1, s * 2))
    if P.get('mid'):
        a = ramp(t, P.get('mid_t', 0.8), 0.6)
        txt(d, (W // 2, P.get('mid_y', 480)), P['mid'], font(BLK, P.get('mid_size', 130)), fill=P.get('mid_col', WH), alpha=255 * a, sh=6)
    if P.get('counter'):
        v0, v1, f, lab, t0 = P['counter']
        a = ramp(t, t0, 0.4)
        if a > 0:
            y = P.get('counter_y', 470)
            txt(d, (W // 2, y), countnum(v0, v1, ramp(t, t0, 2.0), f), font(BLK, P.get('counter_size', 210)), fill=SAND, alpha=255 * a, sh=8)
            pill(d, (W // 2, y + 160), lab, font(XB, 46), bg=(6, 9, 10, 215), fg=WH, alpha=255 * ramp(t, t0 + 0.6, 0.5))
    if P.get('cards'):
        cards = P['cards']; n = len(cards); cw = 400; gap = 30; x0 = W // 2 - (n * cw + (n - 1) * gap) // 2; y0 = P.get('cards_y', 560)
        for i, (big, small, tc) in enumerate(cards):
            a = eout(ramp(t, tc, 0.5))
            if a <= 0: continue
            x = x0 + i * (cw + gap); yy = y0 + int(40 * (1 - a))
            d.rounded_rectangle((x, yy, x + cw, yy + 210), 22, fill=(6, 9, 10, int(215 * a)), outline=EM + (int(255 * a),), width=3)
            txt(d, (x + cw // 2, yy + 82), big, font(BLK, 74), fill=SAND, alpha=255 * a, sh=0)
            txt(d, (x + cw // 2, yy + 158), small, font(SB, 32), alpha=255 * a, sh=0)
    if P.get('bottom'):
        a = ramp(t, P.get('bottom_t', 2.0), 0.6)
        pill(d, (W // 2, P.get('bottom_y', 640)), P['bottom'], font(XB, 46), bg=(6, 9, 10, 220), fg=SAND, alpha=255 * a)

def sc_hook(c, P, d):
    t = c.t
    v = 30_000_000 + 5_000_000 * eout(cl(t / 1.2))
    sc = 1 + 0.025 * math.sin(t * 4)
    txt(d, (W // 2, 420), fmt_sp(v), font(BLK, int(220 * sc)), fill=SAND, sh=8)
    for i, w in enumerate(['KISHI', '1 YILDA', '1 SHAHARGA']):
        a = ramp(t, 0.3 + i * 0.45, 0.35)
        x = [W // 2 - 480, W // 2, W // 2 + 500][i]
        pill(d, (x, 610), w, font(BLK, 58), alpha=255 * a)

def sc_hook2(c, P, d):
    t = c.t
    s = back(ramp(t, 0.2, 0.6))
    if s > 0.03: pill(d, (W // 2, 170), "≈ O'ZBEKISTON AHOLISI", font(BLK, int(64 * s)), alpha=255 * min(1, s * 2))
    items = [('1400', 'yillik kengayish', 6.1), ('HAJJ', 'raqamlarda', 10.4), ('UZB', "O'zbekistondan nechta?", 13.3)]
    for i, (a1, b1, tt) in enumerate(items):
        a = eout(ramp(t, tt, 0.5)); x = 300 + i * 660; y = 470 + int(50 * (1 - a))
        if a <= 0: continue
        d.rounded_rectangle((x - 280, y - 140, x + 280, y + 140), 26, fill=(6, 9, 10, int(205 * a)), outline=EM + (int(255 * a),), width=4)
        txt(d, (x, y - 30), a1, font(BLK, 100), fill=SAND, alpha=255 * a, sh=0)
        txt(d, (x, y + 70), b1, font(SB, 38), alpha=255 * a, sh=0)
    s = back(ramp(t, 16.2, 0.6))
    if s > 0.03: pill(d, (W // 2, 800), 'ENG HAYRATLANARLISI — OXIRIDA', font(BLK, int(58 * s)), bg=SAND, fg=DARK, alpha=255 * min(1, s * 2))

# ---- map ----
_geo = {}
def lonlat(lon, lat):
    # region lon 25..80, lat 8..50 -> screen with margins
    x = 120 + (lon - 25) / 55 * (W - 240); y = 90 + (50 - lat) / 42 * (H - 180) * 1.0
    return x, y
def sc_map(c, P, d):
    t = c.t
    if 'polys' not in _geo:
        g = json.load(open(S + 'world.geojson'))['features']; polys = []
        for f in g:
            a3 = f['properties'].get('ADM0_A3') or f['properties'].get('ISO_A3')
            geom = f['geometry']; rings = geom['coordinates'] if geom['type'] == 'Polygon' else [p[0] for p in geom['coordinates']]
            if geom['type'] == 'Polygon': rings = [geom['coordinates'][0]]
            for r in rings:
                xs = [p[0] for p in r]; ys = [p[1] for p in r]
                if max(xs) < 15 or min(xs) > 90 or max(ys) < 0 or min(ys) > 60: continue
                polys.append((a3, [lonlat(*p) for p in r]))
        _geo['polys'] = polys
    a = ramp(t, 0.0, 0.6)
    for a3, pts in _geo['polys']:
        if len(pts) < 3: continue
        if a3 == 'SAU': fill = EM + (int(150 * ramp(t, 0.6, 0.6)) + 60,)
        elif a3 == 'UZB': fill = SAND + (int(160 * ramp(t, 7.0, 0.6)) + 50,)
        else: fill = (60, 72, 68, int(170 * a))
        d.polygon(pts, fill=fill, outline=(120, 140, 130, int(200 * a)))
    mx, my = lonlat(39.83, 21.42); tx, ty = lonlat(69.28, 41.31)
    txt(d, lonlat(36.0, 22.0), 'Qizil dengiz', font(SB, 28), fill=(170, 200, 220), alpha=200 * ramp(t, 2.5, 0.6), sh=2)
    pr = eout(ramp(t, 7.6, 2.5))
    if pr > 0:
        pts = []
        for i in range(41):
            u = i / 40 * pr; x = mx + (tx - mx) * u; y = my + (ty - my) * u - math.sin(math.pi * u) * 160
            pts.append((x, y))
        if len(pts) > 1: d.line(pts, fill=WH + (255,), width=5)
        txt(d, ((mx + tx) / 2, (my + ty) / 2 - 190), countnum(0, 3500, pr, '~{:,.0f} km'), font(BLK, 64), fill=WH, sh=4)
    for (x, y, nm, col, tt) in ((mx, my, 'MAKKA', EM, 0.3), (tx, ty, 'TOSHKENT', SAND, 7.0)):
        s = back(ramp(t, tt, 0.5))
        if s <= 0.02: continue
        r = 16 * s; d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=WH + (255,), width=4)
        pr2 = (t * 1.2) % 1; rr = 16 + 40 * pr2
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(200 * (1 - pr2)),), width=3)
        txt(d, (x + 30, y - 34), nm, font(BLK, 48), anchor='lm', sh=4)
    a2 = ramp(t, 11.1, 0.6)
    pill(d, (W // 2, 900), "Samolyotda ~5–6 soat", font(XB, 44), bg=(6, 9, 10, 220), fg=SAND, alpha=255 * a2)

def sc_scale(c, P, d):
    """tower 601 m vs house vs Kaaba 13 m, to scale; then zoom to the base"""
    t = c.t
    z = 1 + 13 * ease(ramp(t, 4.5, 2.5))  # zoom factor on the base
    base_y = 940; m2px = 680 / 601 * z
    gx = 300
    d.line((gx - 200, base_y, W - 100, base_y), fill=SAND + (200,), width=3)
    items = [('Soat minorasi', 601, 70, 640, (120, 130, 126)), ("Ka'ba", 13.1, 12.8, 960, (16, 16, 16)), ('4–5 qavatli uy', 14, 10, 1500, (90, 110, 120))]
    for i, (nm, hm, wm, cx, col) in enumerate(items):
        a = ramp(t, 0.3 + i * 0.6, 0.5)
        if a <= 0: continue
        h = hm * m2px * eout(a); w = max(6, wm * m2px)
        cx2 = W // 2 + (cx - W // 2) * (1 if z < 2 else 1)
        x0 = cx2 - w / 2
        if i == 0:  # tower: shaft + clock (fades out while zooming to the base)
            ta = int(255 * (1 - 0.85 * ramp(z, 1.5, 2.0)))
            x0 = cx - w / 2 - (z - 1) * 120; cx2 = x0 + w / 2
            d.rectangle((x0, base_y - h, x0 + w, base_y), fill=col + (ta,))
            if h > 120 and z < 2: d.ellipse((cx2 - w * 0.4, base_y - h * 0.78 - w * 0.4, cx2 + w * 0.4, base_y - h * 0.78 + w * 0.4), fill=WH + (255,))
            if z > 3: txt(d, (300, 300), '↑ 601 m minora', font(XB, 44), fill=GR, anchor='lm')
            if z < 3: txt(d, (cx2 + w / 2 + 20, base_y - h), '601 m', font(BLK, 60), fill=SAND, anchor='lm')
        elif i == 1:
            d.rectangle((x0, base_y - h, x0 + w, base_y), fill=col + (255,), outline=SAND + (255,), width=2)
            if h > 30: d.rectangle((x0, base_y - h * 0.8, x0 + w, base_y - h * 0.72), fill=(214, 172, 80, 255))
            lab_y = base_y - h - 40 if z > 3 else base_y - 60
            txt(d, (cx2, min(lab_y, base_y - 40)), "Ka'ba · ~13 m", font(BLK, 50 if z > 3 else 34), fill=EM, sh=3)
        else:
            d.rectangle((x0, base_y - h, x0 + w, base_y), fill=col + (255,))
            if z > 3:
                for fl in range(1, 5):
                    yy = base_y - h * fl / 4.6; d.line((x0, yy, x0 + w, yy), fill=(40, 50, 55, 255), width=2)
                txt(d, (cx2, base_y - h - 40), '4–5 qavat', font(XB, 40), fill=WH)
    a = ramp(t, 8.0, 0.6)
    txt(d, (W // 2, 140), "13 m  vs  601 m", font(BLK, 80), fill=WH, alpha=255 * ramp(t, 0.2, 0.5))
    pill(d, (W // 2, 1000 - 80), "Tomonlari ~11 va ~12 m", font(XB, 42), bg=(6, 9, 10, 220), fg=SAND, alpha=255 * a)
    rank_badge(d, t, 9)

def sc_question(c, P, d):
    t = c.t
    s = back(ramp(t, 0.1, 0.6))
    if s > 0.03: pill(d, (W // 2, 170), 'SAVOL', font(BLK, int(70 * s)), bg=SAND, fg=DARK, alpha=255 * min(1, s * 2))
    for i, line in enumerate(P['q'].split('\n')):
        txt(d, (W // 2, 360 + i * 92), line, font(BLK, 76), alpha=255 * ramp(t, 0.4 + i * 0.25, 0.5), sh=5)
    opts = P.get('opts')
    if opts:
        n = len(opts)
        for i, o in enumerate(opts):
            a = eout(ramp(t, 1.4 + i * 0.35, 0.4)); x = W // 2 + (i - (n - 1) / 2) * 470
            if a <= 0: continue
            d.rounded_rectangle((x - 200, 610, x + 200, 760), 24, fill=(6, 9, 10, int(220 * a)), outline=EM + (int(255 * a),), width=4)
            txt(d, (x, 686), o, font(BLK, 64), fill=SAND, alpha=255 * a, sh=0)
            txt(d, (x - 165, 636), 'ABC'[i], font(XB, 28), fill=EM, alpha=255 * a, sh=0)
    # countdown ring during hold
    rem = c.D - t
    if rem < 2.4:
        p = cl(1 - rem / 2.4); r = 56; cx, cy = W // 2, 880
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(80, 90, 86, 255), width=8)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=SAND + (255,), width=8)
        txt(d, (cx, cy), str(max(1, int(math.ceil(rem)))), font(BLK, 54), sh=0)

def sc_kiswa(c, P, d):
    t = c.t
    txt(d, (W // 2, 150), 'JAVOB: ~120 kg OLTIN IP', font(BLK, 70), fill=SAND, alpha=255 * ramp(t, 0.1, 0.4), sh=5)
    rank_badge(d, t, 8, x=170, y=200, t0=3.2)
    rows = [('Tabiiy ipak', 670, EM, 6.4), ('Oltin ip', 120, SAND, 0.6), ('Kumush ip', 100, (200, 205, 210), 10.7)]
    for i, (nm, v, col, tt) in enumerate(rows):
        a = eout(ramp(t, tt, 1.2)); y = 380 + i * 170
        if ramp(t, tt, 0.3) <= 0: continue
        txt(d, (360, y), nm, font(XB, 52), anchor='rm', alpha=255 * ramp(t, tt, 0.3))
        wlen = 1100 * v / 670 * a
        d.rounded_rectangle((400, y - 44, 400 + max(10, wlen), y + 44), 14, fill=col + (255,))
        txt(d, (420 + wlen, y), ('~' if v < 670 else '~') + countnum(0, v, a, '{:.0f}') + ' kg', font(BLK, 64), anchor='lm', fill=WH)
    pill(d, (W // 2, 900), "Kiswa · Ka'baning yopinchig'i", font(XB, 42), bg=(6, 9, 10, 220), fg=SAND, alpha=255 * ramp(t, 4.5, 0.5))

def sc_numtitle(c, P, d):
    t = c.t; a = eout(ramp(t, 0.1, 0.7))
    rank_badge(d, t, P['rank'], x=W // 2, y=300, t0=0.05)
    s = back(ramp(t, 0.35, 0.7))
    if s > 0.03: txt(d, (W // 2, 560), P['title'], font(BLK, int(170 * s)), fill=SAND, sh=6)
    w = int(700 * eout(ramp(t, 0.6, 0.8)))
    if w: d.rectangle((W // 2 - w // 2, 680, W // 2 + w // 2, 687), fill=EM + (255,))
    txt(d, (W // 2, 750), P['sub'], font(SB, 46), alpha=255 * ramp(t, 0.9, 0.6))

TL2 = [(638, '~638', 'ilk devor', 0.6), (785, "VIII asr oxiri", 'Abbosiylar: ayvonlar', 1.6), (1575, '1570-yillar', 'Usmoniylar: gumbazlar', 2.6),
       (1955, '1955–1976', "1-kengaytirish", 3.6), (1988, "1980–90-y.", "2-kengaytirish", 4.6), (2015, '2015 →', "3-kengaytirish", 5.6)]
def sc_timeline2(c, P, d):
    t = c.t; x0, x1, y = 160, W - 160, 540
    pr = eout(ramp(t, 0.2, 5.6)); xe = x0 + (x1 - x0) * pr
    d.line((x0, y, xe, y), fill=EM + (255,), width=8)
    txt(d, (W // 2, 170), "1400 YIL: HOVLIDAN MAJMUAGACHA", font(BLK, 66), alpha=255 * ramp(t, 0.1, 0.5))
    for i, (v, yr, lab, tt) in enumerate(TL2):
        x = x0 + (x1 - x0) * i / (len(TL2) - 1)
        a = ramp(t, tt, 0.4)
        if a <= 0: continue
        up = i % 2 == 0; yy = y - 150 if up else y + 150
        r = 18 * back(a)
        d.ellipse((x - r, y - r, x + r, y + r), fill=SAND + (255,), outline=WH + (255,), width=3)
        d.line((x, y + (-r if up else r), x, yy + (55 if up else -55)), fill=WH + (int(160 * a),), width=2)
        txt(d, (x, yy - 10), yr, font(BLK, 46), fill=SAND, alpha=255 * a)
        txt(d, (x, yy + 38), lab, font(SB, 30), alpha=255 * a)
    pill(d, (W // 2, 900), "Eng katta o'zgarishlar — so'nggi 70 yilda", font(XB, 44), bg=(6, 9, 10, 220), fg=SAND, alpha=255 * ramp(t, 6.4, 0.6))

CAP = [('1955–1976', "300 ming+", 0.3), ("1980–90-yillar", '~1 mln', 1.0), ('Bugun', '2,5–3 mln', 2.75)]
def sc_cap(c, P, d):
    t = c.t; show = P['show']
    rank_badge(d, t, 6, t0=0.05 if P.get('badge') else 99)
    if P.get('badge'):
        a = ramp(t, 1.2, 0.4) * (1 - ramp(t, 6.6, 0.6))
        txt(d, (W // 2, 480), '3 000 000', font(BLK, 200), fill=SAND, alpha=255 * a, sh=8)
        pill(d, (W // 2, 640), "kishi · masjid sig'imi (bugun)", font(XB, 46), bg=(6, 9, 10, 215), fg=WH, alpha=255 * a * ramp(t, 1.8, 0.4))
        if t < 7.0: return
    txt(d, (W // 2, 140), "MASJID SIG'IMI", font(BLK, 72), alpha=255, sh=5)
    base = 900; maxh = 600; bw = 300
    for i, (lab, val, v) in enumerate(CAP):
        x = W // 2 + (i - 1) * 460
        st = P['t'][i] if i < len(P['t']) else 999
        if i < show[0]: a = 1
        elif i < show[1]: a = eout(ramp(t, st, 1.4))
        else: continue
        h = maxh * v / 2.75 * a
        d.rounded_rectangle((x - bw / 2, base - h, x + bw / 2, base), 12, fill=(EM if i == 2 else SAND) + (255,))
        if a > 0.05:
            txt(d, (x, base - h - 50), val, font(BLK, 64), fill=WH)
            txt(d, (x, base + 46), lab, font(SB, 36), fill=GR)
    if P.get('note'): pill(d, (W // 2, 235), P['note'], font(SB, 30), bg=(6, 9, 10, 200), fg=GR, alpha=255 * ramp(t, 1.0, 0.5))

def sc_tash(c, P, d):
    t = c.t
    txt(d, (W // 2, 150), 'TAQQOSLASH', font(BLK, 66), alpha=255 * ramp(t, 0.1, 0.4))
    for i, (nm, v, lab, col, tt) in enumerate((('Masjid al-Haram', 3.0, "~3 mln kishi", EM, 0.4), ('Toshkent', 3.18, '3,18 mln aholi (2026)', SAND, 3.3))):
        a = back(ramp(t, tt, 0.8)); x = W // 2 + (i * 2 - 1) * 420; r = 250 * math.sqrt(v / 3.18) * a
        if a <= 0.02: continue
        d.ellipse((x - r, 540 - r, x + r, 540 + r), fill=col + (220,))
        txt(d, (x, 540), lab.split(' ')[0] + ' ' + lab.split(' ')[1], font(BLK, 70), fill=DARK, sh=0)
        txt(d, (x, 860), nm, font(XB, 50), sh=3)
        txt(d, (x, 915), ' '.join(lab.split(' ')[2:]), font(SB, 32), fill=GR, sh=2)
    txt(d, (W // 2, 540), '≈', font(BLK, 120), alpha=255 * ramp(t, 4.0, 0.4))

HAJJ = [(1920, 0.0586), (1950, 0.1), (1965, 0.3), (1975, 0.7), (1990, 0.83), (2000, 1.73), (2010, 2.85), (2012, 3.16),
        (2019, 2.49), (2020, 0.001), (2021, 0.059), (2022, 0.90), (2023, 1.85), (2024, 1.83), (2025, 1.67)]
def hx(yr): return 220 + (yr - 1915) / (2028 - 1915) * (W - 400)
def hy(v): return 900 - v / 3.4 * 620
def sc_hajj(c, P, d):
    t = c.t; y0, y1 = P['range']; dur = P.get('dur', 4.0)
    if P.get('rank'): rank_badge(d, t, P['rank'], x=120, y=170)
    cur = y0 + (y1 - y0) * ease(ramp(t, P.get('t0', 0.3), dur))
    txt(d, (W // 2 - 60, 120), "HAJJ ZIYORATCHILARI SONI", font(BLK, 60), sh=4)
    for v in (1, 2, 3):
        y = hy(v); d.line((220, y, W - 180, y), fill=(255, 255, 255, 40), width=2)
        txt(d, (200, y), '%d mln' % v, font(SB, 32), fill=GR, anchor='rm', sh=0)
    d.line((220, hy(0), W - 180, hy(0)), fill=SAND + (160,), width=3)
    for yr in (1920, 1950, 1980, 2000, 2025):
        txt(d, (hx(yr), hy(0) + 34), str(yr), font(SB, 32), fill=GR, sh=0)
    pts = []
    for i, (yr, v) in enumerate(HAJJ):
        if yr <= cur: pts.append((hx(yr), hy(v)))
        else:
            if i > 0 and HAJJ[i - 1][0] < cur:
                y_, v_ = HAJJ[i - 1]; u = (cur - y_) / (yr - y_); pts.append((hx(cur), hy(v_ + (v - v_) * u)))
            break
    if len(pts) > 1:
        poly = pts + [(pts[-1][0], hy(0)), (pts[0][0], hy(0))]
        d.polygon(poly, fill=EM + (60,))
        d.line(pts, fill=EM + (255,), width=6, joint='curve')
    for yr, v in HAJJ:
        if yr <= cur: d.ellipse((hx(yr) - 7, hy(v) - 7, hx(yr) + 7, hy(v) + 7), fill=SAND + (255,))
    for (yr, lab, tt) in P.get('labels', []):
        a = ramp(t, tt, 0.4)
        if a <= 0: continue
        v = dict(HAJJ)[yr]; x, y = hx(yr), hy(v)
        yy = y - 70 if v > 0.5 else y - 120
        if yr == 2020: yy = y - 180
        txt(d, (x, yy), lab, font(BLK, 44), fill=WH, alpha=255 * a, sh=4)
        d.line((x, yy + 24, x, y - 10), fill=WH + (int(180 * a),), width=2)
    txt(d, (W // 2 - 60, 178), "1920–1990: faqat chet elliklar (taxminiy) · keyin jami · manba: GASTAT", font(SB, 30), fill=GR, alpha=220, sh=0)

def sc_dots(c, P, d):
    t = c.t
    txt(d, (W // 2, 120), '1 ta o\'rin  ≈  2 500 kishiga', font(BLK, 68), alpha=255 * ramp(t, 0.2, 0.5))
    n = 2500; cols = 100; rows = 25; s = 14; x0 = W // 2 - cols * s // 2; y0 = 250
    a = ramp(t, 0.5, 2.5)
    k = int(n * a)
    for i in range(k):
        x = x0 + (i % cols) * s; y = y0 + (i // cols) * s
        d.ellipse((x, y, x + 9, y + 9), fill=(110, 120, 116, 255))
    hi = 1237
    if t > 6.9:
        x = x0 + (hi % cols) * s; y = y0 + (hi // cols) * s; rr = 6 + 30 * (1 - ramp(t, 6.9, 0.8))
        d.ellipse((x - 3, y - 3, x + 12, y + 12), fill=EM + (255,))
        d.ellipse((x + 4 - rr, y + 4 - rr, x + 4 + rr, y + 4 + rr), outline=EM + (255,), width=4)
    cards = [("37 mln+", "O'zbekiston aholisi", 0.8), ('15 000', 'Hajj kvotasi / yil', 5.2)]
    for i, (b, sm, tt) in enumerate(cards):
        aa = eout(ramp(t, tt, 0.5)); x = W // 2 + (i * 2 - 1) * 330
        if aa <= 0: continue
        d.rounded_rectangle((x - 290, 680, x + 290, 860), 22, fill=(6, 9, 10, int(215 * aa)), outline=EM + (int(255 * aa),), width=3)
        txt(d, (x, 745), b, font(BLK, 76), fill=SAND, alpha=255 * aa, sh=0)
        txt(d, (x, 815), sm, font(SB, 34), alpha=255 * aa, sh=0)

def sc_umra(c, P, d):
    t = c.t
    rank_badge(d, t, 1, x=W // 2, y=170)
    a = ramp(t, 0.2, 0.3)
    txt(d, (W // 2, 420), countnum(0, 35_680_000, ramp(t, 0.9, 2.6)), font(BLK, 190), fill=SAND, alpha=255 * a, sh=8)
    pill(d, (W // 2, 560), 'UMRA · 2024-YIL', font(XB, 48), bg=(6, 9, 10, 215), fg=WH, alpha=255 * ramp(t, 1.0, 0.5))
    p = eout(ramp(t, 11.7, 1.5))
    if p > 0:
        x0, x1, y = 260, W - 260, 760; tot = 35.68; xm = x0 + (x1 - x0) * 18.88 / tot * p
        d.rounded_rectangle((x0, y - 50, xm, y + 50), 12, fill=EM + (255,))
        d.rounded_rectangle((xm, y - 50, x0 + (x1 - x0) * p, y + 50), 12, fill=SAND + (255,))
        if p > 0.9:
            txt(d, ((x0 + xm) / 2, y), "Saudiya ichidan 18,88 mln", font(XB, 38), fill=DARK, sh=0)
            txt(d, ((xm + x1) / 2, y), 'Chet eldan 16,80 mln', font(XB, 38), fill=DARK, sh=0)

def sc_umra2(c, P, d):
    t = c.t
    txt(d, (W // 2, 150), countnum(0, 97_500, ramp(t, 0.2, 1.6), '~{:,.0f}'), font(BLK, 150), fill=SAND, alpha=255 * ramp(t, 0.1, 0.3), sh=6)
    pill(d, (W // 2, 275), 'kishi · HAR KUNI', font(XB, 46), bg=(6, 9, 10, 215), fg=WH, alpha=255 * ramp(t, 0.6, 0.4))
    rows = [('Umra (2024)', 35.68, EM, 4.1), ('Hajj (2024)', 1.83, SAND, 4.9), ("O'zbekiston aholisi", 38.2, (120, 150, 200), 8.2)]
    for i, (nm, v, col, tt) in enumerate(rows):
        a = eout(ramp(t, tt, 1.0)); y = 470 + i * 150
        if ramp(t, tt, 0.3) <= 0: continue
        txt(d, (560, y), nm, font(XB, 46), anchor='rm', alpha=255 * ramp(t, tt, 0.3))
        wl = 1000 * v / 38.2 * a
        d.rounded_rectangle((600, y - 46, 600 + max(8, wl), y + 46), 12, fill=col + (255,))
        txt(d, (620 + wl, y), ('%.2f' % v).replace('.', ',').rstrip('0').rstrip(',') + ' mln', font(BLK, 54), anchor='lm')
    a = ramp(t, 6.6, 0.4)
    txt(d, (1300, 545), '≈ 20×', font(BLK, 90), fill=SAND, alpha=255 * a, sh=5)

RECAP = [('601 m', 'soat minorasi'), ('~13 m', "Ka'ba"), ('670 kg', 'ipak'), ('1400 yil', 'kengayish'), ('3 mln', 'sig\'im'), ('35,7 mln', 'umra / yil')]
def sc_recap(c, P, d):
    t = c.t
    for i, (b, s) in enumerate(RECAP):
        tt = [1.0, 3.1, 4.9, 7.1, 9.5, 11.4][i]; a = eout(ramp(t, tt, 0.5))
        if a <= 0: continue
        x = 360 + (i % 3) * 600; y = 330 + (i // 3) * 330 + int(40 * (1 - a))
        d.rounded_rectangle((x - 270, y - 130, x + 270, y + 130), 24, fill=(6, 9, 10, int(210 * a)), outline=(EM if i == 5 else SAND) + (int(255 * a),), width=4)
        txt(d, (x, y - 20), b, font(BLK, 96), fill=SAND if i < 5 else EM, alpha=255 * a, sh=0)
        txt(d, (x, y + 75), s, font(SB, 38), alpha=255 * a, sh=0)

VOTE = ['601 m', '~13 m', '670 kg', '~638', '3 mln', '58 ming', '3,16 mln', '~1 000', '15 000', '35,7 mln']
def sc_vote(c, P, d):
    t = c.t
    pill(d, (W // 2, 140), 'QAYSI RAQAM ENG HAYRATLANARLI?', font(BLK, 56), bg=SAND, fg=DARK, alpha=255 * ramp(t, 0.1, 0.4))
    for i, v in enumerate(VOTE):
        n = 10 - i; a = eout(ramp(t, 0.6 + i * 0.25, 0.4))
        if a <= 0: continue
        x = 250 + (i % 5) * 355; y = 410 + (i // 5) * 300
        d.rounded_rectangle((x - 160, y - 110, x + 160, y + 110), 22, fill=(6, 9, 10, int(215 * a)), outline=EM + (int(255 * a),), width=3)
        d.ellipse((x - 150, y - 100, x - 90, y - 40), fill=EM + (int(255 * a),))
        txt(d, (x - 120, y - 70), str(n), font(BLK, 34), fill=DARK, alpha=255 * a, sh=0)
        txt(d, (x, y + 15), v, font(BLK, 58), fill=SAND, alpha=255 * a, sh=0)
    pill(d, (W // 2, 935), 'Raqamini izohlarda yozing 👇'.replace(' 👇', ''), font(XB, 44), bg=(6, 9, 10, 220), fg=WH, alpha=255 * ramp(t, 4.0, 0.5))

def sc_end(c, P, d):
    t = c.t
    txt(d, (W // 2, 170), 'TAQQOS', font(BLK, 120), fill=SAND, alpha=255 * ramp(t, 0.1, 0.5), sh=6)
    a = eout(ramp(t, 0.6, 0.6))
    if a > 0:
        x0, y0 = W // 2 - 640, 300 + int(40 * (1 - a))
        d.rounded_rectangle((x0, y0, x0 + 820, y0 + 460), 26, fill=(6, 9, 10, int(230 * a)), outline=EM + (int(255 * a),), width=5)
        if 'end_im' not in _bgc:
            im = Image.open(A + 'mk2_old1889.jpg').convert('RGB')
            _bgc['end_im'] = None
        txt(d, (x0 + 410, y0 + 70), 'KEYINGI VIDEO', font(XB, 40), fill=EM, alpha=255 * a, sh=0)
        txt(d, (x0 + 410, y0 + 190), 'Dunyoni o\'zgartirgan', font(BLK, 64), alpha=255 * a, sh=0)
        txt(d, (x0 + 410, y0 + 270), '5 ta allomamiz', font(BLK, 64), fill=SAND, alpha=255 * a, sh=0)
        txt(d, (x0 + 410, y0 + 370), "Xorazmiy · Buxoriy · Beruniy · Ibn Sino · Ulug'bek", font(SB, 28), fill=GR, alpha=255 * a, sh=0)
    s = back(ramp(t, 1.4, 0.6))
    if s > 0.03: pill(d, (W // 2 + 470, 530), "OBUNA BO'LING", font(BLK, int(64 * s)), bg=RED, fg=WH, alpha=255 * min(1, s * 2))
    txt(d, (W // 2, 880), "Ko'rganingiz uchun rahmat!", font(SB, 44), alpha=255 * ramp(t, 2.0, 0.6))

# scene table: type -> (photos [(key, move, dark)], overlay, params). photos=None -> pattern background
L3 = lambda a, b: {'l3': (a, b)}
SCENES = {
 'hook': ([('night2', 'in', 0.55), ('aer', 'out', 0.55)], sc_hook, {}),
 'hook2': ([('gm1', 'in', 0.6), ('kb5', 'right', 0.6), ('arf2', 'in', 0.6), ('uz2', 'left', 0.6)], sc_hook2, {}),
 'map': (None, sc_map, {}),
 'n10': ([('clk2', 'up', 0.45), ('clk1', 'in', 0.4), ('night1', 'out', 0.45)], sc_pill, {'rank': 10, 'counter': (0, 601, '{:.0f} m', 'Soat minorasi · 2012-yil', 0.4), 'counter_y': 440}),
 'n10b': ([('clk3', 'in', 0.35), ('fromtw', 'right', 0.4)], sc_pill, {'top': "SHAHARNING ISTALGAN JOYIDAN KO'RINADI", 'top_t': 0.4, 'bottom': "Lekin eng muhim nuqta — undan ancha kichik", 'bottom_t': 7.8, 'bottom_y': 860}),
 'n9': (None, sc_scale, {}),
 'n9b': ([('kb1', 'in', 0.4), ('kb6', 'right', 0.4), ('kb2', 'out', 0.4)], sc_pill, {'mid': '≈ 46× past', 'mid_size': 150, 'mid_col': SAND, 'mid_t': 2.0, 'bottom': "~2 mlrd musulmon · kuniga 5 mahal shu tomonga", 'bottom_t': 4.5, 'bottom_y': 860}),
 'n9c': ([('door', 'in', 0.45), ('kis1', 'up', 0.45)], sc_pill, {'top': "KA'BA ESHIGI", 'top_t': 0.3, 'cards': [('2+ m', 'yerdan balandda', 1.0), ('~3 m', 'balandligi', 4.4), ('~280 kg', 'sof oltin', 7.4)], 'cards_y': 600}),
 'q1': (None, sc_question, {'q': "Kiswaga qancha\noltin ip ketadi?", 'opts': ['12 kg', '120 kg', '1 200 kg']}),
 'n8': (None, sc_kiswa, {}),
 'n8b': ([('kis3', 'in', 0.45), ('kis4', 'right', 0.45), ('kb3', 'in', 0.45), ('kb7', 'out', 0.4)], sc_pill, {'cards': [('47', "bo'lak", 0.4), ('14 m', 'balandlik', 2.3), ('200+', 'usta', 6.1), ('20 mln+', 'riyol', 8.6)], 'cards_y': 560, 'bottom': 'HAR YILI YANGILANADI', 'bottom_t': 15.5, 'bottom_y': 360}),
 'title2': ([('old1889', 'in', 0.55)], sc_numtitle, {'rank': 7, 'title': '~638', 'sub': "Ka'ba atrofidagi hovli ilk bor devor bilan o'ralgan"}),
 'n7': ([('old1888', 'right', 0.4), ('old1889', 'in', 0.35), ('old1910a', 'out', 0.35)], sc_pill, {'top': 'OCHIQ MAYDON · ~638-YIL', 'top_t': 0.4, 'bottom': "bir futbol maydonidan ham kichik", 'bottom_t': 13.5, 'bottom_y': 860}),
 'n7b': ([('old1910m', 'right', 0.35), ('roof2', 'in', 0.4), ('roof3', 'up', 0.4), ('inside', 'left', 0.4)], sc_pill, {'top': 'ABBOSIYLAR → USMONIYLAR', 'top_t': 0.4, 'bottom': "Me'mor Sinan · 1570-yillar · gumbazlar", 'bottom_t': 12.4, 'bottom_y': 860}),
 'timeline2': (None, sc_timeline2, {}),
 'n6': (None, sc_cap, {'show': (0, 1), 't': [7.5], 'badge': True}),
 'n6b': (None, sc_cap, {'show': (1, 3), 't': [0, 4.8, 12.6], 'note': "Bugungi sig'im manbalarda 2,5–3 mln deb beriladi"}),
 'n6d': ([('clkcon', 'in', 0.4), ('ext', 'right', 0.4), ('gm1', 'out', 0.4), ('night2', 'in', 0.45)], sc_pill, {'cards': [('300 000 m²', 'yer ajratildi', 3.0), ('40 mlrd', 'riyol', 6.8), ('$10 mlrd+', 'loyiha narxi', 8.9)], 'cards_y': 560}),
 'n6c': (None, sc_tash, {}),
 'n5': ([('caravan', 'right', 0.4), ('old1910c', 'in', 0.35), ('old1910m', 'left', 0.35)], sc_pill, {'rank': 5, 'counter': (0, 58584, '{:,.0f}', "chet ellik ziyoratchi · 1920-yil", 0.9), 'counter_y': 430, 'bottom': "O'rta asrlarda: yiliga ~20–60 ming", 'bottom_t': 2.6, 'bottom_y': 860}),
 'n5b': (None, sc_hajj, {'range': (1915, 1990), 'dur': 6.0, 't0': 0.0, 'labels': [(1920, '58 ming', 0.3), (1950, '100 ming', 3.0)]}),
 'n4': (None, sc_hajj, {'rank': 4, 'range': (1990, 2012), 'dur': 3.0, 'labels': [(1950, '100 ming', 0), (2012, '3 161 573 · REKORD', 3.4)]}),
 'q3': (None, sc_question, {'q': "2020-yilda Hajjni\nnechta kishi ado etgan?", 'opts': ['~1 000', '100 000', '1 mln']}),
 'n3': (None, sc_hajj, {'rank': 3, 'range': (2012, 2021), 'dur': 2.0, 'labels': [(2012, '3,16 mln', 0), (2020, '~1 000 · PANDEMIYA', 2.2)]}),
 'n3b': ([('arf2', 'in', 0.55), ('mina1', 'right', 0.5), ('jam', 'in', 0.5), ('bus', 'left', 0.5)], sc_pill, {'cards': [('1 833 164', 'Hajj 2024', 2.4), ('1 673 230', 'Hajj 2025', 8.5), ('420 000+', 'xodim va ko\'ngilli', 17.1)], 'cards_y': 520, 'bottom': '1 xizmatchi ≈ 4 ziyoratchiga', 'bottom_t': 21.6, 'bottom_y': 830}),
 'n2': ([('uz1', 'in', 0.45), ('uz2', 'right', 0.45), ('uz3', 'in', 0.45)], sc_pill, {'rank': 2, 'counter': (0, 15000, '{:,.0f}', "O'zbekiston uchun Hajj kvotasi · 2025, 2026", 1.0), 'counter_y': 440}),
 'n2b': (None, sc_dots, {}),
 'n2c': ([('taw2', 'in', 0.45), ('um34', 'right', 0.4), ('taw1', 'in', 0.45)], sc_pill, {'top': 'UMRA · YIL BO\'YI', 'top_t': 6.3, 'mid': 'ENG HAYRATLANARLI RAQAM →', 'mid_size': 80, 'mid_t': 9.8, 'mid_y': 540}),
 'q5': (None, sc_question, {'q': "Bir yilda nechta kishi\nUmra qiladi?", 'opts': ['3 mln', '12 mln', '35 mln']}),
 'n1': ([('night3', 'in', 0.6), ('taw3', 'right', 0.6), ('um9', 'in', 0.6)], sc_umra, {}),
 'n1b': (None, sc_umra2, {}),
 'recap': ([('kb8', 'in', 0.7), ('night2', 'out', 0.7)], sc_recap, {}),
 'vote': (None, sc_vote, {}),
 'outro': (None, sc_end, {}),
}
CHAP = {'hook': None, 'ch1': "10–8 · Ka'ba atrofida", 'ch2': '7–6 · 1400 yillik kengayish', 'ch3': '5–3 · Hajj raqamlarda', 'ch4': "2 · O'zbekistondan", 'ch5': '1 · Umra'}
HOLD = {'q1': 2.4, 'q3': 2.4, 'q5': 2.4, 'title2': 0.5, 'vote': 1.0, 'n10': 0.5, 'n4': 0.6, 'n1': 0.8, 'n6c': 0.5}
END_EXTRA = 8.0
GAP = 0.35

def build_timeline():
    sys.path.insert(0, S); from script import SEG
    groups = [('hook', 'ch1'), ('ch2',), ('ch3',), ('ch4', 'ch5')]
    TW = json.load(open(S + 'tr_words.json'))
    sr = 48000; voices = []
    for i in range(4):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', S + 'v%d.mp3' % (i + 1), '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'])
        voices.append(np.frombuffer(raw, np.float32))
    # per segment: (voice idx, start s, end s, words)
    segs = []
    for gi, g in enumerate(groups):
        ws = [w for w in TW[gi] if w['type'] == 'word']; k = 0
        items = [x for x in SEG if x[0] in g]
        for j, x in enumerate(items):
            n = len(x[2].split()); sw = ws[k:k + n]; k += n
            assert [w['text'] for w in sw] == x[2].split(), (x[1], [w['text'] for w in sw][:5])
            segs.append({'g': gi, 'words': sw, 'ch': x[0], 'type': x[1]})
        assert k == len(ws)
    # cut points: midpoint of the pause between segments inside the same voice file
    for i, s in enumerate(segs):
        prev = segs[i - 1] if i else None; nxt = segs[i + 1] if i + 1 < len(segs) else None
        s['a'] = 0.0 if (prev is None or prev['g'] != s['g']) else (prev['words'][-1]['end'] + s['words'][0]['start']) / 2
        s['b'] = len(voices[s['g']]) / sr if (nxt is None or nxt['g'] != s['g']) else (s['words'][-1]['end'] + nxt['words'][0]['start']) / 2
    out = [np.zeros(int(0.15 * sr), np.float32)]; scenes = []; words = []; t = 0.15
    for i, s in enumerate(segs):
        v = voices[s['g']]; chunk = v[int(s['a'] * sr):int(s['b'] * sr)]
        extra = HOLD.get(s['type'], 0.0)
        if i + 1 < len(segs) and segs[i + 1]['g'] != s['g']: extra += GAP
        if i + 1 == len(segs): extra += END_EXTRA
        out.append(chunk); out.append(np.zeros(int(extra * sr), np.float32))
        D = len(chunk) / sr + extra
        scenes.append({'i': i, 'type': s['type'], 'ch': s['ch'], 't0': round(t, 3), 'dur': round(D, 3)})
        for w in s['words']:
            words.append({'w': w['text'], 't0': round(t + w['start'] - s['a'], 3), 't1': round(t + w['end'] - s['a'], 3), 'scene': i})
        t += D
    audio = np.concatenate(out)
    with wave.open(S + 'narr.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((audio.clip(-1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({'scenes': scenes, 'words': words, 'total': round(t, 3)}, open(S + 'timeline.json', 'w'), ensure_ascii=False, indent=0)
    print('total', round(t, 2), 'scenes', len(scenes))
    for s in scenes: print(s['type'], s['t0'], s['dur'])

def load_tl(): return json.load(open(S + 'timeline.json'))

def caption_chunks(words):
    chunks = []; cur = []
    for w in words:
        if cur and (len(cur) >= 7 or w['scene'] != cur[-1]['scene'] or w['t0'] - cur[-1]['t1'] > 0.5):
            chunks.append(cur); cur = []
        cur.append(w)
        if w['w'][-1:] in '.!?,:' and len(cur) >= 3: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def draw_caption(d, chunk, t):
    f = font(BD, 42)
    ws = [w['w'] for w in chunk]
    total = sum(d.textlength(x + ' ', font=f) for x in ws)
    x = W // 2 - total / 2; y = 1018
    d.rounded_rectangle((x - 24, y - 34, x + total + 10, y + 30), 14, fill=(0, 0, 0, 170))
    act = None
    for j, w in enumerate(chunk):
        if w['t0'] - 0.05 <= t: act = j
    for j, w in enumerate(chunk):
        d.text((x, y), w['w'], font=f, fill=(SAND if j == act else WH) + (255,), anchor='lm')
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
    if sc is None: sc = TL['scenes'][0] if T < TL['scenes'][0]['t0'] else TL['scenes'][-1]
    spec, fn, P = SCENES[sc['type']]
    k = T - sc['t0']; c = Ctx(k, sc['dur']); credit = None
    if spec:
        im, ck = bg_for(spec, k, sc['dur']); credit = CRED.get(ck)
    else:
        im = grad_bg(T)
    im = im.convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fn(c, P, d)
    txt(d, (60, 58), 'TAQQOS', font(BLK, 40), fill=EM, anchor='lm', sh=2)
    chl = 'Yakun' if sc['type'] in ('recap', 'vote', 'outro') else CHAP.get(sc['ch'])
    if chl: txt(d, (240, 58), '| ' + chl, font(SB, 30), anchor='lm', sh=2)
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
        if n % 900 == 0: print(path, n, '/', n1, flush=True)
    p.stdin.close(); p.wait()

def ambient():
    """very soft generated pad (no melody, no percussion) under the voice"""
    TL = load_tl(); sr = 48000; n = int(TL['total'] * sr); t = np.arange(n) / sr
    sig = np.zeros(n, np.float32)
    for f0, ph in ((110.0, 0), (164.8, 1.3), (220.0, 2.1), (82.4, 0.7)):
        lfo = 0.55 + 0.45 * np.sin(2 * np.pi * (0.03 + f0 / 20000) * t + ph)
        sig += (np.sin(2 * np.pi * f0 * t + ph) * lfo).astype(np.float32)
    rng = np.random.default_rng(1); noise = rng.standard_normal(n).astype(np.float32)
    k = 400; noise = np.convolve(noise, np.ones(k) / k, mode='same') * 6
    sig = sig / 4 + noise * 0.3
    fade = np.minimum(1, np.minimum(t / 3, (TL['total'] - t) / 3)).clip(0, 1)
    sig = sig * fade * 0.02
    with wave.open(S + 'amb.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((sig.clip(-1, 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'timeline': build_timeline()
    elif cmd == 'audio': ambient()
    elif cmd == 'render': render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif cmd == 'still':
        TL = load_tl(); CH = caption_chunks(TL['words']); os.makedirs(S + 'prev', exist_ok=True)
        for t in sys.argv[2].split(','):
            frame(float(t), TL, CH).save(S + 'prev/prev_%s.jpg' % t, quality=85)
