"""Reusable pastel ink-style locations for Taqqos "Iqtisod: nega?" (Akmal series), 1920x1080, drawn once at 2x.
Static layers: kitchen (bills on the table), bazaar (fruit stalls), bank (cash counter), railway (freight yard + crane),
cotton field (+ factory), textile factory (spools, conveyor), old city (generic domes for tourism), construction site.
Each loc_<name>() -> RGBA 1920x1080 background. Optional fg_<name>() -> RGBA foreground (drawn over Akmal).
Animated overlays: anim_<name>(img, t) draw moving elements (steam, wagons, crane, spools, tourists, plane ...).
Everything drawn in code (free)."""
import math, random
from PIL import Image, ImageDraw
from akmal_tik import K, SS, INK

W, H = 1920, 1080


def canvas(col):
    im = Image.new('RGBA', (W * SS, H * SS), col + (255,))
    return im, K(ImageDraw.Draw(im))


def finish(im):
    return im.resize((W, H), Image.LANCZOS)


def vgrad(k, x0, y0, x1, y1, top, bot, step=4):
    for y in range(int(y0), int(y1), step):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(a + (b - a) * t) for a, b in zip(top, bot))
        k.d.rectangle(k.P(x0, y, x1, y + step), fill=c)


def skyline(k, y, col, seed=3, hmin=60, hmax=220, xa=-20, xb=W):
    r = random.Random(seed)
    x = xa
    while x < xb:
        bw, bh = r.uniform(70, 160), r.uniform(hmin, hmax)
        k.d.rectangle(k.P(max(x, xa), y - bh, min(x + bw, xb), y), fill=col)
        x += bw + r.uniform(6, 24)


# ------------------------------------------------------------------ kitchen
def loc_kitchen():
    im, k = canvas((246, 226, 206))
    vgrad(k, 0, 0, W, 760, (250, 232, 214), (238, 214, 194))
    for x in range(0, W, 120):                                   # tiles band
        k.d.rectangle(k.P(x, 560, x + 118, 640), fill=(232, 240, 236))
    k.ln([(0, 560), (W, 560)], 3); k.ln([(0, 640), (W, 640)], 3)
    # window with winter city
    k.rr(1210, 110, 1760, 520, 18, (180, 200, 228))
    vgrad(k, 1226, 126, 1744, 504, (176, 196, 232), (226, 222, 236))
    skyline(k, 504, (200, 206, 228), 9, 60, 260, 1226, 1744)
    k.ln([(1485, 112), (1485, 518)], 8); k.ln([(1212, 315), (1758, 315)], 8)
    k.rr(1190, 510, 1780, 540, 8, (236, 236, 240))
    # shelf with jars and teapot
    k.rr(140, 230, 760, 252, 6, (190, 140, 100))
    for i, c in enumerate([(240, 180, 90), (200, 90, 70), (120, 170, 110), (240, 220, 150)]):
        x = 180 + i * 140
        k.rr(x, 140, x + 90, 230, 16, c)
        k.rr(x + 8, 126, x + 82, 146, 6, (120, 90, 70), 3 * SS)
    # calendar
    k.rr(860, 150, 1060, 380, 10, (255, 255, 255))
    k.d.rectangle(k.P(862, 152, 1058, 200), fill=(220, 70, 70))
    for r_ in range(4):
        for c_ in range(5):
            k.d.rectangle(k.P(880 + c_ * 34, 220 + r_ * 38, 900 + c_ * 34, 240 + r_ * 38), fill=(200, 200, 210))
    return finish(im)


