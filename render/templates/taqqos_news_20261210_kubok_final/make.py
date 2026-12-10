#!/usr/bin/env python3
"""Taqqos news Short 10.12.2026 — O'zbekiston kubogi finali: Navbahor 0:0 Lokomotiv (pen 0:2), Kozlov 4 saves.
Own motion graphics only. Usage: python3 make.py out.mp4 | python3 make.py prev 0,0.5,1.5,...  (writes prev_<t>.jpg)"""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TEMPO = 1.12
FD = '/home/claude/rw/render/fonts/'
def F(sz, w='black'):
    return ImageFont.truetype(FD + {'black': 'InterDisplay-Black.otf', 'xb': 'InterDisplay-ExtraBold.otf', 'b': 'Inter-Bold.otf'}[w], sz)
WR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
WORDS = [(w, a / TEMPO, b / TEMPO) for w, a, b in WR if w != '—']
def ws(i): return WORDS[i][1]
VOICE_END = WORDS[-1][2]
DUR = round(VOICE_END + 0.55, 2)

YEL = (255, 213, 79); WHITE = (255, 255, 255); BLACK = (0, 0, 0)
NAV = (34, 170, 90); NAV2 = (230, 245, 235)       # Navbahor green / white
LOK = (220, 40, 50); LOK2 = (255, 255, 255)       # Lokomotiv red / white
CX = 470  # content centre (right side kept free)

