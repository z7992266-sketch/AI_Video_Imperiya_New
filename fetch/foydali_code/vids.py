import sys, math, random
sys.path.insert(0, '/home/claude/foy')
from eng import *
from words import A, B
from PIL import Image, ImageDraw

TEMPO = 1.1

def gauge(d, cx, cy, r, val, limit=None):
    d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=(25, 25, 32), outline=(90, 90, 110), width=8)
    def ang(v): return math.radians(225 - 270 * v / 200)
    for v in range(0, 201, 10):
        a = ang(v); r1 = r - (34 if v % 20 == 0 else 18)
        col = RED if v >= 140 else WHITE
        d.line([(cx + r1 * math.cos(a), cy - r1 * math.sin(a)), (cx + (r - 4) * math.cos(a), cy - (r - 4) * math.sin(a))], fill=col, width=6 if v % 20 == 0 else 3)
        if v % 40 == 0:
            rr = r - 70
            d.text((cx + rr * math.cos(a), cy - rr * math.sin(a)), str(v), font=F(int(r * 0.15), 'bold'), fill=WHITE, anchor='mm')
    if limit is not None:
        a = ang(limit)
        d.line([(cx + (r - 40) * math.cos(a), cy - (r - 40) * math.sin(a)), (cx + (r + 14) * math.cos(a), cy - (r + 14) * math.sin(a))], fill=YEL, width=10)
    a = ang(val)
    d.line([(cx, cy), (cx + (r - 30) * math.cos(a), cy - (r - 30) * math.sin(a))], fill=RED, width=12)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=RED, outline=WHITE, width=5)

def money(d, t, t0, t1, target, y, col=YEL, sz=140, suffix=" SO'M"):
    if t < t0: return
    v = target * ease((t - t0) / max(0.05, t1 - t0))
    s = 1 + 0.08 * max(0, 1 - abs(t - t1) / 0.15)
    text(d, (540, y), numfmt(v) + suffix, int(sz * s), fill=col, stroke=10)

def thermo(d, x, y0, y1, frac, col=RED):
    d.rounded_rectangle([x - 40, y0, x + 40, y1], 40, fill=(235, 235, 240), outline=BLK, width=6)
    d.ellipse([x - 75, y1 - 40, x + 75, y1 + 110], fill=col, outline=BLK, width=6)
    top = y1 - (y1 - y0 - 30) * frac
    d.rounded_rectangle([x - 22, top, x + 22, y1 + 10], 22, fill=col)
    for k in range(6):
        yy = y0 + 40 + k * (y1 - y0 - 60) / 5
        d.line([(x + 40, yy), (x + 70, yy)], fill=WHITE, width=5)

def disc(img, cx, cy, r, ang, heat):
    d = ImageDraw.Draw(img)
    glow = (int(lerp(120, 255, heat)), int(lerp(120, 90, heat)), int(lerp(130, 30, heat)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=glow, outline=BLK, width=10)
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=(70, 70, 80), outline=BLK, width=8)
    for k in range(18):
        a = ang + k * 2 * math.pi / 18
        for rr in (0.6, 0.78):
            px, py = cx + r * rr * math.cos(a + rr), cy + r * rr * math.sin(a + rr)
            d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(40, 30, 30))
    for k in range(5):
        a = ang + k * 2 * math.pi / 5
        px, py = cx + r * 0.25 * math.cos(a), cy + r * 0.25 * math.sin(a)
        d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(200, 200, 210))
    # caliper
    d.rounded_rectangle([cx + r * 0.55, cy - r * 0.55, cx + r * 1.08, cy + r * 0.25], 40, fill=RED, outline=BLK, width=8)
    text(d, (cx + r * 0.82, cy - r * 0.15), 'DOT4', 40, fill=WHITE, stroke=4)

