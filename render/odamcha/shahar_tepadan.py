"""Taqqos style variant (owner 24 Dec 2026): "shaharni tepadan qaraganda: mashinalar tirbandligi, piyoda odamlar".
Top-down city view in the same pastel ink style as Akmal: crossroads, rooftops with shadows, trees,
a jammed avenue (stop-and-go), a side street that flows, pedestrians on sidewalks and a zebra crossing,
traffic light, slow camera pull-back. Everything drawn in code (free)."""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1280, 720, 30, 2
CW, CH = 1500, 860                       # world canvas (camera moves over it)
INK = (58, 63, 92)
ROAD, LANE, WALK, GRASS = (150, 154, 170), (235, 236, 240), (214, 210, 204), (196, 218, 190)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
rng = np.random.default_rng(5)

HY0, HY1 = 360, 520          # avenue (horizontal), 4 lanes
VX0, VX1 = 820, 940          # side street (vertical), 2 lanes
ZEBRA_X = (640, 700)         # zebra across the avenue, west of the crossroads


def P(*v):
    return [x * S for x in v]


def static_layer():
    im = Image.new("RGB", (CW * S, CH * S), GRASS)
    d = ImageDraw.Draw(im)
    # sidewalks
    d.rectangle(P(0, HY0 - 34, CW, HY1 + 34), fill=WALK)
    d.rectangle(P(VX0 - 30, 0, VX1 + 30, CH), fill=WALK)
    # roads
    d.rectangle(P(0, HY0, CW, HY1), fill=ROAD)
    d.rectangle(P(VX0, 0, VX1, CH), fill=ROAD)
    # lane markings
    for y in (HY0 + 40, HY0 + 120):
        for x in range(0, CW, 60):
            if not (VX0 - 10 < x < VX1 + 10):
                d.rectangle(P(x, y - 2, x + 30, y + 2), fill=LANE)
    d.rectangle(P(0, (HY0 + HY1) / 2 - 4, VX0, (HY0 + HY1) / 2 + 4), fill=(240, 214, 120))
    d.rectangle(P(VX1, (HY0 + HY1) / 2 - 4, CW, (HY0 + HY1) / 2 + 4), fill=(240, 214, 120))
    for y in range(0, CH, 60):
        if not (HY0 - 10 < y < HY1 + 10):
            d.rectangle(P((VX0 + VX1) / 2 - 2, y, (VX0 + VX1) / 2 + 2, y + 30), fill=LANE)
    # zebra
    for y in range(HY0 + 6, HY1 - 6, 22):
        d.rectangle(P(ZEBRA_X[0], y, ZEBRA_X[1], y + 12), fill=(246, 246, 248))
    d.rectangle(P(ZEBRA_X[1] + 6, HY0, ZEBRA_X[1] + 10, (HY0 + HY1) / 2), fill=(246, 246, 248))  # stop line
    # buildings: rooftops with a soft shadow and roof details
    blocks = [(0, 0, VX0 - 30, HY0 - 34), (VX1 + 30, 0, CW, HY0 - 34), (0, HY1 + 34, VX0 - 30, CH), (VX1 + 30, HY1 + 34, CW, CH)]
    roofs = [(236, 222, 214), (222, 228, 240), (240, 232, 206), (214, 226, 222), (232, 214, 224)]
    for bx0, by0, bx1, by1 in blocks:
        x = bx0 + 24
        while x < bx1 - 90:
            w = rng.uniform(110, 220)
            y = by0 + 24
            while y < by1 - 80:
                h = rng.uniform(90, 170)
                x1, y1 = min(x + w, bx1 - 24), min(y + h, by1 - 24)
                if x1 - x > 60 and y1 - y > 50:
                    d.rectangle(P(x + 14, y + 14, x1 + 14, y1 + 14), fill=(150, 160, 150))      # shadow
                    col = roofs[rng.integers(len(roofs))]
                    d.rectangle(P(x, y, x1, y1), fill=col, outline=INK, width=4 * S)
                    d.rectangle(P(x + 12, y + 12, x1 - 12, y1 - 12), outline=tuple(int(c * 0.9) for c in col), width=3 * S)
                    for _ in range(rng.integers(1, 4)):                                         # AC units / vents
                        ax, ay = rng.uniform(x + 20, x1 - 40), rng.uniform(y + 20, y1 - 34)
                        d.rectangle(P(ax, ay, ax + 22, ay + 16), fill=(200, 204, 214), outline=INK, width=2 * S)
                y = y1 + rng.uniform(26, 40)
            x += w + rng.uniform(26, 40)
    # street trees along the sidewalks
    for x in range(30, CW, 95):
        for y in (HY0 - 60, HY1 + 60):
            if abs(x - (VX0 + VX1) / 2) > 120:
                r = rng.uniform(22, 30)
                d.ellipse(P(x - r + 8, y - r + 8, x + r + 8, y + r + 8), fill=(150, 170, 150))
                d.ellipse(P(x - r, y - r, x + r, y + r), fill=(150, 196, 150), outline=INK, width=3 * S)
                d.ellipse(P(x - r * 0.5, y - r * 0.6, x + r * 0.1, y - r * 0.05), fill=(176, 214, 170))
    return im


