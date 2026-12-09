# Taqqos long 2026-12-10 — "Kubok finali: Navbahor vs Lokomotiv". Own PIL motion graphics only (no logos/photos).
# usage: python3 build.py audio                 -> voice.wav + music-mixed final audio (mix.wav), timeline.json
#        python3 build.py still t1,t2,...       -> prev/<t>.jpg
#        python3 build.py render i n            -> part_i.mp4 (video only, frames split in n parts)
import json, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
W, H, FPS = 1920, 1080, 30
FD = '/usr/share/fonts/opentype/inter/'
BLK = FD + 'InterDisplay-Black.otf'; XB = FD + 'InterDisplay-ExtraBold.otf'; BD = FD + 'Inter-Bold.otf'; SB = FD + 'Inter-SemiBold.otf'
NAV = (30, 170, 90); LOK = (214, 46, 58); YEL = (255, 213, 79); WH = (246, 248, 252); GR = (150, 160, 182)
BG0 = (7, 11, 24); BG1 = (16, 24, 46); BRONZE = (205, 127, 50); SILVER = (192, 198, 210); GOLD = (255, 196, 40)
TEAMS = {'NAV': ('NAVBAHOR', NAV), 'LOK': ('LOKOMOTIV', LOK), 'NEF': ('NEFTCHI', (225, 180, 30)),
         'PAX': ('PAXTAKOR', (40, 120, 70)), 'OKMK': ('OKMK', (230, 120, 30)), 'AND': ('ANDIJON', (50, 110, 220)),
         'NAS': ('NASAF', (40, 160, 200)), 'QOQ': ("QO'QON-1912", (120, 90, 200))}
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(4, int(s)))
    return _fc[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, t0, d=0.5): return cl((t - t0) / d)

# ---------------- timeline ----------------
CH = {1: 30.119, 2: 45.166, 3: 87.327, 4: 72.281, 5: 64.444, 6: 45.714}
GAP = 0.7; TAIL = 6.0
SEGT = {  # segment start inside its chunk (from ElevenLabs word timings; chunk 3 from silence alignment)
 1: {'hook': 0, 'teaser': 3.90, 'sides': 13.38, 'promise': 20.853},
 2: {'s_title': 0, 's_champ': 2.32, 's_tie': 13.013, 's_bronze': 20.8, 's_loko': 33.34, 's_loop': 40.96},
 3: json.load(open(os.path.join(D, 'c3_align.json'))),
 4: {'l_title': 0, 'l_promo': 3.333, 'l_nef': 14.92, 'l_and': 29.16, 'l_et': 38.72, 'l_pax': 50.72, 'l_loop': 70.04},
 5: {'c_title': 0, 'c1': 2.98, 'c2': 12.773, 'c3': 22.72, 'c4': 36.773, 'c5': 46.98, 'c_q': 59.88},
 6: {'p_goals': 0, 'p_fourth': 11.41, 'p_time': 25.88, 'p_cta': 33.42},
}
OFF = {}; t = 0.0
for c in range(1, 7): OFF[c] = t; t += CH[c] + (GAP if c < 6 else 0)
TOTAL = t + TAIL
SCENES = []  # (start, end, key)
allk = []
for c in range(1, 7):
    for k, s in sorted(SEGT[c].items(), key=lambda kv: kv[1]): allk.append((OFF[c] + s, k, c))
for i, (s, k, c) in enumerate(allk):
    e = allk[i + 1][0] if i + 1 < len(allk) else TOTAL
    # scene boundary sits slightly before the next segment's voice (visual leads voice by 0.12 s)
    SCENES.append([max(0, s - (0.12 if i else 0)), e - 0.12 if i + 1 < len(allk) else e, k, c])
def A(c, x): return OFF[c] + x  # absolute time of a word inside chunk c

# ---------------- background ----------------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_base = None
def bg_base():
    global _base
    if _base is None:
        r = np.sqrt(((_xx / W - 0.5) * 1.5) ** 2 + ((_yy / H - 0.42) * 1.2) ** 2).clip(0, 1)[..., None]
        _base = (np.array(BG1, np.float32) * (1 - r) + np.array(BG0, np.float32) * r)
    return _base
_diag = (_xx * 0.8 + _yy)  # diagonal coordinate
def background(t, mode='split', tint=None):
    b = bg_base().copy()
    if mode == 'split':
        # two club colour halves along a moving diagonal + sliding stripes
        edge = W * 0.5 + 60 * math.sin(t * 0.6)
        u = (_xx - edge + (_yy - H / 2) * 0.35)
        m = (1 / (1 + np.exp(-u / 18)))[..., None]
        cl_ = np.array(NAV, np.float32) * (1 - m) + np.array(LOK, np.float32) * m
        stripes = (((_diag + t * 160) % 120) < 60).astype(np.float32)[..., None]
        b = b * 0.55 + cl_ * (0.28 + 0.06 * stripes)
    elif mode == 'nav' or mode == 'lok' or mode == 'tint':
        col = np.array(NAV if mode == 'nav' else LOK if mode == 'lok' else (tint or (60, 80, 140)), np.float32)
        stripes = (((_diag + t * 110) % 160) < 80).astype(np.float32)[..., None]
        b = b * 0.78 + col * (0.16 + 0.05 * stripes)
    else:
        stripes = (((_diag + t * 90) % 200) < 2).astype(np.float32)[..., None]
        b = b + stripes * 10
    im = Image.fromarray(b.clip(0, 255).astype(np.uint8))
    # floodlight beams + drifting particles
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i, (x0, sp, ph) in enumerate(((160, 0.35, 0.0), (W - 160, 0.31, 1.7), (W // 2, 0.27, 3.1))):
        ang = math.radians(90 + 28 * math.sin(t * sp + ph))
        L = 1500; wdt = 0.09
        p1 = (x0 + L * math.cos(ang - wdt), -40 + L * math.sin(ang - wdt)); p2 = (x0 + L * math.cos(ang + wdt), -40 + L * math.sin(ang + wdt))
        d.polygon([(x0, -40), p1, p2], fill=(255, 255, 235, 16))
    rnd = random.Random(7)
    for i in range(46):
        x = (rnd.random() * W + t * (20 + rnd.random() * 40)) % W
        y = (rnd.random() * H - t * (10 + rnd.random() * 30)) % H
        r = 1.5 + rnd.random() * 2.5; a = int(60 + 60 * math.sin(t * 2 + i))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, max(0, a)))
    im = Image.alpha_composite(im.convert('RGBA'), ov)
    return im

# ---------------- drawing helpers ----------------
def T(d, xy, s, f, fill=WH, anchor='mm', alpha=255, stroke=0, sc=(0, 0, 0), sh=3):
    fl = fill + (int(alpha),) if len(fill) == 3 else fill
    if stroke:
        d.text(xy, s, font=f, fill=fl, anchor=anchor, stroke_width=stroke, stroke_fill=sc + (int(alpha),))
    else:
        if sh: d.text((xy[0] + sh, xy[1] + sh), s, font=f, fill=(0, 0, 0, int(alpha * 0.55)), anchor=anchor)
        d.text(xy, s, font=f, fill=fl, anchor=anchor)
def pill(d, xy, s, f, bg=YEL, fg=BG0, anchor='mm', pad=22, alpha=255, r=16):
    if alpha <= 0: return
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    d.rounded_rectangle((bb[0] - pad, bb[1] - pad * 0.62, bb[2] + pad, bb[3] + pad * 0.62), r, fill=bg + (int(alpha),))
    d.text(xy, s, font=f, fill=fg + (int(alpha),), anchor=anchor)
def panel(d, box, col=(10, 14, 30), a=215, r=26, outline=None):
    d.rounded_rectangle(box, r, fill=col + (int(a),), outline=(outline + (255,)) if outline else None, width=4 if outline else 0)
def badge(d, cx, cy, code, r=120, alpha=255, label=True):
    name, col = TEAMS[code]
    if r < 4 or alpha <= 0: return
    d.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=(255, 255, 255, int(alpha)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(alpha),))
    d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), outline=(255, 255, 255, int(alpha * 0.5)), width=4)
    ini = name[:3] if code not in ('OKMK',) else 'OKMK'
    T(d, (cx, cy), ini, font(BLK, r * (0.58 if len(ini) <= 3 else 0.42)), alpha=alpha, sh=0)
    if label: T(d, (cx, cy + r + 50), name, font(XB, 46), alpha=alpha)