def bottle(d, cx, cy, level, col=(205, 150, 40), wcol=None):
    d.rounded_rectangle([cx - 140, cy - 190, cx + 140, cy + 210], 50, fill=(60, 60, 75), outline=WHITE, width=8)
    d.rectangle([cx - 60, cy - 260, cx + 60, cy - 190], fill=(230, 60, 60), outline=WHITE, width=6)
    top = cy + 200 - 380 * level
    d.rounded_rectangle([cx - 128, top, cx + 128, cy + 198], 40, fill=col)
    if wcol:
        d.rounded_rectangle([cx - 128, cy + 120, cx + 128, cy + 198], 40, fill=wcol)
    text(d, (cx, cy - 20), 'DOT 4', 58, fill=WHITE, stroke=6)

def drop(d, x, y, s=1.0, col=(90, 170, 255)):
    d.polygon([(x, y - 40 * s), (x - 24 * s, y), (x + 24 * s, y)], fill=col)
    d.ellipse([x - 24 * s, y - 22 * s, x + 24 * s, y + 26 * s], fill=col)

def cta(img, d, t, t0):
    text(d, (540, 520), "SAQLAB QO'YING", 110, fill=YEL, stroke=10)
    k = ease((t - t0) / 0.3)
    # bookmark
    bx, by = 370, 880; s = lerp(0.3, 1, k)
    d.polygon([(bx - 90 * s, by - 150 * s), (bx + 90 * s, by - 150 * s), (bx + 90 * s, by + 150 * s), (bx, by + 70 * s), (bx - 90 * s, by + 150 * s)], fill=YEL, outline=BLK)
    # paper plane flying
    px = lerp(560, 760, ease((t - t0 - 0.6) / 0.6)); py = lerp(950, 820, ease((t - t0 - 0.6) / 0.6))
    d.polygon([(px - 110, py), (px + 120, py - 90), (px - 30, py + 40)], fill=WHITE, outline=BLK)
    d.polygon([(px - 30, py + 40), (px + 120, py - 90), (px - 10, py + 110)], fill=(190, 200, 220), outline=BLK)
    if t > t0 + 0.9:
        text(d, (540, 1120), "DO'STINGIZGA YUBORING", 80, fill=WHITE, stroke=8)

