"""Taqqos 'Dada va o'g'il' test scene: Uzbek courtyard, ink-outline cartoon, 6 s, 1280x720."""
import math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1280 * S, 720 * S
FPS, DUR = 30, 7.0
OUT = "/home/claude/demo/taqqos_hovli_demo.mp4"
STILL = "/home/claude/demo/taqqos_hovli_kadr.png"
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
INK = (40, 30, 28)
LW = 5 * S

def font(size, w=700):
    f = ImageFont.truetype(MONT, int(size * S))
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def P(x, y): return (x * S, y * S)

def poly(d, pts, fill, w=LW):
    d.polygon([P(*p) for p in pts], fill=fill, outline=INK, width=int(w))

def ell(d, x0, y0, x1, y1, fill, w=LW):
    d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=INK, width=int(w))

def rect(d, x0, y0, x1, y1, fill, r=0, w=LW):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=INK, width=int(w))

def ln(d, pts, w=LW, col=INK):
    d.line([P(*p) for p in pts], fill=col, width=int(w), joint="curve")

# ---------------- static background (drawn once) ----------------
bg = Image.new("RGB", (W, H), (238, 214, 190))
d = ImageDraw.Draw(bg)
# floor with tiles in perspective
d.rectangle([0, 430 * S, W, H], fill=(225, 200, 180))
for k in range(-10, 22):
    ln(d, [(640 + k * 40, 430), (640 + k * 130, 720)], 2 * S, (190, 165, 150))
for y in (470, 520, 585, 660):
    ln(d, [(0, y), (1280, y)], 2 * S, (190, 165, 150))
ln(d, [(0, 430), (1280, 430)], 3 * S)
# wooden door + frame
rect(d, 560, 120, 700, 430, (205, 160, 120))
for x in (595, 630, 665):
    ln(d, [(x, 130), (x, 425)], 3 * S, (150, 110, 80))
# tandir (clay oven)
poly(d, [(150, 430), (140, 300), (170, 230), (230, 205), (290, 230), (320, 300), (310, 430)], (220, 175, 140))
ell(d, 195, 270, 265, 345, (255, 190, 60))
ell(d, 210, 285, 250, 340, (255, 225, 120), 0)
# kazan on the fire (left foreground)
rect(d, 40, 520, 260, 600, (200, 175, 160), 16)
ell(d, 90, 560, 210, 610, (250, 120, 40), 0)
d.polygon([P(115, 600), P(135, 560), P(150, 590), P(168, 552), P(185, 600)], fill=(255, 190, 40))
ell(d, 50, 475, 250, 515, (60, 55, 55))
d.chord([50 * S, 430 * S, 250 * S, 560 * S], 0, 180, fill=(55, 50, 50), outline=INK, width=LW)
ell(d, 65, 480, 235, 510, (235, 175, 80))
for k in range(9):
    x = 85 + k * 17
    ln(d, [(x, 496), (x + 10, 490)], 4 * S, (230, 110, 40))
# so'ri / tables with patterned cloth
def table(x0, y0, x1, y1):
    rect(d, x0, y0, x1, y1, (250, 240, 225), 6)
    by = y1 - 22
    d.rectangle([x0 * S + LW, by * S, x1 * S - LW, (y1 - 4) * S], fill=(70, 140, 90))
    n = int((x1 - x0) / 22)
    for k in range(n):
        xx = x0 + 6 + k * 22
        d.polygon([P(xx, y1 - 6), P(xx + 11, by + 2), P(xx + 22, y1 - 6)], fill=(210, 80, 60))
    for xx in (x0 + 20, x1 - 30):
        rect(d, xx, y1, xx + 14, y1 + 50, (150, 110, 80), 2, 3 * S)
    ell(d, (x0 + x1) / 2 - 60, y0 - 12, (x0 + x1) / 2 + 60, y0 + 12, (195, 150, 105), 3 * S)
table(360, 380, 560, 440)
table(760, 360, 1000, 420)
# grapevine top right
ln(d, [(1280, 40), (1150, 80), (1050, 60), (960, 90)], 9 * S, (120, 85, 55))
ln(d, [(1210, 60), (1220, 430)], 14 * S, (120, 85, 55))
for gx, gy in ((1130, 110), (1030, 100), (1185, 130), (975, 120)):
    for r in range(4):
        for c in range(4 - r):
            cx, cy = gx - (3 - r) * 7 + c * 15, gy + r * 14
            ell(d, cx - 8, cy - 8, cx + 8, cy + 8, (150, 80, 140), 2 * S)
    poly(d, [(gx - 25, gy - 25), (gx, gy - 45), (gx + 25, gy - 25), (gx, gy - 12)], (110, 160, 80), 3 * S)
bg_np = np.asarray(bg)

# ---------------- characters ----------------
SKIN = (240, 200, 160)

