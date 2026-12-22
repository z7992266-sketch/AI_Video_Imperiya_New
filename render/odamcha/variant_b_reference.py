"""Variant B: faster cuts, camera pan underground->surface, taxi at a closed metan station, face punch-in, queue."""
import math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 720 * S, 1280 * S
FPS, DUR = 30, 8.0
OUT = "/home/claude/demo/taqqos_variant_B.mp4"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
SKIN, DARK, WHITE = (245, 205, 160), (35, 30, 40), (255, 255, 255)
YEL = (255, 214, 0)

def font(path, size, wght=None):
    f = ImageFont.truetype(path, int(size * S))
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def cl(t): return max(0.0, min(1.0, t))
def ease(t): t = cl(t); return t * t * (3 - 2 * t)
def back(t):
    t = cl(t); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def line(d, p, q, w, col):
    d.line([p, q], fill=col, width=int(w)); r = w / 2
    for x, y in (p, q): d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def head(d, cx, cy, hr, t, shock=0.0, hat=(40, 120, 230), sweat=0.0):
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=SKIN)
    d.chord([cx - hr * 1.02, cy - hr * 1.05, cx + hr * 1.02, cy + hr * 0.6], 180, 360, fill=hat)
    d.rectangle([cx - hr * 1.02, cy - hr * 0.3, cx + hr * 1.02, cy - hr * 0.1], fill=(240, 240, 250))
    pr = hr * 0.25
    d.ellipse([cx - pr, cy - hr * 1.3 - pr * 0.5, cx + pr, cy - hr * 1.3 + pr * 1.5], fill=(240, 240, 250))
    u = hr / 48
    er = (9 + 10 * ease(shock)) * u
    for side in (-1, 1):
        ex, ey = cx + side * 18 * u, cy + 6 * u
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=WHITE, outline=DARK, width=max(1, int(2 * u)))
        p = 5 * u * (1 - 0.3 * shock)
        d.ellipse([ex - p, ey - p + 2 * u, ex + p, ey + p + 2 * u], fill=DARK)
        # eyebrows jump up when shocked
        by = ey - er - (6 + 10 * shock) * u
        line(d, (ex - 10 * u, by + side * 0), (ex + 10 * u, by - side * 3 * u * (1 - shock)), 3 * u, DARK)
    my = cy + 30 * u
    if shock > 0.3:
        mr = 6 * u + 10 * u * ease(shock)
        d.ellipse([cx - mr * 0.8, my - mr, cx + mr * 0.8, my + mr], fill=(120, 30, 40))
    else:
        pts = [(cx - 14 * u + i * 4 * u, my + math.sin(t * 40 + i) * 2 * u) for i in range(8)]
        d.line(pts, fill=DARK, width=max(1, int(3 * u)))
    if sweat > 0:
        sx, sy = cx + hr * 0.85, cy - hr * 0.2 + (t * 60 % 30) * u
        d.polygon([(sx, sy - 14 * u), (sx + 8 * u, sy + 4 * u), (sx - 8 * u, sy + 4 * u)], fill=(120, 200, 255))
        d.ellipse([sx - 8 * u, sy - 4 * u, sx + 8 * u, sy + 12 * u], fill=(120, 200, 255))

def odamcha(d, x, y, sc, t, shirt=(230, 70, 60), shock=0.0, shiver=0.0, walk=0.0, hat=(40, 120, 230)):
    u = sc * S
    x += math.sin(t * 60) * 3 * u * shiver
    y -= abs(math.sin(walk * math.pi)) * 6 * u if walk else 0
    hip = (x, y - 70 * u); neck = (x, y - 150 * u)
    sw = math.sin(walk * math.pi * 2) * 18 * u if walk else 0
    line(d, hip, (x - 18 * u + sw, y), 16 * u, DARK); line(d, hip, (x + 18 * u - sw, y), 16 * u, DARK)
    d.rounded_rectangle([x - 34 * u, y - 160 * u, x + 34 * u, y - 62 * u], radius=24 * u, fill=shirt)
    for side in (-1, 1):
        sh = (x + side * 30 * u, y - 145 * u)
        a0 = math.radians(100 if side > 0 else 80); a1 = math.radians(-60 if side > 0 else -120)
        a = a0 + (a1 - a0) * ease(shock)
        el = (sh[0] + math.cos(a) * 45 * u, sh[1] + math.sin(a) * 45 * u)
        b = a - side * math.radians(40) * (1 - ease(shock)) - side * math.radians(25) * ease(shock)
        hd = (el[0] + math.cos(b) * 40 * u, el[1] + math.sin(b) * 40 * u)
        line(d, sh, el, 14 * u, shirt); line(d, el, hd, 14 * u, shirt)
        d.ellipse([hd[0] - 11 * u, hd[1] - 11 * u, hd[0] + 11 * u, hd[1] + 11 * u], fill=SKIN)
    head(d, neck[0], neck[1] - 42 * u, 48 * u, t, shock=shock, hat=hat)

