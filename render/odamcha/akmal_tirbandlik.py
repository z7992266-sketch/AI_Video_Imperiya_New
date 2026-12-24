"""Taqqos new style test (owner 24 Dec 2026): "shunaqa ham qil, bir xil bo'lmasin, mo'ylovli amakiga qo'shimcha".
Soft pastel "graphic novel" illustration with ink outlines, camera pans (Ken Burns) between shots.
New character: AKMAL, a young driver (dark bomber jacket, wristwatch, no moustache).
Shot A: driver's POV in a traffic jam (brake lights blinking, slow push-in).
Shot B: side view, Akmal glances at his watch and frowns. Text: "Har kuni 2 soat tirbandlikda?"
Everything drawn in code (free)."""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, S = 1280, 720, 30, 2          # output size, supersampling
CW, CH = int(W * 1.15), int(H * 1.15)    # canvas a bit larger than the frame for camera moves
INK = (58, 63, 92)
LW = 5 * S
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


def canvas(w=CW, h=CH):
    im = Image.new("RGB", (w * S, h * S), (232, 236, 246))
    return im, ImageDraw.Draw(im)


def P(*xy):  # scale points
    return [v * S for v in xy]


def car_rear(d, cx, by, w, col, light=False):
    """Rear of a car: body, rear window, tail lights. cx = centre, by = bottom y, w = width (canvas px)."""
    h = w * 0.62
    x0, x1, y0 = cx - w / 2, cx + w / 2, by - h
    d.rounded_rectangle(P(x0, y0 + h * 0.18, x1, by), radius=w * 0.12 * S, fill=col, outline=INK, width=max(2, int(LW * w / 260)))
    d.rounded_rectangle(P(x0 + w * 0.14, y0, x1 - w * 0.14, y0 + h * 0.42), radius=w * 0.1 * S, fill=tuple(int(c * 0.82) for c in col), outline=INK, width=max(2, int(LW * w / 300)))
    d.rounded_rectangle(P(x0 + w * 0.2, y0 + h * 0.06, x1 - w * 0.2, y0 + h * 0.36), radius=w * 0.06 * S, fill=(170, 186, 214))
    lc = (255, 70, 80) if light else (196, 92, 98)
    for sx in (x0 + w * 0.05, x1 - w * 0.25):
        d.rounded_rectangle(P(sx, y0 + h * 0.5, sx + w * 0.2, y0 + h * 0.66), radius=w * 0.03 * S, fill=lc, outline=INK, width=max(1, int(LW * w / 400)))
    d.rectangle(P(cx - w * 0.13, y0 + h * 0.7, cx + w * 0.13, y0 + h * 0.84), fill=(240, 240, 235), outline=INK, width=max(1, int(LW * w / 500)))
    return [(sx + w * 0.1, y0 + h * 0.58, w * 0.22) for sx in (x0 + w * 0.05, x1 - w * 0.25)]


COLS = [(236, 238, 242), (214, 222, 236), (240, 226, 196), (220, 200, 200), (205, 220, 214), (245, 245, 240), (190, 200, 225)]


def traffic(d, horizon, base, left, right, rows=7, seed=3):
    """Rows of cars receding to the horizon; returns tail-light positions for the glow layer."""
    rng = np.random.default_rng(seed)
    lights = []
    for r in range(rows, -1, -1):
        t = r / rows
        y = horizon + (base - horizon) * (1 - t) ** 1.6
        w = 330 * (1 - t) ** 1.6 + 26
        span_l = CW / 2 + (left - CW / 2) * (1 - t * 0.8)
        span_r = CW / 2 + (right - CW / 2) * (1 - t * 0.8)
        n = max(2, int((span_r - span_l) / (w * 1.12)))
        for i in range(n):
            cx = span_l + (i + 0.5) * (span_r - span_l) / n + rng.uniform(-w * 0.05, w * 0.05)
            lights += car_rear(d, cx, y, w, COLS[rng.integers(len(COLS))])
    return lights


