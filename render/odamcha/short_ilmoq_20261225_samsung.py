"""Taqqos ILMOQ (hook) Short #1 — "Samsung boshida nima sotgan?" -> long 56pQWRUM5rY (1080x1920, 30 fps).
B-variant fast flat cartoon with AKMAL (akmal_tik sprite), pastel + ink, white-flash cuts, stamps with shake,
rolling counters, mini map with moving arrow, code-drawn icons. No logos, no real faces.
Usage: python3 short_ilmoq_20261225_samsung.py OUTDIR [--preview t1,t2,...]
"""
import math, os, sys, json, random
from multiprocessing import Pool
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from short_metan_20261222 import (W, H, FPS, FB, FI, font, clamp, ease_out, ease_io, back_out, lerp, paste_c,
                                  tsp, grad, sunburst, cached, draw_stamp, shake_amt, check_mark)
from akmal_tik import place_akmal

ASSET = os.path.join(os.path.dirname(HERE), 'assets', 'taqqos_20261225_ilmoq1')
WORDS = json.load(open(os.path.join(ASSET, 'words.json')))
DUR = 31.6
INK = (40, 44, 66)
YEL = (255, 214, 10)
RED = (230, 40, 50)
CREAM = (255, 246, 228)
P_BLUE = ((206, 226, 255), (238, 246, 255))
P_PEACH = ((255, 222, 200), (255, 243, 232))
P_MINT = ((200, 240, 222), (238, 252, 245))
P_LILAC = ((226, 214, 255), (246, 240, 255))
P_SEA = ((178, 220, 246), (226, 244, 255))


# ---------------- subtitles ----------------
def build_chunks():
    chunks, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= 3 or w['text'][-1] in '.!?,:—':
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks
CHUNKS = build_chunks()


def subtitle(img, t):
    if t >= 28.05:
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
    for i in range(16):  # drifting soft circles = constant motion
        x = (r.random() * W + 40 * t * (1 + i % 3)) % (W + 200) - 100
        y = r.random() * H + 30 * math.sin(t * 1.3 + i)
        rr = r.uniform(30, 90)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 70))
    return img


def floor(img, y=1240, col=(250, 232, 205)):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, W, H], fill=col)
    d.line([(0, y), (W, y)], fill=INK, width=6)


