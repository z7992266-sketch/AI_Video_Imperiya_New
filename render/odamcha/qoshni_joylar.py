"""New pastel ink-style Akmal locations (26 Dec 2026, long "O'zbekiston va Qozog'iston 8 ta raqamda").
Same look as iqtisod_joylar.py (drawn once at 2x, ink outlines, soft pastel). Each loc_<name>() -> RGBA 1920x1080,
optional anim_<name>(img, t) for moving parts, fg_<name>() for a foreground layer over Akmal.
  steppe     — endless steppe road at golden hour, oil pumpjacks nodding, wind-blown grass, clouds drifting
  playground — city yard playground: swings, slide, strollers, kids running (births chapter)
  office     — office desk with laptop, salary chart on a screen, wall clock (salary chapter)
  border     — highway with trucks queuing at a generic checkpoint canopy, road sign with distances (trade chapter)
Everything drawn in code (free). No real logos or station names."""
import math, random
from PIL import Image, ImageDraw
from akmal_tik import K, SS, INK
from iqtisod_joylar import canvas, finish, vgrad, skyline

W, H = 1920, 1080


# ------------------------------------------------------------------ steppe + oil
def pumpjack_static(k, x, y, s):
    k.poly([(x - 90 * s, y), (x + 120 * s, y), (x + 110 * s, y - 16 * s), (x - 80 * s, y - 16 * s)], (150, 140, 130), 3 * SS)
    k.poly([(x - 10 * s, y - 16 * s), (x + 10 * s, y - 16 * s), (x + 4 * s, y - 150 * s), (x - 4 * s, y - 150 * s)], (120, 116, 130), 3 * SS)
    k.poly([(x - 50 * s, y - 16 * s), (x - 40 * s, y - 16 * s), (x + 2 * s, y - 150 * s)], (120, 116, 130), 3 * SS)


def loc_steppe():
    im, k = canvas((236, 214, 160))
    vgrad(k, 0, 0, W, 560, (250, 206, 160), (252, 236, 200))
    k.ell(1380, 300, 1560, 480, (255, 236, 170), 0)                       # low sun
    k.d.rectangle(k.P(0, 520, W, H), fill=(226, 196, 120))
    vgrad(k, 0, 520, W, H, (214, 190, 120), (236, 206, 130))
    # far hills
    k.d.polygon(k.P(0, 540, 300, 500, 640, 530, 980, 490, 1400, 525, 1920, 500, 1920, 560, 0, 560), fill=(206, 176, 128))
    # road to the horizon
    k.d.polygon(k.P(880, 540, 1000, 540, 1500, H, 380, H), fill=(120, 116, 124), outline=INK, width=4 * SS)
    for i in range(9):
        y0 = 560 + (i ** 1.7) * 9
        y1 = y0 + 8 + i * 4
        k.d.polygon(k.P(938 - i * 3, y0, 942 + i * 3, y0, 943 + i * 3.6, y1, 937 - i * 3.6, y1), fill=(250, 240, 210))
    # grass tufts
    r = random.Random(11)
    for _ in range(140):
        x, y = r.uniform(0, W), r.uniform(560, H)
        if 380 + (y - 540) * -0.95 < x < 1500 + (y - 1080) * 0.95 and y > 600 and abs(x - 940) < (y - 540) * 1.05: continue
        s = 0.4 + (y - 560) / 520
        for j in range(3):
            k.ln([(x + j * 6 * s, y), (x + j * 6 * s + r.uniform(-8, 8) * s, y - 26 * s)], max(1, 2 * s), (170, 150, 80))
    # pumpjack bases (beams drawn animated)
    for x, y, s in PJ:
        pumpjack_static(k, x, y, s)
    # power line poles
    for i in range(6):
        x = 120 + i * 300; y = 560 + i * 4
        k.ln([(x, y), (x, y - 120)], 4)
        k.ln([(x - 30, y - 110), (x + 30, y - 110)], 4)
    return finish(im)


PJ = [(260, 760, 1.25), (1560, 700, 0.95), (1760, 610, 0.55), (560, 600, 0.5)]