def taxi(d, x, y, sc, t, wheel_rot, driver_shock=0.0, color=(255, 196, 0), cough=0.0):
    u = sc * S
    bob = math.sin(t * 30) * 2 * u
    y += bob
    # body
    d.rounded_rectangle([x - 150 * u, y - 70 * u, x + 150 * u, y], radius=22 * u, fill=color)
    d.rounded_rectangle([x - 90 * u, y - 125 * u, x + 70 * u, y - 60 * u], radius=24 * u, fill=color)
    d.rounded_rectangle([x - 78 * u, y - 115 * u, x + 58 * u, y - 68 * u], radius=14 * u, fill=(170, 215, 245))
    # driver head in window
    head(d, x - 10 * u, y - 88 * u, 22 * u, t, shock=driver_shock, hat=(40, 120, 230))
    d.rounded_rectangle([x - 78 * u, y - 115 * u, x + 58 * u, y - 68 * u], radius=14 * u, outline=DARK, width=int(4 * u))
    # TAXI sign + checker
    d.rounded_rectangle([x - 34 * u, y - 150 * u, x + 26 * u, y - 125 * u], radius=6 * u, fill=WHITE)
    d.text((x - 4 * u, y - 138 * u), "TAXI", font=font(ANTON, 14 * sc), fill=DARK, anchor="mm")
    for k in range(8):
        if k % 2 == 0: d.rectangle([x - 150 * u + k * 37 * u, y - 38 * u, x - 150 * u + (k + 1) * 37 * u, y - 26 * u], fill=DARK)
    # lights
    d.ellipse([x + 132 * u, y - 55 * u, x + 150 * u, y - 37 * u], fill=(255, 250, 200))
    # wheels
    for wx in (x - 95 * u, x + 95 * u):
        r = 34 * u
        d.ellipse([wx - r, y - r, wx + r, y + r], fill=DARK)
        d.ellipse([wx - r * 0.5, y - r * 0.5, wx + r * 0.5, y + r * 0.5], fill=(190, 190, 200))
        for s in range(3):
            a = wheel_rot + s * 2 * math.pi / 3
            d.line([(wx, y), (wx + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5)], fill=DARK, width=int(4 * u))
    # exhaust cough puffs
    if cough > 0:
        for k in range(3):
            ph = (t * 2 + k / 3) % 1
            px, py = x - 160 * u - ph * 80 * u, y - 15 * u - ph * 30 * u
            pr = (10 + ph * 26) * u
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(90, 90, 100, int(200 * (1 - ph) * cough)))

def text_pop(img, d, txt, f, cx, cy, fill, scale=1.0, stroke=8, rot=0):
    if scale <= 0.01: return
    bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke * S)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    layer = Image.new("RGBA", (tw + 40 * S, th + 40 * S), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((20 * S - bb[0], 20 * S - bb[1]), txt, font=f, fill=fill, stroke_width=stroke * S, stroke_fill=(10, 10, 20))
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def subtitle(d, s):
    f = font(MONT, 30, 800)
    bb = d.textbbox((0, 0), s, font=f); pw = bb[2] - bb[0] + 40 * S
    d.rounded_rectangle([W / 2 - pw / 2, H * 0.885, W / 2 + pw / 2, H * 0.935], radius=18 * S, fill=(10, 10, 20, 210))
    d.text((W / 2, H * 0.91), s, font=f, fill=WHITE, anchor="mm")

def flash(img, a):
    if a > 0: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(255 * a))))

rng = np.random.default_rng(5)
snow = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6) * S, rng.uniform(60, 160) * S) for _ in range(80)]
fBig, fMid, fH = font(ANTON, 120), font(ANTON, 78), font(ANTON, 62)

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W//S}x{H//S}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                         "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

