"""Taqqos ILMOQ (hook) Short #2 — "Turkiyaga 52 mln sayyoh — O'zbekistonga-chi?" -> long ZUWA8y1bNYM (1080x1920, 30 fps).
B-variant fast flat cartoon with AKMAL (akmal_tik sprite), pastel + ink, white-flash cuts, stamps with shake,
rolling counters, flag-free mini map with moving plane arrows, code-drawn icons (plane, suitcase, dollar, trophy).
Usage: python3 short_ilmoq_20261226_turkiya.py OUTDIR [--preview t1,t2,...]
"""
import math, os, sys, json, random
from multiprocessing import Pool
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from short_metan_20261222 import (W, H, FPS, FB, FI, font, clamp, ease_out, ease_io, back_out, lerp, paste_c,
                                  tsp, grad, sunburst, cached, draw_stamp, shake_amt, check_mark)
from akmal_tik import place_akmal

ASSET = os.path.join(os.path.dirname(HERE), 'assets', 'taqqos_20261226_ilmoq2')
WORDS = [w for w in json.load(open(os.path.join(ASSET, 'words.json'))) if w['text'].strip() not in ('—', '-')]
DUR = 30.5
INK = (40, 44, 66)
YEL = (255, 214, 10)
RED = (230, 40, 50)
GRN = (60, 170, 90)
BLU = (60, 140, 230)
P_BLUE = ((206, 226, 255), (238, 246, 255))
P_PEACH = ((255, 222, 200), (255, 243, 232))
P_MINT = ((200, 240, 222), (238, 252, 245))
P_LILAC = ((226, 214, 255), (246, 240, 255))
P_SEA = ((178, 220, 246), (226, 244, 255))
P_SKY = ((150, 205, 250), (225, 242, 255))


# ---------------- subtitles ----------------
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
    if t >= 27.2:
        return
    ch = None
    for c in CHUNKS:
        if c[0]['start'] - 0.05 <= t <= c[-1]['end'] + 0.12:
            ch = c
    if ch is None:
        prev = [c for c in CHUNKS if c[-1]['end'] < t and t - c[-1]['end'] < 0.35]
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
    scale = min(1.0, 900 / bw)
    ov = Image.new('RGBA', (int(bw), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([0, 0, bw - 1, 119], radius=40, fill=(20, 22, 38, 220))
    x = pad
    for w_, wd, ww in zip(ch, widths, words):
        active = w_['start'] - 0.03 <= t <= w_['end'] + 0.05
        d.text((x, 62), ww, font=f, fill=YEL if active else (255, 255, 255), anchor='lm')
        x += wd + sp
    paste_c(img, ov, 540, 1450, scale)


# ---------------- backgrounds ----------------
def bg(pal, t, seed=1):
    img = cached(('g', pal), lambda: grad(W, H, *pal)).copy()
    d = ImageDraw.Draw(img, 'RGBA')
    r = random.Random(seed)
    for i in range(16):
        x = (r.random() * W + 40 * t * (1 + i % 3)) % (W + 200) - 100
        y = r.random() * H + 30 * math.sin(t * 1.3 + i)
        rr = r.uniform(30, 90)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 70))
    return img


def floor(img, y=1240, col=(250, 232, 205)):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, W, H], fill=col)
    d.line([(0, y), (W, y)], fill=INK, width=6)


def clouds(img, t, seed=3, speed=120):
    d = ImageDraw.Draw(img)
    r = random.Random(seed)
    for i in range(6):
        x = (r.random() * 1400 - speed * t * (0.6 + 0.4 * (i % 3))) % 1500 - 220
        y = 380 + r.random() * 900
        s = r.uniform(0.7, 1.3)
        for dx, dy, rr in [(0, 0, 60), (55, -20, 70), (115, 0, 55), (60, 20, 60)]:
            d.ellipse([x + dx * s - rr * s, y + dy * s - rr * s, x + dx * s + rr * s, y + dy * s + rr * s],
                      fill=(255, 255, 255), outline=None)