def trophy(d, cx, cy, s=1.0, col=GOLD, alpha=255):
    a = int(alpha); c = col + (a,); dk = tuple(int(v * 0.7) for v in col) + (a,)
    w = 70 * s; h = 90 * s
    d.ellipse((cx - w - 28 * s, cy - h * 0.9, cx - w + 22 * s, cy - h * 0.2), outline=c, width=max(2, int(9 * s)))
    d.ellipse((cx + w - 22 * s, cy - h * 0.9, cx + w + 28 * s, cy - h * 0.2), outline=c, width=max(2, int(9 * s)))
    d.chord((cx - w, cy - h * 1.6, cx + w, cy + h * 0.25), 0, 180, fill=c)
    d.rectangle((cx - w, cy - h * 1.0, cx + w, cy - h * 0.66), fill=c)
    d.rectangle((cx - 12 * s, cy + h * 0.2, cx + 12 * s, cy + h * 0.65), fill=dk)
    d.rounded_rectangle((cx - 48 * s, cy + h * 0.62, cx + 48 * s, cy + h * 0.85), 6, fill=c)
    d.rectangle((cx - 60 * s, cy + h * 0.85, cx + 60 * s, cy + h * 1.05), fill=dk)
def medal(d, cx, cy, r, col, txt_, alpha=255):
    a = int(alpha)
    d.polygon([(cx - r * 0.6, cy - r * 1.75), (cx - r * 0.1, cy - r * 0.8), (cx + r * 0.1, cy - r * 0.8), (cx + r * 0.6, cy - r * 1.75)], fill=(NAV[0], NAV[1], NAV[2], a))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,), outline=(255, 255, 255, a), width=5)
    T(d, (cx, cy), txt_, font(BLK, r * 0.9), fill=(40, 25, 10), alpha=alpha, sh=0)
def heart(d, cx, cy, s, col, alpha=255):
    a = int(alpha); r = s * 0.5
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.25), fill=col + (a,))
    d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.25), fill=col + (a,))
    d.polygon([(cx - s * 0.97, cy - 0.1 * s), (cx + s * 0.97, cy - 0.1 * s), (cx, cy + s * 1.05)], fill=col + (a,))
def num(v0, v1, p): return '%d' % round(v0 + (v1 - v0) * eout(p))
def source(d, s, alpha=200):
    T(d, (40, H - 34), 'Manba: ' + s, font(SB, 26), fill=(200, 206, 220), anchor='lm', alpha=alpha, sh=2)

def scoreboard(d, a, b, sa, sb, y=420, info=None, alpha=255, flash=0., sub=None, w=760):
    cx = W // 2; al = int(alpha)
    panel(d, (cx - w, y - 92, cx + w, y + 92), a=int(225 * alpha / 255), r=30)
    for code, x, anc in ((a, cx - w + 30, 'lm'), (b, cx + w - 30, 'rm')):
        name, col = TEAMS[code]
        bx = x + 62 if anc == 'lm' else x - 62
        d.ellipse((bx - 56, y - 56, bx + 56, y + 56), fill=col + (al,))
        T(d, (bx, y), name[:3] if code != 'OKMK' else 'OKMK', font(BLK, 40 if code != 'OKMK' else 28), alpha=alpha, sh=0)
        T(d, (x + 140 if anc == 'lm' else x - 140, y), name, font(XB, 58), anchor=anc, alpha=alpha, sh=0)
    fc = tuple(int(YEL[i] * (1 - flash) + 255 * flash) for i in range(3))
    d.rounded_rectangle((cx - 150, y - 74, cx + 150, y + 74), 18, fill=fc + (al,))
    T(d, (cx, y + 2), '%s : %s' % (sa, sb), font(BLK, 100), fill=BG0, alpha=alpha, sh=0)
    if info: pill(d, (cx, y - 150), info, font(XB, 40), bg=(0, 0, 0), fg=WH, alpha=alpha)
    if sub: pill(d, (cx, y + 150), sub, font(BD, 38), bg=YEL, fg=BG0, alpha=alpha)

def timeline_bar(d, t, t0, dur, events, y=760, maxmin=90, alpha=255, keys=None):
    """events: list of (minute, label, side, t_show); keys: [(t, minute)] keyframes for the progress bar"""
    x0, x1 = 260, W - 260
    if keys:
        p = 0.
        for (ta, ma), (tb, mb) in zip(keys, keys[1:]):
            if t >= ta: p = (ma + (mb - ma) * cl((t - ta) / max(0.01, tb - ta))) / maxmin
    else:
        p = eout(ramp(t, t0, dur))
    d.rounded_rectangle((x0, y - 10, x1, y + 10), 10, fill=(255, 255, 255, int(50 * alpha / 255)))
    d.rounded_rectangle((x0, y - 10, x0 + (x1 - x0) * p, y + 10), 10, fill=YEL + (int(alpha),))
    for m in ((0, "0'"), (45, "45'"), (90, "90'")) + (((120, "120'"),) if maxmin > 90 else ()):
        xx = x0 + (x1 - x0) * m[0] / maxmin
        T(d, (xx, y + 44), m[1], font(SB, 30), fill=GR, alpha=alpha, sh=0)
    for j, (mn, lab, side, ts) in enumerate(events):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        xx = x0 + (x1 - x0) * min(mn, maxmin) / maxmin
        ly = y - 70 - 62 * j
        lx = min(max(xx, x0 + 120), x1 - 160)
        d.line((xx, y - 24, xx, ly + 22), fill=(255, 255, 255, int(150 * a)), width=3)
        T(d, (lx, ly), lab, font(XB, 36), alpha=255 * a, sh=2)
        col = NAV if side == 'NAV' else LOK if side == 'LOK' else TEAMS.get(side, ('', (200, 200, 200)))[1]
        s = back(a)
        d.ellipse((xx - 22 * s, y - 22 * s, xx + 22 * s, y + 22 * s), fill=col + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)