def fg_kitchen():
    """Table in the foreground with bills, calculator, piyola + choynak."""
    im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    k = K(ImageDraw.Draw(im))
    k.poly([(-20, 820), (W + 20, 820), (W + 20, H + 20), (-20, H + 20)], (196, 140, 96))
    k.d.rectangle(k.P(0, 832, W, 850), fill=(176, 122, 82))
    # papers / bills
    for i, (x, y, a) in enumerate([(380, 870, -8), (560, 900, 6), (760, 875, -3)]):
        pts = []
        for dx, dy in ((-110, -60), (110, -60), (110, 60), (-110, 60)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca))
        k.poly(pts, (252, 252, 246), 4 * SS)
        for j in range(4):
            yy = -36 + j * 22
            p0 = (x - 80 * math.cos(math.radians(a)) - yy * math.sin(math.radians(a)), y - 80 * math.sin(math.radians(a)) + yy * math.cos(math.radians(a)))
            p1 = (x + 60 * math.cos(math.radians(a)) - yy * math.sin(math.radians(a)), y + 60 * math.sin(math.radians(a)) + yy * math.cos(math.radians(a)))
            k.ln([p0, p1], 4, (190, 196, 210))
    # calculator
    k.rr(1060, 860, 1230, 1010, 14, (70, 76, 96))
    k.rr(1078, 876, 1212, 916, 6, (190, 220, 190), 3 * SS)
    for r_ in range(3):
        for c_ in range(4):
            k.rr(1080 + c_ * 33, 930 + r_ * 26, 1104 + c_ * 33, 950 + r_ * 26, 4, (220, 220, 230), 2 * SS)
    # teapot + bowl (choynak, piyola) with blue-white pattern
    k.ell(1430, 820, 1610, 960, (240, 244, 250))
    k.ell(1470, 790, 1570, 830, (240, 244, 250))
    k.poly([(1600, 880), (1690, 820), (1700, 836), (1612, 912)], (240, 244, 250))
    for j in range(5):
        k.ell(1450 + j * 30, 870, 1472 + j * 30, 892, (70, 110, 190), 0)
    k.d.chord(k.P(1290, 880, 1390, 960), 0, 180, fill=(240, 244, 250), outline=INK, width=4 * SS)
    k.ln([(1300, 900), (1380, 900)], 4, (70, 110, 190))
    return im.resize((W, H), Image.LANCZOS)


def anim_kitchen(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(5):                                       # steam from the bowl
        p = (t * 0.5 + j * 0.2) % 1
        x = 1340 + math.sin(p * 8 + j) * 16
        y = 880 - p * 220
        r = 14 + p * 30
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(70 * (1 - p))))
    rnd = random.Random(1)
    for i in range(40):                                       # snow outside
        x0, y0, sp = rnd.uniform(1226, 1744), rnd.uniform(0, 1), rnd.uniform(40, 90)
        y = 126 + ((y0 * 378 + sp * t) % 378)
        x = x0 + math.sin(t + i) * 8
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 220))


# ------------------------------------------------------------------ bazaar
FRUIT = [((250, 160, 60), 'o'), ((150, 40, 70), 'g'), ((120, 170, 70), 'u'), ((240, 210, 90), 'q'), ((70, 140, 70), 't')]


def crate(k, x, y, w, col, kind, seed):
    r = random.Random(seed)
    k.rr(x, y, x + w, y + 90, 8, (196, 150, 100))
    for i in range(3):
        k.ln([(x + 6, y + 24 + i * 26), (x + w - 6, y + 24 + i * 26)], 3, (160, 116, 76))
    rr_ = {'q': 34, 't': 40}.get(kind, 17)
    n = int(w / (rr_ * 1.6))
    for row in range(2 if kind in 'qt' else 3):
        for i in range(n - row):
            cx = x + rr_ + 6 + i * (w - 2 * rr_ - 12) / max(1, n - 1 - row) + row * rr_ * 0.5
            cy = y - row * rr_ * 1.1 + 4 + r.uniform(-3, 3)
            k.ell(cx - rr_, cy - rr_ * (0.8 if kind == 'q' else 1), cx + rr_, cy + rr_ * (0.8 if kind == 'q' else 1), col, 3 * SS)
            if kind == 't':
                for s in (-0.5, 0, 0.5):
                    k.ln([(cx + s * rr_, cy - rr_ * 0.9), (cx + s * rr_ * 0.8, cy + rr_ * 0.9)], 3, (40, 90, 40))