for i in range(int(FPS * DUR)):
    t = i / FPS
    img = Image.new("RGBA", (W, H), (14, 22, 52, 255))
    d = ImageDraw.Draw(img, "RGBA")
    shake = 0
    if t < 1.8:
        # ---- SCENE 1: camera pans from underground gas up to a cold house ----
        cam = (1 - ease((t - 0.3) / 1.3)) * H * 0.75          # world y offset
        ground = H * 0.62 + cam
        d.rectangle([0, 0, W, ground], fill=(14, 22, 52))
        for (sx, sy, r, sp) in snow:
            yy = (sy + sp * t) % H
            if yy < ground: d.ellipse([sx - r, yy - r, sx + r, yy + r], fill=(255, 255, 255, 150))
        cols = [(120, 85, 55), (100, 70, 45), (85, 58, 38), (70, 48, 32)]
        for k, c in enumerate(cols):
            d.rectangle([0, ground + k * H * 0.25, W, ground + (k + 1) * H * 0.25], fill=c)
        d.rectangle([0, ground - 10 * S, W, ground + 8 * S], fill=(235, 240, 250))
        # gas reservoir pulsing deep below
        gy = ground + H * 0.62; pr = 1 + 0.05 * math.sin(t * 8)
        d.ellipse([W * 0.15, gy - 170 * S * pr, W * 0.85, gy + 170 * S * pr], fill=(40, 140, 255))
        d.ellipse([W * 0.25, gy - 110 * S * pr, W * 0.75, gy + 60 * S * pr], fill=(110, 190, 255))
        d.text((W / 2, gy), "GAZ", font=fBig, fill=WHITE, anchor="mm", stroke_width=6 * S, stroke_fill=(20, 60, 140))
        # pipe going up with a question mark
        d.rectangle([W * 0.5 - 14 * S, ground + 8 * S, W * 0.5 + 14 * S, gy - 165 * S], fill=(150, 150, 160))
        for k in range(10):
            yy = gy - 170 * S - ((t * 300 * S + k * 70 * S) % (gy - ground - 180 * S))
            d.ellipse([W / 2 - 7 * S, yy - 7 * S, W / 2 + 7 * S, yy + 7 * S], fill=(110, 190, 255))
        # house + cold odamcha
        hx, hy = W * 0.68, ground - 10 * S
        d.rectangle([hx - 120 * S, hy - 190 * S, hx + 120 * S, hy], fill=(200, 120, 90))
        d.polygon([(hx - 140 * S, hy - 190 * S), (hx, hy - 300 * S), (hx + 140 * S, hy - 190 * S)], fill=(150, 60, 50))
        d.rectangle([hx - 60 * S, hy - 150 * S, hx + 10 * S, hy - 90 * S], fill=(60, 70, 90))
        odamcha(d, W * 0.28, ground - 10 * S, 1.2, t, shiver=1.0)
        text_pop(img, d, "YER OSTIDA", fMid, W / 2, H * 0.12, WHITE, back((t - 0.05) / 0.3))
        text_pop(img, d, "GAZ KO'P...", fMid, W / 2, H * 0.2, (120, 200, 255), back((t - 0.3) / 0.3))
        sub = "Yer ostida gaz ko'p..."
        if t > 1.2: sub = "...uyda esa sovuq"
        subtitle(d, sub)
        flash(img, cl((t - 1.7) / 0.1))
    elif t < 3.6:
        # ---- SCENE 2: taxi drives to the metan station: YOPIQ ----
        lt = t - 1.8
        d.rectangle([0, 0, W, H * 0.62], fill=(18, 28, 64))
        for (sx, sy, r, sp) in snow:
            yy = (sy + sp * t) % (H * 0.62); d.ellipse([sx - r, yy - r, sx + r, yy + r], fill=(255, 255, 255, 150))
        d.rectangle([0, H * 0.62, W, H], fill=(60, 62, 72))
        speed = 1 - ease((lt - 0.6) / 0.6)
        for k in range(8):
            xx = (k * 260 * S - lt * 900 * S * (0.3 + 0.7 * speed)) % (W + 260 * S) - 130 * S
            d.rectangle([xx, H * 0.75, xx + 120 * S, H * 0.765], fill=(240, 240, 240))
        # station
        sx = W * 0.72
        d.rectangle([sx - 20 * S, H * 0.3, sx + 20 * S, H * 0.62], fill=(170, 170, 180))
        d.rounded_rectangle([sx - 150 * S, H * 0.24, sx + 150 * S, H * 0.33], radius=16 * S, fill=(30, 140, 90))
        d.text((sx, H * 0.285), "METAN", font=fH, fill=WHITE, anchor="mm")
        # taxi arrives
        cx = W * (-0.3 + 0.62 * ease(lt / 1.0))
        stop = lt > 1.0
        taxi(d, cx, H * 0.72, 1.25, t, wheel_rot=-lt * 18 * (1 if not stop else 0.0),
             driver_shock=ease((lt - 1.15) / 0.25), cough=1.0 if stop else 0.0)
        # YOPIQ stamp slams in
        if lt > 1.05:
            p = cl((lt - 1.05) / 0.18)
            sc = 2.4 - 1.4 * ease(p)
            text_pop(img, d, "YOPIQ!", fBig, sx, H * 0.43, (255, 70, 70), sc, rot=-12)
            if p < 1: shake = (1 - p) * 18 * S
        if speed > 0.2:
            for k in range(6):
                yy = H * (0.55 + k * 0.035); x0 = cx - 260 * S - k * 30 * S
                d.line([(x0, yy), (x0 - 160 * S, yy)], fill=(255, 255, 255, 120), width=int(4 * S))
        text_pop(img, d, "METAN ZAPRAVKA...", fH, W / 2, H * 0.1, WHITE, back(lt / 0.3))
        subtitle(d, "Metan zapravkaga keldingiz..." if lt < 1.05 else "...yopiq!")
        flash(img, cl((t - 3.5) / 0.1))
    elif t < 5.2:
        # ---- SCENE 3: face punch-in + NEGA?! ----
        lt = t - 3.6
        img.paste((255, 214, 0, 255), (0, 0, W, H))
        # radial burst
        for k in range(18):
            a = k * math.pi / 9 + lt * 0.8
            d.polygon([(W / 2, H * 0.5), (W / 2 + math.cos(a) * H, H * 0.5 + math.sin(a) * H),
                       (W / 2 + math.cos(a + 0.17) * H, H * 0.5 + math.sin(a + 0.17) * H)], fill=(255, 190, 0))
        hr = (220 + 60 * back(lt / 0.35)) * S
        head(d, W / 2, H * 0.55, hr, t, shock=1.0, sweat=1.0)
        text_pop(img, d, "NEGA?!", font(ANTON, 170), W / 2, H * 0.17, (255, 60, 60), back((lt - 0.1) / 0.3), stroke=10)
        for k in range(5):
            st = 0.3 + k * 0.15
            if lt > st:
                a = k * 1.3
                text_pop(img, d, "?", font(ANTON, 90), W / 2 + math.cos(a) * 280 * S, H * 0.55 + math.sin(a) * 340 * S,
                         WHITE, back((lt - st) / 0.25), rot=math.degrees(math.sin(t * 6 + k)) * 0.3)
        if lt < 0.25: shake = (0.25 - lt) / 0.25 * 22 * S
        subtitle(d, "Nega gazimiz bor-u, o'zimizga yetmaydi?")
        flash(img, cl((t - 5.1) / 0.1))
    else:
        # ---- SCENE 4: long queue, camera tracks along it ----
        lt = t - 5.2
        d.rectangle([0, 0, W, H * 0.62], fill=(14, 22, 52))
        for (sx, sy, r, sp) in snow:
            yy = (sy + sp * t) % (H * 0.62); d.ellipse([sx - r, yy - r, sx + r, yy + r], fill=(255, 255, 255, 150))
        d.rectangle([0, H * 0.62, W, H], fill=(60, 62, 72))
        cam = lt * 420 * S
        cols = [(255, 196, 0), (230, 230, 235), (80, 140, 230), (200, 60, 60), (255, 196, 0), (60, 170, 110)]
        for k in range(9):
            taxi(d, W * 0.3 + k * 360 * S - cam, H * 0.72 + (k % 2) * 4 * S, 0.95, t + k,
                 wheel_rot=0, color=cols[k % len(cols)], driver_shock=0.0)
        odamcha(d, W * 0.12 + 0 * S, H * 0.80, 1.0, t, shiver=1.0)
        text_pop(img, d, "NAVBAT...", fMid, W / 2, H * 0.12, WHITE, back(lt / 0.3))
        text_pop(img, d, "JAVOB — VIDEODA", fH, W / 2, H * 0.22, YEL, back((lt - 1.4) / 0.3))
        subtitle(d, "Tasavvur qiling: dekabr, uzun navbat..." if lt < 1.4 else "Javobi — videoda")
    frame = np.asarray(img.convert("RGB"))
    if shake:
        dx, dy = math.sin(t * 90) * shake, math.cos(t * 70) * shake
        frame = cv2.warpAffine(frame, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    proc.stdin.write(cv2.resize(frame, (W // S, H // S), interpolation=cv2.INTER_AREA).tobytes())
proc.stdin.close(); proc.wait()
print("done", OUT)