def ease(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def ease_io(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0., min(1., x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- scene times (word indices after removing dashes) ----------------
# 0 Bir .. 4 qaytardi! | 5 Navbahor 6 nega 7 yutqazdi 8 oxirida | 9 O'zbekiston 10 kubogi 11 finali 12 Navbahor 13 Lokomotiv
# 14 Bir 15 yuz 16 yigirma 17 daqiqa 18 gol 19 yo'q 20 nol-nol | 21 Penaltilarda 22 Lokomotiv 23 darvozaboni 24 Aleksey 25 Kozlov
# 26 to'rtta 27 zarbani 28 qaytardi | 29 Hisob 30 ikki-nol | 31 Lokomotiv 32 to'rtinchi 33 kubok 34 to'qqiz 35 yildan 36 keyin
# 37 Navbahor 38 qo'ldan 39 kelganini 40 qildi 41 lekin 42 Kozlov 43 devor 44 bo'lib 45 turdi | 46 Navbahor 47 muxlislari
# 48 boshingizni 49 baland 50 tuting | 51 Siz 52 kimni 53 qahramon 54 deb 55 bilasiz 56 Izohda 57 yozing
S = [0, ws(5) - 0.05, ws(9) - 0.08, ws(14) - 0.08, ws(21) - 0.08, ws(29) - 0.08, ws(31) - 0.08, ws(37) - 0.08, ws(46) - 0.08, ws(51) - 0.08, DUR]
assert WORDS[29][0] == 'Hisob' and WORDS[51][0] == 'Siz' and WORDS[46][0] == 'Navbahor', [w[0] for w in WORDS]

# ---------------- background ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def make_bg(top, bot):
    g = (yy / H)[..., None]
    img = np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g
    r = np.sqrt((xx - CX) ** 2 + (yy - 900) ** 2)[..., None]
    img *= (1.15 - 0.45 * np.clip(r / 1300, 0, 1))
    return np.clip(img, 0, 255).astype(np.uint8)
BG_MAIN = make_bg((8, 14, 34), (6, 40, 28))
BG_NAV = make_bg((6, 46, 26), (4, 20, 14))
BG_LOK = make_bg((48, 8, 14), (16, 6, 10))
stripes = ((((xx + yy * 0.55) // 90) % 2) == 0)

def bg_for(t):
    if S[6] <= t < S[7]: base = BG_LOK
    elif S[8] <= t < S[9]: base = BG_NAV
    else: base = BG_MAIN
    off = int(t * 60) % 180
    st = np.roll(stripes, off, axis=1)
    a = base.astype(np.int16)
    a[st] += 7
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------------- drawing helpers ----------------
def text_c(d, x, y, s, f, fill=WHITE, stroke=0, sc=BLACK, anchor='mm'):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc)

def fit_font(s, maxw, start, w='black'):
    sz = start
    while sz > 40:
        f = F(sz, w)
        if f.getlength(s) <= maxw: return f
        sz -= 4
    return F(40, w)

def ball(d, x, y, r, rot=0.):
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=(20, 20, 20), width=max(2, int(r * 0.08)))
    pts = [(x + r * 0.38 * math.cos(rot + k * 2 * math.pi / 5), y + r * 0.38 * math.sin(rot + k * 2 * math.pi / 5)) for k in range(5)]
    d.polygon(pts, fill=(25, 25, 25))
    for k in range(5):
        a = rot + k * 2 * math.pi / 5 + math.pi / 5
        cx, cy = x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)
        rr = r * 0.2
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(25, 25, 25))

def glove(d, x, y, s=1.0, col=(250, 250, 250), acc=YEL):
    """Goalkeeper glove, palm facing viewer, centre (x, y)."""
    o = (15, 15, 15); lw = max(3, int(6 * s))
    # fingers
    for k, (dx, h) in enumerate([(-66, 120), (-22, 140), (22, 136), (66, 112)]):
        fx = x + dx * s; top = y - (60 + h) * s
        d.rounded_rectangle((fx - 20 * s, top, fx + 20 * s, y - 20 * s), radius=int(20 * s), fill=col, outline=o, width=lw)
    # thumb
    d.rounded_rectangle((x - 150 * s, y - 40 * s, x - 75 * s, y + 10 * s), radius=int(25 * s), fill=col, outline=o, width=lw)
    # palm
    d.rounded_rectangle((x - 92 * s, y - 70 * s, x + 92 * s, y + 90 * s), radius=int(40 * s), fill=col, outline=o, width=lw)
    d.rounded_rectangle((x - 70 * s, y - 40 * s, x + 70 * s, y + 40 * s), radius=int(20 * s), fill=acc)
    # cuff
    d.rounded_rectangle((x - 86 * s, y + 80 * s, x + 86 * s, y + 140 * s), radius=int(12 * s), fill=(30, 30, 30), outline=o, width=lw)
    d.rectangle((x - 86 * s, y + 100 * s, x + 86 * s, y + 116 * s), fill=acc)

def goal(d, x0, y0, x1, y1, alpha=255):
    net = (255, 255, 255, 70)
    for gx in range(int(x0), int(x1), 34): d.line((gx, y0, gx, y1), fill=net, width=2)
    for gy in range(int(y0), int(y1), 34): d.line((x0, gy, x1, gy), fill=net, width=2)
    d.line((x0, y1, x0, y0, x1, y0, x1, y1), fill=(255, 255, 255, alpha), width=16, joint='curve')
    d.line((x0 - 120, y1, x1 + 120, y1), fill=(255, 255, 255, 140), width=6)

def scoreboard(d, x, y, left, right, label=None, s=1.0, flash=0.):
    w2 = 330 * s; h2 = 62 * s
    d.rounded_rectangle((x - w2, y - h2, x + w2, y + h2), radius=int(22 * s), fill=(10, 12, 20, 235), outline=(255, 255, 255, 200), width=4)
    d.rounded_rectangle((x - w2 + 10 * s, y - h2 + 10 * s, x - w2 + 30 * s, y + h2 - 10 * s), radius=6, fill=NAV)
    d.rounded_rectangle((x + w2 - 30 * s, y - h2 + 10 * s, x + w2 - 10 * s, y + h2 - 10 * s), radius=6, fill=LOK)
    f = F(int(50 * s), 'xb'); fb = F(int(84 * s))
    text_c(d, x - w2 + 120 * s, y, 'NAV', f)
    text_c(d, x + w2 - 120 * s, y, 'LOK', f)
    col = tuple(int(WHITE[k] * (1 - flash) + YEL[k] * flash) for k in range(3))
    text_c(d, x, y + 2 * s, '%s : %s' % (left, right), fb, fill=col)
    if label:
        fl = F(int(36 * s), 'xb')
        tw = fl.getlength(label) + 40
        d.rounded_rectangle((x - tw / 2, y + h2 + 4, x + tw / 2, y + h2 + 56 * s), radius=14, fill=YEL)
        text_c(d, x, y + h2 + 4 + 26 * s, label, fl, fill=BLACK)

def trophy(d, x, y, s=1.0):
    gold = (255, 200, 60); dk = (150, 100, 10)
    d.ellipse((x - 190 * s, y - 120 * s, x - 70 * s, y + 20 * s), outline=gold, width=int(22 * s))
    d.ellipse((x + 70 * s, y - 120 * s, x + 190 * s, y + 20 * s), outline=gold, width=int(22 * s))
    d.chord((x - 140 * s, y - 260 * s, x + 140 * s, y + 120 * s), 0, 180, fill=gold, outline=dk, width=5)
    d.rectangle((x - 140 * s, y - 170 * s, x + 140 * s, y - 70 * s), fill=gold)
    d.rectangle((x - 140 * s, y - 175 * s, x + 140 * s, y - 150 * s), fill=(255, 225, 120))
    d.rectangle((x - 30 * s, y + 110 * s, x + 30 * s, y + 190 * s), fill=gold)
    d.rounded_rectangle((x - 120 * s, y + 185 * s, x + 120 * s, y + 250 * s), radius=10, fill=dk)
    d.rounded_rectangle((x - 95 * s, y + 195 * s, x + 95 * s, y + 240 * s), radius=8, fill=gold)

def shirt(d, x, y, col, col2, s=1.0, num=None):
    pts = [(-70, -110), (-150, -60), (-120, 0), (-80, -20), (-80, 130), (80, 130), (80, -20), (120, 0), (150, -60), (70, -110), (30, -90), (-30, -90)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=col, outline=(15, 15, 15), width=5)
    d.rectangle((x - 80 * s, y + 20 * s, x + 80 * s, y + 45 * s), fill=col2)
    if num: text_c(d, x, y + 85 * s, num, F(int(60 * s)), fill=col2, stroke=3)

# ---------------- captions ----------------
CAP_Y = 1300
FC = F(78, 'black')
def caption_groups():
    groups, cur = [], []
    for i, (w, a, b) in enumerate(WORDS):
        cur.append(i)
        end = w[-1] in '.!?:,' or len(cur) == 3
        if end:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    return groups
GROUPS = caption_groups()
def draw_captions(d, t):
    for gi, g in enumerate(GROUPS):
        g0 = WORDS[g[0]][1] - 0.05
        g1 = WORDS[GROUPS[gi + 1][0]][1] - 0.05 if gi + 1 < len(GROUPS) else VOICE_END + 0.3
        if g0 <= t < g1:
            words = [WORDS[i][0].upper().rstrip(',.:') for i in g]
            f = FC
            gap = 22
            widths = [f.getlength(w) for w in words]
            tot = sum(widths) + gap * (len(words) - 1)
            if tot > 840:
                f = fit_font(' '.join(words), 840, 78); widths = [f.getlength(w) for w in words]; tot = sum(widths) + gap * (len(words) - 1)
            x = CX - tot / 2
            pop = ease((t - g0) / 0.12)
            for i, w, wd in zip(g, words, widths):
                active = WORDS[i][1] - 0.03 <= t
                cur = active and (i == g[-1] or t < WORDS[i + 1][1] - 0.03)
                fill = YEL if cur else (WHITE if active else (200, 200, 200))
                yo = -8 if cur else 0
                d.text((x, CAP_Y + yo + (1 - pop) * 20), w, font=f, fill=fill, anchor='lm', stroke_width=8, stroke_fill=BLACK)
                x += wd + gap
            return

# ---------------- scenes ----------------
HOOK_F = None
def hook_text(d, t, alpha=1.0):
    l1, l2 = '4 TA PENALTINI', 'QAYTARDI!'
    f = fit_font(l1, 780, 124)
    sc = 1 + 0.06 * math.sin(t * 6) if t > 0.3 else 1
    p = back(t / 0.25) if t >= 0 else 1
    f2 = F(int(f.size * 1.1 * sc))
    text_c(d, CX, 640, l1, F(int(f.size * sc)), fill=YEL + (int(255 * alpha),), stroke=9)
    text_c(d, CX, 640 + f.size * 1.08, l2, f2, fill=YEL + (int(255 * alpha),), stroke=9)

def save_anim(d, lt, gx, gy, side, s=1.0):
    """one penalty: ball from bottom toward goal at (gx, gy) side; glove dives; ball deflects. lt in [0, 1.0]"""
    # ball path
    bx0, by0 = CX, 1200
    tx = gx + side * 150 * s; ty = gy - 40 * s
    hit = 0.42
    if lt < hit:
        k = ease_io(lt / hit)
        bx = bx0 + (tx - bx0) * k; by = by0 + (ty - by0) * k - 80 * math.sin(k * math.pi)
        r = 46 - 18 * k
    else:
        k = (lt - hit) / (1 - hit)
        bx = tx - side * 420 * k; by = ty - 300 * k + 500 * k * k
        r = 28 + 6 * k
    # glove dive
    gk = ease((lt - 0.1) / 0.32)
    glx = gx + side * 150 * s * gk; gly = gy + 10 - 30 * gk
    glove(d, glx, gly, 0.62 * s)
    if lt >= hit - 0.02:
        ball(d, bx, by, r, rot=lt * 12)
    else:
        ball(d, bx, by, r, rot=lt * 12)
    if hit <= lt < hit + 0.18:
        q = (lt - hit) / 0.18
        rr = 60 + 140 * q
        d.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), outline=(255, 255, 255, int(220 * (1 - q))), width=10)