def loc_bazaar():
    im, k = canvas((240, 228, 210))
    vgrad(k, 0, 0, W, 520, (198, 214, 238), (240, 228, 214))
    # arches in the back
    for i in range(7):
        x = 40 + i * 270
        k.rr(x, 150, x + 230, 560, 10, (230, 206, 170))
        k.d.pieslice(k.P(x + 20, 170, x + 210, 360), 180, 360, fill=(160, 186, 214), outline=INK, width=4 * SS)
        k.d.rectangle(k.P(x + 20, 264, x + 210, 540), fill=(160, 186, 214))
        k.ln([(x + 20, 264), (x + 20, 540)], 4); k.ln([(x + 210, 264), (x + 210, 540)], 4)
    k.d.rectangle(k.P(0, 560, W, H), fill=(214, 200, 180))
    k.ln([(0, 560), (W, 560)], 4)
    # three stalls with striped awnings
    for s, (x0, cols) in enumerate([(60, ((236, 90, 80), (250, 246, 236))), (690, ((70, 150, 210), (250, 246, 236))), (1320, ((240, 180, 60), (250, 246, 236)))]):
        for i in range(6):
            c = cols[i % 2]
            k.poly([(x0 + i * 90, 300), (x0 + (i + 1) * 90, 300), (x0 + (i + 1) * 90 + 10, 400), (x0 + i * 90 + 10, 400)], c, 3 * SS)
        for i in range(6):
            k.d.chord(k.P(x0 + i * 90 + 10, 370, x0 + (i + 1) * 90 + 10, 430), 0, 180, fill=cols[i % 2], outline=INK, width=3 * SS)
        k.rr(x0 + 10, 400, x0 + 26, 700, 4, (150, 110, 80)); k.rr(x0 + 534, 400, x0 + 550, 700, 4, (150, 110, 80))
        k.rr(x0 - 10, 660, x0 + 570, 760, 10, (178, 130, 90))
        for j in range(3):
            col, kind = FRUIT[(s * 2 + j) % 5]
            crate(k, x0 + 10 + j * 185, 600, 170, col, kind, s * 10 + j)
    return finish(im)


