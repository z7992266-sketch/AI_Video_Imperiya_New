"""Taqqos YOQILG'I #3 BENZIN — B-variant cinematic flat-cartoon Short (1080x1920, 30 fps).
Reuses helpers of short_metan_20261222.py / short_propan_20261223.py.
Usage: python3 short_benzin_20261224.py OUTDIR [--preview t1,t2,...]
"""
import math, os, sys, json, random
from multiprocessing import Pool
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import short_metan_20261222 as B  # noqa
from short_metan_20261222 import (W, H, FPS, FB, FI, font, clamp, ease_out, ease_io, back_out, lerp, paste_c, paste_feet,
                                  tsp, grad, NIGHT, snow, sunburst, cached, road_world, push, gauge, check_mark,
                                  draw_stamp, shake_amt, sc_drive, sc_nega, city_strip, fmt_thousands)
from odamcha import draw_odamcha, draw_taxi, draw_face_big  # noqa
import short_propan_20261223 as P  # noqa  (sc_tip icons, clock etc.)

ASSET = os.path.join(os.path.dirname(HERE), 'assets', 'taqqos_20261224_benzin')
DUR = 42.4
WORDS = json.load(open(os.path.join(ASSET, 'words.json')))
INK = (30, 32, 44)
YEL = (255, 214, 10)
RED = (230, 40, 50)
GRN = (34, 197, 94)
FUEL = (255, 170, 40)