# ---------------- icons (all code-drawn) ----------------
def icon_plane(sz=520, col=(250, 250, 255)):
    w, h = sz, int(sz * 0.62)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = h * 0.5
    # wings
    wing = [(w * 0.42, cy), (w * 0.62, cy), (w * 0.36, h * 0.02), (w * 0.28, h * 0.02)]
    d.polygon(wing, fill=(200, 214, 236), outline=INK); d.line(wing + [wing[0]], fill=INK, width=7)
    wing2 = [(w * 0.42, cy), (w * 0.62, cy), (w * 0.36, h * 0.98), (w * 0.28, h * 0.98)]
    d.polygon(wing2, fill=(200, 214, 236), outline=INK); d.line(wing2 + [wing2[0]], fill=INK, width=7)
    # tail
    tail = [(w * 0.06, cy), (w * 0.16, cy), (w * 0.08, h * 0.12), (w * 0.02, h * 0.12)]
    d.polygon(tail, fill=RED, outline=INK); d.line(tail + [tail[0]], fill=INK, width=7)
    # body
    d.rounded_rectangle([w * 0.03, cy - h * 0.11, w * 0.97, cy + h * 0.11], radius=int(h * 0.11), fill=col, outline=INK, width=8)
    for k in range(7):
        x = w * (0.3 + k * 0.08)
        d.ellipse([x - 9, cy - 22, x + 9, cy - 4], fill=(110, 170, 230), outline=INK, width=3)
    d.rectangle([w * 0.03 + 30, cy + 8, w * 0.95, cy + 18], fill=RED)
    return im


def icon_suitcase(sz=220, col=(240, 120, 70)):
    w, h = sz, int(sz * 1.1)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([w * 0.32, 0, w * 0.68, h * 0.22], radius=18, outline=INK, width=10)
    d.rounded_rectangle([8, h * 0.16, w - 8, h - 30], radius=30, fill=col, outline=INK, width=9)
    for x in (w * 0.33, w * 0.67):
        d.line([(x, h * 0.18), (x, h - 34)], fill=INK, width=6)
    for x in (w * 0.22, w * 0.78):
        d.ellipse([x - 18, h - 40, x + 18, h - 4], fill=(60, 60, 70), outline=INK, width=4)
    d.rounded_rectangle([w * 0.55, h * 0.3, w * 0.85, h * 0.45], radius=8, fill=(255, 255, 255), outline=INK, width=4)
    return im


def icon_bill(sz=300):
    w, h = sz, int(sz * 0.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=16, fill=(160, 220, 160), outline=INK, width=8)
    d.ellipse([w / 2 - h * 0.3, h * 0.2, w / 2 + h * 0.3, h * 0.8], fill=(210, 245, 210), outline=INK, width=5)
    d.text((w / 2, h / 2 + 2), "$", font=font(FB, int(h * 0.5)), fill=(40, 120, 60), anchor='mm')
    return im


def icon_trophy(sz=420):
    w, h = sz, int(sz * 1.15)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gold = (255, 200, 40)
    for side in (-1, 1):
        cx = w / 2 + side * w * 0.36
        d.arc([cx - w * 0.16, h * 0.1, cx + w * 0.16, h * 0.42], 0, 360, fill=INK, width=14)
        d.arc([cx - w * 0.16, h * 0.1, cx + w * 0.16, h * 0.42], 0, 360, fill=gold, width=7)
    d.pieslice([w * 0.18, -h * 0.25, w * 0.82, h * 0.6], 0, 180, fill=gold, outline=INK, width=10)
    d.rectangle([w * 0.44, h * 0.58, w * 0.56, h * 0.78], fill=gold, outline=INK, width=8)
    d.rounded_rectangle([w * 0.26, h * 0.76, w * 0.74, h * 0.96], radius=12, fill=(150, 100, 60), outline=INK, width=9)
    d.text((w / 2, h * 0.2), "1", font=font(FB, int(sz * 0.26)), fill=(255, 255, 255), anchor='mm')
    return im


def icon_dome(sz=520):
    """Generic blue-dome silhouette (not a specific building)."""
    w, h = sz, int(sz * 1.0)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sand = (240, 214, 160)
    d.rectangle([w * 0.18, h * 0.5, w * 0.82, h * 0.98], fill=sand, outline=INK, width=9)
    d.ellipse([w * 0.24, h * 0.18, w * 0.76, h * 0.66], fill=(60, 170, 200), outline=INK, width=9)
    d.rectangle([w * 0.24, h * 0.5, w * 0.76, h * 0.56], fill=sand, outline=INK, width=6)
    for k in range(5):
        x = w * (0.3 + k * 0.1)
        d.arc([x - 22, h * 0.22, x + 22, h * 0.6], 260, 280, fill=(30, 110, 150), width=5)
    d.rounded_rectangle([w * 0.42, h * 0.72, w * 0.58, h * 0.98], radius=40, fill=(60, 170, 200), outline=INK, width=7)
    for x in (w * 0.06, w * 0.86):
        d.rectangle([x, h * 0.3, x + w * 0.08, h * 0.98], fill=sand, outline=INK, width=7)
        d.rectangle([x - 6, h * 0.26, x + w * 0.08 + 6, h * 0.32], fill=(60, 170, 200), outline=INK, width=6)
    return im