def anim_bazaar(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for i, x in enumerate((330, 960, 1590)):                 # swinging lamps
        a = math.sin(t * 1.6 + i) * 0.12
        lx, ly = x + math.sin(a) * 120, 260 + math.cos(a) * 120 - 120 + 120
        d.line([(x, 140), (lx, ly)], fill=INK, width=4)
        d.ellipse([lx - 26, ly - 10, lx + 26, ly + 34], fill=(255, 230, 140), outline=INK, width=4)
        d.ellipse([lx - 60, ly - 30, lx + 60, ly + 70], fill=(255, 240, 160, 40))
    for i in range(6):                                       # shoppers silhouettes walking far
        x = (i * 340 + t * (40 + i * 6)) % (W + 200) - 100
        y = 600
        d.ellipse([x - 18, y - 120, x + 18, y - 84], fill=(150, 140, 160, 200))
        d.rounded_rectangle([x - 26, y - 86, x + 26, y], radius=14, fill=(160, 150, 175, 200))


# ------------------------------------------------------------------ bank / cash counter
def loc_bank():
    im, k = canvas((226, 232, 240))
    vgrad(k, 0, 0, W, 700, (232, 236, 246), (214, 222, 236))
    for x in range(120, W, 360):                              # columns
        k.rr(x, 80, x + 70, 700, 6, (240, 242, 248))
        k.rr(x - 14, 60, x + 84, 100, 6, (230, 232, 240)); k.rr(x - 14, 680, x + 84, 720, 6, (230, 232, 240))
    # counter windows
    for i in range(3):
        x = 300 + i * 470
        k.rr(x, 240, x + 380, 560, 14, (200, 220, 236))
        k.d.rectangle(k.P(x + 14, 254, x + 366, 546), fill=(214, 230, 244))
        k.ln([(x + 40, 270), (x + 120, 520)], 6, (240, 248, 255))
        k.rr(x + 120, 190, x + 260, 236, 10, (60, 120, 200))
        k.d.text(k.P(x + 190, 213), str(i + 1), fill=(255, 255, 255), anchor='mm',
                 font=__import__('PIL.ImageFont', fromlist=['x']).truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", 34 * SS))
    k.d.rectangle(k.P(0, 700, W, H), fill=(200, 204, 214))
    k.rr(-20, 560, W + 20, 720, 0, (120, 140, 170))
    k.d.rectangle(k.P(0, 560, W, 590), fill=(150, 168, 196))
    return finish(im)


def anim_bank(img, t):
    """Money counting machine on the counter: bills flipping."""
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = 1500, 600
    d.rounded_rectangle([x - 130, y - 40, x + 130, y + 80], radius=16, fill=(70, 76, 96), outline=INK, width=5)
    d.rounded_rectangle([x - 60, y - 20, x + 60, y + 10], radius=6, fill=(150, 220, 170), outline=INK, width=3)
    n = int(t * 14) % 100
    d.text((x, y - 5), f"{n:03d}", fill=(20, 60, 30), anchor='mm', font=__import__('PIL.ImageFont', fromlist=['x']).truetype(
        "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", 26))
    for j in range(5):
        p = (t * 3 + j * 0.2) % 1
        a = math.pi * p
        bx = x + math.cos(a) * 90
        by = y - 60 - math.sin(a) * 70
        d.polygon([(bx - 50, by - 12), (bx + 50, by - 12), (bx + 50, by + 12), (bx - 50, by + 12)], fill=(150, 200, 140), outline=INK)


# ------------------------------------------------------------------ railway freight yard
def loc_railway():
    im, k = canvas((214, 226, 240))
    vgrad(k, 0, 0, W, 600, (186, 206, 238), (236, 232, 236))
    # mountains
    k.d.polygon(k.P(0, 600, 260, 330, 520, 600), fill=(190, 200, 226))
    k.d.polygon(k.P(380, 600, 760, 260, 1120, 600), fill=(178, 190, 220))
    k.d.polygon(k.P(980, 600, 1400, 300, 1820, 600), fill=(190, 200, 226))
    for (a, b, c) in ((260, 330, 0), (760, 260, 0), (1400, 300, 0)):
        k.d.polygon(k.P(a - 50, b + 60, a, b, a + 50, b + 60), fill=(250, 250, 255))
    k.d.rectangle(k.P(0, 600, W, H), fill=(206, 196, 180))
    # container stacks
    cols = [(220, 90, 70), (70, 140, 200), (240, 180, 60), (90, 170, 120), (160, 110, 190)]
    for i in range(6):
        for j in range(2 if i % 2 else 3):
            x, y = 60 + i * 150, 560 - j * 70
            k.rr(x, y - 66, x + 140, y, 4, cols[(i + j) % 5], 3 * SS)
            for s in range(6):
                k.ln([(x + 14 + s * 20, y - 60), (x + 14 + s * 20, y - 6)], 2, (0, 0, 0))
    # crane
    k.d.rectangle(k.P(1260, 200, 1290, 600), fill=(250, 200, 60), outline=INK, width=4 * SS)
    k.d.rectangle(k.P(1500, 200, 1530, 600), fill=(250, 200, 60), outline=INK, width=4 * SS)
    k.rr(1180, 180, 1640, 220, 4, (250, 200, 60))
    # rails
    for yy in (840, 900):
        k.d.rectangle(k.P(0, yy, W, yy + 12), fill=(120, 120, 130))
    for x in range(0, W, 60):
        k.d.rectangle(k.P(x, 830, x + 24, 924), fill=(150, 120, 90))
    for yy in (840, 900):
        k.d.rectangle(k.P(0, yy, W, yy + 12), fill=(110, 110, 122))
    return finish(im)


def wagon(d, x, y, col, label=None, f=None):
    d.rounded_rectangle([x, y - 150, x + 300, y - 20], radius=8, fill=col, outline=INK, width=5)
    for s in range(7):
        d.line([(x + 20 + s * 40, y - 140), (x + 20 + s * 40, y - 30)], fill=(0, 0, 0, 60), width=3)
    for wx in (x + 50, x + 250):
        d.ellipse([wx - 26, y - 40, wx + 26, y + 12], fill=(60, 60, 70), outline=INK, width=4)
    if label and f:
        d.text((x + 150, y - 85), label, fill=(255, 255, 255), anchor='mm', font=f, stroke_width=3, stroke_fill=INK)


def anim_railway(img, t, speed=160, labels=None):
    from PIL import ImageFont
    d = ImageDraw.Draw(img, 'RGBA')
    # crane trolley + hook with a container
    tx = 1300 + (math.sin(t * 0.7) * 0.5 + 0.5) * 220
    d.rectangle([tx - 30, 196, tx + 30, 226], fill=(70, 76, 96), outline=INK, width=3)
    hy = 380 + math.sin(t * 1.1) * 60
    d.line([(tx, 226), (tx, hy)], fill=INK, width=4)
    d.rounded_rectangle([tx - 80, hy, tx + 80, hy + 62], radius=4, fill=(70, 140, 200), outline=INK, width=4)
    # moving freight train
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", 40)
    cols = [(200, 80, 70), (90, 140, 190), (230, 170, 70), (90, 160, 110)]
    off = (t * speed) % 320
    for i in range(-1, 8):
        x = i * 320 - off
        lab = labels[i % len(labels)] if labels else None
        wagon(d, x, 880, cols[i % 4], lab, f)


# ------------------------------------------------------------------ cotton field + factory
def loc_cotton():
    im, k = canvas((220, 232, 214))
    vgrad(k, 0, 0, W, 520, (180, 206, 240), (236, 236, 230))
    # factory in the distance
    k.rr(1260, 300, 1700, 520, 6, (206, 200, 210))
    for i in range(5):
        k.d.polygon(k.P(1260 + i * 88, 300, 1304 + i * 88, 250, 1348 + i * 88, 300), fill=(196, 190, 204), outline=INK, width=3 * SS)
    k.rr(1620, 150, 1660, 300, 4, (190, 180, 190))
    for i in range(6):
        k.rr(1290 + i * 66, 400, 1330 + i * 66, 440, 4, (170, 200, 230), 3 * SS)
    k.d.rectangle(k.P(0, 520, W, H), fill=(140, 180, 110))
    # rows of cotton bushes in perspective
    r = random.Random(4)
    for row in range(8):
        y = 540 + row ** 1.5 * 24
        sc = 0.4 + row * 0.18
        x = -40 + r.uniform(0, 40)
        while x < W + 40:
            k.ell(x - 40 * sc, y - 30 * sc, x + 40 * sc, y + 16 * sc, (90, 140, 70), 2 * SS)
            for b in range(3):
                bx, by = x + r.uniform(-28, 28) * sc, y - r.uniform(0, 26) * sc
                k.ell(bx - 11 * sc, by - 10 * sc, bx + 11 * sc, by + 10 * sc, (252, 252, 250), max(1, int(2 * SS)))
            x += 95 * sc
    return finish(im)


def anim_cotton(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(6):                                        # chimney smoke
        p = (t * 0.25 + j / 6) % 1
        x = 1640 + p * 160 + math.sin(p * 6) * 20
        y = 150 - p * 140
        r = 20 + p * 50
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 245, int(140 * (1 - p))))
    for i in range(4):                                        # floating cotton fluff
        x = (i * 520 + t * 60) % W
        y = 380 + math.sin(t * 1.3 + i) * 60
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 255, 255, 230))