def frame(t):
    img = bg_for(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # ---- scene 0: hook (0 – S1) : glove blocks ball, scoreboard 0:0 -> PEN 0:2 ----
    if t < S[1]:
        flip = t >= 1.6
        scoreboard(d, CX, 400, '0', '2' if flip else '0', label=('PENALTILAR' if flip else '120 DAQIQA'), s=0.9, flash=max(0, 1 - (t - 1.6) / 0.5) if flip else 0)
        hook_text(d, t)
        goal(d, CX - 330, 1000, CX + 330, 1230)
        lt = (t + 0.25) % 1.6 / 1.6 * 1.25
        save_anim(d, min(lt, 1.0), CX, 1110, 1 if int((t + 0.25) // 1.6) % 2 == 0 else -1)
    # ---- scene 1: open loop "Navbahor nega yutqazdi? javob oxirida" ----
    elif t < S[2]:
        lt = t - S[1]
        scoreboard(d, CX, 400, '0', '2', label='PENALTILAR', s=0.9)
        p = back(lt / 0.3)
        f = fit_font('NEGA YUTQAZDI?', 780, 112)
        shirt(d, CX, 820 + (1 - p) * 200, NAV, NAV2, 1.05 + 0.04 * math.sin(lt * 5), num='?')
        text_c(d, CX, 1080, 'NAVBAHOR', F(84), fill=(120, 235, 160), stroke=7)
        text_c(d, CX, 1180, 'NEGA YUTQAZDI?', f, fill=YEL, stroke=8)
        if lt > 0.9:
            q = ease((lt - 0.9) / 0.3)
            fs = F(46, 'xb'); tw = fs.getlength('JAVOB — OXIRIDA') + 50
            d.rounded_rectangle((CX - tw / 2, 600 - 36, CX + tw / 2, 600 + 36), radius=30, fill=(255, 255, 255, int(235 * q)))
            text_c(d, CX, 600, 'JAVOB — OXIRIDA', fs, fill=(0, 0, 0, int(255 * q)))
    # ---- scene 2: O'zbekiston kubogi finali, Navbahor vs Lokomotiv ----
    elif t < S[3]:
        lt = t - S[2]
        fT = fit_font("O'ZBEKISTON KUBOGI", 760, 84)
        text_c(d, CX, 430, "O'ZBEKISTON KUBOGI", fT, fill=WHITE, stroke=6)
        fw = F(64); tw = fw.getlength('FINAL') + 70
        d.rounded_rectangle((CX - tw / 2, 490, CX + tw / 2, 570), radius=20, fill=YEL)
        text_c(d, CX, 530, 'FINAL', fw, fill=BLACK)
        pa = ease(lt / 0.45); pb = ease((lt - (ws(13) - S[2]) + 0.25) / 0.4)
        shirt(d, CX - 210 - (1 - pa) * 600, 830, NAV, NAV2, 1.0)
        text_c(d, CX - 210 - (1 - pa) * 600, 1030, 'NAVBAHOR', F(58), fill=(120, 235, 160), stroke=6)
        if lt > (ws(13) - S[2]) - 0.3:
            shirt(d, CX + 210 + (1 - pb) * 600, 830, LOK, LOK2, 1.0)
            text_c(d, CX + 210 + (1 - pb) * 600, 1030, 'LOKOMOTIV', F(58), fill=(255, 140, 140), stroke=6)
        text_c(d, CX, 840, 'VS', F(int(90 * (1 + 0.08 * math.sin(lt * 8)))), fill=YEL, stroke=7)
        text_c(d, CX, 1130, '10-dekabr · Paxtakor stadioni', F(44, 'xb'), fill=(230, 230, 230), stroke=4)
    # ---- scene 3: 120 daqiqa, 0:0 ----
    elif t < S[4]:
        lt = t - S[3]
        k = ease_io(lt / ((ws(17) + 0.3) - S[3]))
        mins = int(round(120 * k))
        cx, cy, R = CX, 790, 250
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255, 60), width=30)
        if k > 0:
            d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * k, fill=YEL, width=30)
        text_c(d, cx, cy - 10, "%d'" % mins, F(170), fill=WHITE, stroke=6)
        text_c(d, cx, cy + 115, 'DAQIQA', F(48, 'xb'), fill=(220, 220, 220))
        if t >= ws(18) - 0.1:
            q = back((t - ws(18) + 0.1) / 0.3)
            scoreboard(d, CX, 1150, '0', '0', label='GOL YO\'Q', s=0.85 + 0.15 * q)
    # ---- scene 4: penalties, Kozlov 4 saves ----
    elif t < S[5]:
        lt = t - S[4]
        span = S[5] - S[4]
        per = (span - 0.3) / 4
        n = min(4, int(lt // per) + 1)
        sl = (lt % per) / per
        goal(d, CX - 340, 820, CX + 340, 1080)
        save_anim(d, min(1.0, sl * 1.15), CX, 960, [1, -1, 1, -1][n - 1])
        saved = n - 1 + (1 if sl * 1.15 >= 0.42 else 0)
        text_c(d, CX, 430, 'KOZLOV', F(96), fill=WHITE, stroke=8)
        text_c(d, CX, 520, 'LOKOMOTIV DARVOZABONI', F(40, 'xb'), fill=(255, 150, 150), stroke=4)
        # save counter
        for k in range(4):
            x = CX - 225 + k * 150
            on = k < saved
            d.rounded_rectangle((x - 60, 620, x + 60, 740), radius=20, fill=(YEL if on else (255, 255, 255, 40)), outline=(0, 0, 0), width=4)
            text_c(d, x, 680, str(k + 1), F(80), fill=(BLACK if on else (255, 255, 255, 120)))
        text_c(d, CX, 1170, '%d TA SEYV' % saved if saved else 'PENALTILAR', F(80), fill=YEL, stroke=8)
    # ---- scene 5: Hisob 0:2 ----
    elif t < S[6]:
        lt = t - S[5]
        q = back(lt / 0.3)
        scoreboard(d, CX, 820, '0', '2', label='PENALTILAR SERIYASI', s=0.7 + 0.5 * q, flash=max(0, 1 - lt / 0.8))
        text_c(d, CX, 520, 'HISOB', F(100), fill=WHITE, stroke=8)
        text_c(d, CX, 1080, '0:0 (120 daqiqa)', F(54, 'xb'), fill=(220, 220, 220), stroke=4)
    # ---- scene 6: 4-kubok, 9 yildan keyin ----
    elif t < S[7]:
        lt = t - S[6]
        q = back(lt / 0.35)
        trophy(d, CX, 700, 0.9 * q + 0.02 * math.sin(lt * 4))
        text_c(d, CX, 430, '4-KUBOK', F(int(120 * min(1, q) + 1)), fill=YEL, stroke=9)
        # timeline
        tl = ease((t - ws(34) + 0.3) / 0.5)
        ys = 1080
        years = ['2014', '2016', '2017', '2026']
        xs = [CX - 330, CX - 160, CX + 10, CX + 330]
        d.line((xs[0], ys, xs[3], ys), fill=(255, 255, 255, 150), width=6)
        for k, (yr, x) in enumerate(zip(years, xs)):
            on = k < 3 or tl > 0.6
            d.ellipse((x - 16, ys - 16, x + 16, ys + 16), fill=(YEL if (k == 3 and on) else WHITE) if on else (90, 90, 90))
            text_c(d, x, ys + 50, yr, F(46, 'xb'), fill=(YEL if k == 3 else WHITE) if on else (120, 120, 120), stroke=4)
        if tl > 0:
            x0, x1 = xs[2], xs[2] + (xs[3] - xs[2]) * tl
            d.line((x0, ys - 50, x1, ys - 50), fill=YEL, width=8)
            d.line((x0, ys - 66, x0, ys - 34), fill=YEL, width=8)
            if tl > 0.95:
                d.line((xs[3], ys - 66, xs[3], ys - 34), fill=YEL, width=8)
                text_c(d, (xs[2] + xs[3]) / 2, ys - 100, '9 YIL', F(64), fill=YEL, stroke=6)
    # ---- scene 7: Navbahor attacked, Kozlov = devor ----
    elif t < S[8]:
        lt = t - S[7]
        # brick wall
        wy0, wy1 = 640, 860
        for r in range(4):
            y0 = wy0 + r * 55
            off = 0 if r % 2 == 0 else 60
            for c in range(-1, 7):
                x0 = CX - 360 + off + c * 120
                x0c, x1c = max(CX - 360, x0), min(CX + 360, x0 + 114)
                if x1c > x0c:
                    d.rectangle((x0c, y0, x1c, y0 + 49), fill=(176, 70, 50), outline=(60, 20, 15), width=3)
        glove(d, CX, 590, 0.55)
        # green arrows attacking from below
        for k in range(5):
            ph = (lt * 1.1 + k * 0.21) % 1.0
            ax = CX - 300 + k * 150
            ay = 1180 - ph * 290
            d.polygon([(ax, ay - 50), (ax - 38, ay + 10), (ax - 14, ay + 10), (ax - 14, ay + 70), (ax + 14, ay + 70), (ax + 14, ay + 10), (ax + 38, ay + 10)],
                      fill=NAV + (int(255 * (1 - ph * 0.6)),), outline=(10, 60, 30))
        text_c(d, CX, 440, 'KOZLOV = DEVOR', fit_font('KOZLOV = DEVOR', 780, 100), fill=YEL, stroke=8)
        if lt < 2.4:
            text_c(d, CX, 1160, "NAVBAHOR HUJUMI", F(56, 'xb'), fill=(150, 240, 180), stroke=5)
    # ---- scene 8: respect to Navbahor fans ----
    elif t < S[9]:
        lt = t - S[8]
        q = back(lt / 0.35)
        shirt(d, CX, 760, NAV, NAV2, 1.25 * q + 0.03 * math.sin(lt * 4))
        text_c(d, CX, 450, 'NAVBAHOR', F(110), fill=WHITE, stroke=8)
        text_c(d, CX, 545, 'MUXLISLARI', F(64, 'xb'), fill=(160, 245, 190), stroke=6)
        if t >= ws(48) - 0.1:
            q2 = ease((t - ws(48) + 0.1) / 0.3)
            f = fit_font('BOSHINGIZNI BALAND', 800, 84)
            text_c(d, CX, 1040 + (1 - q2) * 40, 'BOSHINGIZNI BALAND', f, fill=(255, 255, 255, int(255 * q2)), stroke=7)
            text_c(d, CX, 1140 + (1 - q2) * 40, 'TUTING!', F(96), fill=YEL + (int(255 * q2),), stroke=8)
    # ---- scene 9: CTA ----
    else:
        lt = t - S[9]
        loop_k = ease((t - (DUR - 0.5)) / 0.5)
        q = back(lt / 0.3)
        shirt(d, CX - 190, 800, NAV, NAV2, 0.75 * q)
        shirt(d, CX + 190, 800, LOK, LOK2, 0.75 * q)
        glove(d, CX, 800, 0.5 * q + 0.03 * math.sin(lt * 6))
        text_c(d, CX, 450, 'QAHRAMON', F(118), fill=YEL, stroke=9)
        text_c(d, CX, 570, 'KIM?', F(118), fill=YEL, stroke=9)
        if t >= ws(56) - 0.1:
            q2 = ease((t - ws(56) + 0.1) / 0.3)
            fs = F(60); tw = fs.getlength('IZOHDA YOZING') + 80
            yb = 1060
            d.rounded_rectangle((CX - tw / 2, yb - 50, CX + tw / 2, yb + 50), radius=40, fill=(255, 255, 255, int(240 * q2)))
            text_c(d, CX, yb, 'IZOHDA YOZING', fs, fill=(0, 0, 0, int(255 * q2)))
            ay = yb + 80 + 14 * math.sin(lt * 10)
            d.polygon([(CX - 36, ay), (CX + 36, ay), (CX, ay + 46)], fill=YEL + (int(255 * q2),))
        if loop_k > 0:
            ov2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(ov2)
            scoreboard(d2, CX, 400, '0', '0', label='120 DAQIQA', s=0.9)
            goal(d2, CX - 330, 1000, CX + 330, 1230)
            save_anim(d2, 0.25 * loop_k, CX, 1110, 1)
            ov = Image.blend(ov, ov2, loop_k)
            d = ImageDraw.Draw(ov)
    draw_captions(d, t)
    img = img.convert('RGBA')
    img.alpha_composite(ov)
    # pattern interrupt: quick white flash at scene starts
    for s0 in S[1:-1]:
        if 0 <= t - s0 < 0.1:
            a = 1 - (t - s0) / 0.1
            img = Image.blend(img, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.25 * a)
    # punch zoom at scene starts
    z = 1.0
    for s0 in S[1:-1]:
        if 0 <= t - s0 < 0.25:
            z = 1 + 0.04 * (1 - (t - s0) / 0.25)
    if t < 0.25: z = 1 + 0.05 * (1 - t / 0.25)
    if z > 1.0001:
        nw, nh = int(W * z), int(H * z)
        img = img.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    return img.convert('RGB')

if __name__ == '__main__':
    if sys.argv[1] == 'prev':
        for s in sys.argv[2].split(','):
            frame(float(s)).save('prev_%s.jpg' % s, quality=85)
        print('DUR', DUR, 'scenes', [round(x, 2) for x in S]); sys.exit()
    out = sys.argv[1]
    n = int(round(DUR * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('done', out, DUR)
