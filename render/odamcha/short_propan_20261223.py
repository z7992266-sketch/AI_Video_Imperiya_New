"""Taqqos YOQILG'I #2 PROPAN — B-variant cinematic flat-cartoon Short (1080x1920, 30 fps).
Reuses helpers/scenes of short_metan_20261222.py. Usage: python3 short_propan_20261223.py OUTDIR [--preview t1,t2,...]
"""
import math, os, sys, json, random
from multiprocessing import Pool
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import short_metan_20261222 as B  # noqa
from short_metan_20261222 import (W, H, FPS, FB, font, clamp, ease_out, ease_io, back_out, lerp, paste_c, paste_feet,
                                  tsp, grad, NIGHT, snow, sunburst, cached, road_world, push, gauge, check_mark,
                                  draw_stamp, shake_amt, sc_drive, sc_nega, icon_car)
from odamcha import draw_odamcha, draw_taxi, draw_face_big  # noqa

ASSET = os.path.join(os.path.dirname(HERE), 'assets', 'taqqos_20261223_propan')
DUR = 44.9
WORDS = json.load(open(os.path.join(ASSET, 'words.json')))

PROP = (60, 150, 240)     # propane = blue
BUT = (255, 150, 40)      # butane = orange
INK = (30, 32, 44)

# ---------------- subtitle pill (own words) ----------------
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
        d.text((x, 62), ww, font=f, fill=(255, 214, 10) if active else (255, 255, 255), anchor='lm')
        x += wd + sp
    paste_c(img, ov, 540, 1440, scale)

