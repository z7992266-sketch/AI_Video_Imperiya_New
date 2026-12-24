"""Taqqos "Qanday ishlaydi?" cutaway format test (owner 25 Dec 2026: a cross-section explainer like the
"Usta Buva" earth-tube video, but with another scenario). Scenario: what happens inside a tandir.
Cross-section of a clay tandir: coals ignite, heat rises, clay walls slowly glow (they store heat),
a dough disc is slapped onto the wall and browns, steam rises; two arrows show it bakes from the hot wall
and the hot air. Karaoke subtitles (2-3 words, current word in a yellow box). 1080x1920, code-drawn, free."""
import math, subprocess, wave, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
INK = (58, 48, 46)
FB = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
rng = np.random.default_rng(4)
CX, TOP, BOT = 540, 760, 1420      # tandir centre x, mouth y, floor y


def font(n, wght=800):
    f = ImageFont.truetype(FB, n)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def P(*v):
    return [x * S for x in v]


def jar_outline(r_mouth, r_belly, inset=0):
    """Points of a tandir cross-section side (right half), from the mouth down to the floor."""
    pts = []
    for k in range(41):
        t = k / 40
        y = TOP + (BOT - TOP) * t
        r = r_mouth + (r_belly - r_mouth) * math.sin(min(1, t * 1.25) * math.pi / 2) - inset
        pts.append((r, y))
    return pts


OUT = jar_outline(170, 330)
INN = jar_outline(120, 270)


def poly_side(outer, inner, sign):
    pts = [(CX + sign * r, y) for r, y in outer] + [(CX + sign * r, y) for r, y in reversed(inner)]
    return [c for p in pts for c in p]