# ------------------------------------------------------------------ textile factory interior
def loc_factory():
    im, k = canvas((222, 226, 236))
    vgrad(k, 0, 0, W, 600, (226, 230, 240), (210, 216, 230))
    for x in range(0, W, 240):                                # skylights
        k.d.polygon(k.P(x, 0, x + 200, 0, x + 170, 120, x + 30, 120), fill=(200, 222, 246), outline=INK, width=3 * SS)
    k.d.rectangle(k.P(0, 600, W, H), fill=(190, 194, 206))
    # spinning frames row
    k.rr(80, 330, 1840, 560, 12, (160, 176, 200))
    k.rr(80, 300, 1840, 340, 8, (130, 146, 176))
    # conveyor
    k.rr(0, 780, W, 840, 0, (90, 96, 116))
    for x in range(30, W, 120):
        k.ell(x - 22, 790, x + 22, 834, (150, 156, 170), 3 * SS)
    return finish(im)


def tshirt(d, x, y, s, col):
    pts = [(-60, -50), (-25, -60), (0, -50), (25, -60), (60, -50), (85, -15), (55, 0), (50, 60), (-50, 60), (-55, 0), (-85, -15)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=col, outline=INK, width=4)
    d.arc([x - 22 * s, y - 70 * s, x + 22 * s, y - 40 * s], 0, 180, fill=INK, width=3)