def board(lines, w=900, h=420):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=30, fill=(30, 34, 52), outline=INK, width=10)
    d.rectangle([30, 30, w - 30, 110], fill=(255, 190, 40))
    d.text((w / 2, 70), "KELISH / ARRIVALS", font=font(FB, 56), fill=INK, anchor='mm')
    return im


def mini_map():
    """Flag-free stylised region: Black Sea, Turkey, Caspian, Uzbekistan."""
    w, h = 1080, 900
    im = Image.new('RGBA', (w, h), (178, 220, 246, 255)); d = ImageDraw.Draw(im)
    land = (246, 232, 196)
    d.rectangle([0, 0, w, h], fill=land)
    def blob(pts, fill, wd=7):
        d.polygon(pts, fill=fill); d.line(pts + [pts[0]], fill=INK, width=wd)
    sea = (178, 220, 246)
    blob([(60, 250), (170, 190), (330, 200), (410, 250), (380, 330), (240, 350), (110, 330)], sea)          # Black Sea
    blob([(560, 160), (620, 150), (650, 260), (640, 400), (600, 520), (560, 480), (540, 330)], sea)          # Caspian
    blob([(0, 660), (300, 640), (470, 700), (520, 900), (0, 900)], sea)                                      # Mediterranean
    tr = [(30, 420), (140, 380), (300, 375), (440, 360), (500, 420), (480, 520), (380, 560), (230, 560), (120, 600), (40, 560)]
    blob(tr, (255, 205, 170), 8)
    uz = [(700, 260), (800, 230), (880, 300), (960, 330), (1010, 400), (930, 430), (860, 470), (800, 430), (720, 380), (690, 320)]
    blob(uz, (190, 230, 200), 8)
    d.text((265, 470), "TURKIYA", font=font(FB, 58), fill=INK, anchor='mm')
    d.text((850, 520), "O'ZBEKISTON", font=font(FB, 44), fill=INK, anchor='mm')
    return im


TR_C = (265, 465)
UZ_C = (850, 360)


# ---------------- scenes ----------------
def sc_hook(t, lt, dur):
    img = cached(('g', P_SKY), lambda: grad(W, H, *P_SKY)).copy()
    clouds(img, t, 3, 260)
    d = ImageDraw.Draw(img)
    px = lerp(120, 1300, lt / 1.8)
    py = 1000 - 120 * lt
    for k in range(5):  # speed lines
        d.line([(px - 520 - k * 40, py - 60 + k * 30), (px - 300 - k * 30, py - 60 + k * 30)], fill=(255, 255, 255), width=10)
    paste_c(img, cached('plane', lambda: icon_plane(560)), px, py, 1.0, rot=8)
    floor(img, 1300, (236, 226, 206))
    for i in range(4):
        at = 0.2 + 0.25 * i
        if lt > at:
            col = [(240, 120, 70), (90, 160, 230), (250, 190, 30), (150, 110, 220)][i]
            paste_c(img, cached(('suit', col), lambda col=col: icon_suitcase(200, col)), 160 + i * 250, 1230,
                    back_out((lt - at) / 0.25), rot=(-1) ** i * 6)
    return img