def static_layers():
    """Background (yard, ground, brick base) and the clay wall mask, drawn at 2x and downscaled."""
    im = Image.new("RGB", (W * S, H * S), (226, 232, 242))
    d = ImageDraw.Draw(im)
    for y in range(0, 900 * S, 6):  # morning sky
        t = y / (900 * S)
        d.rectangle([0, y, W * S, y + 6], fill=(int(250 - 40 * t), int(222 - 10 * t), int(196 + 30 * t)))
    d.rectangle(P(0, 520, W, 900), fill=(236, 222, 200))                         # yard wall
    for y in range(540, 900, 44):
        for x in range((y // 44) % 2 * 60, W, 120):
            d.rectangle(P(x, y, x + 112, y + 38), outline=(214, 196, 170), width=3 * S)
    d.rectangle(P(0, 1200, W, H), fill=(150, 104, 72))                           # ground (cut away)
    for _ in range(260):
        x, y, r = rng.uniform(0, W), rng.uniform(1220, H), rng.uniform(2, 9)
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(126, 86, 58) if rng.random() < 0.6 else (176, 128, 92))
    d.rectangle(P(0, 1190, W, 1212), fill=(120, 150, 90))                        # grass line
    # brick platform under the tandir (cut)
    d.rectangle(P(CX - 380, BOT - 20, CX + 380, 1560), fill=(196, 110, 84), outline=INK, width=5 * S)
    for y in range(int(BOT) - 10, 1560, 40):
        off = ((y // 40) % 2) * 50
        for x in range(CX - 380 + off, CX + 380, 100):
            d.rectangle(P(x, y, min(x + 96, CX + 380), y + 36), outline=(160, 84, 64), width=3 * S)
    # interior cavity (dark) and the air vent at the bottom
    cav = [(CX + r, y) for r, y in INN] + [(CX - r, y) for r, y in reversed(INN)]
    d.polygon(P(*[c for p in cav for c in p]), fill=(46, 32, 30))
    d.rectangle(P(CX + 250, BOT - 90, CX + 400, BOT - 30), fill=(46, 32, 30), outline=INK, width=4 * S)
    im = cv2.resize(np.asarray(im), (W, H), interpolation=cv2.INTER_AREA)
    # wall mask (both cut sides) at 1x for colour animation
    m = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(m)
    for sgn in (-1, 1):
        md.polygon(P(*poly_side(OUT, INN, sgn)), fill=255)
    mask = cv2.resize(np.asarray(m), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    # wall outline + clay texture strokes
    ol = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    od = ImageDraw.Draw(ol)
    for sgn in (-1, 1):
        od.polygon(P(*poly_side(OUT, INN, sgn)), outline=INK + (255,), width=5 * S)
        for k in range(10, 40, 3):  # cut-surface hatching
            (ro, yo), (ri, yi) = OUT[k], INN[k]
            od.line(P(CX + sgn * (ri + 6), yi + 8, CX + sgn * (ro - 6), yo - 8), fill=(120, 80, 60, 90), width=3 * S)
    outline = cv2.resize(np.asarray(ol), (W, H), interpolation=cv2.INTER_AREA)
    # distance-from-inside map for the heat-soak effect (0 at inner surface -> 1 at outer)
    dist_in = cv2.distanceTransform((1 - (mask > 0.5)).astype(np.uint8) * 0 + (mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    return im, mask, outline, dist_in


def karaoke(d, words, t0, t, y=1690):
    """Show 2-3 words at a time; the current word sits in a yellow box."""
    if t < t0:
        return
    idx = int((t - t0) / 0.42)
    if idx >= len(words) + 2:
        return
    idx = min(idx, len(words) - 1)
    g0 = (idx // 3) * 3
    group = words[g0:g0 + 3]
    f = font(66)
    widths = [d.textlength(w, font=f) for w in group]
    total = sum(widths) + 24 * (len(group) - 1)
    x = W / 2 - total / 2
    for k, w in enumerate(group):
        cur = g0 + k == idx
        if cur:
            d.rounded_rectangle([x - 12, y - 46, x + widths[k] + 12, y + 46], radius=16, fill=(255, 205, 40))
        d.text((x, y), w, font=f, fill=(30, 24, 20) if cur else "white", anchor="lm",
               stroke_width=0 if cur else 5, stroke_fill=(20, 16, 14))
        x += widths[k] + 24


SCRIPT = [  # (start time, words)
    (0.4, "Tandirda non nega kuymaydi-yu, a'lo pishadi?".split()),
    (3.6, "Avval tagida cho'g' yonadi.".split()),
    (6.0, "Issiqlik yuqoriga ko'tarilib, loy devorlarni qizdiradi.".split()),
    (9.6, "Loy issiqlikni o'ziga to'playdi va sekin qaytaradi.".split()),
    (13.2, "Xamir issiq devorga yopishadi.".split()),
    (15.8, "Pastdan devor, ichidan issiq havo pishiradi.".split()),
    (19.0, "Shuning uchun non tekis va qarsildoq chiqadi!".split()),
]
T = 24.5


def main():
    bg, mask, outline, dist_in = static_layers()
    clay_cold = np.array([186, 124, 86], np.float32)
    clay_hot = np.array([255, 120, 50], np.float32)
    parts = []   # heat particles
    global GLOW
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    for r, al in ((260, 40), (180, 60), (110, 90)):
        gd.ellipse([CX - r, BOT - 60 - r * 0.5, CX + r, BOT - 60 + r * 0.5], fill=(255, 140, 40, al))
    GLOW = cv2.GaussianBlur(np.asarray(gl), (0, 0), 25)
    wall_cache = None
    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "/tmp/tandir_v.mp4"], stdin=subprocess.PIPE)
    m3 = mask[..., None]
    # heat soaks in from the inner surface: soak depth grows with time
    dn = dist_in / max(1, dist_in.max())
    for i in range(int(T * FPS)):
        t = i / FPS
        fire = min(1, max(0, (t - 3.6) / 1.5))
        soak = min(1, max(0, (t - 6.0) / 6.0))
        if wall_cache is None or i % 3 == 0:
            heat = np.clip((soak * 1.25 - dn * 0.9), 0, 1)[..., None] if soak > 0 else np.zeros_like(m3)
            pulse = 0.08 * math.sin(t * 3) * (soak > 0.5)
            wall = clay_cold + (clay_hot - clay_cold) * np.clip(heat * (0.85 + pulse), 0, 1)
            frame = bg.astype(np.float32) * (1 - m3) + wall * m3
            a = outline[..., 3:4].astype(np.float32) / 255
            wall_cache = (frame * (1 - a) + outline[..., :3] * a).astype(np.uint8)
        frame = wall_cache
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im, "RGBA")
        # coals + fire glow
        if fire > 0:
            for k in range(14):
                x = CX - 200 + k * 30 + 8 * math.sin(k * 3.1)
                y = BOT - 30 - (k % 3) * 14
                g = int(160 + 95 * fire * (0.7 + 0.3 * math.sin(t * 9 + k)))
                d.ellipse([x - 22, y - 16, x + 22, y + 16], fill=(g, int(g * 0.35), 30), outline=(70, 30, 20))
            g = GLOW.copy(); g[..., 3] = (g[..., 3] * fire).astype(np.uint8)
            im = Image.alpha_composite(im.convert("RGBA"), Image.fromarray(g))
            d = ImageDraw.Draw(im, "RGBA")
            # rising heat particles inside the cavity
            if i % 2 == 0:
                parts.append([CX + rng.uniform(-170, 170), BOT - 60, rng.uniform(90, 150), rng.uniform(0, 6)])
        for p in parts:
            p[1] -= p[2] / FPS
            p[0] += math.sin(t * 2 + p[3]) * 0.8
        parts[:] = [p for p in parts if p[1] > TOP - 40]
        for x, y, v, ph in parts:
            life = (BOT - 60 - y) / (BOT - TOP)
            rin = INN[max(0, min(40, int((y - TOP) / (BOT - TOP) * 40)))][0] - 16
            if abs(x - CX) > rin:
                continue
            r = 4 + 4 * life
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, int(170 - 80 * life), 60, int(150 * (1 - life))))
        # heat arrows towards the walls (6-12 s)
        if 6.0 < t < 12.5:
            for sgn in (-1, 1):
                for k, yy in enumerate((1000, 1140, 1280)):
                    ph = ((t * 1.4 + k * 0.3) % 1)
                    x0 = CX + sgn * 40
                    x1 = CX + sgn * (INN[int((yy - TOP) / (BOT - TOP) * 40)][0] - 20)
                    xa = x0 + (x1 - x0) * ph
                    d.line([x0, yy, xa, yy], fill=(255, 160, 60, 220), width=10)
                    d.polygon([(xa + sgn * 26, yy), (xa, yy - 16), (xa, yy + 16)], fill=(255, 160, 60, 230))
        # thermometer on the right
        if t > 6:
            tx, ty0, ty1 = 905, 900, 1300
            d.rounded_rectangle([tx - 22, ty0, tx + 22, ty1], radius=22, fill=(255, 255, 255, 230), outline=INK, width=4)
            lvl = ty1 - 20 - (ty1 - ty0 - 60) * soak
            d.rounded_rectangle([tx - 10, lvl, tx + 10, ty1 - 20], radius=10, fill=(230, 60, 50))
            d.ellipse([tx - 36, ty1 - 30, tx + 36, ty1 + 42], fill=(230, 60, 50), outline=INK, width=4)
        # dough disc: flies in from the mouth, sticks to the left wall, browns
        if t > 13.0:
            k = 24
            ro, yy = INN[k]
            wx, wy = CX - ro + 14, yy
            fly = min(1, (t - 13.0) / 0.6)
            e = 1 - (1 - fly) ** 3
            x = CX + (wx - CX) * e
            y = TOP - 160 + (wy - (TOP - 160)) * e
            brown = min(1, max(0, (t - 14.0) / 5.0))
            col = tuple(int(a + (b - a) * brown) for a, b in zip((246, 230, 196), (214, 150, 70)))
            wdt = 80 * e + 10 if fly < 1 else 48
            d.ellipse([x - wdt / 2 + (0 if fly < 1 else -4), y - 125, x + wdt / 2, y + 125], fill=col, outline=INK, width=4)
            if fly >= 1:
                for kk in range(5):
                    d.ellipse([x - 7, y - 95 + kk * 46, x + 7, y - 81 + kk * 46], fill=tuple(int(c * 0.8) for c in col))
                # steam
                stm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                sd = ImageDraw.Draw(stm)
                for kk in range(4):
                    ph = (t * 0.6 + kk * 0.25) % 1
                    sx, sy = x + 30 + ph * 70, y - 40 - ph * 260
                    sd.ellipse([sx - 18 - ph * 20, sy - 18 - ph * 20, sx + 18 + ph * 20, sy + 18 + ph * 20], fill=(255, 255, 255, int(90 * (1 - ph))))
                im = Image.alpha_composite(im.convert("RGBA"), stm)
                d = ImageDraw.Draw(im, "RGBA")
                if t > 15.8:  # two baking arrows: from the wall and from the hot air
                    d.line([x - 60, y, x - 18, y], fill=(255, 90, 60, 240), width=12)
                    d.polygon([(x - 8, y), (x - 26, y - 16), (x - 26, y + 16)], fill=(255, 90, 60))
                    d.line([CX + 60, y + 40, x + 40, y + 10], fill=(255, 190, 80, 240), width=12)
                    d.polygon([(x + 26, y + 6), (x + 48, y - 6), (x + 46, y + 24)], fill=(255, 190, 80))
                    f = font(34, 700)
                    d.text((x - 70, y + 120), "devordan", font=f, fill="white", anchor="mm", stroke_width=4, stroke_fill=INK)
                    d.text((CX + 90, y + 90), "issiq havodan", font=f, fill="white", anchor="mm", stroke_width=4, stroke_fill=INK)
        # labels
        if 9.6 < t < 13:
            al = int(255 * min(1, (t - 9.6) * 3))
            d.rounded_rectangle([CX + 120, 820, CX + 470, 900], radius=18, fill=(20, 16, 34, int(al * 0.85)))
            d.text((CX + 295, 860), "LOY = BATAREYA", font=ImageFont.truetype(ANTON, 46), fill=(255, 214, 80, al), anchor="mm")
        # camera: frame the tandir larger (slow push-in), then draw UI on top
        z = 1.22 + 0.06 * (t / T)
        M = np.float32([[z, 0, W / 2 - CX * z], [0, z, 1000 - 1130 * z]])
        im = Image.fromarray(cv2.warpAffine(np.asarray(im.convert("RGB")), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        d = ImageDraw.Draw(im, "RGBA")
        # hook title
        if t < 3.6:
            a = min(1, t * 4 + 0.6)
            f1 = ImageFont.truetype(ANTON, int(112 * a))
            d.text((W / 2, 200), "TANDIR ICHIDA", font=f1, fill="white", anchor="mm", stroke_width=8, stroke_fill=INK)
            d.text((W / 2, 330), "NIMA BO'LADI?", font=ImageFont.truetype(ANTON, int(128 * a)), fill=(255, 214, 80), anchor="mm", stroke_width=8, stroke_fill=INK)
        d.text((W - 40, 60), "@taqqos_uzb", font=font(30, 700), fill=(255, 255, 255, 200), anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0, 120))
        for t0, words in SCRIPT:
            nxt = [s for s, _ in SCRIPT if s > t0]
            if t0 <= t < (nxt[0] if nxt else T):
                karaoke(d, words, t0, t)
        # end card
        if t > T - 2.4:
            a = min(1, (t - (T - 2.4)) * 3)
            ov = Image.new("RGBA", (W, H), (16, 12, 28, int(200 * a)))
            im = Image.alpha_composite(im.convert("RGBA"), ov)
            d = ImageDraw.Draw(im)
            d.text((W / 2, 860), "TAQQOS", font=ImageFont.truetype(ANTON, 160), fill=(255, 214, 80), anchor="mm", stroke_width=8, stroke_fill=INK)
            d.text((W / 2, 1000), "Qanday ishlaydi?", font=font(64), fill="white", anchor="mm")
            d.rounded_rectangle([W / 2 - 230, 1100, W / 2 + 230, 1190], radius=45, fill=(255, 205, 40))
            d.text((W / 2, 1145), "🔔 OBUNA BO'LING".replace("🔔 ", ""), font=font(46), fill=(30, 24, 20), anchor="mm")
        out.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        if i == int(16.5 * FPS):
            im.convert("RGB").save("/home/claude/demo2/tandir_kadr.png")
    out.stdin.close(); out.wait()
    # simple sound bed: low fire crackle + soft whooshes on scene changes
    sr = 44100
    n = int(T * sr)
    a = np.zeros(n, np.float32)
    r = np.random.default_rng(2)
    crack = r.normal(0, 1, n) * 0.02
    crack[: int(3.6 * sr)] = 0
    pops = r.random(n) < 0.0006
    crack[pops] += r.uniform(0.2, 0.5, pops.sum())
    a += np.convolve(crack, np.exp(-np.arange(200) / 30), mode="same").astype(np.float32) * 0.5
    for t0, _ in SCRIPT:
        k = np.arange(int(0.3 * sr)) / sr
        i0 = int(t0 * sr)
        a[i0:i0 + len(k)] += (r.normal(0, 1, len(k)) * np.sin(np.pi * k / k[-1]) * 0.06).astype(np.float32)[: n - i0]
    with wave.open("/tmp/tandir_a.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/tandir_v.mp4", "-i", "/tmp/tandir_a.wav", "-c:v", "copy", "-c:a", "aac", "-shortest",
                    "/home/claude/demo2/tandir_ichida.mp4"], check=True)


if __name__ == "__main__":
    main()