def anim_factory(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    cols = [(240, 120, 110), (110, 160, 230), (250, 210, 90), (140, 200, 150), (255, 255, 255)]
    for i in range(14):                                       # spinning spools
        x = 150 + i * 122
        d.rounded_rectangle([x - 30, 360, x + 30, 520], radius=10, fill=cols[i % 5], outline=INK, width=4)
        ph = t * 12 + i
        for j in range(5):
            yy = 370 + ((j * 30 + ph * 20) % 150)
            d.line([(x - 28, yy), (x + 28, yy - 6)], fill=(0, 0, 0, 50), width=3)
        d.line([(x, 360), (x + math.sin(ph) * 10, 300)], fill=(255, 255, 255), width=2)
    off = (t * 140) % 260
    for i in range(-1, 9):                                    # t-shirts riding the conveyor
        tshirt(d, i * 260 + off, 740, 1.0, cols[i % 5])


# ------------------------------------------------------------------ old city (tourism) — generic architecture
def loc_oldcity():
    im, k = canvas((244, 230, 206))
    vgrad(k, 0, 0, W, 640, (170, 200, 240), (250, 232, 210))
    tile = (60, 160, 180)
    sand = (232, 200, 150)
    # left minaret-like tower, central portal with dome, right dome building (generic, no specific landmark)
    k.rr(140, 220, 230, 640, 10, sand)
    for y in range(260, 620, 60):
        k.d.rectangle(k.P(146, y, 224, y + 18), fill=tile)
    k.rr(126, 190, 244, 230, 8, sand)
    k.rr(560, 200, 1240, 640, 6, sand)
    k.d.pieslice(k.P(700, 260, 1100, 760), 180, 360, fill=(120, 90, 60), outline=INK, width=5 * SS)
    k.d.pieslice(k.P(740, 300, 1060, 760), 180, 360, fill=tile, outline=INK, width=4 * SS)
    for y in range(230, 620, 40):
        k.ln([(580, y), (690, y)], 6, tile); k.ln([(1110, y), (1220, y)], 6, tile)
    k.ell(1340, 230, 1660, 470, tile)
    k.d.rectangle(k.P(1330, 350, 1670, 640), fill=sand, outline=INK, width=5 * SS)
    for i in range(4):
        k.d.pieslice(k.P(1360 + i * 76, 440, 1420 + i * 76, 560), 180, 360, fill=(120, 90, 60))
        k.d.rectangle(k.P(1360 + i * 76, 500, 1420 + i * 76, 600), fill=(120, 90, 60))
    for i in range(10):
        k.ln([(1360 + i * 30, 250 + abs(i - 4.5) * 8), (1350 + i * 32, 350)], 3, (40, 120, 140))
    k.d.rectangle(k.P(0, 640, W, H), fill=(226, 206, 176))
    k.ln([(0, 640), (W, 640)], 4)
    for x in range(0, W, 140):
        k.ln([(x, 640), (x - 200, H)], 2, (210, 190, 160))
    return finish(im)


def tourist(d, x, y, s, col, ph, bag=(200, 80, 80)):
    leg = math.sin(ph) * 14 * s
    d.line([(x, y - 70 * s), (x - leg, y)], fill=INK, width=int(10 * s))
    d.line([(x, y - 70 * s), (x + leg, y)], fill=INK, width=int(10 * s))
    d.rounded_rectangle([x - 26 * s, y - 150 * s, x + 26 * s, y - 64 * s], radius=int(14 * s), fill=col, outline=INK, width=4)
    d.ellipse([x - 22 * s, y - 196 * s, x + 22 * s, y - 150 * s], fill=(238, 200, 172), outline=INK, width=4)
    d.chord([x - 24 * s, y - 204 * s, x + 24 * s, y - 166 * s], 180, 360, fill=(250, 240, 200), outline=INK, width=3)   # sun hat
    d.rounded_rectangle([x + 34 * s, y - 70 * s, x + 74 * s, y - 4 * s], radius=int(8 * s), fill=bag, outline=INK, width=4)
    d.line([(x + 26 * s, y - 100 * s), (x + 54 * s, y - 74 * s)], fill=INK, width=4)


def anim_oldcity(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    px = (t * 220) % (W + 600) - 300                          # plane
    py = 120 + math.sin(t) * 10
    d.polygon([(px - 90, py), (px + 90, py - 6), (px + 110, py + 6), (px - 90, py + 16)], fill=(250, 250, 255), outline=INK)
    d.polygon([(px - 10, py + 4), (px + 30, py + 4), (px - 30, py + 60)], fill=(230, 232, 240), outline=INK)
    d.polygon([(px - 80, py), (px - 70, py - 34), (px - 50, py)], fill=(230, 232, 240), outline=INK)
    cols = [(240, 120, 110), (110, 160, 230), (250, 210, 90), (140, 200, 150), (200, 150, 220)]
    for i in range(7):
        sp = 60 + (i % 3) * 18
        x = (i * 300 + t * sp) % (W + 300) - 150
        y = 900 + (i % 3) * 50
        tourist(d, x, y, 0.9 + (i % 3) * 0.12, cols[i % 5], t * 6 + i)


# ------------------------------------------------------------------ construction site
def loc_build():
    im, k = canvas((226, 230, 236))
    vgrad(k, 0, 0, W, 700, (186, 206, 236), (236, 232, 230))
    skyline(k, 700, (206, 212, 230), 12, 80, 260)
    k.d.rectangle(k.P(0, 700, W, H), fill=(196, 176, 150))
    # house frame (bricks)
    x0, y0 = 300, 420
    for r_ in range(8):
        for c_ in range(12 - (1 if r_ % 2 else 0)):
            x = x0 + c_ * 70 + (35 if r_ % 2 else 0)
            y = 700 - (r_ + 1) * 34
            k.rr(x, y, x + 68, y + 32, 3, (214, 130, 96), 2 * SS)
    k.rr(x0 + 300, 520, x0 + 440, 700, 4, (120, 90, 60))
    k.rr(x0 + 600, 540, x0 + 720, 640, 4, (170, 200, 230))
    # tower crane
    k.d.rectangle(k.P(1400, 120, 1440, 700), fill=(250, 200, 60), outline=INK, width=4 * SS)
    for y in range(140, 700, 40):
        k.ln([(1400, y), (1440, y + 40)], 3)
    k.rr(900, 110, 1700, 140, 4, (250, 200, 60))
    k.rr(1600, 140, 1680, 200, 4, (120, 126, 140))
    return finish(im)


def anim_build(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    tx = 950 + (math.sin(t * 0.6) * 0.5 + 0.5) * 380
    d.rectangle([tx - 24, 136, tx + 24, 156], fill=(70, 76, 96), outline=INK, width=3)
    hy = 300 + math.sin(t * 0.9) * 80
    d.line([(tx, 156), (tx, hy)], fill=INK, width=4)
    for j in range(3):
        d.rounded_rectangle([tx - 70 + j * 46, hy, tx - 26 + j * 46, hy + 28], radius=3, fill=(214, 130, 96), outline=INK, width=3)


LOCS = {n[4:]: f for n, f in globals().items() if n.startswith('loc_')}
FGS = {n[3:]: f for n, f in globals().items() if n.startswith('fg_')}
ANIMS = {n[5:]: f for n, f in globals().items() if n.startswith('anim_')}

if __name__ == '__main__':
    import sys
    outdir = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/w'
    for n, f in LOCS.items():
        im = f()
        if n in ANIMS:
            ANIMS[n](im, 1.3)
        if n in FGS:
            im.alpha_composite(FGS[n]())
        im.convert('RGB').resize((960, 540)).save(f'{outdir}/loc_{n}.jpg', quality=85)
    print('ok', list(LOCS))