def dada(d, x, y, t, talk, point):
    """Father: do'ppi, moustache, green shirt. (x, y) = feet."""
    bob = math.sin(t * 2.5) * 2
    y += bob
    # legs + shoes
    for dx in (-18, 18):
        rect(d, x + dx - 12, y - 120, x + dx + 12, y - 8, (70, 70, 80), 6, 4 * S)
        ell(d, x + dx - 20, y - 16, x + dx + 18, y + 4, (50, 40, 35), 4 * S)
    # body (shirt)
    rect(d, x - 48, y - 255, x + 48, y - 110, (120, 160, 90), 26)
    ln(d, [(x, y - 245), (x, y - 120)], 3 * S, (80, 110, 60))
    # back arm
    ln(d, [(x - 42, y - 235), (x - 60, y - 170), (x - 50, y - 125)], 22 * S, (120, 160, 90))
    ell(d, x - 62, y - 135, x - 38, y - 111, SKIN, 3 * S)
    # pointing arm (animated)
    a = math.radians(-20 - 25 * point)
    sx, sy = x + 40, y - 230
    ex, ey = sx + math.cos(a) * 70, sy + math.sin(a) * 70 + 40
    hx, hy = ex + math.cos(a) * 65, ey + math.sin(a) * 65
    ln(d, [(sx, sy), (ex, ey), (hx, hy)], 22 * S, (120, 160, 90))
    ell(d, hx - 14, hy - 12, hx + 14, hy + 12, SKIN, 3 * S)
    ln(d, [(hx + 8, hy - 2), (hx + 34, hy - 10)], 7 * S, SKIN)
    # head
    hx0, hy0 = x, y - 320
    ell(d, hx0 - 62, hy0 - 66, hx0 + 62, hy0 + 66, SKIN)
    ell(d, hx0 + 50, hy0 - 8, hx0 + 70, hy0 + 20, SKIN, 3 * S)  # ear
    # do'ppi (black skullcap with white pattern)
    d.chord([(hx0 - 60) * S, (hy0 - 95) * S, (hx0 + 60) * S, (hy0 - 5) * S], 180, 360, fill=(30, 28, 30), outline=INK, width=LW)
    for k in range(5):
        px = hx0 - 40 + k * 20
        d.arc([(px - 8) * S, (hy0 - 70) * S, (px + 8) * S, (hy0 - 54) * S], 180, 360, fill=(240, 240, 240), width=3 * S)
    # eyes (blink)
    blink = (t % 3.2) < 0.12
    for dx in (-22, 22):
        if blink:
            ln(d, [(hx0 + dx - 12, hy0 + 2), (hx0 + dx + 12, hy0 + 2)], 4 * S)
        else:
            ell(d, hx0 + dx - 14, hy0 - 14, hx0 + dx + 14, hy0 + 16, (255, 255, 255), 4 * S)
            ell(d, hx0 + dx - 4, hy0 - 2, hx0 + dx + 8, hy0 + 10, INK, 0)
        ln(d, [(hx0 + dx - 14, hy0 - 26), (hx0 + dx + 14, hy0 - 30)], 5 * S)
    # nose
    ell(d, hx0 - 12, hy0 + 8, hx0 + 14, hy0 + 34, (230, 175, 135), 4 * S)
    # moustache
    d.chord([(hx0 - 38) * S, (hy0 + 22) * S, (hx0 + 38) * S, (hy0 + 56) * S], 180, 360, fill=INK)
    # mouth (talking)
    mo = 4 + 10 * talk
    ell(d, hx0 - 12, hy0 + 40, hx0 + 12, hy0 + 40 + mo, (140, 50, 50), 3 * S)