def sc_map(t, lt, dur, target='tr'):
    img = bg(P_SEA, t, 6)
    m = cached('map', mini_map)
    view = m.copy(); d = ImageDraw.Draw(view)
    tgt = TR_C if target == 'tr' else UZ_C
    rnd = random.Random(5 if target == 'tr' else 9)
    starts = [(rnd.choice([-80, 1160]), rnd.uniform(-60, 960)) for _ in range(10 if target == 'tr' else 4)]
    for i, (sx, sy) in enumerate(starts):
        k = clamp((lt - i * 0.08) / 0.9)
        if k <= 0:
            continue
        n = 18
        for j in range(int(n * k)):
            u0, u1 = j / n, (j + 0.5) / n
            p0 = (lerp(sx, tgt[0], u0), lerp(sy, tgt[1], u0) - 120 * math.sin(math.pi * u0))
            p1 = (lerp(sx, tgt[0], u1), lerp(sy, tgt[1], u1) - 120 * math.sin(math.pi * u1))
            d.line([p0, p1], fill=RED if target == 'tr' else GRN, width=8)
        ex = lerp(sx, tgt[0], k); ey = lerp(sy, tgt[1], k) - 120 * math.sin(math.pi * k)
        d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=(255, 255, 255), outline=INK, width=5)
    z = (0.8 if target == 'tr' else 1.0) + 0.08 * lt
    top = 600 if target == 'tr' else 420
    vv = view.resize((int(1080 * z), int(900 * z)), Image.BILINEAR)
    x0, y0 = int(540 - 540 * z), top
    img.alpha_composite(vv, (x0, y0))
    ImageDraw.Draw(img).rectangle([max(0, x0), y0, min(W, x0 + vv.width), y0 + vv.height], outline=INK, width=10)
    if target == 'uz' and lt > 0.5:
        paste_c(img, tsp("O'ZBEKISTON", 110, YEL), 540, 1240, back_out((lt - 0.5) / 0.25))
    return img


def sc_chi(t, lt, dur):
    img = sunburst(W, H, t * 0.8, (255, 236, 160), (255, 214, 110))
    floor(img, 1300, (250, 232, 205))
    place_akmal(img, 540, 1560, 1.0, 'think', talk=abs(math.sin(lt * 13)) if lt < 1.0 else 0, arm='shrug', blink=(int(t * 10) % 29 == 5))
    q = tsp("?", 220, RED, (255, 255, 255))
    for i, (x, y) in enumerate([(220, 760), (860, 720), (900, 1060)]):
        if lt > 0.1 * i:
            paste_c(img, q, x, y + 12 * math.sin(lt * 7 + i), back_out((lt - 0.1 * i) / 0.2), rot=(-1) ** i * 14)
    paste_c(img, tsp("O'ZBEKISTONGA-CHI?", 100, (255, 255, 255)), 540, 380, back_out(lt / 0.25))
    return img


def calendar(sz, top, big):
    w, h = sz, int(sz * 1.05)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, w - 10, h - 10], radius=40, fill=(255, 255, 255), outline=INK, width=10)
    d.rounded_rectangle([10, 30, w - 10, 190], radius=40, fill=RED, outline=INK, width=10)
    d.rectangle([14, 140, w - 14, 186], fill=RED)
    d.text((w / 2, 112), top, font=font(FB, 80), fill=(255, 255, 255), anchor='mm')
    d.text((w / 2, (190 + h) / 2), big, font=font(FB, int(sz * 0.3)), fill=INK, anchor='mm')
    for x in (w * 0.3, w * 0.7):
        d.rounded_rectangle([x - 16, 0, x + 16, 70], radius=12, fill=(200, 200, 210), outline=INK, width=6)
    return im