def anim_steppe(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(3):                                         # drifting clouds
        x = (i * 700 + t * 18) % (W + 400) - 200
        y = 120 + i * 70
        for j, (dx, r) in enumerate([(0, 50), (55, 66), (120, 48)]):
            d.ellipse([x + dx - r, y - r * 0.7, x + dx + r, y + r * 0.7], fill=(255, 248, 236, 210))
    for n, (x, y, s) in enumerate(PJ):                         # nodding pumpjack beams
        a = math.sin(t * 1.6 + n) * 0.22
        px, py = x, y - 150 * s
        L1, L2 = 150 * s, 95 * s
        hx, hy = px - math.cos(a) * L1, py + math.sin(a) * L1
        tx, ty = px + math.cos(a) * L2, py - math.sin(a) * L2
        d.line([(hx, hy), (tx, ty)], fill=INK, width=max(4, int(22 * s)))
        d.line([(hx, hy), (tx, ty)], fill=(80, 84, 104), width=max(2, int(14 * s)))
        d.pieslice([hx - 34 * s, hy - 40 * s, hx + 10 * s, hy + 40 * s], 90, 270, fill=(220, 160, 60), outline=INK, width=3)
        d.line([(hx - 12 * s, hy), (hx - 12 * s, y - 10 * s)], fill=INK, width=max(2, int(4 * s)))
        d.ellipse([tx - 26 * s, ty - 26 * s, tx + 26 * s, ty + 26 * s], fill=(70, 74, 94), outline=INK, width=3)
    for i in range(10):                                        # wind streaks
        p = (t * 0.6 + i / 10) % 1
        x = p * W; y = 600 + (i * 47) % 400
        d.line([(x, y), (x + 60, y - 4)], fill=(255, 250, 230, int(160 * math.sin(p * math.pi))), width=3)


# ------------------------------------------------------------------ playground
def loc_playground():
    im, k = canvas((214, 232, 220))
    vgrad(k, 0, 0, W, 600, (190, 214, 244), (232, 238, 244))
    skyline(k, 600, (210, 214, 232), 21, 160, 420)
    for i in range(7):                                         # apartment block windows
        x0 = 120 + i * 260
        k.rr(x0, 330, x0 + 200, 600, 6, (236, 226, 214), 3 * SS)
        for yy in range(350, 590, 50):
            for xx in range(x0 + 18, x0 + 190, 46):
                k.d.rectangle(k.P(xx, yy, xx + 28, yy + 30), fill=(176, 200, 230))
    k.d.rectangle(k.P(0, 600, W, H), fill=(170, 206, 140))
    k.d.polygon(k.P(200, 700, 1720, 700, 1900, H, 20, H), fill=(240, 214, 170), outline=INK, width=4 * SS)   # sand area
    # slide
    k.rr(1260, 560, 1290, 860, 6, (240, 120, 100)); k.rr(1380, 560, 1410, 860, 6, (240, 120, 100))
    k.rr(1240, 548, 1430, 580, 8, (250, 200, 80))
    k.poly([(1410, 570), (1440, 570), (1700, 860), (1650, 870)], (110, 170, 230), 4 * SS)
    for yy in range(600, 860, 50):
        k.ln([(1275, yy), (1395, yy)], 5)
    # swing frame
    k.ln([(380, 860), (480, 520), (580, 860)], 10, INK); k.ln([(380, 860), (480, 520), (580, 860)], 6, (110, 170, 230))
    k.ln([(760, 860), (860, 520), (960, 860)], 10, INK); k.ln([(760, 860), (860, 520), (960, 860)], 6, (110, 170, 230))
    k.ln([(480, 520), (860, 520)], 10, INK); k.ln([(480, 520), (860, 520)], 6, (110, 170, 230))
    # benches + trees
    for x in (90, 1780):
        k.rr(x - 20, 420, x + 20, 720, 8, (150, 110, 80))
        k.ell(x - 130, 260, x + 130, 520, (120, 180, 100))
    return finish(im)


def stroller(d, x, y, s, col):
    d.pieslice([x - 60 * s, y - 100 * s, x + 50 * s, y + 10 * s], 180, 360, fill=col, outline=INK, width=4)
    d.rounded_rectangle([x - 60 * s, y - 46 * s, x + 50 * s, y], radius=10, fill=col, outline=INK, width=4)
    d.line([(x + 50 * s, y - 40 * s), (x + 90 * s, y - 100 * s)], fill=INK, width=5)
    for wx in (x - 40 * s, x + 30 * s):
        d.ellipse([wx - 16 * s, y - 4 * s, wx + 16 * s, y + 28 * s], fill=(70, 74, 94), outline=INK, width=3)


def kid(d, x, y, s, col, ph):
    sw = math.sin(ph) * 18 * s
    d.line([(x, y - 40 * s), (x - sw, y)], fill=INK, width=int(8 * s)); d.line([(x, y - 40 * s), (x + sw, y)], fill=INK, width=int(8 * s))
    d.rounded_rectangle([x - 18 * s, y - 90 * s, x + 18 * s, y - 36 * s], radius=int(10 * s), fill=col, outline=INK, width=3)
    d.line([(x - 16 * s, y - 80 * s), (x - 30 * s - sw * 0.6, y - 52 * s)], fill=INK, width=int(7 * s))
    d.line([(x + 16 * s, y - 80 * s), (x + 30 * s + sw * 0.6, y - 52 * s)], fill=INK, width=int(7 * s))
    d.ellipse([x - 18 * s, y - 128 * s, x + 18 * s, y - 90 * s], fill=(238, 200, 172), outline=INK, width=3)
    d.chord([x - 19 * s, y - 130 * s, x + 19 * s, y - 104 * s], 180, 360, fill=(46, 38, 44))


def anim_playground(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for n, px in enumerate((560, 760)):                        # swings
        a = math.sin(t * 2.4 + n * 1.5) * 0.5
        ex, ey = px + math.sin(a) * 260, 520 + math.cos(a) * 260
        d.line([(px - 20, 520), (ex - 20, ey)], fill=INK, width=4); d.line([(px + 20, 520), (ex + 20, ey)], fill=INK, width=4)
        d.rounded_rectangle([ex - 40, ey - 8, ex + 40, ey + 10], radius=5, fill=(250, 200, 80), outline=INK, width=3)
        kid(d, ex, ey + 4, 0.8, [(240, 120, 140), (120, 190, 120)][n], 0.0)
    for i, (col, sp) in enumerate([((240, 160, 80), 120), ((150, 120, 210), 160), ((90, 170, 220), 140)]):   # kids running
        x = (i * 640 + t * sp) % (W + 200) - 100
        kid(d, x, 980 - i * 40, 1.1 - i * 0.1, col, t * 9 + i)
    sx = 1080 + math.sin(t * 0.7) * 120                        # stroller pushed back and forth
    stroller(d, sx, 930, 1.1, (240, 170, 190))
    stroller(d, 260 + math.sin(t * 0.5 + 1) * 60, 1000, 1.0, (150, 200, 240))


# ------------------------------------------------------------------ office
def loc_office():
    im, k = canvas((234, 230, 240))
    vgrad(k, 0, 0, W, 760, (236, 232, 244), (222, 220, 236))
    k.rr(1180, 90, 1800, 520, 14, (190, 210, 236))                    # big window with city
    vgrad(k, 1196, 106, 1784, 504, (186, 206, 240), (236, 232, 240))
    skyline(k, 504, (200, 204, 228), 5, 80, 320, 1196, 1784)
    k.ln([(1490, 92), (1490, 518)], 8)
    k.ell(860, 110, 1020, 270, (255, 255, 255))                       # wall clock
    k.ln([(940, 190), (940, 130)], 6); k.ln([(940, 190), (985, 205)], 6)
    k.rr(120, 140, 640, 470, 12, (250, 250, 252))                     # whiteboard with salary chart
    for i, h in enumerate([90, 130, 120, 170, 210, 250]):
        k.rr(170 + i * 75, 430 - h, 220 + i * 75, 430, 4, [(150, 190, 240), (120, 200, 160)][i % 2], 3 * SS)
    k.ln([(160, 430), (610, 430)], 4)
    k.d.rectangle(k.P(0, 760, W, H), fill=(196, 170, 140))            # floor
    k.rr(-20, 700, W + 20, 790, 10, (170, 130, 100))                  # desk
    k.rr(1240, 520, 1620, 720, 12, (70, 76, 96))                      # laptop
    k.rr(1262, 540, 1598, 700, 8, (200, 226, 250), 3 * SS)
    k.poly([(1200, 720), (1660, 720), (1700, 750), (1160, 750)], (150, 156, 176), 4 * SS)
    k.rr(1700, 620, 1790, 720, 14, (240, 240, 244))                   # mug
    k.rr(300, 640, 560, 700, 6, (250, 250, 250))                      # papers
    k.rr(320, 620, 580, 680, 6, (255, 246, 220))
    return finish(im)


def anim_office(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(t * 2) % 7                                               # screen chart growing
    for i in range(min(6, n + 1)):
        h = [40, 60, 55, 80, 100, 120][i]
        d.rectangle([1290 + i * 48, 690 - h, 1320 + i * 48, 690], fill=(70, 160, 110), outline=INK, width=2)
    for j in range(3):                                               # coffee steam
        p = (t * 0.4 + j / 3) % 1
        x = 1745 + math.sin(p * 7 + j) * 10; y = 610 - p * 90
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(255, 255, 255, int(150 * (1 - p))))
    a = t * 0.8                                                      # clock second hand
    d.line([(940, 190), (940 + math.sin(a) * 62, 190 - math.cos(a) * 62)], fill=(220, 60, 60), width=3)


# ------------------------------------------------------------------ border / trade road
def loc_border():
    im, k = canvas((226, 226, 214))
    vgrad(k, 0, 0, W, 520, (180, 206, 240), (236, 236, 230))
    k.d.polygon(k.P(0, 520, 420, 470, 900, 500, 1400, 460, 1920, 500, 1920, 540, 0, 540), fill=(200, 196, 170))
    k.d.rectangle(k.P(0, 530, W, H), fill=(196, 206, 150))
    k.d.polygon(k.P(0, 640, W, 600, W, 860, 0, 900), fill=(126, 122, 132), outline=INK, width=4 * SS)  # road
    for x in range(0, W, 160):
        y = 770 - x * 0.04
        k.d.rectangle(k.P(x, y - 4, x + 90, y + 4), fill=(250, 240, 200))
    # generic checkpoint canopy
    k.rr(1180, 380, 1760, 430, 8, (236, 236, 240))
    k.d.rectangle(k.P(1180, 430, 1760, 446), fill=(70, 140, 220))
    for x in (1210, 1460, 1720):
        k.rr(x, 430, x + 26, 640, 4, (220, 220, 228))
    k.rr(1490, 560, 1580, 650, 6, (240, 240, 244))                    # booth
    k.rr(1505, 575, 1565, 610, 4, (176, 200, 230), 3 * SS)
    # road sign with distances (generic)
    k.rr(160, 360, 172, 640, 3, (200, 200, 210))
    k.rr(60, 300, 520, 420, 12, (70, 140, 100))
    return finish(im)


def truck(d, x, y, s, col):
    d.rounded_rectangle([x - 170 * s, y - 120 * s, x + 60 * s, y], radius=8, fill=col, outline=INK, width=4)
    d.rounded_rectangle([x + 60 * s, y - 90 * s, x + 140 * s, y], radius=12, fill=(236, 236, 240), outline=INK, width=4)
    d.rectangle([x + 84 * s, y - 80 * s, x + 128 * s, y - 50 * s], fill=(176, 200, 230), outline=INK, width=2)
    for wx in (x - 130 * s, x - 60 * s, x + 100 * s):
        d.ellipse([wx - 20 * s, y - 14 * s, wx + 20 * s, y + 26 * s], fill=(60, 64, 84), outline=INK, width=3)


def anim_border(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    from long_yoqilgi_20261223 import font, ANTON
    d.text((290, 336), "TOSHKENT  →", fill=(255, 255, 255), anchor='mm', font=font(ANTON, 40))
    d.text((290, 388), "CHIMKENT  ←", fill=(255, 255, 255), anchor='mm', font=font(ANTON, 40))
    cols = [(230, 120, 90), (90, 150, 220), (240, 200, 80), (120, 180, 120), (200, 120, 180)]
    for i in range(5):                                               # trucks rolling in both lanes
        x = (i * 520 + t * 90) % (W + 600) - 300
        truck(d, x, 735 - x * 0.04, 0.9, cols[i])
    for i in range(3):
        x = W + 300 - ((i * 760 + t * 120) % (W + 600))
        truck(d, x, 860 - x * 0.04, 1.05, cols[(i + 2) % 5])
    if int(t * 1.5) % 2 == 0:                                        # barrier light blink
        d.ellipse([1586, 556, 1606, 576], fill=(250, 80, 80), outline=INK, width=2)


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
        im.convert('RGB').resize((960, 540)).save(f'{outdir}/loc_{n}.jpg', quality=85)
    print('ok', list(LOCS))