def ogil(d, x, y, t, talk):
    """Son: spiky hair, grey hoodie, dark vest, phone."""
    sway = math.sin(t * 2.0 + 1) * 2
    x += sway
    for dx in (-16, 16):
        rect(d, x + dx - 11, y - 115, x + dx + 11, y - 8, (45, 45, 55), 5, 4 * S)
        ell(d, x + dx - 18, y - 16, x + dx + 16, y + 4, (235, 235, 235), 4 * S)
    rect(d, x - 46, y - 250, x + 46, y - 105, (200, 200, 205), 24)        # hoodie
    rect(d, x - 40, y - 245, x + 40, y - 115, (50, 60, 90), 18)           # vest
    ln(d, [(x, y - 240), (x, y - 118)], 3 * S, (200, 200, 205))
    for yy in range(-235, -120, 22):
        ln(d, [(x - 38, y + yy), (x + 38, y + yy)], 2 * S, (35, 45, 70))
    # arm with phone
    ln(d, [(x - 40, y - 230), (x - 55, y - 175), (x - 20, y - 165)], 20 * S, (200, 200, 205))
    rect(d, x - 30, y - 210, x - 2, y - 160, (30, 30, 35), 5, 3 * S)
    rect(d, x - 27, y - 206, x - 5, y - 166, (220, 230, 240), 3, 0)
    ln(d, [(x + 40, y - 230), (x + 52, y - 170), (x + 44, y - 125)], 20 * S, (200, 200, 205))
    # head
    hx0, hy0 = x, y - 312
    ell(d, hx0 - 58, hy0 - 62, hx0 + 58, hy0 + 62, SKIN)
    # spiky hair
    pts = [(hx0 - 60, hy0 - 10)]
    for k in range(9):
        pts += [(hx0 - 55 + k * 14, hy0 - 70 - (12 if k % 2 else 0)), (hx0 - 48 + k * 14, hy0 - 50)]
    pts += [(hx0 + 62, hy0 - 10), (hx0 + 50, hy0 - 40), (hx0 - 50, hy0 - 40)]
    poly(d, pts, (40, 35, 35), 3 * S)
    ell(d, hx0 - 72, hy0 - 6, hx0 - 52, hy0 + 22, SKIN, 3 * S)  # ear
    # bored/curious eyes (half lids)
    for dx in (-20, 20):
        ell(d, hx0 + dx - 13, hy0 - 10, hx0 + dx + 13, hy0 + 14, (255, 255, 255), 4 * S)
        ell(d, hx0 + dx - 9, hy0 - 2, hx0 + dx + 3, hy0 + 10, INK, 0)
        d.chord([(hx0 + dx - 14) * S, (hy0 - 12) * S, (hx0 + dx + 14) * S, (hy0 + 8) * S], 180, 360, fill=SKIN, outline=INK, width=3 * S)
    ell(d, hx0 - 10, hy0 + 10, hx0 + 12, hy0 + 30, (230, 175, 135), 4 * S)
    mo = 4 + 9 * talk
    ell(d, hx0 - 10, hy0 + 36, hx0 + 10, hy0 + 36 + mo, (140, 50, 50), 3 * S)

# speech lines: (start, end, who, text)
LINES = [(0.0, 3.2, "dada", "Bilasanmi, bitta zapravkada metan bor —"),
         (3.2, 5.2, "ogil", "Dada, qishda metan yopiq-ku?"),
         (5.2, 7.0, "dada", "Ana, nega yopiqligini bilasanmi?")]

def subtitle(d, txt):
    f = font(26, 700)
    bb = d.textbbox((0, 0), txt, font=f); pw = bb[2] - bb[0] + 50 * S
    d.rounded_rectangle([W / 2 - pw / 2, 640 * S, W / 2 + pw / 2, 695 * S], radius=12 * S, fill=(30, 30, 35, 200))
    d.text((W / 2, 667 * S), txt, font=f, fill=(255, 255, 255), anchor="mm")

steam_seed = [(70 + k * 30, k * 0.7) for k in range(6)]
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W//S}x{H//S}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                         "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(FPS * DUR)):
    t = i / FPS
    img = Image.fromarray(bg_np.copy()).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # rising steam
    for (sx, ph) in steam_seed:
        for k in range(4):
            p = (t * 0.6 + ph + k * 0.25) % 1
            yy = 470 - p * 220; xx = sx + math.sin(p * 9 + ph) * 15
            a = int(170 * (1 - p))
            r = 12 + p * 22
            d.ellipse([(xx - r) * S, (yy - r) * S, (xx + r) * S, (yy + r) * S], fill=(255, 255, 255, a // 5))
    who = next((w for a, b, w, _ in LINES if a <= t < b), "")
    txt = next((s for a, b, _, s in LINES if a <= t < b), "")
    lip = abs(math.sin(t * 14))
    dada(d, 470, 600, t, lip if who == "dada" else 0, ease((t - 0.3) / 0.5) if t < 5.2 else 1 - ease((t - 5.2) / 0.4))
    ogil(d, 860, 610, t, lip if who == "ogil" else 0)
    # topic sign pops in
    if t > 1.0:
        sc = min(1.0, 0.6 + 0.4 * ease((t - 1.0) / 0.3))
        f = font(30 * sc, 800)
        d.rounded_rectangle([540 * S, 40 * S, 740 * S, 95 * S], radius=10 * S, fill=(255, 255, 255), outline=INK, width=4 * S)
        d.text((640 * S, 67 * S), "METAN?", font=f, fill=INK, anchor="mm")
    subtitle(d, txt)
    frame = np.asarray(img.convert("RGB"))
    small = cv2.resize(frame, (W // S, H // S), interpolation=cv2.INTER_AREA)
    if i == int(FPS * 3.6):
        Image.fromarray(small).save(STILL)
    proc.stdin.write(small.tobytes())
proc.stdin.close(); proc.wait()
print("done")