def sc_year(t, lt, dur):
    img = bg(P_LILAC, t, 4); floor(img, 1280)
    k = ease_out(lt / 0.9)
    yr = int(round(lerp(2019, 2025, k)))
    paste_c(img, calendar(560, "YIL", str(yr)), 620, 840, back_out(lt / 0.3), rot=-5 + 3 * math.sin(lt * 4))
    place_akmal(img, 190, 1560, 0.72, 'n', talk=abs(math.sin(lt * 13)), arm='point')
    paste_c(img, tsp("TURKIYA", 130, YEL), 600, 360, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
    return img


def fmt_m(n):
    return f"{n:,}".replace(',', ' ')


def sc_count_tr(t, lt, dur):
    img = bg(P_PEACH, t, 7); floor(img, 1180, (226, 200, 160))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1080, W, 1180], fill=(120, 124, 140), outline=INK, width=6)
    for i in range(12):
        x = (i * 110 + lt * 300) % (W + 110) - 55
        d.ellipse([x - 22, 1108, x + 22, 1152], fill=(200, 200, 210), outline=INK, width=4)
    cols = [(240, 120, 70), (90, 160, 230), (250, 190, 30), (150, 110, 220), (90, 190, 140)]
    for i in range(6):
        x = ((i * 260 + lt * 300) % 1560) - 240
        col = cols[i % 5]
        paste_c(img, cached(('suit', col), lambda col=col: icon_suitcase(170, col)), x, 990, 1.0)
    k = ease_out(lt / 1.9)
    n = int(round(52_800_000 * k / 100_000)) * 100_000
    paste_c(img, tsp(fmt_m(n), 150, YEL), 540, 640, 1.0 + 0.04 * math.sin(lt * 12) * (1 - k))
    paste_c(img, tsp("SAYYOH", 110, (255, 255, 255)), 540, 800, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    paste_c(img, tsp("TURKIYAGA", 100, (255, 255, 255)), 540, 380, back_out(lt / 0.25))
    return img


def person(d, x, y, s, col):
    d.ellipse([x - 16 * s, y - 70 * s, x + 16 * s, y - 38 * s], fill=(240, 200, 160), outline=INK, width=3)
    d.rounded_rectangle([x - 22 * s, y - 38 * s, x + 22 * s, y + 20 * s], radius=int(10 * s), fill=col, outline=INK, width=3)


def sc_xorijlik(t, lt, dur):
    img = bg(P_MINT, t, 8); floor(img, 1200, (236, 226, 206))
    b = cached('board', lambda: board([]))
    paste_c(img, b, 540, 620, back_out(lt / 0.3))
    d = ImageDraw.Draw(img)
    rows = ["XORIJLIK SAYYOH", "  52,8 MLN  ✓"]
    f = font(FB, 64)
    for i, r in enumerate(["XORIJLIK SAYYOH", "2025: 52,8 MLN"]):
        if lt > 0.3 + 0.35 * i:
            n = int(len(r) * clamp((lt - 0.3 - 0.35 * i) / 0.4))
            d.text((540, 600 + i * 110), r[:n], font=f, fill=(255, 230, 120), anchor='mm')
    rnd = random.Random(4)
    cols = [(240, 120, 70), (90, 160, 230), (250, 190, 30), (150, 110, 220), (90, 190, 140), (230, 90, 130)]
    for i in range(14):
        x = (rnd.uniform(-200, 1100) + lt * rnd.uniform(140, 260)) % 1300 - 110
        y = 1150 + rnd.uniform(0, 50) + 6 * abs(math.sin(lt * 9 + i))
        person(d, x, y, 1.4, cols[i % 6])
    return img


def sc_compare(t, lt, dur):
    img = bg(P_BLUE, t, 10)
    d = ImageDraw.Draw(img)
    base = 1250
    maxh = 700
    vals = [(52.8, "52,8 MLN", "SAYYOH (TR)", RED), (39.5, "39,5 MLN", "O'ZB. AHOLISI", GRN)]
    for i, (v, lab, cap, col) in enumerate(vals):
        k = ease_out((lt - 0.15 - 0.3 * i) / 0.9)
        if k <= 0:
            continue
        hh = maxh * v / 52.8 * k
        x0 = 170 + i * 440
        d.rounded_rectangle([x0, base - hh, x0 + 300, base], radius=24, fill=col, outline=INK, width=9)
        paste_c(img, tsp(lab, 76, (255, 255, 255)), x0 + 150, base - hh - 60, 1.0)
        paste_c(img, tsp(cap, 52, YEL), x0 + 150, base + 60, 1.0)
    d.line([(100, base), (980, base)], fill=INK, width=8)
    paste_c(img, tsp("KO'PROQ!", 110, YEL), 540, 330, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    return img


def sc_money(t, lt, dur, part=0):
    img = bg(P_MINT if part == 0 else P_PEACH, t, 11 + part)
    if part == 0:
        rnd = random.Random(12)
        for i in range(18):
            x = rnd.uniform(40, 1040)
            y = (rnd.uniform(-600, 0) + lt * rnd.uniform(500, 800)) % 1500 + 250
            paste_c(img, cached('bill', lambda: icon_bill(240)), x, y, 1.0, rot=25 * math.sin(lt * 3 + i))
        paste_c(img, tsp("FAQAT TURIZMDAN", 100, (255, 255, 255)), 540, 380, back_out(lt / 0.25))
    else:
        floor(img, 1280)
        k = ease_out(lt / 1.4)
        stack = int(14 * k)
        for i in range(stack):
            paste_c(img, cached('bill', lambda: icon_bill(300)), 760, 1230 - i * 34, 1.0)
        n = int(round(65 * k))
        paste_c(img, tsp(f"${n} MLRD", 170, YEL), 540, 640, 1.0 + 0.04 * math.sin(lt * 12) * (1 - k))
        paste_c(img, tsp("BIR YILDA", 100, (255, 255, 255)), 540, 400, back_out(lt / 0.25))
        place_akmal(img, 250, 1560, 0.8, 'shock', talk=abs(math.sin(lt * 12)) if lt < 1.0 else 0, arm='shrug')
    return img


def sc_count_uz(t, lt, dur):
    img = bg(P_LILAC, t, 13); floor(img, 1240, (240, 226, 196))
    paste_c(img, cached('dome', lambda: icon_dome(520)), 720, 990, lerp(0.9, 1.0, ease_out(lt / 0.5)))
    k = ease_out(lt / 1.5)
    n = int(round(11_700_000 * k / 100_000)) * 100_000
    paste_c(img, tsp(fmt_m(n), 150, YEL), 540, 470, 1.0 + 0.04 * math.sin(lt * 12) * (1 - k))
    paste_c(img, tsp("SAYYOH", 100, (255, 255, 255)), 540, 330, back_out(lt / 0.25))
    place_akmal(img, 220, 1560, 0.75, 'happy', talk=abs(math.sin(lt * 12)), arm='point')
    return img


def sc_kam(t, lt, dur):
    img = bg(P_PEACH, t, 14)
    d = ImageDraw.Draw(img)
    base = 1180
    for i, (v, lab, col) in enumerate([(52.8, "52,8", RED), (11.7, "11,7", GRN)]):
        hh = 560 * v / 52.8 * ease_out(lt / 0.5)
        x0 = 640 + i * 200
        d.rounded_rectangle([x0, base - hh, x0 + 160, base], radius=18, fill=col, outline=INK, width=7)
        d.text((x0 + 80, base + 50), lab, font=font(FB, 56), fill=INK, anchor='mm')
    d.line([(600, base), (1040, base)], fill=INK, width=7)
    place_akmal(img, 300, 1560, 1.0, 'worry', talk=abs(math.sin(lt * 13)) if lt < 1.2 else 0, arm='shrug')
    paste_c(img, tsp("KAM DEYSIZMI?", 120, (255, 255, 255)), 540, 380, back_out(lt / 0.25))
    return img


def sc_rekord(t, lt, dur):
    img = sunburst(W, H, -t * 0.8, (190, 210, 255), (170, 192, 250))
    paste_c(img, cached('trophy', lambda: icon_trophy(460)), 540, 840, back_out(lt / 0.35) * (1 + 0.03 * math.sin(lt * 8)), rot=4 * math.sin(lt * 5))
    rnd = random.Random(15)
    d = ImageDraw.Draw(img)
    for i in range(30):  # confetti
        x = rnd.uniform(0, W); y = (rnd.uniform(-400, 0) + lt * rnd.uniform(400, 700)) % 1400 + 200
        c = [(240, 80, 80), (255, 214, 10), (90, 190, 140), (90, 160, 230)][i % 4]
        d.rectangle([x, y, x + 22, y + 12], fill=c)
    paste_c(img, tsp("2025", 120, (255, 255, 255)), 540, 400, back_out(lt / 0.25))
    return img


def sc_47(t, lt, dur):
    img = bg(P_MINT, t, 16)
    d = ImageDraw.Draw(img)
    d.line([(120, 1250), (980, 1250)], fill=INK, width=8)
    d.line([(120, 1250), (120, 560)], fill=INK, width=8)
    k = ease_io(lt / 1.6)
    pts = [(120 + 860 * u, 1180 - 520 * (u ** 1.6)) for u in [j / 40 for j in range(41)]]
    m = max(2, int(41 * k))
    d.line(pts[:m], fill=GRN, width=22, joint='curve')
    ex, ey = pts[m - 1]
    d.polygon([(ex + 40, ey - 40), (ex - 30, ey - 30), (ex + 30, ey + 30)], fill=GRN, outline=INK)
    paste_c(img, tsp("2024", 60, INK), 200, 1310, 1.0)
    paste_c(img, tsp("2025", 60, INK), 900, 1310, 1.0)
    n = int(round(47 * ease_out(lt / 1.5)))
    paste_c(img, tsp(f"+{n}%", 220, YEL), 430, 700, 1.0 + 0.04 * math.sin(lt * 12) * (1 - k))
    paste_c(img, tsp("O'SISH", 110, (255, 255, 255)), 540, 380, back_out(lt / 0.25))
    return img


def end_card():
    w, h = 980, 470
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=36, fill=(255, 255, 255), outline=INK, width=10)
    d.rounded_rectangle([30, 30, 200, h - 30], radius=24, fill=(40, 44, 66))
    d.polygon([(90, 185), (90, 285), (165, 235)], fill=(255, 255, 255))
    lines = ["Turkiyaga yiliga", "52 million sayyoh!", "O'zbekiston va Turkiya", "8 ta raqamda"]
    f = font(FB, 56)
    for i, ln in enumerate(lines):
        d.text((228, 95 + i * 92), ln, font=f, fill=INK, anchor='lm')
    return im


def sc_end(t, lt, dur):
    img = sunburst(W, H, t * 0.6, (255, 236, 160), (255, 218, 110))
    paste_c(img, tsp("TO'LIQ VIDEO", 140, RED, (255, 255, 255)), 540, 360, back_out(lt / 0.25))
    card = cached('card', end_card)
    paste_c(img, card, 540, 820, back_out((lt - 0.15) / 0.3) if lt > 0.15 else 0)
    d = ImageDraw.Draw(img)
    ay = 1060 + 30 * abs(math.sin(lt * 5))
    d.polygon([(470, ay), (610, ay), (610, ay + 110), (680, ay + 110), (540, ay + 240), (400, ay + 110), (470, ay + 110)],
              fill=RED, outline=INK, width=8)
    place_akmal(img, 160, 1640, 0.55, 'happy', talk=abs(math.sin(lt * 12)) if lt < 2.7 else 0, arm='point')
    paste_c(img, tsp("HAVOLA PASTDA", 90, (255, 255, 255)), 600, 1480, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    return img


SCENES = [
    (0.00, 1.60, sc_hook, {}),
    (1.60, 3.14, sc_map, {'target': 'tr'}),
    (3.14, 4.40, sc_chi, {}),
    (4.40, 6.45, sc_year, {}),
    (6.45, 8.85, sc_count_tr, {}),
    (8.85, 10.85, sc_xorijlik, {}),
    (10.85, 13.55, sc_compare, {}),
    (13.55, 15.20, sc_money, {'part': 0}),
    (15.20, 17.22, sc_money, {'part': 1}),
    (17.22, 19.40, sc_map, {'target': 'uz'}),
    (19.40, 21.56, sc_count_uz, {}),
    (21.56, 22.92, sc_kam, {}),
    (22.92, 24.50, sc_rekord, {}),
    (24.50, 27.22, sc_47, {}),
    (27.22, DUR, sc_end, {}),
]
STAMPS = [(12.55, "KO'P!", 540, 760), (16.2, '65 MLRD $', 540, 1000), (23.15, 'REKORD!', 540, 1220), (25.9, '+47%', 700, 1000)]
HOOK_T1 = 3.14


def frame_at(t):
    for (t0, t1, fn, kw) in SCENES:
        if t0 <= t < t1 or (t >= t1 and (t0, t1) == SCENES[-1][:2]):
            img = fn(t, t - t0, t1 - t0, **kw)
            break
    img = img.convert('RGBA')
    if t < HOOK_T1:  # hook: the fact as a question, huge, 62 % -> 100 %
        k = clamp(t / 0.22)
        sc = lerp(0.62, 1.0, back_out(k))
        wob = 1 + 0.02 * math.sin(t * 6)
        paste_c(img, tsp("TURKIYAGA 52 MLN", 100, (255, 255, 255)), 540, 300, sc * wob)
        paste_c(img, tsp("SAYYOH —", 100, (255, 255, 255)), 540, 410, sc * wob)
        paste_c(img, tsp("O'ZBEKISTONGA-CHI?", 96, YEL), 540, 525, sc * wob)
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
            frame_at(float(ts)).save(os.path.join(outdir, f"p_{float(ts):05.2f}.jpg"), quality=85)
        sys.exit(0)
    n = int(DUR * FPS)
    jobs = [(i, min(n, i + 30), outdir) for i in range(0, n, 30)]
    with Pool(int(os.environ.get('NPROC', '4'))) as p:
        done = sum(p.map(render_range, jobs))
    print('frames', done)