# ------------------------------------------------------------- VIDEO A
def frameA(tv):
    dur = 32.48 / TEMPO + 0.5
    if tv > dur - 0.35: tv = 0.25  # loop back to hook
    t = tv * TEMPO
    img = bg(t, (20, 24, 44) if t < 20.85 else (44, 18, 22))
    d = ImageDraw.Draw(img)
    if t < 3.0:
        img = flash(img, RED, 0.18 + 0.12 * math.sin(t * 18)); d = ImageDraw.Draw(img)
        disc(img, 540, 1030, 200, t * 9, 0.5 + 0.5 * abs(math.sin(t * 4)))
        d = ImageDraw.Draw(img)
        # sparks
        rnd = random.Random(int(t * 30))
        for _ in range(14):
            a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(215, 280)
            x, y = 540 + rr * math.cos(a), 1030 + rr * math.sin(a)
            if 770 < y < 1220: d.line([(x, y), (x + 30 * math.cos(a), y + 30 * math.sin(a))], fill=(255, 190, 60), width=6)
        text(d, (540, 420), 'TORMOZ', 140, fill=YEL, stroke=12)
        text(d, (540, 555), 'SUYUQLIGINI', 130, fill=YEL, stroke=12)
        text(d, (540, 700), 'ALMASHTIRMAYSIZMI?', 120, fill=YEL, stroke=12)
        stamp(img, 'XATO!', 2.3, t, (540, 1030))
    elif t < 4.9:
        text(d, (540, 520), "ENG QIZIG'I —", 110, fill=WHITE, stroke=10)
        text(d, (540, 660), 'OXIRIDA', 130, fill=YEL, stroke=11)
        s = 1 + 0.12 * math.sin(t * 8)
        lay = Image.new('RGBA', (500, 500), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        dd.text((250, 250), '?', font=F(int(380 * s)), fill=YEL + (255,), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 255))
        lay = lay.rotate(math.sin(t * 5) * 20, resample=Image.BICUBIC)
        img.paste(lay, (290, 740), lay)
    elif t < 9.5:
        badge(d, 1, 4.9, t)
        text(d, (540, 480), 'YANGI SUYUQLIK', 96, fill=YEL, stroke=10)
        fr = ease((t - 6.6) / 1.2) * 0.92
        thermo(d, 300, 600, 1080, fr)
        v = 230 * ease((t - 6.6) / 1.1)
        text(d, (700, 800), f'{int(v)}°C', 170, fill=WHITE if t < 7.7 else (255, 120, 60), stroke=11)
        if t > 8.2: text(d, (700, 980), 'DAN YUQORIDA', 64, fill=WHITE, stroke=7)
        if t > 8.7: text(d, (700, 1080), 'QAYNAYDI', 64, fill=YEL, stroke=7)
    elif t < 12.3:
        badge(d, 2, 9.5, t)
        text(d, (540, 480), 'HAVODAN NAMLIK', 100, fill=YEL, stroke=10)
        # cloud
        for cx, cy, r in ((420, 640, 70), (510, 610, 90), (610, 640, 75), (520, 670, 70)):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 215, 235))
        bottle(d, 540, 960, 0.75)
        for k in range(5):
            ph = ((t - 9.6) * 1.4 + k * 0.2) % 1.0
            drop(d, 450 + k * 45, lerp(720, 860, ph), 0.8)
        if t > 11.1: text(d, (540, 1215), 'TORTADI!', 76, fill=WHITE, stroke=8)
    elif t < 17.1:
        text(d, (540, 470), '+3,5% SUV', 130, fill=(110, 190, 255), stroke=11)
        bottle(d, 290, 960, 0.75, wcol=(90, 170, 255))
        for k in range(3):
            ph = ((t - 12.3) * 1.2 + k * 0.33) % 1.0
            drop(d, 230 + k * 60, lerp(620, 760, ph), 0.7)
        if t < 14.6: v = 230
        else: v = 230 - 75 * ease((t - 14.6) / 1.2)
        col = WHITE if t < 14.6 else RED
        text(d, (720, 900), f'{int(round(v))}°C', 160, fill=col, stroke=11)
        if t > 14.7:
            d.polygon([(690, 1010), (750, 1010), (720, 1080)], fill=RED)
            d.rectangle([705, 980, 735, 1012], fill=RED)
        if t > 16.2: text(d, (720, 1150), 'DA QAYNAYDI!', 64, fill=YEL, stroke=7)
        if 12.5 < t < 14.6: text(d, (720, 1050), 'oldin', 56, fill=(200, 200, 200), stroke=5, w='bold')
    elif t < 20.85:
        badge(d, 3, 17.1, t)
        text(d, (540, 480), 'HAR 2 YILDA', 120, fill=YEL, stroke=11)
        cx, cy, r = 540, 880, 240
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(70, 70, 90), width=34)
        k = ease((t - 17.6) / 1.8)
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * k, fill=GRN, width=34)
        text(d, (cx, cy - 30), str(1 if k < 0.5 else 2), 200, fill=WHITE, stroke=10)
        text(d, (cx, cy + 110), 'YIL', 80, fill=WHITE, stroke=8)
        if t > 19.7: text(d, (540, 1190), 'ALMASHTIRING!', 84, fill=GRN, stroke=8)
    elif t < 27.2:
        img = flash(img, RED, 0.08 + 0.08 * math.sin(t * 10)); d = ImageDraw.Draw(img)
        text(d, (540, 420), 'ASLIDA...', 120, fill=YEL, stroke=11)
        # brake line tube
        d.rounded_rectangle([90, 560, 990, 700], 70, fill=(205, 150, 40), outline=WHITE, width=8)
        rnd = random.Random(7)
        nb = int(14 * ease((t - 22.3) / 1.5))
        for i in range(nb):
            x0 = rnd.uniform(140, 940); r0 = rnd.uniform(16, 42)
            x = (x0 + (t - 22) * 60 * rnd.uniform(0.6, 1.4)) % 860 + 120
            y = 630 + 25 * math.sin(t * 3 + i)
            r = r0 * (0.8 + 0.2 * math.sin(t * 6 + i))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(150, 150, 150), width=3)
        if t > 22.4: text(d, (540, 765), "BUG' PUFAKLARI", 74, fill=WHITE, stroke=7)
        # pedal
        pk = ease((t - 24.4) / 0.6) + 0.06 * math.sin(t * 14) * (t > 25)
        a = math.radians(lerp(-20, 25, pk))
        px, py = 150, 990
        ex, ey = px + 280 * math.cos(a), py + 280 * math.sin(a)
        d.line([(px, py), (ex, ey)], fill=(170, 170, 180), width=30)
        d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=(120, 120, 130))
        d.rounded_rectangle([ex - 20, ey - 80, ex + 40, ey + 80], 14, fill=(60, 60, 70), outline=WHITE, width=5)
        if t > 24.5:
            text(d, (740, 900), 'PEDAL', 90, fill=WHITE, stroke=9)
            text(d, (740, 1000), 'YUMSHAYDI!', 84, fill=RED, stroke=9, maxw=560)
        pass
    elif t < 29.8:
        cta(img, d, t, 27.2)
    else:
        text(d, (540, 520), 'SIZ-CHI?', 130, fill=YEL, stroke=11)
        text(d, (540, 760), 'OXIRGI MARTA', 100, fill=WHITE, stroke=10)
        text(d, (540, 890), 'QACHON', 120, fill=YEL, stroke=10)
        text(d, (540, 1020), 'ALMASHTIRGANSIZ?', 100, fill=WHITE, stroke=10)
    captions(d, A, t)
    return img