def sky_city(d, horizon):
    for y in range(0, horizon * S, 4):
        t = y / (horizon * S)
        c = tuple(int(a + (b - a) * t) for a, b in zip((196, 206, 230), (236, 230, 236)))
        d.rectangle([0, y, CW * S, y + 4], fill=c)
    # hazy skyline + TV tower silhouette
    rng = np.random.default_rng(7)
    x = 0
    while x < CW:
        bw, bh = rng.uniform(50, 120), rng.uniform(40, 150)
        d.rectangle(P(x, horizon - bh, x + bw, horizon), fill=(206, 210, 228))
        x += bw + rng.uniform(4, 20)
    tx = CW * 0.72
    d.polygon(P(tx - 10, horizon, tx + 10, horizon, tx + 3, horizon - 300, tx - 3, horizon - 300), fill=(190, 196, 220))
    d.ellipse(P(tx - 16, horizon - 250, tx + 16, horizon - 222), fill=(190, 196, 220))
    d.line(P(tx, horizon - 300, tx, horizon - 340), fill=(190, 196, 220), width=3 * S)


def shot_a():
    """Driver's POV: road jam through the windshield, dashboard, wheel and hands."""
    im, d = canvas()
    hz = int(CH * 0.38)
    sky_city(d, hz)
    d.rectangle(P(0, hz, CW, CH), fill=(200, 204, 214))
    lights = traffic(d, hz, int(CH * 0.74), -120, CW + 120)
    # cabin: A-pillars, roof, mirror
    d.polygon(P(0, 0, 210, 0, 30, CH * 0.78, 0, CH * 0.8), fill=(214, 216, 226), outline=INK, width=LW)
    d.polygon(P(CW, 0, CW - 210, 0, CW - 30, CH * 0.78, CW, CH * 0.8), fill=(214, 216, 226), outline=INK, width=LW)
    d.rectangle(P(0, 0, CW, 54), fill=(222, 224, 232), outline=INK, width=LW)
    mx = CW / 2
    d.line(P(mx, 54, mx, 96), fill=INK, width=6 * S)
    d.rounded_rectangle(P(mx - 160, 92, mx + 160, 160), radius=24 * S, fill=(150, 160, 186), outline=INK, width=LW)
    d.rounded_rectangle(P(mx - 146, 100, mx + 146, 152), radius=18 * S, fill=(205, 214, 232))
    # dashboard
    dy = CH * 0.74
    d.polygon(P(0, dy + 40, CW * 0.3, dy, CW * 0.7, dy, CW, dy + 40, CW, CH, 0, CH), fill=(122, 128, 150), outline=INK, width=LW)
    d.rounded_rectangle(P(CW * 0.28, dy + 30, CW * 0.52, dy + 120), radius=40 * S, fill=(82, 88, 110), outline=INK, width=LW)
    for gx in (CW * 0.33, CW * 0.45):
        d.ellipse(P(gx - 42, dy + 38, gx + 42, dy + 112), fill=(64, 70, 92), outline=(180, 186, 206), width=3 * S)
        d.line(P(gx, dy + 75, gx + 26, dy + 52), fill=(255, 120, 90), width=3 * S)
    # steering wheel + hands
    wx, wy = CW * 0.4, CH * 1.02
    d.ellipse(P(wx - 260, wy - 230, wx + 260, wy + 230), outline=INK, width=34 * S)
    d.ellipse(P(wx - 252, wy - 222, wx + 252, wy + 222), outline=(70, 74, 92), width=22 * S)
    d.ellipse(P(wx - 70, wy - 60, wx + 70, wy + 60), fill=(70, 74, 92), outline=INK, width=LW)
    for hx, hy in ((wx - 220, wy - 120), (wx + 220, wy - 120)):
        d.rounded_rectangle(P(hx - 40, hy - 34, hx + 40, hy + 40), radius=26 * S, fill=(234, 196, 168), outline=INK, width=LW)
        d.rectangle(P(hx - 30, hy + 30, hx + 30, CH), fill=(70, 76, 100), outline=INK, width=LW)
    return im, lights


