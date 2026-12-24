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
    # Akmal: torso
    bx, by = CW * 0.78, CH * 0.62
    d.polygon(P(bx - 230, CH, bx - 200, by, bx - 80, by - 70, bx + 120, by - 70, bx + 230, by + 20, bx + 260, CH), fill=(66, 74, 98), outline=INK, width=LW)
    d.polygon(P(bx - 40, by - 70, bx + 60, by - 70, bx + 30, by + 60, bx - 10, by + 60), fill=(150, 156, 172), outline=INK, width=LW)  # t-shirt
    d.line(P(bx - 60, by - 64, bx - 20, by + 200), fill=(44, 50, 70), width=4 * S)  # zip line
    # left arm to the wheel
    d.line(P(bx - 170, by + 20, sx + 40, sy - 150), fill=INK, width=74 * S)
    d.line(P(bx - 170, by + 20, sx + 40, sy - 150), fill=(66, 74, 98), width=62 * S)
    d.ellipse(P(sx + 5, sy - 190, sx + 85, sy - 112), fill=(234, 196, 168), outline=INK, width=LW)
    # head
    hx, hy = bx + 10, by - 230
    d.rectangle(P(hx - 34, hy + 90, hx + 34, hy + 170), fill=(226, 186, 156), outline=INK, width=LW)  # neck
    d.ellipse(P(hx - 105, hy - 120, hx + 95, hy + 135), fill=(236, 198, 170), outline=INK, width=LW)
    d.ellipse(P(hx + 70, hy - 20, hx + 112, hy + 44), fill=(226, 186, 156), outline=INK, width=LW)  # ear
    hair = P(hx - 112, hy - 20, hx - 100, hy - 110, hx - 40, hy - 150, hx + 40, hy - 150, hx + 100, hy - 100, hx + 104, hy - 20,
             hx + 70, hy - 60, hx + 20, hy - 80, hx - 30, hy - 70, hx - 80, hy - 40)
    d.polygon(hair, fill=(52, 44, 50), outline=INK, width=LW)
    # stubble
    d.chord(P(hx - 80, hy + 40, hx + 70, hy + 132), 25, 155, fill=(226, 190, 166))
    # eyes looking down-left at the watch, frowning brows
    for ex in (hx - 60, hx + 5):
        if eyes:
            d.line(P(ex - 18, hy + 8, ex + 18, hy + 8), fill=INK, width=4 * S)
        else:
            d.ellipse(P(ex - 18, hy - 8, ex + 18, hy + 20), fill="white", outline=INK, width=3 * S)
            off = -8 * arm
            d.ellipse(P(ex - 8 + off, hy + 2 + 6 * arm, ex + 8 + off, hy + 18 + 6 * arm), fill=(40, 34, 40))
    d.line(P(hx - 86, hy - 28, hx - 34, hy - 16), fill=(52, 44, 50), width=9 * S)   # angry brows
    d.line(P(hx - 16, hy - 16, hx + 34, hy - 30), fill=(52, 44, 50), width=9 * S)
    d.line(P(hx - 24, hy + 20, hx - 34, hy + 58), fill=INK, width=3 * S)            # nose
    d.line(P(hx - 34, hy + 58, hx - 18, hy + 60), fill=INK, width=3 * S)
    d.arc(P(hx - 60, hy + 80, hx + 10, hy + 110), 200, 340, fill=INK, width=5 * S)   # frown
    # right arm: elbow on the door, forearm rising to the face, watch
    ex0, ey0 = bx + 150, by + 120
    wx = bx - 40 - 180 * arm
    wy = CH + 40 - (CH + 40 - (by + 70)) * arm
    d.line(P(bx + 180, by + 10, ex0, ey0), fill=INK, width=80 * S)
    d.line(P(bx + 180, by + 10, ex0, ey0), fill=(66, 74, 98), width=68 * S)
    d.line(P(ex0, ey0, wx, wy), fill=INK, width=76 * S)
    d.line(P(ex0, ey0, wx, wy), fill=(66, 74, 98), width=64 * S)
    d.ellipse(P(wx - 50, wy - 38, wx + 26, wy + 38), fill=(234, 196, 168), outline=INK, width=LW)  # fist
    d.rounded_rectangle(P(wx + 10, wy - 34, wx + 46, wy + 34), radius=8 * S, fill=(40, 44, 56), outline=INK, width=LW)  # watch
    d.ellipse(P(wx + 14, wy - 14, wx + 42, wy + 14), fill=(200, 220, 240))
    return im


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