# ------------------------------------------------------------- VIDEO B
def police(img, t, amt=0.22):
    return flash(img, RED if int(t * 6) % 2 == 0 else BLUE, amt)

def footer(d):
    text(d, (540, 1430), "1 BHM = 440 000 so'm  ·  MJtK 128³-modda", 48, fill=(220, 220, 230), stroke=5, w='bold')

def section(d, t, n, t0, label, lim_over, val_t, target, bhm):
    badge(d, n, t0, t)
    text(d, (540, 480), label, 104, fill=YEL, stroke=10)
    v = lerp(60, 60 + lim_over, ease((t - t0 - 0.6) / 1.4)) + 3 * math.sin(t * 9)
    gauge(d, 540, 800, 200, v, limit=60)
    money(d, t, val_t, val_t + 0.9, target, 1100, col=YEL if target < 2e6 else (255, 90, 70), sz=130)
    if t > val_t + 0.9: text(d, (540, 1205), bhm, 60, fill=WHITE, stroke=6)

def frameB(tv):
    dur = 32.32 / TEMPO + 0.5
    if tv > dur - 0.35: tv = 0.25
    t = tv * TEMPO
    img = bg(t, (16, 30, 26) if t < 20 else (44, 18, 22))
    d = ImageDraw.Draw(img)
    if t < 3.44:
        img = police(img, t, 0.25); d = ImageDraw.Draw(img)
        v = 120 + 75 * math.sin(t * 7)
        gauge(d, 540, 1030, 200, v, limit=60)
        on = int(t * 6) % 2
        d.rounded_rectangle([330, 360, 750, 440], 30, fill=(30, 30, 40), outline=WHITE, width=5)
        d.rounded_rectangle([345, 372, 535, 428], 22, fill=RED if on else (90, 30, 30))
        d.rounded_rectangle([545, 372, 735, 428], 22, fill=(90, 120, 255) if not on else (30, 40, 90))
        rnd = random.Random(3)
        for i in range(10):
            ph = (t * 0.9 + i * 0.1) % 1.0
            x = 540 + (rnd.uniform(-1, 1)) * 520 * ph; y = 1030 - 180 * ph + 300 * ph * ph
            lay = Image.new('RGBA', (180, 90), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.rounded_rectangle([2, 2, 178, 88], 10, fill=(60, 170, 90, 255), outline=(20, 80, 40, 255), width=5)
            dd.text((90, 45), "so'm", font=F(34, 'bold'), fill=(230, 255, 230, 255), anchor='mm')
            lay = lay.rotate(t * 200 * (1 if i % 2 else -1) + i * 40, expand=True)
            if 830 < y < 1180: img.paste(lay, (int(x - lay.size[0] / 2), int(y - lay.size[1] / 2)), lay)
        d = ImageDraw.Draw(img)
        text(d, (540, 590), "2 200 000 SO'M", 140, fill=YEL, stroke=12)
        text(d, (540, 730), 'BIR LAHZADA!', 124, fill=YEL, stroke=12)
    elif t < 5.36:
        text(d, (540, 520), "ENG QIZIG'I —", 110, fill=WHITE, stroke=10)
        text(d, (540, 660), 'OXIRIDA', 130, fill=YEL, stroke=11)
        s = 1 + 0.12 * math.sin(t * 8)
        lay = Image.new('RGBA', (500, 500), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        dd.text((250, 250), '?', font=F(int(380 * s)), fill=YEL + (255,), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 255))
        lay = lay.rotate(math.sin(t * 5) * 20, resample=Image.BICUBIC)
        img.paste(lay, (290, 740), lay)
    elif t < 10.6:
        section(d, t, 1, 5.36, '+20 KM/SOAT GACHA', 20, 9.0, 440000, '1 BHM'); footer(d)
    elif t < 15.0:
        section(d, t, 2, 10.6, '+20 … 40 KM/SOAT', 40, 13.17, 2200000, '5 BHM'); footer(d)
    elif t < 19.96:
        img = police(img, t, 0.1); d = ImageDraw.Draw(img)
        section(d, t, 3, 15.0, '+40 … 60 KM/SOAT', 60, 17.54, 3960000, '9 BHM'); footer(d)
    elif t < 24.2:
        text(d, (540, 420), 'ASLIDA...', 120, fill=YEL, stroke=11)
        d.rounded_rectangle([60, 560, 1020, 740], 30, fill=(30, 60, 40), outline=GRN, width=6)
        text(d, (300, 650), '+20 KM', 100, fill=WHITE, stroke=8)
        text(d, (760, 650), '440 000', 100, fill=GRN, stroke=8)
        if t > 20.75:
            k = ease((t - 20.75) / 0.25)
            y = lerp(1000, 860, k)
            d.rounded_rectangle([60, y - 90, 1020, y + 90], 30, fill=(70, 20, 20), outline=RED, width=6)
            text(d, (300, y), '+21 KM', 100, fill=WHITE, stroke=8)
            text(d, (760, y), '2 200 000', 96, fill=(255, 90, 70), stroke=8)
        if t > 22.6: stamp(img, '×5', 22.6, t, (540, 1100), sz=170, ang=-8)
        footer(d)
    elif t < 27.6:
        img = police(img, t, 0.2); d = ImageDraw.Draw(img)
        text(d, (540, 480), "+60 KM DAN KO'P", 104, fill=YEL, stroke=10)
        v = lerp(60, 135, ease((t - 24.3) / 1.2)) + 4 * math.sin(t * 11)
        gauge(d, 540, 800, 200, v, limit=60)
        money(d, t, 25.7, 26.9, 6600000, 1100, col=(255, 80, 60), sz=140)
        if t > 26.9: text(d, (540, 1205), '15 BHM', 60, fill=WHITE, stroke=6)
        footer(d)
    elif t < 30.3:
        cta(img, d, t, 27.6)
    else:
        text(d, (540, 560), 'SIZ QANCHA', 120, fill=WHITE, stroke=10)
        text(d, (540, 700), 'TEZLIKDA', 130, fill=YEL, stroke=11)
        text(d, (540, 840), 'HAYDAYSIZ?', 130, fill=YEL, stroke=11)
        gauge(d, 540, 1100, 120, 60 + 20 * math.sin(t * 3), limit=60)
    captions(d, B, t)
    return img

if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'still':
        for v, fn in (('a', frameA), ('b', frameB)):
            for tt in [float(x) for x in sys.argv[2].split(',')]:
                fn(tt).save(f'/home/claude/foy/qa_{v}_{tt:05.2f}.png')
    else:
        fn = frameA if which == 'a' else frameB
        L = (32.48 if which == 'a' else 32.32) / TEMPO + 0.5
        rc = render(f'/home/claude/foy/{which}_raw.mp4', L, fn, f'/home/claude/foy/{which}_voice.mp3', TEMPO)
        print('rc', rc)