def shot_b(arm, eyes):
    """Side view of Akmal in the driver's seat. arm 0..1 = hand moves from wheel to watch; eyes 0 open / 1 closed."""
    im, d = canvas()
    # window opening with the jam outside
    d.rectangle(P(0, 0, CW, CH), fill=(214, 218, 230))
    win = P(60, 120, CW * 0.58, 120, CW * 0.70, CH * 0.62, 60, CH * 0.62)
    out = Image.new("RGB", im.size, (226, 228, 238))
    od = ImageDraw.Draw(out)
    hz = int(CH * 0.26)
    for y in range(0, hz * S, 4):
        od.rectangle([0, y, CW * S, y + 4], fill=(212 + y * 20 // (hz * S), 216, 232))
    traffic(od, hz, int(CH * 0.66), -60, CW * 0.75, rows=5, seed=11)
    out = out.filter(ImageFilter.GaussianBlur(2 * S))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(win, fill=255)
    im.paste(out, (0, 0), mask)
    d.polygon(win, outline=INK, width=LW)
    # side mirror
    d.rounded_rectangle(P(CW * 0.36, CH * 0.43, CW * 0.47, CH * 0.56), radius=30 * S, fill=(120, 128, 150), outline=INK, width=LW)
    d.rounded_rectangle(P(CW * 0.375, CH * 0.445, CW * 0.455, CH * 0.545), radius=24 * S, fill=(196, 206, 228))
    # door / dash
    d.polygon(P(0, CH * 0.62, CW * 0.72, CH * 0.62, CW, CH * 0.7, CW, CH, 0, CH), fill=(170, 176, 196), outline=INK, width=LW)
    d.rounded_rectangle(P(20, CH * 0.66, CW * 0.36, CH * 0.92), radius=60 * S, fill=(118, 124, 146), outline=INK, width=LW)
    for gx in (CW * 0.1, CW * 0.22):
        d.ellipse(P(gx - 56, CH * 0.70, gx + 56, CH * 0.86), fill=(84, 90, 112), outline=(190, 196, 214), width=3 * S)
    # steering wheel (side ellipse)
    sx, sy = CW * 0.27, CH * 0.78
    d.ellipse(P(sx - 70, sy - 190, sx + 70, sy + 190), outline=INK, width=30 * S)
    d.ellipse(P(sx - 64, sy - 184, sx + 64, sy + 184), outline=(64, 68, 86), width=18 * S)
    draw_akmal(d, im, CW * 0.78, CH * 0.62, sx, sy, arm, eyes)
    return im


JACKET, JACKET_D, SKIN, SKIN_D, HAIR = (62, 70, 96), (48, 55, 78), (236, 198, 170), (218, 176, 148), (46, 38, 44)


def limb(d, a, b, w, col):
    """Arm segment with ink outline and rounded ends."""
    d.line(P(*a, *b), fill=INK, width=int((w + 12) * S))
    for x, y in (a, b):
        d.ellipse(P(x - (w + 12) / 2, y - (w + 12) / 2, x + (w + 12) / 2, y + (w + 12) / 2), fill=INK)
    d.line(P(*a, *b), fill=col, width=int(w * S))
    for x, y in (a, b):
        d.ellipse(P(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)


def draw_akmal(d, im, bx, by, sx, sy, arm, eyes):
    """Akmal, 3/4 view: sloped rounded shoulders, short neck, jaw line, bomber jacket with ribbed collar."""
    # left arm (far side) to the wheel, behind the body
    limb(d, (bx - 190, by + 40), (bx - 270, by + 160), 70, JACKET_D)
    limb(d, (bx - 270, by + 160), (sx + 45, sy - 150), 60, JACKET_D)
    d.ellipse(P(sx + 8, sy - 188, sx + 84, sy - 112), fill=SKIN, outline=INK, width=LW)
    # torso: rounded shoulders (wide ellipse) + body, drawn outlined then filled to hide the seam
    sh = (bx - 265, by - 50, bx + 285, by + 170)
    body = (bx - 240, by + 50, bx + 280, CH + 40)
    d.ellipse(P(*sh), outline=INK, width=LW * 2)
    d.rectangle(P(*body), outline=INK, width=LW)
    d.ellipse(P(sh[0] + 5, sh[1] + 5, sh[2] - 5, sh[3] - 5), fill=JACKET)
    d.rectangle(P(body[0] + 5, body[1], body[2] - 5, CH + 40), fill=JACKET)
    # soft fold shadows and the zip
    d.line(P(bx - 120, by + 120, bx - 140, CH), fill=JACKET_D, width=10 * S)
    d.line(P(bx + 150, by + 100, bx + 175, CH), fill=JACKET_D, width=10 * S)
    d.line(P(bx + 5, by + 30, bx - 15, CH), fill=(36, 42, 60), width=5 * S)
    # t-shirt V and ribbed collar
    d.polygon(P(bx - 55, by - 18, bx + 65, by - 18, bx + 5, by + 70), fill=(150, 156, 172), outline=INK, width=LW)
    for side in (-1, 1):
        cx = bx + 5 + side * 62
        d.polygon(P(cx - 42, by - 30, cx + 42, by - 30, cx + side * 30, by + 22, cx - side * 6, by + 30), fill=JACKET_D, outline=INK, width=LW)
        for k in range(3):
            d.line(P(cx - 30 + k * 26, by - 26, cx - 22 + k * 26 + side * 8, by + 18), fill=(40, 46, 64), width=2 * S)
    # neck (short, with shadow under the jaw)
    hx, hy = bx + 8, by - 182
    d.rounded_rectangle(P(hx - 46, hy + 105, hx + 40, by - 10), radius=16 * S, fill=SKIN_D, outline=INK, width=LW)
    # head: cranium + jaw
    d.ellipse(P(hx - 100, hy - 128, hx + 96, hy + 92), fill=SKIN, outline=INK, width=LW)
    d.polygon(P(hx - 96, hy + 10, hx + 92, hy + 10, hx + 74, hy + 98, hx + 20, hy + 138, hx - 36, hy + 136, hx - 84, hy + 92), fill=SKIN, outline=INK, width=LW)
    d.rectangle(P(hx - 90, hy - 10, hx + 86, hy + 30), fill=SKIN)  # hide the seam
    d.line(P(hx - 99, hy + 0, hx - 96, hy + 30), fill=INK, width=LW)
    d.line(P(hx + 95, hy + 0, hx + 92, hy + 30), fill=INK, width=LW)
    d.ellipse(P(hx + 72, hy - 20, hx + 112, hy + 46), fill=SKIN_D, outline=INK, width=LW)  # ear
    # light stubble along the jaw
    d.polygon(P(hx - 70, hy + 92, hx - 30, hy + 128, hx + 20, hy + 130, hx + 66, hy + 94, hx + 40, hy + 112, hx - 40, hy + 112), fill=(222, 186, 162))
    # hair: volume on top, short sides, a few strands forward
    d.polygon(P(hx - 106, hy - 8, hx - 112, hy - 70, hx - 80, hy - 128, hx - 20, hy - 160, hx + 50, hy - 154, hx + 96, hy - 116,
                hx + 108, hy - 40, hx + 96, hy - 6, hx + 82, hy - 62, hx + 30, hy - 86, hx - 10, hy - 74, hx - 50, hy - 92, hx - 84, hy - 58),
              fill=HAIR, outline=INK, width=LW)
    for x0, x1 in ((-40, -66), (0, -18), (40, 28)):
        d.line(P(hx + x0, hy - 120, hx + x1, hy - 78), fill=(78, 66, 72), width=4 * S)
    # face
    for ex in (hx - 58, hx + 8):
        if eyes:
            d.arc(P(ex - 18, hy + 0, ex + 18, hy + 18), 0, 180, fill=INK, width=4 * S)
        else:
            d.ellipse(P(ex - 17, hy - 6, ex + 17, hy + 18), fill="white", outline=INK, width=3 * S)
            off = -7 * arm
            d.ellipse(P(ex - 8 + off, hy + 1 + 5 * arm, ex + 7 + off, hy + 16 + 5 * arm), fill=(40, 34, 40))
    d.line(P(hx - 84, hy - 24, hx - 36, hy - 12), fill=HAIR, width=10 * S)
    d.line(P(hx - 12, hy - 12, hx + 34, hy - 26), fill=HAIR, width=10 * S)
    d.line(P(hx - 24, hy + 16, hx - 34, hy + 58), fill=INK, width=3 * S)
    d.arc(P(hx - 44, hy + 46, hx - 18, hy + 66), 90, 200, fill=INK, width=3 * S)
    d.arc(P(hx - 60, hy + 84, hx + 6, hy + 112), 200, 340, fill=INK, width=5 * S)
    # right (near) arm: shoulder -> elbow resting on the door -> forearm up to the watch
    sxr, syr = bx + 215, by + 60
    ex0, ey0 = bx + 150, by + 210
    wx = bx - 20 - 170 * arm
    wy = CH + 60 - (CH + 60 - (by + 80)) * arm
    limb(d, (sxr, syr), (ex0, ey0), 74, JACKET)
    limb(d, (ex0, ey0), (wx + 20, wy), 66, JACKET)
    d.ellipse(P(wx - 52, wy - 40, wx + 22, wy + 40), fill=SKIN, outline=INK, width=LW)
    d.rounded_rectangle(P(wx + 8, wy - 36, wx + 46, wy + 36), radius=9 * S, fill=(40, 44, 56), outline=INK, width=LW)
    d.ellipse(P(wx + 13, wy - 15, wx + 41, wy + 15), fill=(200, 220, 240))


def down(im):
    a = np.asarray(im)
    return cv2.resize(a, (a.shape[1] // S, a.shape[0] // S), interpolation=cv2.INTER_AREA)


def ken(img, t, z0, z1, x0, x1, y0, y1):
    """Camera move over the larger canvas: zoom and centre interpolate with ease."""
    e = 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, t)))
    z = z0 + (z1 - z0) * e
    cx = (x0 + (x1 - x0) * e) * CW
    cy = (y0 + (y1 - y0) * e) * CH
    sc = W / (CW / z)
    M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def caption(frame, text, t):
    if t <= 0:
        return frame
    a = min(1, t * 3)
    im = Image.fromarray(frame)
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, 64)
    bw = d.textlength(text, font=f) + 60
    y = H - 130 + int((1 - a) * 30)
    d.rounded_rectangle([W / 2 - bw / 2, y, W / 2 + bw / 2, y + 92], radius=22, fill=(20, 16, 34, int(215 * a)))
    d.text((W / 2, y + 46), text, font=f, fill=(255, 214, 80, int(255 * a)), anchor="mm")
    return np.asarray(im)


def main():
    a_img, lights = shot_a()
    a_base = down(a_img)
    glow = np.zeros_like(a_base, dtype=np.uint8)
    for (lx, ly, lw) in [l for l in lights if l[2] > 70]:
        cv2.circle(glow, (int(lx), int(ly)), int(lw * 0.28) + 2, (255, 40, 50), -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 5)
    b_frames = {(k, e): down(shot_b(k / 4, e)) for k in range(5) for e in (0, 1)}

    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/home/claude/demo2/tirbandlik_demo.mp4"],
                           stdin=subprocess.PIPE)
    TA, TB = 3.4, 4.2
    n = int((TA + TB) * FPS)
    for i in range(n):
        t = i / FPS
        if t < TA:
            blink = 0.55 + 0.45 * math.sin(t * 5.5)
            src = cv2.addWeighted(a_base, 1, glow, 0.55 * blink, 0)
            fr = ken(src, t / TA, 1.0, 1.12, 0.5, 0.5, 0.52, 0.47)
            fr = caption(fr, "SOAT 8:15. YANA TIRBANDLIK...", t - 0.4)
        else:
            tb = t - TA
            arm = min(1, max(0, (tb - 0.5) / 0.9))
            k = round(arm * 4)
            eyes = 1 if 2.6 < tb < 2.75 else 0
            fr = ken(b_frames[(k, eyes)], tb / TB, 1.0, 1.1, 0.52, 0.6, 0.5, 0.42)
            fr = caption(fr, "HAR KUNI 2 SOAT TIRBANDLIKDA?", tb - 1.6)
            if tb < 0.12:  # quick white flash on the cut
                fr = cv2.addWeighted(fr, 1 - (0.12 - tb) * 6, np.full_like(fr, 255), (0.12 - tb) * 6, 0)
        out.stdin.write(np.ascontiguousarray(fr).tobytes())
    out.stdin.close(); out.wait()
    Image.fromarray(ken(b_frames[(4, 0)], 0.5, 1.0, 1.1, 0.52, 0.6, 0.5, 0.42)).save("/home/claude/demo2/tirbandlik_kadr.png")


if __name__ == "__main__":
    main()