def chapter(d, t, num_, title, col):
    a = eout(ramp(t, 0.05, 0.6))
    T(d, (W // 2, 400 - int(40 * (1 - a))), num_, font(XB, 64), fill=YEL, alpha=255 * a)
    s = back(ramp(t, 0.25, 0.7))
    if s > 0.03: T(d, (W // 2, 545), title, font(BLK, 130 * s), stroke=6)
    w = int(820 * eout(ramp(t, 0.5, 0.8)))
    if w: d.rectangle((W // 2 - w // 2, 650, W // 2 + w // 2, 662), fill=col + (255,))

# ---------------- map (schematic, real lon/lat of cities) ----------------
CITY = {'Toshkent': (69.24, 41.31), 'Olmaliq': (69.60, 40.85), 'Namangan': (71.67, 41.00), "Farg'ona": (71.78, 40.39)}
def mxy(lon, lat, box=(360, 230, 1560, 880), ext=(68.6, 72.6, 40.0, 41.75)):
    x = box[0] + (lon - ext[0]) / (ext[1] - ext[0]) * (box[2] - box[0])
    y = box[3] - (lat - ext[2]) / (ext[3] - ext[2]) * (box[3] - box[1])
    return x, y
def map_scene(d, t, routes, pins, title=None, alpha=255):
    a = alpha
    panel(d, (300, 190, 1620, 920), col=(8, 16, 34), a=200 * a / 255, r=30)
    for gx in range(340, 1600, 80): d.line((gx, 210, gx, 900), fill=(80, 110, 160, int(40 * a / 255)), width=1)
    for gy in range(220, 900, 80): d.line((320, gy, 1600, gy), fill=(80, 110, 160, int(40 * a / 255)), width=1)
    T(d, (330, 222), 'Sxematik xarita', font(SB, 24), fill=GR, anchor='lt', alpha=a, sh=0)
    for (c0, c1, col, ts) in routes:
        p = eout(ramp(t, ts, 1.4))
        if p <= 0: continue
        (x0, y0), (x1, y1) = mxy(*CITY[c0]), mxy(*CITY[c1])
        n = 40; k = int(n * p)
        for i in range(k):
            if i % 2: continue
            u0, u1 = i / n, (i + 1) / n
            bend = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - math.sin(math.pi * u) * 120)
            d.line((*bend(u0), *bend(u1)), fill=col + (int(a),), width=9)
    for name, col, ts in pins:
        p = back(ramp(t, ts, 0.5))
        if p <= 0.02: continue
        x, y = mxy(*CITY[name])
        r = 18 * p + 8 * math.sin(t * 4) ** 2
        d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), fill=col + (60,))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(a),), outline=(255, 255, 255, int(a)), width=4)
        T(d, (x, y - 52), name, font(XB, 44), alpha=a)
    if title: pill(d, (W // 2, 140), title, font(BLK, 54), alpha=a)

def live_header(d, t):
    # compact live-scoreboard header (top centre) used in the comparison chapter
    cx = W // 2
    panel(d, (cx - 430, 34, cx + 430, 120), col=(0, 0, 0), a=200, r=20)
    d.rounded_rectangle((cx - 420, 44, cx - 200, 110), 14, fill=NAV + (255,)); T(d, (cx - 310, 77), 'NAVBAHOR', font(BLK, 34), sh=0)
    d.rounded_rectangle((cx + 200, 44, cx + 420, 110), 14, fill=LOK + (255,)); T(d, (cx + 310, 77), 'LOKOMOTIV', font(BLK, 32), sh=0)
    blink = 0.5 + 0.5 * math.sin(t * 5)
    d.ellipse((cx - 170, 67, cx - 150, 87), fill=(255, 60, 60, int(120 + 135 * blink)))
    T(d, (cx + 15, 77), 'FINAL • 10.12 • 18:00', font(XB, 30), fill=YEL, sh=0)

# ---------------- scenes ----------------
def sc(key, t, Dd, T0, d, im):
    """t = local time in scene, T0 = absolute scene start"""
    def at(c, x): return A(c, x) - T0  # local time of an absolute word time
    if key == 'hook':
        # frame 0: hook already on screen
        pulse = 1 + 0.03 * math.sin(t * 6)
        T(d, (W // 2, 330), 'LOKOMOTIV FINALDA', font(BLK, 118 * pulse), fill=YEL, stroke=8)
        T(d, (W // 2, 470), 'HECH YUTQAZMAGAN', font(BLK, 118 * pulse), fill=YEL, stroke=8)
        a = ramp(t, 0.6, 0.3)
        pill(d, (W // 2, 610), "3 FINAL — 3 G'ALABA", font(XB, 56), bg=(0, 0, 0), fg=WH, alpha=255 * a)
        pill(d, (W // 2, 990), "NAVBAHOR vs LOKOMOTIV • KUBOK FINALI", font(BLK, 50), alpha=255)
        s = back(ramp(t, 2.85, 0.45))
        if s > 0.03: T(d, (W // 2, 800), 'BUGUN-CHI?', font(BLK, 170 * s), fill=WH, stroke=9)
        return
    if key == 'teaser':
        if t < at(1, 11.30):
            map_scene(d, t, [('Namangan', 'Toshkent', NAV, 0.4)], [('Namangan', NAV, 0.2), ('Toshkent', LOK, 0.5)],
                      title="O'ZBEKISTON KUBOGI • FINAL")
            a = ramp(t, at(1, 7.1), 0.4)
            pill(d, (W // 2, 990), '10-DEKABR • 18:00 • PAXTAKOR STADIONI', font(BLK, 52), alpha=255 * a)
            pill(d, (W // 2, 990 - 1), 'BUGUN • TOSHKENT', font(BLK, 52), alpha=255 * (1 - a) * ramp(t, 0.1, 0.3))
        else:
            tt = t - at(1, 11.30)
            pa = eout(ramp(tt, 0, 0.7)); pb = eout(ramp(tt, 0.2, 0.7))
            badge(d, int(-250 + (W // 2 - 430 + 250) * pa), 500, 'NAV', 170)
            badge(d, int(W + 250 - (W + 250 - (W // 2 + 430)) * pb), 500, 'LOK', 170)
            s = back(ramp(tt, 0.6, 0.5))
            if s > 0.03: T(d, (W // 2, 500), 'VS', font(BLK, 150 * s), fill=YEL, stroke=6)
            pill(d, (W // 2, 150), '10-DEKABR • 18:00 • PAXTAKOR STADIONI', font(BLK, 52))
        return
    if key == 'sides':
        a = eout(ramp(t, 0.0, 0.6)); b = eout(ramp(t, at(1, 16.6), 0.6))
        x = int(-700 + 760 * a)
        panel(d, (x, 230, x + 820, 850), col=(10, 40, 24), a=230 * a, outline=NAV)
        T(d, (x + 410, 310), 'NAVBAHOR', font(BLK, 80), fill=WH, alpha=255 * a)
        medal(d, x + 410, 545, 90, BRONZE, '3', alpha=255 * a)
        T(d, (x + 410, 690), 'BRONZA SOVRINDORI', font(XB, 50), fill=YEL, alpha=255 * a)
        T(d, (x + 410, 770), 'Superliga 2026 • 61 ochko', font(SB, 38), alpha=255 * a)
        x2 = int(W + 120 - (W + 120 - 1040) * b)
        if b > 0:
            panel(d, (x2, 230, x2 + 820, 850), col=(48, 12, 16), a=230 * b, outline=LOK)
            T(d, (x2 + 410, 310), 'LOKOMOTIV', font(BLK, 80), alpha=255 * b)
            T(d, (x2 + 410, 500), '4 : 2', font(BLK, 170), fill=YEL, alpha=255 * b, stroke=6)
            T(d, (x2 + 410, 690), 'NEFTCHINI YIQITGAN', font(XB, 50), fill=YEL, alpha=255 * b)
            T(d, (x2 + 410, 770), 'Kubok chorak finali • Farg\'ona', font(SB, 38), alpha=255 * b)
        return
    if key == 'promise':
        T(d, (W // 2, 170), 'BU VIDEODA', font(BLK, 84), fill=YEL, stroke=5)
        items = [("Finalgacha yo'l: ikkala jamoa", at(1, 22.0)), ("Navbahorning 2 alamli finali", at(1, 23.7)),
                 ("Raqamlarda taqqos: 5 ta ko'rsatkich", at(1, 26.2))]
        for i, (s, ts) in enumerate(items):
            a = ramp(t, ts, 0.4)
            if a <= 0: continue
            y = 330 + i * 140; x = 360 + int(80 * (1 - eout(a)))
            panel(d, (x, y - 56, x + 1200, y + 56), col=(255, 255, 255), a=30 * a, r=18)
            d.ellipse((x + 22, y - 36, x + 94, y + 36), fill=(NAV if i % 2 == 0 else LOK) + (int(255 * a),))
            T(d, (x + 58, y), str(i + 1), font(BLK, 46), alpha=255 * a, sh=0)
            T(d, (x + 130, y), s, font(XB, 54), anchor='lm', alpha=255 * a)
        a = ramp(t, at(1, 27.8), 0.4)
        s = back(a)
        if s > 0.03: pill(d, (W // 2, 820), 'ENG QIZIQ TENGLIK — OXIRIDA', font(BLK, 64 * s), alpha=255 * min(1, a * 2))
        return
    if key == 's_title':
        chapter(d, t, 'SUPERLIGA 2026', 'MAVSUM YAKUNI', YEL); return
    if key == 's_champ':
        s = back(ramp(t, 0.0, 0.7))
        trophy(d, W // 2, 470, 2.3 * max(s, 0.01), GOLD)
        T(d, (W // 2, 140), 'CHEMPION: NEFTCHI', font(BLK, 92), fill=YEL, stroke=6)
        pill(d, (W // 2, 790), '2025 + 2026: KETMA-KET 2 YIL', font(XB, 54), bg=(0, 0, 0), fg=WH, alpha=255 * ramp(t, A(2, 7.6) - T0, 0.4))
        b = back(ramp(t, A(2, 11.2) - T0, 0.5))
        if b > 0.03: pill(d, (W // 2, 910), "7-CHEMPIONLIK", font(BLK, 72 * b), alpha=255 * min(1, b))
        source(d, 'kun.uz 28.11.2026; tribuna.uz'); return
    if key in ('s_tie', 's_bronze', 's_loko'):
        rows = [('1', 'NEFTCHI', 65, GOLD, 'NEF'), ('2', 'PAXTAKOR', 65, SILVER, 'PAX'), ('3', 'NAVBAHOR', 61, BRONZE, 'NAV'),
                ('4', 'NASAF', 54, None, 'NAS'), ('5', 'LOKOMOTIV', 52, None, 'LOK')]
        T0tab = A(2, 13.013) - T0  # table starts with s_tie
        T(d, (W // 2, 120), 'SUPERLIGA 2026 • YAKUNIY JADVAL', font(BLK, 64), fill=YEL, stroke=4)
        hl = {'s_tie': ('NEF', 'PAX'), 's_bronze': ('NAV',), 's_loko': ('LOK',)}[key]
        for i, (pos, nm, pts, mc, code) in enumerate(rows):
            a = eout(ramp(t, T0tab + i * 0.18, 0.5))
            y = 250 + i * 120; x = 300 + int(140 * (1 - a))
            on = code in hl
            col = TEAMS[code][1]
            panel(d, (x, y - 50, x + 1320, y + 50), col=(255, 255, 255) if on else (12, 18, 36), a=(60 if on else 210) * a, r=16,
                  outline=YEL if on else None)
            d.rounded_rectangle((x, y - 50, x + 26, y + 50), 8, fill=col + (int(255 * a),))
            if mc: d.ellipse((x + 50, y - 32, x + 114, y + 32), fill=mc + (int(255 * a),))
            T(d, (x + 82, y), pos, font(BLK, 44), fill=(20, 20, 20) if mc else WH, alpha=255 * a, sh=0)
            T(d, (x + 150, y), nm, font(XB, 54), anchor='lm', alpha=255 * a)
            bw = int(620 * pts / 65 * eout(ramp(t, T0tab + 0.4 + i * 0.18, 1.0)))
            d.rounded_rectangle((x + 560, y - 18, x + 560 + bw, y + 18), 10, fill=col + (int(220 * a),))
            T(d, (x + 1290, y), str(pts), font(BLK, 58), fill=YEL if on else WH, anchor='rm', alpha=255 * a)
        if key == 's_tie':
            b = ramp(t, A(2, 16.37) - T0, 0.4)
            pill(d, (W // 2, 905), "65 = 65, OLTIN — FARG'ONAGA", font(BLK, 54), alpha=255 * b)
        if key == 's_bronze':
            pill(d, (W // 2, 905), "30 O'YIN • 18 G'ALABA • 61 OCHKO", font(BLK, 54), alpha=255 * ramp(t, 0.3, 0.4))
            b = ramp(t, A(2, 26.46) - T0, 0.4)
            pill(d, (W // 2, 1000), "So'nggi tur: Navbahor 2:1 Qo'qon-1912", font(XB, 42), bg=(0, 0, 0), fg=WH, alpha=255 * b)
        if key == 's_loko':
            pill(d, (W // 2, 905), "2025: PRO LIGA → 2026: SUPERLIGADA 5-O'RIN", font(BLK, 50), alpha=255 * ramp(t, 0.3, 0.4))
        source(d, 'fcneftchi.uz jadvali; uza.uz 02.12.2026; RSSSF'); return
    if key == 's_loop':
        s = back(ramp(t, 0.1, 0.6))
        if s > 0.03: T(d, (W // 2, 470), 'LEKIN...', font(BLK, 190 * s), fill=YEL, stroke=8)
        pill(d, (W // 2, 680), "FINALGA YO'L — BUNDAN HAM QIZIQ", font(BLK, 58), bg=(0, 0, 0), fg=WH, alpha=255 * ramp(t, 0.8, 0.4)); return
    # ---- chapter 1: Navbahor
    if key == 'n_title': chapter(d, t, "1-BO'LIM", "NAVBAHOR YO'LI", NAV); return
    if key == 'n_derby':
        tr = A(3, 11.31) - T0
        sa = '3' if t >= tr + 0.2 else '0'; sb = '2' if t >= tr + 0.2 else '0'
        fl = max(0., 1 - abs(t - tr - 0.2) * 3)
        a = eout(ramp(t, 0, 0.5))
        scoreboard(d, 'NAV', 'NEF', sa, sb, y=470, info="20-NOYABR • NAMANGAN • SUPERLIGA, 28-TUR", alpha=255 * a, flash=fl,
                   sub='VODIY DERBISI' if t < tr else 'CHEMPIONLIK MASALASI KEYINGA QOLDI')
        q = ramp(t, A(3, 8.91) - T0, 0.4) * (1 - ramp(t, tr, 0.3))
        pill(d, (W // 2, 760), "NEFTCHI CHEMPIONLIKKA JUDA YAQIN EDI", font(BLK, 50), bg=(0, 0, 0), fg=WH, alpha=255 * q)
        b = ramp(t, A(3, 16.95) - T0, 0.4)
        pill(d, (W // 2, 820), "53' — JOEL KOJO", font(BLK, 60), bg=NAV, fg=WH, alpha=255 * b)
        source(d, 'zamin.uz, uza.uz 20.11.2026'); return
    if key in ('n_semi', 'n_goal'):
        tg = A(3, 30.0) - T0
        scored = t >= tg
        fl = max(0., 1 - abs(t - tg) * 3) if key == 'n_goal' else 0
        scoreboard(d, 'OKMK', 'NAV', '0', '1' if scored else '0', y=400, info="24-NOYABR • LOKOMOTIV STADIONI • YARIM FINAL",
                   alpha=255, flash=fl)
        if key == 'n_goal':
            timeline_bar(d, t, 0, 3.0, [(21, "21' Kojo (pas: Jiyanov)", 'NAV', tg)], y=760, keys=[(0, 0), (tg, 21), (tg + 14, 90)])
            b = ramp(t, A(3, 34.19) - T0, 0.4)
            pill(d, (W // 2, 930), "HISOB O'ZGARMADI — NAVBAHOR FINALDA", font(BLK, 50), alpha=255 * b)
        else:
            pill(d, (W // 2, 700), "O'ZBEKISTON KUBOGI", font(BLK, 64), alpha=255 * ramp(t, 0.3, 0.4))
        source(d, 'kun.uz 25.11.2026; zamin.uz'); return
    if key == 'n_cups':
        T(d, (W // 2, 140), 'NAVBAHOR: 3 TA KUBOK', font(BLK, 86), fill=YEL, stroke=5)
        for i, (yr, ts) in enumerate((('1992', 40.63), ('1995', 43.11), ('1998', 44.6))):
            s = back(ramp(t, A(3, ts) - T0, 0.5))
            if s <= 0.03: continue
            x = W // 2 + (i - 1) * 470
            trophy(d, x, 520, 1.9 * s, GOLD)
            T(d, (x, 760), yr, font(BLK, 80 * s), stroke=4)
        b = ramp(t, A(3, 48.08) - T0, 0.4)
        pill(d, (W // 2, 900), "MUSTAQIL O'ZBEKISTONNING 1-KUBOGI — NAMANGANDA", font(BLK, 50), bg=NAV, fg=WH, alpha=255 * b)
        source(d, 'RSSSF; Wikipedia (Uzbekistan Cup)'); return
    if key == 'n_pain':
        T(d, (W // 2, 130), 'IKKI ALAMLI FINAL', font(BLK, 92), fill=YEL, stroke=5)
        a = eout(ramp(t, A(3, 55.68) - T0, 0.5)); b = eout(ramp(t, A(3, 62.15) - T0, 0.5))
        if a > 0:
            y = 360; x = int(-1500 + 1700 * a)
            panel(d, (x, y - 95, x + 1520, y + 95), a=225, outline=(90, 90, 110))
            T(d, (x + 40, y - 40), '2022 • FINAL', font(XB, 40), fill=GR, anchor='lm', sh=0)
            T(d, (x + 40, y + 30), 'NASAF  2 : 1  NAVBAHOR', font(BLK, 70), anchor='lm')
            pill(d, (x + 1340, y), "QO'SHIMCHA VAQT", font(XB, 36), bg=LOK, fg=WH)
        if b > 0:
            y = 620; x = int(W + 100 - (W + 100 - 200) * b)
            panel(d, (x, y - 95, x + 1520, y + 95), a=225, outline=(90, 90, 110))
            T(d, (x + 40, y - 40), '2024 • FINAL', font(XB, 40), fill=GR, anchor='lm', sh=0)
            T(d, (x + 40, y + 30), 'ANDIJON  3 : 2  NAVBAHOR', font(BLK, 70), anchor='lm')
            pill(d, (x + 1340, y), "QO'SHIMCHA VAQT", font(XB, 36), bg=LOK, fg=WH)
        c = back(ramp(t, A(3, 68.34) - T0, 0.5))
        if c > 0.03: pill(d, (W // 2, 870), "G'ALABA GOLI: 120+ DAQIQADA", font(BLK, 60 * c), alpha=255 * min(1, c))
        source(d, 'RSSSF; kun.uz 05.10.2024; daryo.uz 31.10.2022'); return
    if key == 'n_revansh':
        s = back(ramp(t, 0.1, 0.6))
        if s > 0.03: T(d, (W // 2, 400), 'REVANSH?', font(BLK, 220 * s), fill=YEL, stroke=9)
        for i, s_ in enumerate(('2 FINAL', "2 MARTA QO'SHIMCHA VAQT", 'FARQ — 1 GOL')):
            a = ramp(t, 0.8 + i * 0.7, 0.4)
            pill(d, (W // 2 + (i - 1) * 560, 700), s_, font(XB, 44), bg=(0, 0, 0), fg=WH, alpha=255 * a)
        return
    if key == 'n_loop':
        s = back(ramp(t, 0.1, 0.5))
        if s > 0.03: T(d, (W // 2, 480), "AMMO LOKOMOTIV YO'LI...", font(BLK, 110 * s), fill=WH, stroke=7)
        return
    # ---- chapter 2: Lokomotiv
    if key == 'l_title': chapter(d, t, "2-BO'LIM", "LOKOMOTIV YO'LI", LOK); return
    if key == 'l_promo':
        T(d, (W // 2, 130), "PRO LIGADAN — FINALGACHA", font(BLK, 84), fill=YEL, stroke=5)
        steps = [('2025', 'PRO LIGA', "1-O'RIN", 0.3), ('2026', 'SUPERLIGA', "5-O'RIN • 52 OCHKO", A(4, 9.76) - T0),
                 ('2026', "O'ZBEKISTON KUBOGI", 'FINAL', A(4, 12.48) - T0)]
        for i, (yr, lg, res, ts) in enumerate(steps):
            a = eout(ramp(t, ts, 0.5))
            if a <= 0: continue
            x = 200 + i * 540; y = 820 - i * 190 - int(60 * (1 - a))
            panel(d, (x, y - 110, x + 500, y + 110), col=(48, 12, 16), a=230 * a, outline=LOK)
            T(d, (x + 250, y - 60), yr, font(XB, 40), fill=GR, alpha=255 * a, sh=0)
            T(d, (x + 250, y), lg, font(BLK, 46 if len(lg) < 12 else 36), alpha=255 * a)
            T(d, (x + 250, y + 60), res, font(XB, 38), fill=YEL, alpha=255 * a)
        source(d, 'Wikipedia (2025 Uzbekistan Pro League); fcneftchi.uz jadvali'); return
    if key == 'l_nef':
        tn = A(4, 21.74) - T0
        if t < tn:
            map_scene(d, t, [('Toshkent', "Farg'ona", LOK, 0.3)], [('Toshkent', LOK, 0.1), ("Farg'ona", (225, 180, 30), 0.6)],
                      title='20-OKTYABR • KUBOK CHORAK FINALI')
        else:
            tt = t - tn
            sa = num(0, 2, ramp(tt, 0.2, 1.2)); sb = num(0, 4, ramp(tt, 1.0, 1.8))
            scoreboard(d, 'NEF', 'LOK', sa, sb, y=450, info="20-OKTYABR • FARG'ONA • CHORAK FINAL", flash=max(0., 1 - abs(tt - 2.8) * 3))
            c = back(ramp(t, A(4, 25.36) - T0, 0.5))
            if c > 0.03: pill(d, (W // 2, 760), 'AMALDAGI CHEMPION KUBOKDAN CHIQDI!', font(BLK, 62 * c), alpha=255 * min(1, c))
        source(d, 'zamin.uz; RSSSF; daryo.uz'); return
    if key in ('l_and', 'l_et'):
        g1 = A(4, 41.68) - T0; g2 = A(4, 45.36) - T0
        sb = '2' if t >= g2 else '1' if t >= g1 else '0'
        fl = max(0., 1 - min(abs(t - g1), abs(t - g2)) * 3) if key == 'l_et' else 0
        scoreboard(d, 'AND', 'LOK', '0', sb, y=380, info="24-NOYABR • OLMALIQ • YARIM FINAL", flash=fl,
                   sub="120 DAQIQA" if key == 'l_and' else None)
        ev = [(75, 'Andijon penaltisi — gol emas', 'AND', A(4, 36.86) - T0), (97, "97' Reimov", 'LOK', g1), (108, "108' Abduxoliqov", 'LOK', g2)]
        pen = A(4, 36.86) - T0
        timeline_bar(d, t, 0, 9.0, ev, y=720, maxmin=120, keys=[(pen - 7.5, 0), (pen, 75), (g1 - 1.0, 95), (g1, 97), (g2, 108), (g2 + 4, 120)])
        if key == 'l_et':
            c = ramp(t, A(4, 48.48) - T0, 0.4)
            pill(d, (W // 2, 900), 'LOKOMOTIV FINALDA', font(BLK, 64), bg=LOK, fg=WH, alpha=255 * c)
        source(d, 'kun.uz 25.11.2026; zamin.uz'); return
    if key == 'l_pax':
        e1 = A(4, 57.16) - T0; e2 = A(4, 60.22) - T0; e3 = A(4, 64.76) - T0
        sa = '2' if t >= e3 else '1' if t >= e2 else '0'; sb = '1' if t >= e1 else '0'
        fl = max(0., 1 - min(abs(t - e1), abs(t - e2), abs(t - e3)) * 3)
        scoreboard(d, 'LOK', 'PAX', sa, sb, y=380, info="20-NOYABR • TOSHKENT DERBISI • SUPERLIGA, 28-TUR", flash=fl)
        timeline_bar(d, t, 0.5, 14.0, [(4, "4' Paxtakor", 'PAX', e1), (81, "81' Yaxshiboyev", 'LOK', e2), (90, "90+2' Abduxoliqov", 'LOK', e3)], y=720,
                     keys=[(e1 - 1.5, 0), (e1, 4), (e2, 81), (e3, 90)])
        c = ramp(t, A(4, 67.44) - T0, 0.4)
        pill(d, (W // 2, 900), "LOKOMOTIV G'ALABASI", font(BLK, 60), bg=LOK, fg=WH, alpha=255 * c)
        source(d, 'zamin.uz; uza.uz 20.11.2026'); return
    if key == 'l_loop':
        p = eout(ramp(t, 0, 1.0))
        d.rectangle((0, 0, int(W / 2 * p), H), fill=NAV + (150,)); d.rectangle((W - int(W / 2 * p), 0, W, H), fill=LOK + (150,))
        s = back(ramp(t, 0.5, 0.5))
        if s > 0.03: T(d, (W // 2, 520), 'YONMA-YON', font(BLK, 170 * s), fill=YEL, stroke=8)
        return
    # ---- chapter 3: comparison
    if key == 'c_title': chapter(d, t, "3-BO'LIM", 'RAQAMLARDA TAQQOS', YEL); live_header(d, t); return
    if key in ('c1', 'c2', 'c3', 'c4', 'c5'):
        live_header(d, t)
        i = int(key[1]); a = eout(ramp(t, 0, 0.5))
        title = {1: 'LIGA 2026', 2: "O'ZARO O'YINLAR 2026", 3: "KUBOKDAGI YO'L 2026", 4: "O'ZBEKISTON KUBOGI: SONI", 5: 'FINALLAR TARIXI'}[i]
        pill(d, (W // 2, 200), '%d / 5   %s' % (i, title), font(BLK, 56), alpha=255 * a)
        Lx, Rx = 150, W // 2 + 30; top, bot = 290, 940
        la = eout(ramp(t, 0.2, 0.5)); ra = eout(ramp(t, {1: A(5, 9.06), 2: A(5, 19.64), 3: A(5, 29.64), 4: A(5, 40.59), 5: A(5, 48.78)}[i] - T0, 0.5))
        if i in (1, 4, 5): la, ra = (la, ra) if i != 5 else (eout(ramp(t, A(5, 55.66) - T0, 0.5)), eout(ramp(t, 0.3, 0.5)))
        for side, x, col, al in (('L', Lx, NAV, la), ('R', Rx, LOK, ra)):
            if al <= 0: continue
            panel(d, (x, top + int(40 * (1 - al)), x + 790, bot), col=tuple(int(c * 0.25) for c in col), a=230 * al, outline=col)
            T(d, (x + 395, top + 60), 'NAVBAHOR' if side == 'L' else 'LOKOMOTIV', font(BLK, 60), alpha=255 * al)
            cx = x + 395
            if i == 1:
                pos, pts = ("3-O'RIN", 61) if side == 'L' else ("5-O'RIN", 52)
                T(d, (cx, 505), num(0, pts, ramp(t, (0.3 if side == 'L' else A(5, 11.2) - T0), 1.2)), font(BLK, 220), fill=YEL, alpha=255 * al, stroke=5)
                T(d, (cx, 660), 'OCHKO', font(XB, 50), alpha=255 * al)
                pill(d, (cx, 800), pos, font(BLK, 58), bg=BRONZE if side == 'L' else WH, fg=BG0, alpha=255 * al)
            elif i == 2:
                if side == 'L':
                    T(d, (cx, 440), '17-APREL • TOSHKENT', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 560), 'LOK 0 : 2 NAV', font(BLK, 104), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 690), "Navbahor g'alabasi", font(XB, 46), alpha=255 * al)
                else:
                    T(d, (cx, 440), '4-SENTYABR • NAMANGAN', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 560), 'NAV 1 : 1 LOK', font(BLK, 104), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 690), 'Durang', font(XB, 46), alpha=255 * al)
            elif i == 3:
                if side == 'L':
                    T(d, (cx, 470), 'Yarim final', font(XB, 46), fill=GR, alpha=255 * al)
                    T(d, (cx, 570), 'OKMK 0 : 1', font(BLK, 100), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 700), "21' Joel Kojo", font(XB, 46), alpha=255 * al)
                else:
                    T(d, (cx, 420), 'Chorak final', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 505), 'NEFTCHI 2 : 4', font(BLK, 88), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 630), 'Yarim final', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 715), 'ANDIJON 0 : 2', font(BLK, 88), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 820), "qo'shimcha vaqtda", font(XB, 40), alpha=255 * al)
            elif i == 4:
                yrs = ('1992', '1995', '1998') if side == 'L' else ('2014', '2016', '2017')
                for j, yr in enumerate(yrs):
                    s = back(ramp(t, (0.4 if side == 'L' else A(5, 41.5) - T0) + j * 0.5, 0.5))
                    if s <= 0.03: continue
                    xx = cx + (j - 1) * 240
                    trophy(d, xx, 560, 1.15 * s, GOLD)
                    T(d, (xx, 720), yr, font(BLK, 54), alpha=255 * al)
                T(d, (cx, 840), '3 TA KUBOK', font(BLK, 60), fill=YEL, alpha=255 * al)
            elif i == 5:
                if side == 'R':
                    T(d, (cx, 420), 'Finallardagi natija', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 560), '3 / 3', font(BLK, 200), fill=YEL, alpha=255 * al, stroke=5)
                    T(d, (cx, 700), "2014 • 2016 • 2017 — g'alaba", font(XB, 42), alpha=255 * al)
                    pill(d, (cx, 820), '100% • BUGUN 4-FINAL', font(BLK, 50), alpha=255 * al)
                else:
                    T(d, (cx, 420), 'Oxirgi 2 final: 2022 va 2024', font(XB, 44), fill=GR, alpha=255 * al)
                    T(d, (cx, 540), 'NASAF 2 : 1', font(BLK, 84), fill=YEL, alpha=255 * al, stroke=4)
                    T(d, (cx, 660), 'ANDIJON 3 : 2', font(BLK, 84), fill=YEL, alpha=255 * al, stroke=4)
                    pill(d, (cx, 820), "IKKALASI HAM QO'SHIMCHA VAQTDA", font(BLK, 40), alpha=255 * al)
        if i == 4:
            c = ramp(t, A(5, 45.34) - T0, 0.4)
            pill(d, (W // 2, 1010), 'HISOB TENG: 3 — 3', font(BLK, 50), alpha=255 * c)
        src = {1: 'fcneftchi.uz jadvali; RSSSF', 2: 'RSSSF; Wikipedia; zamin.uz; kursiv.uz', 3: 'kun.uz; zamin.uz; RSSSF',
               4: 'RSSSF; Wikipedia (Uzbekistan Cup)', 5: 'RSSSF; Wikipedia (Uzbekistan Cup)'}[i]
        source(d, src); return
    if key == 'c_q':
        live_header(d, t)
        a = eout(ramp(t, 0, 0.5))
        T(d, (W // 2, 260), 'SIZNINGCHA NIMA MUHIMROQ?', font(BLK, 76), fill=YEL, stroke=5, alpha=255 * a)
        la = eout(ramp(t, A(5, 61.42) - T0, 0.5)); ra = eout(ramp(t, A(5, 62.52) - T0, 0.5))
        if la: panel(d, (230, 420, 900, 760), col=(48, 12, 16), a=230 * la, outline=LOK); T(d, (565, 590), 'TAJRIBA', font(BLK, 90), alpha=255 * la)
        if ra: panel(d, (1020, 420, 1690, 760), col=(10, 40, 24), a=230 * ra, outline=NAV); T(d, (1355, 560), '28 YILLIK', font(BLK, 80), alpha=255 * ra); T(d, (1355, 650), "SOG'INCH", font(BLK, 80), alpha=255 * ra)
        s = back(ramp(t, 0.6, 0.4))
        if s > 0.03: T(d, (W // 2, 590), 'yoki', font(XB, 56 * s), fill=YEL)
        return
    # ---- payoff + final
    if key == 'p_goals':
        T(d, (W // 2, 140), "LIGADA URILGAN GOLLAR", font(BLK, 80), fill=YEL, stroke=5)
        a1 = ramp(t, A(6, 4.26) - T0, 1.4); a2 = ramp(t, A(6, 6.46) - T0, 1.4)
        for x, col, nm, aa in ((W // 2 - 480, NAV, 'NAVBAHOR', a1), (W // 2 + 480, LOK, 'LOKOMOTIV', a2)):
            pa = eout(ramp(t, 0, 0.5))
            panel(d, (x - 360, 270, x + 360, 820), col=tuple(int(c * 0.28) for c in col), a=230 * pa, outline=col)
            T(d, (x, 340), nm, font(BLK, 64), alpha=255 * pa)
            T(d, (x, 560), num(0, 52, aa) if aa > 0 else '?', font(BLK, 260), fill=YEL, stroke=6, alpha=255 * pa)
            T(d, (x, 740), 'GOL • 30 O\'YIN', font(XB, 46), alpha=255 * pa)
        s = back(ramp(t, A(6, 9.52) - T0, 0.5))
        if s > 0.03: T(d, (W // 2, 560), '=', font(BLK, 220 * s), fill=WH, stroke=8)
        c = ramp(t, A(6, 9.52) - T0, 0.4)
        pill(d, (W // 2, 930), "BITTA HAM FARQ YO'Q!", font(BLK, 66), alpha=255 * c)
        source(d, 'fcneftchi.uz yakuniy jadvali; RSSSF (29-turgacha)'); return
    if key == 'p_fourth':
        ts = A(6, 16.76) - T0
        if t < ts:
            T(d, (W // 2, 130), "KIM YUTSA — 4-KUBOK", font(BLK, 84), fill=YEL, stroke=5)
            rows = [('PAXTAKOR', 14, (40, 120, 70)), ('BUNYODKOR', 4, (90, 90, 160)), ('NASAF', 4, (40, 160, 200)), ('NAVBAHOR', 3, NAV), ('LOKOMOTIV', 3, LOK)]
            for i, (nm, n, col) in enumerate(rows):
                a = eout(ramp(t, 0.1 + i * 0.15, 0.5)); y = 270 + i * 125
                T(d, (520, y), nm, font(XB, 54), anchor='rm', alpha=255 * a)
                bw = int(1000 * n / 14 * eout(ramp(t, 0.3 + i * 0.15, 1.0)))
                d.rounded_rectangle((560, y - 34, 560 + bw, y + 34), 12, fill=col + (int(255 * a),))
                plus = (nm in ('NAVBAHOR', 'LOKOMOTIV')) and t > 1.8
                if plus:
                    pb = ramp(t, 1.8, 0.6)
                    d.rounded_rectangle((560 + bw, y - 34, 560 + bw + int(1000 / 14 * pb), y + 34), 12, fill=YEL + (int(200 * (0.6 + 0.4 * math.sin(t * 6))),))
                T(d, (580 + bw + (80 if plus else 10), y), str(n) + ('+1?' if plus else ''), font(BLK, 54), anchor='lm', alpha=255 * a)
            source(d, 'RSSSF; Wikipedia (Uzbekistan Cup)')
        else:
            tt = t - ts
            T(d, (W // 2, 200), 'BUGUN BITTA SERIYA UZILADI', font(BLK, 84), fill=YEL, stroke=5)
            a = eout(ramp(tt, A(6, 19.57) - A(6, 16.76), 0.5)); b = eout(ramp(tt, A(6, 22.59) - A(6, 16.76), 0.5))
            if a: panel(d, (150, 360, 930, 800), col=(48, 12, 16), a=230 * a, outline=LOK); T(d, (540, 470), 'LOKOMOTIV', font(BLK, 70), alpha=255 * a); T(d, (540, 620), '100%', font(BLK, 160), fill=YEL, alpha=255 * a, stroke=5); T(d, (540, 750), 'finallarda', font(XB, 46), alpha=255 * a)
            if b: panel(d, (990, 360, 1770, 800), col=(10, 40, 24), a=230 * b, outline=NAV); T(d, (1380, 470), 'NAVBAHOR', font(BLK, 70), alpha=255 * b); T(d, (1380, 620), '28 YIL', font(BLK, 160), fill=YEL, alpha=255 * b, stroke=5); T(d, (1380, 750), 'kubok kutmoqda', font(XB, 46), alpha=255 * b)
        return
    if key == 'p_time':
        map_scene(d, t, [('Namangan', 'Toshkent', NAV, 0.3)], [('Namangan', NAV, 0.1), ('Toshkent', LOK, 0.2)], title='FINAL BUGUN • TOSHKENT')
        pill(d, (W // 2, 990), '18:00 • PAXTAKOR STADIONI • TOSHKENT', font(BLK, 56), alpha=255 * ramp(t, 0.3, 0.4))
        c = ramp(t, A(6, 30.6) - T0, 0.4)
        pill(d, (W // 2, 270), 'HAKAMLAR — XITOYDAN', font(XB, 46), bg=(0, 0, 0), fg=WH, alpha=255 * c)
        source(d, 'aniq.uz; tafs.uz 09.12.2026'); return
    if key == 'p_cta':
        s = back(ramp(t, 0.0, 0.6))
        if s > 0.03: T(d, (W // 2, 190), 'SIZ KIM UCHUN?', font(BLK, 120 * s), fill=YEL, stroke=8)
        a = eout(ramp(t, A(6, 34.8) - T0, 0.5)); b = eout(ramp(t, A(6, 36.12) - T0, 0.5))
        bt = 1 + 0.08 * math.sin(t * 5)
        if a: heart(d, 560, 470, 120 * bt * a, NAV); T(d, (560, 690), 'NAVBAHOR', font(BLK, 76), alpha=255 * a)
        if b: heart(d, 1360, 470, 120 * bt * b, LOK); T(d, (1360, 690), 'LOKOMOTIV', font(BLK, 76), alpha=255 * b)
        if a and b: T(d, (W // 2, 500), 'yoki', font(XB, 60), fill=WH)
        c = ramp(t, A(6, 37.07) - T0, 0.4)
        pill(d, (W // 2, 850), 'IZOHDA YOZING!', font(BLK, 70), alpha=255 * c)
        e = ramp(t, A(6, 40.99) - T0, 0.5)
        pill(d, (W // 2, 975), "Finaldan keyin natija raqamlarda — obuna bo'ling", font(XB, 44), bg=(0, 0, 0), fg=WH, alpha=255 * e)
        return

BGMODE = {'hook': 'split', 'teaser': 'split', 'sides': 'split', 'promise': 'split', 's_title': 'tint', 's_champ': 'tint',
          's_tie': 'plain', 's_bronze': 'plain', 's_loko': 'plain', 's_loop': 'split', 'n_title': 'nav', 'n_derby': 'nav',
          'n_semi': 'nav', 'n_goal': 'nav', 'n_cups': 'nav', 'n_pain': 'nav', 'n_revansh': 'nav', 'n_loop': 'lok',
          'l_title': 'lok', 'l_promo': 'lok', 'l_nef': 'lok', 'l_and': 'lok', 'l_et': 'lok', 'l_pax': 'lok', 'l_loop': 'split',
          'c_title': 'split', 'c1': 'plain', 'c2': 'plain', 'c3': 'plain', 'c4': 'plain', 'c5': 'plain', 'c_q': 'split',
          'p_goals': 'split', 'p_fourth': 'plain', 'p_time': 'split', 'p_cta': 'split'}

def frame(tabs):
    for s, e, k, c in SCENES:
        if s <= tabs < e: break
    lt = tabs - s
    im = background(tabs, BGMODE.get(k, 'plain'))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sc(k, lt, e - s, s, d, im)
    # scene-in punch: quick zoom-in of the overlay in the first 0.25 s (pattern interrupt), not on the hook frame 0
    p = ramp(lt, 0, 0.25)
    if p < 1 and tabs > 0.5:
        z = 1.06 - 0.06 * eout(p)
        ow, oh = int(W * z), int(H * z)
        ov = ov.resize((ow, oh), Image.BILINEAR).crop(((ow - W) // 2, (oh - H) // 2, (ow - W) // 2 + W, (oh - H) // 2 + H))
    im = Image.alpha_composite(im, ov)
    # small brand bug bottom-right
    d2 = ImageDraw.Draw(im)
    T(d2, (W - 40, H - 34), 'TAQQOS', font(BLK, 30), fill=(255, 255, 255), anchor='rm', alpha=150, sh=0)
    # chapter progress bar at the very bottom
    d2.rectangle((0, H - 6, int(W * tabs / TOTAL), H), fill=YEL + (255,))
    return im.convert('RGB')

def main():
    cmd = sys.argv[1]
    if cmd == 'info':
        print('TOTAL', round(TOTAL, 2))
        for s, e, k, c in SCENES: print('%7.2f %7.2f %s' % (s, e, k))
        json.dump({'total': TOTAL, 'scenes': SCENES, 'off': OFF}, open(os.path.join(D, 'timeline.json'), 'w'), indent=0)
    elif cmd == 'still':
        os.makedirs(os.path.join(D, 'prev'), exist_ok=True)
        for x in sys.argv[2].split(','):
            frame(float(x)).save(os.path.join(D, 'prev', 'p_%06.2f.jpg' % float(x)), quality=85)
    elif cmd == 'render':
        i, n = int(sys.argv[2]), int(sys.argv[3])
        N = int(math.ceil(TOTAL * FPS)); a = N * i // n; b = N * (i + 1) // n
        out = os.path.join(D, 'part_%d.mp4' % i)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(frame(f / FPS).tobytes())
            if (f - a) % 600 == 0: print('part', i, f - a, '/', b - a, flush=True)
        p.stdin.close(); p.wait()
main()