CARCOLS = [(240, 240, 244), (214, 222, 238), (242, 222, 160), (226, 120, 120), (180, 200, 226), (200, 226, 210), (60, 66, 84)]


def draw_car(d, x, y, horiz, col, braking, length=74, width=36, flip=False):
    if horiz:
        x0, y0, x1, y1 = x - length / 2, y - width / 2, x + length / 2, y + width / 2
    else:
        x0, y0, x1, y1 = x - width / 2, y - length / 2, x + width / 2, y + length / 2
    d.rounded_rectangle(P(x0 + 5, y0 + 6, x1 + 5, y1 + 6), radius=10 * S, fill=(120, 124, 140))      # shadow
    d.rounded_rectangle(P(x0, y0, x1, y1), radius=10 * S, fill=col, outline=INK, width=3 * S)
    glass = (120, 140, 176)
    if horiz:   # windshield at the front, brake lights at the back
        fx, bx = (x0 + 14, x1 - 18) if flip else (x1 - 26, x0 + 10)
        d.rounded_rectangle(P(fx, y0 + 5, fx + 12, y1 - 5), radius=4 * S, fill=glass)
        d.rounded_rectangle(P(bx, y0 + 6, bx + 8, y1 - 6), radius=3 * S, fill=glass)
        if braking:
            lxx = x1 - 3 if flip else x0 - 2
            for yy in (y0 + 3, y1 - 9):
                d.rectangle(P(lxx, yy, lxx + 5, yy + 6), fill=(255, 60, 70))
    else:       # driving up
        d.rounded_rectangle(P(x0 + 5, y0 + 14, x1 - 5, y0 + 26), radius=4 * S, fill=glass)
        d.rounded_rectangle(P(x0 + 6, y1 - 18, x1 - 6, y1 - 10), radius=3 * S, fill=glass)


def draw_person(d, x, y, ang, col, hair, phase):
    """Top-down pedestrian: shoulders ellipse, head, little arm/leg swing."""
    ca, sa = math.cos(ang), math.sin(ang)
    sw = math.sin(phase) * 8
    for sgn in (-1, 1):  # feet poking out in front/behind
        fx = x + ca * sw * sgn + (-sa) * 6 * sgn
        fy = y + sa * sw * sgn + ca * 6 * sgn
        d.ellipse(P(fx - 4, fy - 4, fx + 4, fy + 4), fill=(70, 70, 80))
    # shoulders perpendicular to the walking direction
    px, py = -sa, ca
    pts = []
    for t in range(12):
        a = t / 12 * 2 * math.pi
        u, v = math.cos(a) * 15, math.sin(a) * 8.5
        pts += [x + px * u + ca * v, y + py * u + sa * v]
    d.polygon(P(*pts), fill=col, outline=INK, width=2 * S)
    d.ellipse(P(x - 7.5, y - 7.5, x + 7.5, y + 7.5), fill=hair, outline=INK, width=2 * S)