# ---------------- subtitle pill ----------------
def build_chunks():
    chunks, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= 3 or w['text'][-1] in '.!?,:':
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
        prev = [c for c in CHUNKS if c[-1]['end'] < t and t - c[-1]['end'] < 0.3]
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
    scale = min(1.0, 940 / bw)
    ov = Image.new('RGBA', (int(bw), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([0, 0, bw - 1, 119], radius=40, fill=(14, 16, 28, 215))
    x = pad
    for w_, wd, ww in zip(ch, widths, words):
        active = w_['start'] - 0.03 <= t <= w_['end'] + 0.05
        d.text((x, 62), ww, font=f, fill=YEL if active else (255, 255, 255), anchor='lm')
        x += wd + sp
    paste_c(img, ov, 540, 1440, scale)

# ---------------- drawings ----------------
def station_bg():
    im = grad(W, H, *NIGHT)
    d = ImageDraw.Draw(im)
    im.alpha_composite(city_strip(W, 520, 7, (36, 46, 100)), (0, 760))
    d.rectangle([0, 1280, W, H], fill=(232, 238, 248))
    d.rectangle([0, 1430, W, 1700], fill=(62, 66, 80))
    d.rectangle([60, 560, 1020, 660], fill=(200, 60, 40))
    d.rectangle([60, 640, 1020, 660], fill=(150, 40, 30))
    d.rectangle([130, 660, 160, 1300], fill=(200, 205, 215))
    d.rectangle([920, 660, 950, 1300], fill=(200, 205, 215))
    d.text((540, 610), "BENZIN", font=font(FB, 92), fill=(255, 255, 255), anchor='mm')
    return im

def pump(sz=420, col=(200, 60, 40), label="AI-92"):
    s = 2; Wp, Hp = int(sz * 0.62 * s), int(sz * s)
    im = Image.new('RGBA', (Wp + 120 * s, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = Wp / 10
    d.rounded_rectangle([0, 0, Wp, Hp], radius=u * 1.2, fill=col, outline=INK, width=int(u * 0.3))
    d.rounded_rectangle([u * 1.2, u * 1.2, u * 8.8, u * 5.2], radius=u * 0.6, fill=(20, 28, 40))
    d.text((Wp / 2, u * 3.2), label, font=font(FB, int(u * 2.0)), fill=YEL, anchor='mm')
    d.rounded_rectangle([u * 1.2, Hp - u * 3, u * 8.8, Hp - u * 1.2], radius=u * 0.4, fill=(240, 240, 245))
    # hose + nozzle
    d.line([(Wp - u * 0.5, u * 8), (Wp + 70 * s, u * 9), (Wp + 80 * s, u * 15)], fill=INK, width=int(u * 0.7), joint='curve')
    d.rounded_rectangle([Wp + 40 * s, u * 6.5, Wp + 110 * s, u * 9], radius=u * 0.3, fill=(40, 44, 56))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def drop(sz, col=(70, 160, 255)):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, int(S * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, S * 0.3, S, S * 1.3], fill=col, outline=INK, width=int(S * 0.06))
    d.polygon([(S * 0.12, S * 0.65), (S / 2, 0), (S * 0.88, S * 0.65)], fill=col)
    d.line([(S * 0.12, S * 0.65), (S / 2, S * 0.02), (S * 0.88, S * 0.65)], fill=INK, width=int(S * 0.06))
    d.ellipse([S * 0.25, S * 0.65, S * 0.42, S * 0.85], fill=(255, 255, 255, 170))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def receipt(sz, k=1.0):
    s = 2; Wr, Hr = int(sz * 0.62 * s), int(sz * s)
    im = Image.new('RGBA', (Wr, Hr), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hh = Hr * clamp(k)
    pts = [(0, 0), (Wr, 0), (Wr, hh)]
    for i in range(10, -1, -1):
        pts.append((Wr * i / 10, hh - (14 * s if i % 2 else 0)))
    d.polygon(pts, fill=(252, 252, 246), outline=INK)
    f = font(FB, int(Wr * 0.12)); f2 = font(FI, int(Wr * 0.075))
    if hh > Hr * 0.15:
        d.text((Wr / 2, Hr * 0.08), "CHEK", font=f, fill=INK, anchor='mm')
    rows = ["AI-92 .......... 40 L", "SANA .... 24.12", "SHOXOBCHA ..... #", "JAMI ......... ✓"]
    for i, r in enumerate(rows):
        y = Hr * (0.24 + i * 0.13)
        if y < hh - 20 * s:
            d.text((Wr * 0.08, y), r, font=f2, fill=(70, 74, 90), anchor='lm')
            d.line([(Wr * 0.08, y + Hr * 0.05), (Wr * 0.92, y + Hr * 0.05)], fill=(200, 200, 200), width=3)
    return im.resize((Wr // s, Hr // s), Image.LANCZOS)

def notebook(sz, lt):
    s = 2; Wn, Hn = int(sz * 0.78 * s), int(sz * s)
    im = Image.new('RGBA', (Wn, Hn), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, Wn, Hn], radius=24 * s, fill=(250, 248, 236), outline=INK, width=8 * s // 2)
    for i in range(8):
        y = Hn * (0.18 + i * 0.1)
        d.line([(Wn * 0.08, y), (Wn * 0.92, y)], fill=(170, 200, 240), width=3 * s)
    d.line([(Wn * 0.16, 0), (Wn * 0.16, Hn)], fill=(240, 120, 120), width=3 * s)
    f = font(FB, int(Wn * 0.085))
    rows = ["100 KM = 8 L", "100 KM = 8 L", "100 KM = 10 L ?!"]
    for i, r in enumerate(rows):
        at = 0.25 + i * 0.35
        if lt > at:
            n = int(len(r) * clamp((lt - at) / 0.3))
            d.text((Wn * 0.22, Hn * (0.23 + i * 0.2)), r[:n], font=f, fill=RED if i == 2 else (40, 60, 140), anchor='lm')
    return im.resize((Wn // s, Hn // s), Image.LANCZOS)

def magnifier(sz):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(S * 0.62, S * 0.62), (S * 0.95, S * 0.95)], fill=(90, 60, 40), width=int(S * 0.1))
    d.ellipse([S * 0.05, S * 0.05, S * 0.7, S * 0.7], fill=(200, 230, 255, 120), outline=INK, width=int(S * 0.06))
    return im.resize((sz, sz), Image.LANCZOS)

def shield(sz, label):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, int(S * 1.15)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(S * 0.5, 0), (S, S * 0.18), (S * 0.92, S * 0.75), (S * 0.5, S * 1.12), (S * 0.08, S * 0.75), (0, S * 0.18)]
    d.polygon(pts, fill=(60, 140, 240), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=int(S * 0.04))
    d.text((S / 2, S * 0.52), label, font=font(FB, int(S * 0.2)), fill=(255, 255, 255), anchor='mm', stroke_width=int(S * 0.02), stroke_fill=INK)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

# ---------------- scenes ----------------
def sc_station(t, lt, dur):
    img = push(cached('bstation', station_bg).copy(), 1.0 + 0.06 * ease_io(lt / dur), 540, 1100)
    paste_c(img, cached('pumpL', lambda: pump(300, label="AI-92")), 300, 1150)
    paste_c(img, cached('pumpR', lambda: pump(300, label="AI-92")), 780, 1150)
    x = lerp(-300, 560, ease_out(lt / 0.8))
    paste_c(img, draw_taxi(0.95, -lt * 10 * (1 - clamp(lt / 0.8)), {'mouth': 'smile', 'eyes': 'normal'}), x, 1560)
    snow(img, t, 0.6)
    return img

def sc_kecha_bugun(t, lt, dur):
    """KECHA (top, long road) vs BUGUN (bottom, short)."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img.alpha_composite(grad(W, 960, (40, 90, 170), (90, 150, 230)), (0, 0))
    img.alpha_composite(grad(W, 960, (30, 24, 60), (80, 50, 110)), (0, 960))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 760, W, 900], fill=(70, 74, 88)); d.rectangle([0, 1720, W, 1860], fill=(70, 74, 88))
    for x in range(-((int(lt * 900)) % 200), W, 200):
        d.rectangle([x, 824, x + 110, 836], fill=(250, 250, 250))
        d.rectangle([x, 1784, x + 110, 1796], fill=(250, 250, 250))
    kk = ease_out(lt / 1.2)
    long_w = 860 * kk; short_w = 420 * kk
    d.rounded_rectangle([110, 640, 110 + long_w, 680], radius=20, fill=GRN)
    d.rounded_rectangle([110, 1600, 110 + short_w, 1640], radius=20, fill=RED)
    paste_c(img, draw_taxi(0.55, -lt * 20, {'mouth': 'grin', 'eyes': 'happy'}), 110 + long_w * 0.92, 790)
    paste_c(img, draw_taxi(0.55, -lt * 8, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'o', 'sweat': (lt * 1.3) % 1}), 110 + short_w * 0.92 + 40, 1750)
    paste_c(img, tsp("KECHA", 90), 210, 560, back_out(lt / 0.25))
    paste_c(img, tsp("KO'P", 80, GRN, (255, 255, 255)), 900, 560, back_out((lt - 0.5) / 0.25) if lt > 0.5 else 0)
    paste_c(img, tsp("BUGUN", 120, (255, 190, 190)), 290, 1100, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    d.line([(0, 960), (W, 960)], fill=(255, 255, 255), width=10)
    return img

def sc_oktan(t, lt, dur):
    img = sunburst(W, H, t * 0.6, (60, 110, 220), (45, 90, 200))
    paste_c(img, tsp("HAMMASI", 110), 540, 330, back_out(lt / 0.25))
    paste_c(img, tsp("OKTANDA!", 170, YEL), 540, 480, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    paste_c(img, cached('pumpBig', lambda: pump(560, label="OKTAN")), 640, 1080, lerp(0.7, 1.0, back_out(lt / 0.35)), rot=3 * math.sin(lt * 4))
    od = draw_odamcha(1.0, {'arm_r': 120, 'elbow_r': -10, 'mouth': 'grin', 'eyes': 'normal', 'look': (1, -0.2), 'bob': -8 * abs(math.sin(lt * 7))})
    paste_feet(img, od, 180, 1700)
    return img

def sc_bars(t, lt, dur, part=0):
    img = grad(W, H, (16, 22, 50), (40, 60, 120))
    d = ImageDraw.Draw(img, 'RGBA')
    labs = ["AI-80", "AI-92", "AI-95", "AI-98"]
    cols = [(150, 150, 160), (240, 180, 40), (230, 100, 40), (190, 40, 60)]
    ons = [0.15, 0.45, 1.45, 1.9] if part == 0 else [-1, -1, -1, -1]
    base = 1250
    for i, (lb, col) in enumerate(zip(labs, cols)):
        if lt < ons[i]:
            continue
        k = back_out((lt - ons[i]) / 0.35) if part == 0 else 1.0
        cx = 180 + i * 240
        hgt = (260 + i * 110) * k * (1.0 if part == 0 else 0.68)
        hl = (part == 0 and ((i == 1 and 0.4 < lt < 1.45) or (i == 2 and 1.4 < lt < 2.5)))
        d.rounded_rectangle([cx - 95, base - hgt, cx + 95, base], radius=20, fill=col, outline=(255, 255, 255) if hl else INK, width=12 if hl else 6)
        paste_c(img, tsp(lb, 56), cx, base + 60)
        paste_c(img, tsp(lb[3:], 70, (255, 255, 255), INK), cx, base - hgt + 60)
    if part == 0:
        paste_c(img, tsp("OKTAN SONI", 110, YEL), 540, 340, back_out(lt / 0.25))
    else:
        paste_c(img, tsp("OKTAN SONI", 110, YEL), 540, 340, 1.0)
        # arrow up + shield
        k = ease_out(lt / 0.5)
        pass
        paste_c(img, tsp("PORTLASHGA", 96), 540, 470, back_out((lt - 0.8) / 0.25) if lt > 0.8 else 0)
        paste_c(img, tsp("CHIDAMLILIK", 110, (120, 220, 255)), 540, 590, back_out((lt - 1.2) / 0.25) if lt > 1.2 else 0)
        paste_c(img, tsp("RAQAM KATTA = CHIDAMLIROQ", 54, (255, 255, 255)), 540, 710, back_out((lt - 1.6) / 0.25) if lt > 1.6 else 0)
    return img

def cyl_draw(img, cx, cy, cyc, bad, s=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    pst = cy + 120 * s + 170 * s * math.cos(cyc * 2 * math.pi)
    d.rectangle([cx - 170 * s, cy - 160 * s, cx + 170 * s, cy + 420 * s], fill=(80, 82, 96), outline=INK, width=8)
    d.rectangle([cx - 150 * s, cy - 150 * s, cx + 150 * s, pst], fill=(40, 44, 56))
    fire = (cyc < 0.15) if not bad else (0.72 < cyc or cyc < 0.15)
    if fire:
        r = (120 if bad else 90) * s
        d.ellipse([cx - r, cy - 130 * s, cx + r, cy - 130 * s + r * 1.4], fill=(255, 140, 30, 230))
        d.ellipse([cx - r * 0.5, cy - 110 * s, cx + r * 0.5, cy - 110 * s + r * 0.8], fill=(255, 230, 120, 240))
    d.rectangle([cx - 150 * s, pst, cx + 150 * s, pst + 90 * s], fill=(190, 190, 200), outline=INK, width=6)
    d.line([(cx, pst + 90 * s), (cx, cy + 430 * s)], fill=(150, 150, 160), width=int(26 * s))
    d.rectangle([cx - 16 * s, cy - 200 * s, cx + 16 * s, cy - 150 * s], fill=(230, 230, 230), outline=INK, width=3)
    if cyc < 0.08:
        for i in range(6):
            a = i * math.pi / 3
            d.line([(cx, cy - 150 * s), (cx + math.cos(a) * 40 * s, cy - 150 * s + math.sin(a) * 40 * s)], fill=YEL, width=6)

def sc_knock(t, lt, dur):
    img = grad(W, H, (40, 16, 16), (90, 34, 30))
    cyc = (lt * 1.5) % 1
    cyl_draw(img, 290, 760, cyc, False, 0.85)
    cyl_draw(img, 790, 760, (cyc + 0.15) % 1, True, 0.85)
    paste_c(img, tsp("UCHQUN BILAN", 56, GRN), 290, 1200, back_out(lt / 0.25))
    paste_c(img, tsp("TO'G'RI", 72, GRN), 290, 1280, back_out(lt / 0.25))
    paste_c(img, tsp("KUTMAY YONADI", 56, (255, 120, 120)), 790, 1200, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    paste_c(img, tsp("XATO!", 72, (255, 120, 120)), 790, 1280, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    paste_c(img, tsp("OKTAN PAST BO'LSA", 78, YEL), 540, 320, back_out(lt / 0.25))
    return img

def sc_chirr(t, lt, dur):
    img = sunburst(W, H, t * 0.9)
    face = draw_face_big(1.5, {'eyes': 'wide', 'brows': 'up', 'mouth': 'o', 'sweat': clamp(lt / 1.0)})
    paste_c(img, face, 540 + 8 * math.sin(lt * 60), 1000, lerp(1.3, 1.0, ease_out(lt / 0.3)))
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(5):
        r = 120 + ((lt * 400 + i * 80) % 400)
        d.arc([540 - r - 300, 1000 - r, 540 + r - 300, 1000 + r], 150, 210, fill=(230, 30, 40, 200), width=10)
        d.arc([540 - r + 300, 1000 - r, 540 + r + 300, 1000 + r], -30, 30, fill=(230, 30, 40, 200), width=10)
    paste_c(img, tsp("MOTOR", 120, (255, 255, 255), INK), 540, 330, back_out(lt / 0.25))
    paste_c(img, tsp("CHIRILLAYDI!", 130, (230, 30, 40), (255, 255, 255)), 540, 470, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    return img

def sc_power(t, lt, dur):
    img = grad(W, H, (16, 40, 80), (30, 90, 150))
    paste_c(img, gauge(560, lerp(0.85, 0.3, ease_out((lt - 0.4) / 1.2))), 540, 880)
    paste_c(img, tsp("KUCH ↓", 120, (255, 120, 120)), 300, 360, back_out(lt / 0.25))
    paste_c(img, tsp("SARF ↑", 120, YEL), 780, 560, back_out((lt - 1.6) / 0.25) if lt > 1.6 else 0)
    taxi = draw_taxi(0.75, -lt * 4, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'o', 'sweat': (lt * 1.2) % 1})
    paste_c(img, taxi, 540 - lt * 30, 1250 + 5 * math.sin(lt * 25))
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(4):
        k = ((lt * 1.0 + i * 0.25) % 1.0)
        r = 25 + 60 * k
        x = 160 - 120 * k; y = 1300 - 60 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=(60, 60, 70, int(180 * (1 - k))))
    return img

def sc_water(t, lt, dur):
    img = grad(W, H, (30, 26, 60), (70, 50, 100))
    d = ImageDraw.Draw(img, 'RGBA')
    # tank cutaway
    d.rounded_rectangle([180, 720, 900, 1300], radius=60, fill=(235, 238, 245), outline=INK, width=10)
    lvl = 900
    d.rounded_rectangle([200, lvl, 880, 1280], radius=44, fill=FUEL)
    for j in range(30):
        x = 200 + j * 680 / 29
        d.ellipse([x - 8, lvl - 8 + 6 * math.sin(j / 2 + t * 6), x + 8, lvl + 8 + 6 * math.sin(j / 2 + t * 6)], fill=FUEL)
    # drops falling and sinking to bottom (water heavier)
    for i in range(6):
        at = 0.15 + i * 0.2
        if lt < at:
            continue
        k = clamp((lt - at) / 0.9)
        x = 320 + i * 90
        y = lerp(560, 1230 - (i % 2) * 20, ease_io(k))
        paste_c(img, cached('drop', lambda: drop(70)), x, y, 1.0)
    paste_c(img, tsp("SUV", 130, (120, 200, 255)), 260, 380, back_out(lt / 0.25))
    paste_c(img, tsp("+ BENZIN", 110, FUEL), 640, 380, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    paste_c(img, tsp("SIFAT ↓", 120, (255, 120, 120)), 540, 540, back_out((lt - 1.3) / 0.25) if lt > 1.3 else 0)
    return img

def sc_inspect(t, lt, dur, part=0):
    img = grad(W, H, (14, 34, 46), (30, 70, 90))
    paste_c(img, tsp("NOYABR 2026", 96, YEL), 540, 320, 1.0 if part else back_out(lt / 0.25))
    cols, rows = 10, 5
    x0, y0, gap = 120, 620, 94
    for i in range(50):
        r_, c_ = divmod(i, cols)
        at = 0.1 + i * 0.022 if part == 0 else -1
        if lt < at:
            continue
        k = back_out((lt - at) / 0.2) if part == 0 else 1.0
        bad = i in (3, 11, 17, 22, 28, 34, 39, 41, 47)
        col = (200, 210, 225)
        if part == 1:
            col = RED if bad and lt > 0.2 + (i % 9) * 0.05 else (90, 200, 130)
        paste_c(img, cached(('pmini', col), lambda c=col: pump(110, col=c, label="")), x0 + c_ * gap, y0 + r_ * 130, k)
    if part == 0:
        v = int(round(50 * ease_out((lt - 0.1) / 1.2)))
        paste_c(img, tsp(f"{v} TA SHOXOBCHA", 92), 540, 450, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
        mx = 200 + 700 * clamp(lt / dur)
        paste_c(img, magnifier(260), mx, 900 + 80 * math.sin(lt * 4))
        paste_c(img, tsp("TEKSHIRILDI", 80, (120, 220, 255)), 540, 1330, back_out((lt - 1.2) / 0.25) if lt > 1.2 else 0)
    else:
        v = int(round(9 * ease_out((lt - 0.2) / 0.6)))
        paste_c(img, tsp(f"{v} TASIDA", 150, RED, (255, 255, 255)), 540, 460, back_out(lt / 0.25))
        paste_c(img, tsp("TALABGA JAVOB BERMAGAN", 62), 540, 1270, back_out((lt - 0.5) / 0.25) if lt > 0.5 else 0)
        paste_c(img, tsp("65 700 L SOTUVGA CHIQMADI", 52, YEL), 540, 1545, back_out((lt - 1.1) / 0.25) if lt > 1.1 else 0)
        paste_c(img, tsp("Manba: O'zenergoinspeksiya / anhor.uz, daryo.uz", 30, (220, 220, 230), fpath=FI), 540, 1335, 1.0 if lt > 1.1 else 0)
    return img

def sc_price(t, lt, dur, part=0):
    img = cached('bstation', station_bg).copy()
    img = push(img, 1.12 + 0.05 * ease_io(lt / dur), 540, 900)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(0, 0, 0, 90))
    paste_c(img, tsp("NARX HAM", 110), 540, 320, back_out(lt / 0.25) if part == 0 else 1.0)
    paste_c(img, tsp("HAR XIL", 150, YEL), 540, 460, back_out((lt - 0.2) / 0.25) if (part == 0 and lt > 0.2) else (1.0 if part else 0))
    # price boards
    boards = [(250, 900, 12500), (540, 980, 13500), (830, 900, 14800)]
    for i, (bx, by, val) in enumerate(boards):
        at = 0.3 + i * 0.25 if part == 0 else -1
        if lt < at:
            continue
        k = back_out((lt - at) / 0.25) if part == 0 else 1.0
        bw, bh = 250, 260
        bd = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
        dd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=22, fill=(16, 20, 32), outline=(255, 255, 255), width=6)
        dd.text((bw / 2, 52), "AI-92", font=font(FB, 54), fill=(255, 255, 255), anchor='mm')
        shown = val if part == 0 else int(lerp(12000, val, ease_out(lt / 0.8)) // 100 * 100)
        dd.text((bw / 2, 150), fmt_thousands(shown), font=font(FB, 64), fill=YEL, anchor='mm')
        dd.text((bw / 2, 215), "so'm / L", font=font(FI, 34), fill=(200, 200, 210), anchor='mm')
        paste_c(img, bd, bx, by + 8 * math.sin(lt * 3 + i), k)
    if part == 1:
        paste_c(img, tsp("TOSHKENT, 21.12.2026", 60, (255, 255, 255)), 540, 1200, back_out(lt / 0.25))
        paste_c(img, tsp("12 500 – 14 800 SO'M", 84, YEL), 540, 1300, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
        paste_c(img, tsp("Manba: kursiv.media, goldenpages.uz", 30, (220, 220, 230), fpath=FI), 540, 1530, 1.0)
    return img

def sc_maslahat(t, lt, dur):
    img = sunburst(W, H, t * 0.6, (255, 214, 10), (255, 190, 0))
    od = draw_odamcha(1.6, {'arm_r': 165, 'elbow_r': -10, 'mouth': 'grin', 'eyes': 'happy', 'bob': -12 * abs(math.sin(lt * 8))})
    paste_feet(img, od, 540, 1740)
    paste_c(img, tsp("3 TA MASLAHAT", 104, (255, 255, 255), INK), 540, 420, back_out(lt / 0.25))
    for i in range(3):
        at = 0.15 + i * 0.2
        if lt > at:
            paste_c(img, tsp(str(i + 1), 120, (230, 30, 40), (255, 255, 255)), [220, 860, 860][i], [800, 760, 1040][i], back_out((lt - at) / 0.2))
    return img

def sc_tip(t, lt, dur, n=1):
    img = grad(W, H, (20, 50, 110), (50, 100, 180))
    paste_c(img, tsp(f"{n}", 160, YEL), 140, 330, back_out(lt / 0.2))
    if n == 1:
        paste_c(img, tsp("CHEKNI OLING", 90), 560, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, receipt(720, ease_out(lt / 0.8)), 540, 900, 1.0, rot=-4 + 3 * math.sin(lt * 3))
        sub = "DALIL — CHEKDA"
    elif n == 2:
        paste_c(img, tsp("ISHONCHLI JOY", 90), 560, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, cached('pumpT', lambda: pump(520, col=(40, 150, 90), label="AI-92")), 560, 930, back_out(lt / 0.3))
        sub = "BITTA JOYDA QUYING"
    else:
        paste_c(img, tsp("SARFNI YOZING", 90), 560, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, notebook(720, lt), 540, 930, back_out(lt / 0.3), rot=3)
        sub = "FARQNI DARROV KO'RASIZ"
    if lt > 0.6:
        paste_c(img, check_mark(130, clamp((lt - 0.6) / 0.3)), 940, 1120, back_out((lt - 0.6) / 0.2))
    paste_c(img, tsp(sub, 70, YEL), 540, 1300, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    return img

def sc_end(t, lt, dur, part=0):
    img = cached('road', road_world).crop((1400, 0, 1400 + W, H)).copy()
    snow(img, t, 0.7)
    paste_c(img, draw_taxi(1.1, -lt * 6, {'mouth': 'grin', 'eyes': 'happy'}), 600, 1700)
    od = draw_odamcha(1.0, {'arm_r': 150 + 20 * math.sin(lt * 12), 'elbow_r': -20, 'mouth': 'grin', 'eyes': 'normal'})
    paste_feet(img, od, 150, 1600)
    d = ImageDraw.Draw(img)
    if part == 1:
        paste_c(img, tsp("SIZDA QANDAY?", 124, YEL), 540, 470, back_out(lt / 0.25))
        if lt > 0.9:
            paste_c(img, tsp("IZOHDA YOZING", 92), 540, 620, back_out((lt - 0.9) / 0.25))
            ay = 720 + 20 * math.sin((lt - 0.9) * 9)
            d.polygon([(500, ay), (580, ay), (580, ay + 50), (620, ay + 50), (540, ay + 120), (460, ay + 50), (500, ay + 50)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    else:
        paste_c(img, tsp("TO'LIQ VIDEO", 120, YEL), 540, 560, back_out(lt / 0.25))
        paste_c(img, tsp("KANALDA", 100), 540, 700, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
        ay = 360 - 20 * abs(math.sin(lt * 6))
        d.polygon([(500, ay + 120), (580, ay + 120), (580, ay + 70), (620, ay + 70), (540, ay), (460, ay + 70), (500, ay + 70)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    return img

SCENES = [
    (0.00, 1.25, sc_drive, {}),
    (1.25, 2.20, sc_station, {}),
    (2.20, 4.36, sc_kecha_bugun, {}),
    (4.36, 5.10, sc_nega, {}),
    (5.10, 6.70, sc_oktan, {}),
    (6.70, 9.25, sc_bars, {'part': 0}),
    (9.25, 11.95, sc_bars, {'part': 1}),
    (11.95, 14.50, sc_knock, {}),
    (14.50, 16.70, sc_chirr, {}),
    (16.70, 19.62, sc_power, {}),
    (19.62, 21.98, sc_water, {}),
    (21.98, 24.43, sc_inspect, {'part': 0}),
    (24.43, 27.40, sc_inspect, {'part': 1}),
    (27.40, 29.30, sc_price, {'part': 0}),
    (29.30, 33.08, sc_price, {'part': 1}),
    (33.08, 34.02, sc_maslahat, {}),
    (34.02, 35.07, sc_tip, {'n': 1}),
    (35.07, 36.68, sc_tip, {'n': 2}),
    (36.68, 38.17, sc_tip, {'n': 3}),
    (38.17, 39.65, sc_end, {'part': 0}),
    (39.65, DUR, sc_end, {'part': 1}),
]
STAMPS = [(3.62, 'KAM!', 540, 1250), (15.60, 'CHIRR!', 540, 1250), (25.10, 'SIFATSIZ!', 540, 1100), (31.0, 'HAR XIL!', 540, 640)]
HOOK_T1 = 4.36

def frame_at(t):
    for (t0, t1, fn, kw) in SCENES:
        if t0 <= t < t1 or (t >= t1 and (t0, t1) == SCENES[-1][:2]):
            img = fn(t, t - t0, t1 - t0, **kw)
            break
    img = img.convert('RGBA')
    if t < HOOK_T1:
        k = clamp(t / 0.22)
        sc = lerp(0.62, 1.0, back_out(k))
        wob = 1 + 0.02 * math.sin(t * 6)
        paste_c(img, tsp("BITTA ZAPRAVKA —", 84, (255, 255, 255)), 540, 330, sc * wob)
        paste_c(img, tsp("IKKI XIL BENZIN?!", 108, YEL), 540, 460, sc * wob)
    sh = (0, 0)
    for (ts, word, cx, cy) in STAMPS:
        if ts <= t <= ts + 0.72:
            draw_stamp(img, word, t, ts, cx, cy)
        a = shake_amt(t, ts)
        sh = (sh[0] + a[0], sh[1] + a[1])
    subtitle(img, t)
    if sh != (0, 0):
        img = img.transform((W, H), Image.AFFINE, (1, 0, -sh[0], 0, 1, -sh[1]), resample=Image.BILINEAR)
    for (t0, _, _, _) in SCENES[1:]:
        dt = t - t0
        if 0 <= dt < 0.12:
            img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - dt / 0.12) * 0.9))))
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
    jobs = [(i, min(n, i + 40), outdir) for i in range(0, n, 40)]
    with Pool(int(os.environ.get('NPROC', '2'))) as p:
        done = sum(p.map(render_range, jobs))
    print('frames', done)