# ---------------- icons (all code-drawn) ----------------
def icon_phone(sz=420):
    im = Image.new('RGBA', (sz, int(sz * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w, h = sz, int(sz * 1.6)
    d.rounded_rectangle([10, 10, w - 10, h - 10], radius=int(sz * 0.14), fill=(52, 58, 84), outline=INK, width=10)
    d.rounded_rectangle([34, 60, w - 34, h - 70], radius=24, fill=(150, 200, 255))
    for i in range(3):
        for j in range(4):
            x = 70 + i * (w - 140) / 2; y = 120 + j * 120
            d.rounded_rectangle([x - 34, y - 34, x + 34, y + 34], radius=14, fill=[(255, 170, 90), (120, 210, 140), (250, 120, 150), (255, 214, 10)][(i + j) % 4])
    d.rounded_rectangle([w / 2 - 50, 26, w / 2 + 50, 42], radius=8, fill=(30, 32, 44))
    return im


def icon_fish(sz=360, col=(214, 170, 110)):
    im = Image.new('RGBA', (sz, int(sz * 0.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w, h = sz, int(sz * 0.5)
    d.ellipse([w * 0.12, h * 0.15, w * 0.78, h * 0.85], fill=col, outline=INK, width=8)
    d.polygon([(w * 0.74, h * 0.5), (w * 0.98, h * 0.12), (w * 0.98, h * 0.88)], fill=col, outline=INK)
    d.line([(w * 0.74, h * 0.5), (w * 0.98, h * 0.12), (w * 0.98, h * 0.88), (w * 0.74, h * 0.5)], fill=INK, width=8)
    d.ellipse([w * 0.22, h * 0.36, w * 0.30, h * 0.52], fill=INK)
    for k in range(4):  # dried ribs
        x = w * (0.38 + k * 0.08)
        d.arc([x - 20, h * 0.25, x + 20, h * 0.75], 300, 60, fill=(150, 110, 70), width=6)
    return im


def icon_shop(sz=760):
    w, h = sz, int(sz * 0.9)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([40, 200, w - 40, h - 10], fill=(244, 226, 196), outline=INK, width=10)
    d.rectangle([20, 110, w - 20, 210], fill=(250, 250, 250), outline=INK, width=10)
    d.text((w / 2, 162), "SAMSUNG", font=font(FB, 70), fill=(40, 70, 160), anchor='mm')
    n = 8
    for i in range(n):  # striped awning
        x0 = 20 + i * (w - 40) / n
        d.polygon([(x0, 210), (x0 + (w - 40) / n, 210), (x0 + (w - 40) / n, 280), (x0, 280)],
                  fill=(230, 80, 70) if i % 2 == 0 else (255, 255, 255), outline=INK)
    for i in range(n):
        cx = 20 + (i + 0.5) * (w - 40) / n
        d.pieslice([cx - (w - 40) / n / 2, 245, cx + (w - 40) / n / 2, 315], 0, 180,
                   fill=(230, 80, 70) if i % 2 == 0 else (255, 255, 255), outline=INK, width=5)
    d.rectangle([80, 340, 330, 560], fill=(190, 225, 245), outline=INK, width=8)
    d.rectangle([w - 260, 340, w - 90, h - 10], fill=(150, 100, 70), outline=INK, width=8)
    d.ellipse([w - 125, 520, w - 105, 540], fill=YEL)
    # little crates in the window
    for i in range(3):
        d.rectangle([100 + i * 75, 480, 160 + i * 75, 545], fill=(210, 160, 100), outline=INK, width=5)
    return im


def icon_crate(sz=300, kind='fish'):
    im = Image.new('RGBA', (sz, int(sz * 0.8)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w, h = sz, int(sz * 0.8)
    top = h * 0.35
    if kind == 'fish':
        f = icon_fish(int(w * 0.55))
        for i, (x, y, r) in enumerate([(0.3, 0.22, -20), (0.62, 0.2, 15), (0.46, 0.12, 5)]):
            ff = f.rotate(r, expand=True)
            im.alpha_composite(ff, (int(w * x - ff.width / 2), int(h * y - ff.height / 2 + 20)))
    elif kind == 'veg':
        for i, (x, col) in enumerate([(0.25, (240, 120, 50)), (0.5, (120, 180, 70)), (0.75, (200, 60, 70))]):
            d.ellipse([w * x - 50, top - 80, w * x + 50, top + 20], fill=col, outline=INK, width=6)
            d.line([(w * x, top - 80), (w * x + 10, top - 115)], fill=(60, 140, 60), width=10)
    else:  # sack of grain
        d.ellipse([w * 0.2, top - 110, w * 0.8, top + 40], fill=(236, 210, 160), outline=INK, width=7)
    d = ImageDraw.Draw(im)
    d.rectangle([10, top, w - 10, h - 10], fill=(206, 150, 90), outline=INK, width=9)
    for k in range(1, 3):
        y = top + k * (h - 10 - top) / 3
        d.line([(10, y), (w - 10, y)], fill=INK, width=6)
    return im


def star(sz, col=YEL):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = sz / 2; pts = []
    for i in range(10):
        r = sz * (0.47 if i % 2 == 0 else 0.2)
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=max(4, sz // 30), joint='curve')
    return im


def icon_tv(sz=520):
    w, h = sz, int(sz * 0.95)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(w * 0.4, 70), (w * 0.25, 0)], fill=INK, width=10)
    d.line([(w * 0.6, 70), (w * 0.78, 0)], fill=INK, width=10)
    d.rounded_rectangle([10, 70, w - 10, h - 70], radius=40, fill=(176, 120, 80), outline=INK, width=10)
    d.rounded_rectangle([40, 105, w * 0.72, h - 105], radius=36, fill=(120, 170, 160), outline=INK, width=8)
    for k in range(2):
        d.ellipse([w * 0.79, 140 + k * 110, w * 0.79 + 70, 210 + k * 110], fill=(240, 220, 180), outline=INK, width=6)
    d.rectangle([60, h - 70, 100, h - 10], fill=INK); d.rectangle([w - 100, h - 70, w - 60, h - 10], fill=INK)
    return im


def icon_radio(sz=380):
    w, h = sz, int(sz * 0.65)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, w - 10, h - 10], radius=30, fill=(120, 180, 230), outline=INK, width=9)
    d.ellipse([40, 70, 40 + h * 0.6, 70 + h * 0.6], fill=(240, 240, 240), outline=INK, width=7)
    for k in range(4):
        d.line([(w * 0.55, 90 + k * 30), (w * 0.9, 90 + k * 30)], fill=INK, width=6)
    d.line([(w * 0.7, 30), (w * 0.9, -40)], fill=INK, width=7)
    return im


def calendar(sz, top, big):
    w, h = sz, int(sz * 1.05)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, w - 10, h - 10], radius=40, fill=(255, 255, 255), outline=INK, width=10)
    d.rounded_rectangle([10, 30, w - 10, 190], radius=40, fill=RED, outline=INK, width=10)
    d.rectangle([14, 140, w - 14, 186], fill=RED)
    d.text((w / 2, 112), top, font=font(FB, 90), fill=(255, 255, 255), anchor='mm')
    d.text((w / 2, (190 + h) / 2), big, font=font(FB, int(sz * 0.42)), fill=INK, anchor='mm')
    for x in (w * 0.3, w * 0.7):
        d.rounded_rectangle([x - 16, 0, x + 16, 70], radius=12, fill=(200, 200, 210), outline=INK, width=6)
    return im


def mini_map():
    """Flag-free stylised Asia: land blobs, Korea peninsula, Uzbekistan dot."""
    w, h = 1080, 900
    im = Image.new('RGBA', (w, h), (178, 220, 246, 255)); d = ImageDraw.Draw(im)
    land = (246, 232, 196)
    # mainland blob
    d.polygon([(0, 80), (260, 40), (520, 60), (760, 120), (880, 230), (860, 330), (800, 360), (770, 470), (700, 560),
               (620, 640), (520, 700), (420, 760), (300, 720), (180, 760), (60, 700), (0, 640)], fill=land, outline=INK)
    d.line([(0, 80), (260, 40), (520, 60), (760, 120), (880, 230), (860, 330), (800, 360), (770, 470), (700, 560),
            (620, 640), (520, 700), (420, 760), (300, 720), (180, 760), (60, 700), (0, 640)], fill=INK, width=7)
    # Korea peninsula
    kp = [(800, 360), (840, 380), (860, 430), (850, 500), (820, 540), (790, 520), (780, 450), (770, 400)]
    d.polygon(kp, fill=(255, 205, 170), outline=INK)
    d.line(kp + [kp[0]], fill=INK, width=7)
    # Japan islands
    jp = [(920, 330), (960, 360), (990, 430), (970, 520), (930, 580), (900, 560), (930, 470), (905, 390)]
    d.polygon(jp, fill=land, outline=INK); d.line(jp + [jp[0]], fill=INK, width=6)
    # labels
    d.text((420, 330), "OSIYO", font=font(FB, 60), fill=(190, 170, 130), anchor='mm')
    d.text((190, 380), "O'ZBEKISTON", font=font(FB, 40), fill=INK, anchor='mm')
    d.ellipse([175, 410, 205, 440], fill=(60, 140, 230), outline=INK, width=5)
    d.text((700, 640 + 120), "KOREYA", font=font(FB, 52), fill=INK, anchor='mm')
    return im


def counter_sprite(txt, size=260, fill=YEL):
    return tsp(txt, size, fill)


# ---------------- scenes ----------------
def sc_hook(t, lt, dur):
    img = bg(P_BLUE, t, 2); floor(img)
    zoom = 1.0 + 0.06 * lt
    paste_c(img, cached('phone', lambda: icon_phone(380)), 770, 920 + 20 * math.sin(lt * 5), zoom * back_out(lt / 0.3), rot=8 * math.sin(lt * 3))
    q = tsp("?", 200, RED, (255, 255, 255))
    for i, (x, y) in enumerate([(900, 640), (640, 600), (960, 1120)]):
        if lt > 0.15 * i:
            paste_c(img, q, x, y + 10 * math.sin(lt * 7 + i), back_out((lt - 0.15 * i) / 0.2), rot=(-1) ** i * 15)
    place_akmal(img, 300, 1520, 0.95, 'think', talk=abs(math.sin(lt * 14)) if lt < 1.5 else 0, arm='shrug', blink=(int(t * 10) % 31 == 7))
    return img


def sc_emas(t, lt, dur):
    img = bg(P_PEACH, t, 3)
    paste_c(img, cached('phone', lambda: icon_phone(380)), 540, 880, 1.15 + 0.05 * lt, rot=-4)
    if lt > 0.85:  # red X draws
        d = ImageDraw.Draw(img)
        k = clamp((lt - 0.85) / 0.25)
        d.line([(300, 560), (300 + 480 * k, 560 + 680 * k)], fill=RED, width=46)
        k2 = clamp((lt - 1.0) / 0.25)
        if k2 > 0:
            d.line([(780, 560), (780 - 480 * k2, 560 + 680 * k2)], fill=RED, width=46)
    paste_c(img, tsp("TELEFON?", 130, (255, 255, 255)), 540, 330, back_out(lt / 0.25))
    return img


def sc_baliq(t, lt, dur):
    img = sunburst(W, H, t * 0.8, (255, 228, 170), (255, 208, 140))
    d = ImageDraw.Draw(img)
    d.line([(0, 600), (W, 560)], fill=INK, width=8)  # rope
    f = cached('fish', lambda: icon_fish(360))
    for i, x in enumerate([200, 540, 880]):
        sw = 14 * math.sin(lt * 6 + i)
        dy = 600 - i * 13
        if lt > i * 0.12:
            d.line([(x, dy), (x, dy + 120)], fill=INK, width=6)
            paste_c(img, f.rotate(90, expand=True), x, dy + 300, back_out((lt - i * 0.12) / 0.25), rot=sw)
    paste_c(img, tsp("QURITILGAN BALIQ", 92, YEL), 540, 1170, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    return img


def sc_year(t, lt, dur):
    img = bg(P_LILAC, t, 4)
    k = ease_out(lt / 1.6)
    yr = int(round(lerp(2026, 1938, k)))
    paste_c(img, tsp("YIL", 110, (255, 255, 255)), 540, 520, back_out(lt / 0.25))
    paste_c(img, counter_sprite(str(yr), 300), 540, 820, 1.0 + 0.08 * math.sin(lt * 10) * (1 - k))
    # timeline ticks sliding
    d = ImageDraw.Draw(img)
    off = (1 - k) * 600
    d.line([(60, 1120), (1020, 1120)], fill=INK, width=8)
    for i in range(-2, 12):
        x = 540 + i * 120 - off % 120
        d.line([(x, 1095), (x, 1145)], fill=INK, width=6)
    if lt > 1.6:
        paste_c(img, check_mark(150, clamp((lt - 1.6) / 0.3)), 880, 660, 1.0)
    return img


def sc_mart(t, lt, dur):
    img = bg(P_PEACH, t, 5); floor(img, 1260)
    paste_c(img, cached('cal', lambda: calendar(520, "MART", "1")), 600, 840, back_out(lt / 0.3), rot=-6 + 3 * math.sin(lt * 4))
    paste_c(img, tsp("1938", 150, YEL), 600, 360, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
    place_akmal(img, 190, 1560, 0.72, 'n', talk=abs(math.sin(lt * 13)), arm='point', blink=False)
    return img


def sc_map(t, lt, dur):
    img = bg(P_SEA, t, 6)
    m = cached('map', mini_map)
    z = 1.0 + 0.35 * ease_io((lt - 1.3) / 1.2)
    cx = lerp(540, 800, ease_io((lt - 1.3) / 1.2)); cy = lerp(450, 470, ease_io((lt - 1.3) / 1.2))
    view = Image.new('RGBA', (1080, 900), (0, 0, 0, 0))
    mm = m.resize((int(1080 * z), int(900 * z)), Image.BILINEAR)
    view.alpha_composite(mm, (int(540 - cx * z), int(450 - cy * z)))
    d = ImageDraw.Draw(view)
    def P(x, y):
        return (540 + (x - cx) * z, 450 + (y - cy) * z)
    # moving arrow from Uzbekistan to Korea (dashed path)
    k = ease_out(lt / 1.3)
    a, b = (190, 425), (820, 460)
    n = 26
    for i in range(int(n * k)):
        u0, u1 = i / n, (i + 0.5) / n
        p0 = (lerp(a[0], b[0], u0), lerp(a[1], b[1], u0) - 260 * math.sin(math.pi * u0))
        p1 = (lerp(a[0], b[0], u1), lerp(a[1], b[1], u1) - 260 * math.sin(math.pi * u1))
        d.line([P(*p0), P(*p1)], fill=RED, width=10)
    if lt > 1.2:  # pin drops
        pk = back_out((lt - 1.2) / 0.3)
        px, py = P(820, 455)
        py -= (1 - pk) * 200
        d.ellipse([px - 30, py - 100, px + 30, py - 40], fill=RED, outline=INK, width=6)
        d.polygon([(px - 24, py - 60), (px + 24, py - 60), (px, py)], fill=RED, outline=INK)
        d.ellipse([px - 11, py - 81, px + 11, py - 59], fill=(255, 255, 255))
    img.alpha_composite(view, (0, 420))
    ImageDraw.Draw(img).rectangle([0, 420, W, 1320], outline=INK, width=10)
    if lt > 1.4:
        paste_c(img, tsp("TEGU", 140, YEL), 760, 330, back_out((lt - 1.4) / 0.25))
    return img


def sc_shop(t, lt, dur):
    img = bg(P_MINT, t, 7); floor(img, 1250, (236, 226, 206))
    paste_c(img, cached('shop', lambda: icon_shop(760)), 600, 930, lerp(0.85, 1.0, ease_out(lt / 0.5)))
    place_akmal(img, 160, 1560, 0.7, 'happy', talk=abs(math.sin(lt * 12)) if lt < 2.0 else 0, arm='point')
    lbl = tsp("ASOSCHI: LI BYON CHXOL", 62, (255, 255, 255))
    paste_c(img, lbl, 540, 330, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    paste_c(img, tsp("KICHIK SAVDO KOMPANIYASI", 58, YEL), 540, 1330, back_out((lt - 1.1) / 0.25) if lt > 1.1 else 0)
    return img


def sc_goods(t, lt, dur, part=0):
    img = bg(P_PEACH if part == 0 else P_MINT, t, 8 + part); floor(img, 1180, (226, 200, 160))
    d = ImageDraw.Draw(img)
    # moving conveyor table
    d.rectangle([0, 1080, W, 1180], fill=(120, 124, 140), outline=INK, width=6)
    for i in range(12):
        x = (i * 110 + lt * 260) % (W + 110) - 55
        d.ellipse([x - 22, 1108, x + 22, 1152], fill=(200, 200, 210), outline=INK, width=4)
    kinds = ['fish', 'fish', 'fish'] if part == 0 else ['veg', 'sack', 'fish']
    for i, kd in enumerate(kinds):
        x = 1300 - (lt * 420) + i * 380
        x = (x % 1500) - 220
        paste_c(img, cached(('crate', kd), lambda kd=kd: icon_crate(300, kd)), x, 960, 1.0)
    if part == 0:
        paste_c(img, cached('fish', lambda: icon_fish(360)), 540, 640, back_out(lt / 0.3), rot=10 * math.sin(lt * 5))
        paste_c(img, tsp("BALIQ", 140, YEL), 540, 360, back_out(lt / 0.25))
    else:
        paste_c(img, tsp("OZIQ-OVQAT", 130, YEL), 540, 360, back_out(lt / 0.25))
        for i, kd in enumerate(['veg', 'sack']):
            if lt > 0.2 + 0.25 * i:
                paste_c(img, cached(('crate', kd), lambda kd=kd: icon_crate(300, kd)), 330 + 420 * i, 650,
                        back_out((lt - 0.2 - 0.25 * i) / 0.25), rot=(-1) ** i * 6)
    return img


def sc_nomi(t, lt, dur):
    img = sunburst(W, H, -t * 0.7, (190, 210, 255), (170, 192, 250))
    sign = Image.new('RGBA', (860, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(sign)
    d.rounded_rectangle([10, 10, 850, 290], radius=40, fill=(255, 255, 255), outline=INK, width=12)
    d.text((430, 150), "SAMSUNG", font=font(FB, 150), fill=(40, 70, 160), anchor='mm')
    sx = abs(math.cos(clamp(1 - lt / 0.6) * math.pi * 1.5))  # spin-in
    s2 = sign.resize((max(2, int(860 * max(0.05, sx))), 300))
    paste_c(img, s2, 540, 880, 1.0 + 0.03 * math.sin(lt * 6))
    paste_c(img, tsp("NOMI", 140, (255, 255, 255)), 540, 520, back_out(lt / 0.25))
    return img


def sc_stars(t, lt, dur):
    img = bg(P_LILAC, t, 9)
    s = cached('star', lambda: star(300))
    for i, x in enumerate([230, 540, 850]):
        at = 0.2 + i * 0.35
        if lt > at:
            paste_c(img, s, x, 820 - (60 if i == 1 else 0), back_out((lt - at) / 0.25) * (1 + 0.05 * math.sin(lt * 8 + i)), rot=8 * math.sin(lt * 3 + i))
    paste_c(img, tsp("= UCH YULDUZ", 120, YEL), 540, 1120, back_out((lt - 0.9) / 0.25) if lt > 0.9 else 0)
    paste_c(img, tsp("KOREYSCHADA", 90, (255, 255, 255)), 540, 400, back_out(lt / 0.25))
    return img


def sc_31(t, lt, dur):
    img = bg(P_BLUE, t, 10)
    k = ease_out((lt - 0.3) / 1.8)
    n = int(round(31 * k))
    paste_c(img, tsp(f"{n}", 340, YEL), 540, 760, 1.0 + 0.05 * math.sin(lt * 12) * (1 - k))
    paste_c(img, tsp("YILDAN KEYIN", 110, (255, 255, 255)), 540, 1000, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([110, 1160, 970, 1220], radius=30, fill=(255, 255, 255), outline=INK, width=7)
    d.rounded_rectangle([110, 1160, 110 + 860 * k, 1220], radius=30, fill=(60, 140, 230), outline=INK, width=7)
    d.text((130, 1270), "1938", font=font(FB, 60), fill=INK, anchor='lm')
    d.text((950, 1270), "1969", font=font(FB, 60), fill=INK, anchor='rm')
    paste_c(img, tsp("ELEKTRONIKA?", 100, (255, 255, 255)), 540, 400, back_out(lt / 0.25))
    return img


def sc_tv(t, lt, dur, part=0):
    img = bg(P_SEA if part == 0 else P_PEACH, t, 11 + part); floor(img, 1250)
    if part == 0:
        paste_c(img, cached('tv', lambda: icon_tv(520)), 560, 880, back_out(lt / 0.3), rot=3 * math.sin(lt * 4))
        d = ImageDraw.Draw(img)
        for i in range(6):  # screen sparkle lines
            yy = 760 + i * 40 + (lt * 120) % 40
            d.line([(370, yy), (620, yy)], fill=(160, 210, 200), width=6)
        paste_c(img, tsp("1969", 170, YEL), 540, 380, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
    else:
        paste_c(img, cached('tv', lambda: icon_tv(520)), 760, 1000, 0.75, rot=-3)
        paste_c(img, cached('radio', lambda: icon_radio(380)), 780, 640 + 10 * math.sin(lt * 5), back_out(lt / 0.3) * 0.9, rot=5)
        place_akmal(img, 290, 1560, 0.9, 'happy', talk=abs(math.sin(lt * 12)), arm='point')
        paste_c(img, tsp("ELEKTRONIKA", 120, YEL), 540, 380, back_out(lt / 0.25))
    return img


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


def end_card():
    w, h = 980, 470
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=36, fill=(255, 255, 255), outline=INK, width=10)
    d.rounded_rectangle([30, 30, 200, h - 30], radius=24, fill=(40, 44, 66))
    d.polygon([(90, 185), (90, 285), (165, 235)], fill=(255, 255, 255))  # play symbol
    lines = ["Dunyoni o'zgartirgan", "kompaniyalar", "asoschilari: qaysi", "davlatdan va qanday", "boshlashgan?"]
    f = font(FB, 54)
    for i, ln in enumerate(lines):
        d.text((228, 70 + i * 80), ln, font=f, fill=INK, anchor='lm')
    return im


SCENES = [
    (0.00, 1.62, sc_hook, {}),
    (1.62, 3.76, sc_emas, {}),
    (3.76, 5.10, sc_baliq, {}),
    (5.10, 7.78, sc_year, {}),
    (7.78, 9.16, sc_mart, {}),
    (9.16, 11.96, sc_map, {}),
    (11.96, 14.44, sc_shop, {}),
    (14.44, 16.36, sc_goods, {'part': 0}),
    (16.36, 18.18, sc_goods, {'part': 1}),
    (18.18, 19.72, sc_nomi, {}),
    (19.72, 21.98, sc_stars, {}),
    (21.98, 24.70, sc_31, {}),
    (24.70, 26.70, sc_tv, {'part': 0}),
    (26.70, 28.10, sc_tv, {'part': 1}),
    (28.10, DUR, sc_end, {}),
]
STAMPS = [(2.85, 'EMAS!', 540, 1180), (4.36, 'BALIQ!', 540, 820), (16.9, 'SAVDO!', 540, 860), (25.3, '1969!', 540, 1260)]
HOOK_T1 = 1.62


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
        paste_c(img, tsp("SAMSUNG BOSHIDA", 92, (255, 255, 255)), 540, 330, sc * wob)
        paste_c(img, tsp("NIMA SOTGAN?!", 128, YEL), 540, 470, sc * wob)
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