def main():
    base = Image.fromarray(np.asarray(static_layer()))
    # traffic state
    lanes_h = [HY0 + 20, HY0 + 60, HY0 + 100, HY0 + 140]
    cars_h = []
    for i, ly in enumerate(lanes_h):
        x = -60 + rng.uniform(0, 40)
        right = i < 2
        while x < CW + 100:
            if not (ZEBRA_X[0] - 40 < x < ZEBRA_X[1] + 50) and not (VX0 - 50 < x < VX1 + 50):
                cars_h.append({"x": x, "y": ly, "dir": 1 if right else -1, "col": CARCOLS[rng.integers(len(CARCOLS))]})
            x += rng.uniform(84, 96)
    cars_v = []
    for lx in (VX0 + 30, VX1 - 30):
        y = -40
        while y < CH + 100:
            if not (HY0 - 50 < y < HY1 + 50):
                cars_v.append({"x": lx, "y": y, "col": CARCOLS[rng.integers(len(CARCOLS))]})
            y += rng.uniform(110, 150)
    peds = []
    for _ in range(46):  # along sidewalks
        horiz = rng.random() < 0.7
        if horiz:
            y = rng.choice([HY0 - 22, HY0 - 12, HY1 + 12, HY1 + 22]) + rng.uniform(-3, 3)
            peds.append({"x": rng.uniform(0, CW), "y": y, "vx": rng.choice([-1, 1]) * rng.uniform(16, 26), "vy": 0})
        else:
            x = rng.choice([VX0 - 18, VX1 + 18]) + rng.uniform(-3, 3)
            peds.append({"x": x, "y": rng.uniform(0, CH), "vx": 0, "vy": rng.choice([-1, 1]) * rng.uniform(16, 26)})
    for k in range(9):  # crossing the avenue on the zebra
        peds.append({"x": rng.uniform(*ZEBRA_X), "y": HY0 - 30 + k * 28 if k % 2 else HY1 + 30 - k * 24,
                     "vx": 0, "vy": (22 if k % 2 else -22) + rng.uniform(-3, 3), "zebra": True})
    SHIRTS = [(236, 120, 120), (120, 160, 226), (240, 210, 120), (150, 200, 160), (200, 160, 220), (240, 240, 240), (90, 96, 120)]
    HAIRS = [(46, 38, 44), (70, 52, 40), (30, 30, 34), (220, 220, 220), (120, 80, 60)]
    for p in peds:
        p["col"], p["hair"], p["ph"] = SHIRTS[rng.integers(len(SHIRTS))], HAIRS[rng.integers(len(HAIRS))], rng.uniform(0, 6)

    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/home/claude/demo2/shahar_tepadan.mp4"],
                           stdin=subprocess.PIPE)
    T = 7.0
    f = ImageFont.truetype(FONT, 60)
    dt = 1 / FPS
    for i in range(int(T * FPS)):
        t = i * dt
        im = base.copy()
        d = ImageDraw.Draw(im)
        # avenue: stop-and-go wave, cars before the zebra wait
        go = max(0.0, math.sin(t * 1.3)) * 14
        braking = go < 3
        for c in cars_h:
            c["x"] += c["dir"] * go * dt
            if c["x"] > CW + 100: c["x"] -= CW + 200
            if c["x"] < -100: c["x"] += CW + 200
            draw_car(d, c["x"], c["y"], True, c["col"], braking, flip=c["dir"] < 0)
        # side street flows upward
        for c in cars_v:
            c["y"] -= 70 * dt
            if c["y"] < -80: c["y"] += CH + 160
            draw_car(d, c["x"], c["y"], False, c["col"], False)
        for p in peds:
            p["x"] += p["vx"] * dt; p["y"] += p["vy"] * dt; p["ph"] += 9 * dt
            if p.get("zebra"):
                if p["y"] > HY1 + 30: p["y"] = HY0 - 30
                if p["y"] < HY0 - 30: p["y"] = HY1 + 30
            else:
                p["x"] %= CW; p["y"] %= CH
            draw_person(d, p["x"], p["y"], math.atan2(p["vy"], p["vx"]), p["col"], p["hair"], p["ph"])
        # traffic light at the crossroads corner (red for the avenue)
        lx, ly = VX0 - 46, HY0 - 46
        d.rounded_rectangle(P(lx - 12, ly - 30, lx + 12, ly + 30), radius=6 * S, fill=(50, 54, 70), outline=INK, width=2 * S)
        for k, colr in enumerate(((255, 70, 70), (90, 80, 60), (60, 90, 70))):
            d.ellipse(P(lx - 7, ly - 24 + k * 17, lx + 7, ly - 10 + k * 17), fill=colr)
        frame = cv2.resize(np.asarray(im), (CW, CH), interpolation=cv2.INTER_AREA)
        # camera: slow pull-back with a slight drift
        e = 0.5 - 0.5 * math.cos(math.pi * t / T)
        z = 1.55 - 0.45 * e
        cx, cy = CW * (0.50 - 0.04 * e), CH * (0.52 - 0.02 * e)
        sc = W / (CW / z)
        M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
        fr = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # captions
        pil = Image.fromarray(fr)
        dd = ImageDraw.Draw(pil, "RGBA")
        for text, t0, y in (("TOSHKENT. SOAT 18:00", 0.0, 40), ("PIYODA TEZROQ YETIB BORADI?", 3.2, H - 130)):
            if t >= t0:
                a = min(1, (t - t0) * 3 + (0.6 if t0 == 0 else 0))
                bw = dd.textlength(text, font=f) + 56
                dd.rounded_rectangle([W / 2 - bw / 2, y, W / 2 + bw / 2, y + 88], radius=20, fill=(20, 16, 34, int(215 * a)))
                dd.text((W / 2, y + 44), text, font=f, fill=(255, 214, 80, int(255 * a)), anchor="mm")
        fr = np.asarray(pil)
        if i == int(4.0 * FPS):
            pil.save("/home/claude/demo2/shahar_kadr.png")
        out.stdin.write(np.ascontiguousarray(fr).tobytes())
    out.stdin.close(); out.wait()


if __name__ == "__main__":
    main()