# ---------------- drawing helpers ----------------
def cylinder(sz=420, fill_k=1.0, layers=None, t=0.0, label="GAZ"):
    """Gas cylinder (ballon) cutaway. layers = list of (frac, colour) bottom-up."""
    s = 2; Wc, Hc = int(sz * 0.62 * s), int(sz * s)
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = Wc / 10
    d.rounded_rectangle([u * 3.2, 0, u * 6.8, u * 1.6], radius=u * 0.4, fill=(120, 124, 140))
    d.rounded_rectangle([u * 2.4, u * 1.2, u * 7.6, u * 2.2], radius=u * 0.4, fill=(150, 156, 170))
    body = [u * 0.4, u * 2, u * 9.6, Hc - u * 0.2]
    d.rounded_rectangle(body, radius=u * 3, fill=(236, 240, 248), outline=INK, width=int(u * 0.35))
    inner = [u * 1.0, u * 2.6, u * 9.0, Hc - u * 0.8]
    ih = inner[3] - inner[1]
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(inner, radius=u * 2.4, fill=255)
    liq = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(liq)
    layers = layers or [(1.0, PROP)]
    y = inner[3]
    tot = ih * 0.9 * fill_k
    for i, (fr, col) in enumerate(layers):
        hh = tot * fr
        top = y - hh
        pts = [(inner[0], y)]
        for j in range(41):
            x = inner[0] + j * (inner[2] - inner[0]) / 40
            wob = 6 * s * math.sin(j / 4 + t * 7 + i) if i == len(layers) - 1 else 0
            pts.append((x, top + wob))
        pts.append((inner[2], y))
        ld.polygon(pts, fill=col + (255,))
        y = top
    liq.putalpha(Image.composite(liq.getchannel('A'), Image.new('L', im.size, 0), mask))
    im.alpha_composite(liq)
    if label:
        f = font(FB, int(u * 1.5))
        d.rounded_rectangle([u * 1.6, Hc * 0.18, u * 8.4, Hc * 0.18 + u * 2.2], radius=u * 0.5, fill=(255, 255, 255, 230))
        d.text((Wc / 2, Hc * 0.18 + u * 1.1), label, font=f, fill=(200, 30, 40), anchor='mm')
    return im.resize((Wc // s, Hc // s), Image.LANCZOS)

def molecule(r, col, txt=None):
    s = 2; R = r * s
    im = Image.new('RGBA', (R * 2 + 8, R * 2 + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4, 4, R * 2 + 4, R * 2 + 4], fill=col, outline=INK, width=max(2, R // 8))
    d.ellipse([R * 0.55, R * 0.45, R * 0.95, R * 0.85], fill=(255, 255, 255, 150))
    if txt:
        d.text((R + 4, R + 4), txt, font=font(FB, int(R * 0.8)), fill=(255, 255, 255), anchor='mm', stroke_width=max(2, R // 14), stroke_fill=INK)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def thermometer(img, tx, ty, lvl, hgt=600):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([tx - 38, ty, tx + 38, ty + hgt], radius=38, fill=(245, 248, 255), outline=INK, width=8)
    d.ellipse([tx - 70, ty + hgt - 40, tx + 70, ty + hgt + 100], fill=(230, 40, 50), outline=INK, width=8)
    top = ty + hgt - 20 - lvl * (hgt - 60)
    d.rounded_rectangle([tx - 18, top, tx + 18, ty + hgt], radius=18, fill=(230, 40, 50))
    for i in range(7):
        yy = ty + 60 + i * (hgt - 120) / 6
        d.line([(tx + 46, yy), (tx + 76, yy)], fill=(255, 255, 255), width=6)

def bottle(sz, col, lvl_k, label, t):
    s = 2; Wb, Hb = int(sz * 0.6 * s), int(sz * s)
    im = Image.new('RGBA', (Wb, Hb), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = Wb / 10
    d.rounded_rectangle([u * 3.4, 0, u * 6.6, u * 1.8], radius=u * 0.4, fill=(80, 84, 100))
    d.rounded_rectangle([u * 0.6, u * 1.6, u * 9.4, Hb - u * 0.2], radius=u * 1.6, fill=(230, 240, 252, 230), outline=INK, width=int(u * 0.3))
    top = Hb - u * 0.8 - (Hb - u * 3.2) * lvl_k
    pts = [(u * 1.2, Hb - u * 0.8)]
    for j in range(31):
        x = u * 1.2 + j * u * 7.6 / 30
        pts.append((x, top + 5 * s * math.sin(j / 3 + t * 6)))
    pts.append((u * 8.8, Hb - u * 0.8))
    d.polygon(pts, fill=col)
    d.text((Wb / 2, Hb * 0.62), "1 L", font=font(FB, int(u * 2.2)), fill=(255, 255, 255), anchor='mm', stroke_width=int(u * 0.25), stroke_fill=INK)
    out = im.resize((Wb // s, Hb // s), Image.LANCZOS)
    return out

def energy_bar(img, x, y, w, h, k, col, txt):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=(255, 255, 255, 60), outline=(255, 255, 255), width=5)
    if k > 0.02:
        d.rounded_rectangle([x + 8, y + 8, x + 8 + (w - 16) * k, y + h - 8], radius=(h - 16) // 2, fill=col)
    d.text((x + w / 2, y + h / 2), txt, font=font(FB, int(h * 0.5)), fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=INK)

# ---------------- scenes ----------------
def sc_split(t, lt, dur):
    """YOZ (top, sunny, long distance) vs QISH (bottom, snowy, short)."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    top = grad(W, 960, (90, 180, 250), (190, 230, 255)); img.alpha_composite(top, (0, 0))
    bot = grad(W, 960, (24, 34, 80), (70, 96, 170)); img.alpha_composite(bot, (0, 960))
    d = ImageDraw.Draw(img, 'RGBA')
    # sun
    sx, sy = 880, 280
    for i in range(12):
        a = t * 1.5 + i * math.pi / 6
        d.line([(sx + math.cos(a) * 90, sy + math.sin(a) * 90), (sx + math.cos(a) * 130, sy + math.sin(a) * 130)], fill=(255, 200, 40), width=12)
    d.ellipse([sx - 70, sy - 70, sx + 70, sy + 70], fill=(255, 214, 40))
    # roads
    d.rectangle([0, 760, W, 900], fill=(70, 74, 88)); d.rectangle([0, 1720, W, 1860], fill=(70, 74, 88))
    d.rectangle([0, 1640, W, 1720], fill=(236, 242, 252))
    for x in range(-((int(lt * 900)) % 200), W, 200):
        d.rectangle([x, 824, x + 110, 836], fill=(250, 250, 250))
        d.rectangle([x, 1784, x + 110, 1796], fill=(250, 250, 250))
    # distance arrows
    kk = ease_out(lt / 1.2)
    long_w = 860 * kk; short_w = 430 * kk
    d.rounded_rectangle([110, 600, 110 + long_w, 640], radius=20, fill=(34, 197, 94))
    d.rounded_rectangle([110, 1560, 110 + short_w, 1600], radius=20, fill=(230, 50, 50))
    taxi_s = draw_taxi(0.55, -lt * 20, {'mouth': 'grin', 'eyes': 'happy'})
    paste_c(img, taxi_s, 110 + long_w * 0.92, 780)
    taxi_w = draw_taxi(0.55, -lt * 8, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'o', 'sweat': (lt * 1.3) % 1})
    paste_c(img, taxi_w, 110 + short_w * 0.92 + 40, 1740)
    paste_c(img, tsp("YOZ", 90, (255, 255, 255)), 170, 555, back_out(lt / 0.25))
    paste_c(img, tsp("KO'P", 80, (34, 197, 94), (255, 255, 255)), 930, 555, back_out((lt - 0.5) / 0.25) if lt > 0.5 else 0)
    paste_c(img, tsp("QISH", 120, (180, 220, 255)), 250, 1100, back_out((lt - 0.35) / 0.25) if lt > 0.35 else 0)
    dd = ImageDraw.Draw(img)
    dd.line([(0, 960), (W, 960)], fill=(255, 255, 255), width=10)
    snow_l = img.crop((0, 960, W, H)); snow(snow_l, t, 0.6); img.paste(snow_l, (0, 960))
    return img

def sc_cyl_intro(t, lt, dur):
    """'Biz propan deymiz' — cylinder slides in, label PROPAN?, odamcha points."""
    img = grad(W, H, (20, 44, 100), (50, 110, 200))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1500, W, H], fill=(236, 242, 252))
    y = lerp(2300, 1000, ease_out(lt / 0.45))
    cy_ = cylinder(760, 1.0, [(1.0, PROP)], t, "PROPAN?")
    paste_c(img, cy_, 640, y, 1.0, rot=4 * math.sin(lt * 3))
    od = draw_odamcha(1.15, {'arm_r': 120, 'elbow_r': -10, 'mouth': 'smile', 'look': (1, -0.3)})
    paste_feet(img, od, 200, 1640)
    paste_c(img, tsp("BIZ \"PROPAN\" DEYMIZ", 84, (255, 214, 10)), 540, 340, back_out(lt / 0.25))
    snow(img, t, 0.5)
    return push(img, 1.0 + 0.06 * ease_io(lt / dur))

MOLS = None
def mols():
    global MOLS
    if MOLS is None:
        r = random.Random(11)
        MOLS = [(r.random(), r.random(), r.uniform(0.6, 1.6), r.uniform(0, 6.28), i % 2) for i in range(26)]
    return MOLS

def sc_mix(t, lt, dur):
    """Cutaway: cylinder full of blue PROPAN and orange BUTAN balls bouncing."""
    img = grad(W, H, (18, 30, 70), (40, 80, 160))
    # big cylinder outline
    cyl = cached('bigcyl', lambda: cylinder(1100, 0.0, [(1.0, PROP)], 0, None))
    paste_c(img, cyl, 540, 1000, lerp(0.85, 1.0, ease_out(lt / 0.4)))
    ix0, ix1, iy0, iy1 = 300, 780, 700, 1440
    mp = cached('molP', lambda: molecule(52, PROP))
    mb = cached('molB', lambda: molecule(62, BUT))
    for i, (fx, fy, sp, ph, kind) in enumerate(mols()):
        at = i * 0.04
        if lt < at:
            continue
        k = back_out((lt - at) / 0.25)
        x = ix0 + (ix1 - ix0) * (0.5 + 0.45 * math.sin(fx * 6.28 + t * sp + ph))
        y = iy0 + (iy1 - iy0) * (0.5 + 0.45 * math.cos(fy * 6.28 + t * sp * 1.3 + ph))
        paste_c(img, mp if kind == 0 else mb, x, y, k)
    paste_c(img, tsp("PROPAN", 96, PROP, (255, 255, 255)), 280, 300, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    paste_c(img, tsp("+", 110, (255, 255, 255)), 540, 300, back_out((lt - 0.8) / 0.25) if lt > 0.8 else 0)
    paste_c(img, tsp("BUTAN", 96, BUT, (255, 255, 255)), 800, 300, back_out((lt - 0.9) / 0.25) if lt > 0.9 else 0)
    paste_c(img, tsp("ARALASHMA", 80, (255, 214, 10)), 540, 420, back_out((lt - 1.4) / 0.25) if lt > 1.4 else 0)
    return img

def sc_butan_cold(t, lt, dur):
    """BUTAN ~0 °C: orange balls slow down and sink; shivering odamcha."""
    img = grad(W, H, (12, 20, 52), (40, 70, 140))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1560, W, H], fill=(236, 242, 252))
    lvl = lerp(0.6, 0.3, ease_io(lt / 1.6))
    thermometer(img, 880, 560, lvl, 560)
    k0 = clamp(lt / 2.2)
    mb = cached('molB', lambda: molecule(62, BUT))
    for i in range(9):
        ph = i * 0.9
        speed = (1 - k0) * 2.2 + 0.1
        x = 160 + (i % 3) * 210 + 40 * math.sin(t * speed + ph) * (1 - k0)
        yfloat = 700 + (i // 3) * 170 + 60 * math.cos(t * speed * 1.2 + ph) * (1 - k0)
        ysink = 1230 - (i // 3) * 110
        y = lerp(yfloat, ysink, ease_io(k0))
        paste_c(img, mb, x, y, 1.0)
    paste_c(img, tsp("BUTAN", 110, BUT, (255, 255, 255)), 380, 300, back_out(lt / 0.25))
    paste_c(img, tsp("0°C ATROFIDA", 84), 380, 420, back_out((lt - 0.9) / 0.25) if lt > 0.9 else 0)
    paste_c(img, tsp("BUG'LANMAYDI", 84, (255, 120, 120)), 380, 520, back_out((lt - 2.4) / 0.25) if lt > 2.4 else 0)
    paste_c(img, tsp("0°", 70, (255, 255, 255)), 880, 470, 1.0)
    pose = {'arm_l': 38, 'arm_r': 38, 'elbow_l': 115, 'elbow_r': 115, 'mouth': 'shiver', 'brows': 'worried',
            'eyes': 'closed' if (lt % 0.9) < 0.12 else 'normal', 'shake': 6 * math.sin(lt * 70), 'breath': (lt * 1.4) % 1.0}
    paste_feet(img, draw_odamcha(0.8, pose), 930, 1900)
    snow(img, t, 1.0, wind=120)
    return img

def sc_propan_cold(t, lt, dur):
    """PROPAN works to -42 °C: counter rolls down, blue balls keep rising."""
    img = grad(W, H, (8, 14, 44), (30, 56, 120))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1560, W, H], fill=(236, 242, 252))
    k = ease_out((lt - 0.7) / 1.6)
    thermometer(img, 880, 560, lerp(0.35, 0.04, k), 560)
    mp = cached('molP', lambda: molecule(52, PROP))
    for i in range(12):
        ph = i * 0.37
        y = 1450 - ((lt * 380 + i * 130) % 900)
        x = 200 + (i % 4) * 150 + 30 * math.sin(t * 3 + ph)
        paste_c(img, mp, x, y, 1.0)
    v = int(round(-42 * k))
    paste_c(img, tsp("PROPAN", 110, PROP, (255, 255, 255)), 380, 300, back_out(lt / 0.25))
    paste_c(img, tsp(f"{v}°C", 210, (180, 230, 255)), 420, 520, back_out((lt - 0.5) / 0.25) if lt > 0.5 else 0)
    paste_c(img, tsp("GACHA BUG'LANADI", 72), 400, 680, back_out((lt - 2.3) / 0.25) if lt > 2.3 else 0)
    if lt > 2.6:
        paste_c(img, check_mark(150, clamp((lt - 2.6) / 0.3)), 880, 1320, back_out((lt - 2.6) / 0.2))
    snow(img, t, 0.9, wind=150)
    return push(img, 1.0 + 0.05 * ease_io(lt / dur))

def pie2(sz, frac_a, ca, cb, rot=0.0):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S + 20, S + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, S + 10, S + 10], fill=cb, outline=INK, width=10)
    if frac_a > 0.002:
        d.pieslice([10, 10, S + 10, S + 10], -90 + rot, -90 + rot + 360 * frac_a, fill=ca, outline=INK, width=10)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def sc_winter_mix(t, lt, dur, part=0):
    """QISHKI ARALASHMA: pie fills to 85 % propane; part 1 = big counter + cylinder."""
    img = grad(W, H, (14, 30, 70), (40, 70, 140))
    paste_c(img, tsp("QISHKI ARALASHMA", 92, (180, 220, 255)), 540, 330, back_out(lt / 0.25) if part == 0 else 1)
    if part == 0:
        f = 0.5 + 0.35 * ease_io((lt - 0.4) / 2.0)
    else:
        f = 0.85
    p = pie2(620, f, PROP, BUT, rot=0)
    paste_c(img, p, 540, 940, lerp(0.8, 1.0, ease_out(lt / 0.4)) if part == 0 else 1.0 + 0.03 * math.sin(lt * 6))
    if part == 1:
        v = int(round(lerp(50, 85, ease_out(lt / 0.8))))
        paste_c(img, tsp(f"~{v}%", 220, (255, 255, 255), INK), 540, 940, back_out(lt / 0.25))
        paste_c(img, tsp("PROPAN", 90, PROP, (255, 255, 255)), 540, 1110, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    snow(img, t, 0.5)
    return img

def sc_summer_mix(t, lt, dur):
    img = grad(W, H, (90, 170, 240), (200, 235, 255))
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = 900, 1650
    d.ellipse([sx - 90, sy - 90, sx + 90, sy + 90], fill=(255, 214, 40))
    paste_c(img, tsp("YOZGI ARALASHMA", 92, (255, 255, 255), INK), 540, 330, back_out(lt / 0.25))
    p = pie2(560, 0.5, PROP, BUT, rot=lt * 30)
    paste_c(img, p, 540, 900, back_out(lt / 0.3))
    paste_c(img, tsp("50 / 50", 150, (255, 255, 255), INK), 540, 900, back_out((lt - 0.3) / 0.25) if lt > 0.3 else 0)
    paste_c(img, tsp("YARMI PROPAN, YARMI BUTAN", 60, (255, 255, 255), INK), 540, 1260, back_out((lt - 0.5) / 0.25) if lt > 0.5 else 0)
    return img

def sc_scale(t, lt, dur):
    """Balance: PROPAN side lighter (goes up)."""
    img = sunburst(W, H, t * 0.5, (60, 110, 220), (45, 90, 200))
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = 540, 860
    ang = lerp(0, 14, back_out(lt / 0.6)) * math.pi / 180
    d.polygon([(cx - 90, 1320), (cx + 90, 1320), (cx + 20, cy), (cx - 20, cy)], fill=INK)
    L = 380
    x0, y0 = cx - L * math.cos(ang), cy - L * math.sin(ang)
    x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang)
    d.line([(x0, y0), (x1, y1)], fill=INK, width=24)
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(255, 214, 10), outline=INK, width=6)
    for (px, py, col, lab, r) in ((x0, y0, PROP, "PROPAN", 95), (x1, y1, BUT, "BUTAN", 110)):
        d.line([(px, py), (px - 70, py + 150)], fill=INK, width=6); d.line([(px, py), (px + 70, py + 150)], fill=INK, width=6)
        d.chord([px - 130, py + 90, px + 130, py + 230], 0, 180, fill=(220, 225, 235), outline=INK, width=6)
        paste_c(img, cached(('mol', lab), lambda c=col, rr=r: molecule(rr, c)), px, py + 160 - r)
        paste_c(img, tsp(lab, 60, (255, 255, 255), INK), px, py + 300)
    paste_c(img, tsp("PROPAN YENGIL", 104, (255, 214, 10)), 540, 380, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
    return img

def sc_litre(t, lt, dur, part=0):
    """Two 1-litre bottles + energy bars; part 1: -8 % counter."""
    img = grad(W, H, (30, 26, 70), (90, 60, 140))
    kB = back_out(lt / 0.3) if part == 0 else 1
    kP = back_out((lt - 0.25) / 0.3) if (part == 0 and lt > 0.25) else (1 if part == 1 else 0)
    paste_c(img, bottle(520, BUT, 0.85, "BUTAN", t), 300, 860, kB)
    paste_c(img, bottle(520, PROP, 0.85, "PROPAN", t), 780, 860, kP)
    paste_c(img, tsp("BUTAN", 70, BUT, (255, 255, 255)), 300, 520, kB)
    paste_c(img, tsp("PROPAN", 70, PROP, (255, 255, 255)), 780, 520, kP)
    if part == 0:
        paste_c(img, tsp("BIR LITRDA ENERGIYA", 78, (255, 214, 10)), 540, 330, back_out(lt / 0.25))
    if part == 1:
        eb = ease_out(lt / 0.6)
        energy_bar(img, 140, 1160, 320, 90, eb, BUT, "100%")
        ep = ease_out((lt - 0.2) / 0.8) * 0.92
        energy_bar(img, 620, 1160, 320, 90, ep, PROP, "~92%")
        v = int(round(8 * ease_out((lt - 0.5) / 0.7)))
        if lt > 0.5:
            paste_c(img, tsp(f"-{v}%", 200, (255, 80, 80)), 540, 360, back_out((lt - 0.5) / 0.25), rot=-6)
    return img

def sc_gauge(t, lt, dur):
    """Litr o'sha, kuch kam: gauge needle drops fast; taxi worried."""
    img = grad(W, H, (16, 40, 80), (30, 90, 150))
    g = gauge(620, lerp(0.9, 0.25, ease_out((lt - 0.2) / 1.2)))
    paste_c(img, g, 540, 900)
    paste_c(img, tsp("LITR O'SHA —", 100), 540, 360, back_out(lt / 0.25))
    paste_c(img, tsp("KUCH KAM", 120, (255, 214, 10)), 540, 490, back_out((lt - 0.8) / 0.25) if lt > 0.8 else 0)
    taxi = draw_taxi(0.8, -lt * 10, {'eyes': 'wide', 'brows': 'worried', 'mouth': 'o', 'sweat': (lt * 1.2) % 1})
    paste_c(img, taxi, 540, 1250 + 5 * math.sin(lt * 25))
    return img

def sc_cold_engine(t, lt, dur):
    """Cold engine: snowy taxi, exhaust puffs, wobbling gauge, KO'PROQ YOQADI."""
    def mk():
        im = grad(W, H, *NIGHT)
        im.alpha_composite(B.city_strip(W, 520, 5, (36, 46, 100)), (0, 560))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 1080, W, H], fill=(236, 242, 252))
        d.rectangle([0, 1180, W, 1330], fill=(62, 66, 80))
        return im
    img = push(cached('coldeng', mk).copy(), 1.0 + 0.07 * ease_io(lt / dur), 540, 960)
    d = ImageDraw.Draw(img, 'RGBA')
    taxi = draw_taxi(1.15, 0, {'mouth': 'shiver', 'brows': 'worried', 'eyes': 'normal'})
    tx, ty = 620, 1190 + 3 * math.sin(lt * 60)
    paste_c(img, taxi, tx, ty)
    d.ellipse([tx - 150, ty - 215, tx + 110, ty - 160], fill=(250, 252, 255))
    for i in range(5):
        k = ((lt * 1.2 + i * 0.2) % 1.0)
        r = 30 + 90 * k
        x = tx - 380 - 200 * k; y = ty + 60 - 90 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 235, 245, int(200 * (1 - k))))
    paste_c(img, tsp("SOVUQ MOTOR", 110, (180, 220, 255)), 540, 360, back_out(lt / 0.25))
    paste_c(img, tsp("KO'PROQ YOQADI", 96, (255, 214, 10)), 540, 490, back_out((lt - 1.0) / 0.25) if lt > 1.0 else 0)
    paste_c(img, gauge(300, 0.5 + 0.35 * math.sin(lt * 4)), 830, 760, back_out((lt - 0.4) / 0.25) if lt > 0.4 else 0)
    snow(img, t, 1.0, wind=-140)
    return img

def clock_icon(sz, lt):
    s = 2; S = sz * s
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse([0, 0, S, S], fill=INK); d.ellipse([30, 30, S - 30, S - 30], fill=(250, 250, 252))
    for i in range(12):
        a = i * math.pi / 6
        d.line([(S / 2 + math.cos(a) * S * 0.38, S / 2 + math.sin(a) * S * 0.38), (S / 2 + math.cos(a) * S * 0.44, S / 2 + math.sin(a) * S * 0.44)], fill=INK, width=16)
    ah = lt * 3; am = lt * 12
    d.line([(S / 2, S / 2), (S / 2 + math.cos(ah) * S * 0.22, S / 2 + math.sin(ah) * S * 0.22)], fill=INK, width=30)
    d.line([(S / 2, S / 2), (S / 2 + math.cos(am) * S * 0.34, S / 2 + math.sin(am) * S * 0.34)], fill=(230, 40, 40), width=18)
    d.ellipse([S / 2 - 26, S / 2 - 26, S / 2 + 26, S / 2 + 26], fill=INK)
    return c.resize((sz, sz), Image.LANCZOS)

def sc_maslahat(t, lt, dur):
    img = sunburst(W, H, t * 0.6, (255, 214, 10), (255, 190, 0))
    od = draw_odamcha(1.6, {'arm_r': 165, 'elbow_r': -10, 'mouth': 'grin', 'eyes': 'happy', 'bob': -12 * abs(math.sin(lt * 8))})
    paste_feet(img, od, 540, 1740)
    paste_c(img, tsp("3 TA MASLAHAT", 120, (255, 255, 255), INK), 540, 420, back_out(lt / 0.25))
    for i in range(3):
        at = 0.2 + i * 0.25
        if lt > at:
            paste_c(img, tsp(str(i + 1), 120, (230, 30, 40), (255, 255, 255)), [220, 860, 860][i], [800, 760, 1040][i], back_out((lt - at) / 0.2))
    return img

def tyre(sz, rot):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S, S], fill=(36, 36, 42))
    for i in range(24):
        a = rot + i * math.pi / 12
        d.line([(S / 2 + math.cos(a) * S * 0.42, S / 2 + math.sin(a) * S * 0.42), (S / 2 + math.cos(a) * S * 0.5, S / 2 + math.sin(a) * S * 0.5)], fill=(70, 70, 80), width=int(S * 0.03))
    d.ellipse([S * 0.22, S * 0.22, S * 0.78, S * 0.78], fill=(190, 195, 205), outline=(90, 95, 110), width=int(S * 0.02))
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        d.line([(S / 2, S / 2), (S / 2 + math.cos(a) * S * 0.26, S / 2 + math.sin(a) * S * 0.26)], fill=(90, 95, 110), width=int(S * 0.05))
    return im.resize((sz, sz), Image.LANCZOS)

def filter_icon(sz):
    s = 2; S = sz * s
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([S * 0.18, S * 0.08, S * 0.82, S * 0.92], radius=S * 0.08, fill=(70, 120, 200), outline=INK, width=int(S * 0.025))
    for i in range(9):
        y = S * 0.2 + i * S * 0.075
        d.rounded_rectangle([S * 0.26, y, S * 0.74, y + S * 0.04], radius=S * 0.02, fill=(250, 250, 252))
    return im.resize((sz, sz), Image.LANCZOS)

def sc_tip(t, lt, dur, n=1):
    img = grad(W, H, (20, 50, 110), (50, 100, 180))
    d = ImageDraw.Draw(img, 'RGBA')
    paste_c(img, tsp(f"{n}", 160, (255, 214, 10)), 140, 330, back_out(lt / 0.2))
    if n == 1:
        paste_c(img, tsp("SHINA BOSIMI", 104), 600, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, tyre(640, lt * 2), 540, 950, back_out(lt / 0.3))
        g = gauge(300, lerp(0.2, 0.7, ease_out((lt - 0.3) / 0.8)))
        paste_c(img, g, 830, 640, back_out((lt - 0.2) / 0.25) if lt > 0.2 else 0)
        sub = "MUNTAZAM TEKSHIRING"
    elif n == 2:
        paste_c(img, tsp("FILTR", 120), 560, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, filter_icon(560), 540, 920, back_out(lt / 0.3), rot=6 * math.sin(lt * 5))
        sub = "VAQTIDA ALMASHTIRING"
    else:
        paste_c(img, tsp("UZOQ QIZDIRMANG", 92), 600, 330, back_out((lt - 0.05) / 0.25) if lt > 0.05 else 0)
        paste_c(img, clock_icon(560, lt), 540, 930, back_out(lt / 0.3))
        if lt > 0.5:
            k = clamp((lt - 0.5) / 0.3)
            d = ImageDraw.Draw(img, 'RGBA')
            d.line([(260, 650), (260 + 560 * k, 650 + 560 * k)], fill=(230, 40, 40), width=40)
        sub = "BEHUDA YOQMANG"
    if lt > 0.6:
        paste_c(img, check_mark(130, clamp((lt - 0.6) / 0.3)), 900, 1220, back_out((lt - 0.6) / 0.2))
    paste_c(img, tsp(sub, 72, (255, 214, 10)), 540, 1280, back_out((lt - 0.35) / 0.25) if lt > 0.35 else 0)
    return img

def sc_end(t, lt, dur, part=0):
    img = cached('road', road_world).crop((1400, 0, 1400 + W, H)).copy()
    snow(img, t, 0.7)
    paste_c(img, draw_taxi(1.1, -lt * 6, {'mouth': 'grin', 'eyes': 'happy'}), 600, 1700)
    od = draw_odamcha(1.0, {'arm_r': 150 + 20 * math.sin(lt * 12), 'elbow_r': -20, 'mouth': 'grin', 'eyes': 'normal'})
    paste_feet(img, od, 150, 1600)
    d = ImageDraw.Draw(img)
    if part == 1:
        paste_c(img, tsp("SIZDA QANCHA", 116, (255, 214, 10)), 540, 440, back_out(lt / 0.25))
        paste_c(img, tsp("KAM YURYAPTI?", 116, (255, 214, 10)), 540, 570, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
        if lt > 0.9:
            paste_c(img, tsp("IZOHDA YOZING", 92), 540, 720, back_out((lt - 0.9) / 0.25))
            ay = 820 + 20 * math.sin((lt - 0.9) * 9)
            d.polygon([(500, ay), (580, ay), (580, ay + 50), (620, ay + 50), (540, ay + 120), (460, ay + 50), (500, ay + 50)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    else:
        paste_c(img, tsp("TO'LIQ VIDEO", 120, (255, 214, 10)), 540, 560, back_out(lt / 0.25))
        paste_c(img, tsp("KANALDA", 100), 540, 700, back_out((lt - 0.1) / 0.25) if lt > 0.1 else 0)
        ay = 360 - 20 * abs(math.sin(lt * 6))
        d.polygon([(500, ay + 120), (580, ay + 120), (580, ay + 70), (620, ay + 70), (540, ay), (460, ay + 70), (500, ay + 70)], fill=(255, 255, 255), outline=(20, 18, 30), width=6)
    return img

SCENES = [
    (0.00, 1.62, sc_drive, {}),
    (1.62, 4.06, sc_split, {}),
    (4.06, 5.24, sc_nega, {}),
    (5.24, 7.20, sc_cyl_intro, {}),
    (7.20, 9.58, sc_mix, {}),
    (9.58, 13.40, sc_butan_cold, {}),
    (13.40, 17.00, sc_propan_cold, {}),
    (17.00, 19.86, sc_winter_mix, {'part': 0}),
    (19.86, 21.86, sc_winter_mix, {'part': 1}),
    (21.86, 23.40, sc_summer_mix, {}),
    (23.40, 25.08, sc_scale, {}),
    (25.08, 26.46, sc_litre, {'part': 0}),
    (26.46, 28.90, sc_litre, {'part': 1}),
    (28.90, 30.84, sc_gauge, {}),
    (30.84, 33.64, sc_cold_engine, {}),
    (33.64, 34.50, sc_maslahat, {}),
    (34.50, 36.36, sc_tip, {'n': 1}),
    (36.36, 38.28, sc_tip, {'n': 2}),
    (38.28, 40.02, sc_tip, {'n': 3}),
    (40.02, 41.66, sc_end, {'part': 0}),
    (41.66, DUR, sc_end, {'part': 1}),
]
STAMPS = [(3.52, 'KAM!', 540, 1250), (30.24, 'KAM!', 540, 1120)]
HOOK_T1 = 4.06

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
        paste_c(img, tsp("BITTA BALLON GAZ —", 96, (255, 255, 255)), 540, 330, sc * wob)
        paste_c(img, tsp("QISHDA KAM?!", 132, (255, 214, 10)), 540, 460, sc * wob)
    sh = (0, 0)
    for (ts, word, cx, cy) in STAMPS:
        if ts <= t <= ts + 0.95:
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
