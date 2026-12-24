"""Taqqos "Qanday ishlaydi?" format, home heating (owner 25 Dec 2026): 8 radiators, 6 heat well, 2 under
frozen windows stay cold, so the boiler is fine. Shows why and how to fix: (1) trapped air -> bleed with the
Mayevsky valve, then check boiler pressure; (2) unbalanced loop -> close the near radiators' valves a little;
(3) tips: seal the window gap, foil behind the radiator. Top-down house plan with flowing hot water,
inset side view of a radiator, karaoke subtitles. 1080x1920, code-drawn, free."""
import math, subprocess, wave, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
INK = (44, 48, 70)
FB = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


def font(n, w=800):
    f = ImageFont.truetype(FB, n)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def P(*v):
    return [x * S for x in v]


X0, X1, Y0, Y1 = 90, 990, 640, 1560          # house walls
MX, MY = 540, 1100                          # inner walls
PIPE = [(132, 1170), (132, 682), (948, 682), (948, 1518), (132, 1518), (132, 1230)]
RADS = [("t", 210), ("t", 430), ("t", 650), ("t", 870), ("b", 870), ("b", 650), ("b", 430), ("b", 210)]
COLD = {4, 5}                              # the two under frozen windows (bedroom)
NEAR = {0, 1, 2, 3}                        # radiators that get the hot water first


def rad_box(side, x):
    y = Y0 + 18 if side == "t" else Y1 - 40
    return x - 72, y, x + 72, y + 22


def plan_layer():
    im = Image.new("RGB", (W * S, H * S), (236, 238, 244))
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 560, W, 1640), fill=(214, 224, 210))                      # garden around the house
    d.rectangle(P(X0, Y0, X1, Y1), fill=(246, 240, 230))                       # floor
    for x in range(X0, X1, 60):                                                 # floor boards
        d.line(P(x, Y0, x, Y1), fill=(234, 226, 212), width=2 * S)
    d.rectangle(P(X0, Y0, X1, Y1), outline=INK, width=16 * S)                  # outer walls
    d.line(P(MX, Y0, MX, MY - 60), fill=INK, width=10 * S)                     # inner walls with door gaps
    d.line(P(MX, MY + 60, MX, Y1), fill=INK, width=10 * S)
    d.line(P(X0, MY, MX - 160, MY), fill=INK, width=10 * S)
    d.line(P(MX + 160, MY, X1, MY), fill=INK, width=10 * S)
    for side, x in RADS:                                                         # windows in the outer wall
        y = Y0 if side == "t" else Y1
        d.rectangle(P(x - 80, y - 9, x + 80, y + 9), fill=(196, 226, 250), outline=INK, width=3 * S)
        d.line(P(x, y - 9, x, y + 9), fill=INK, width=3 * S)
    for (lbl, x, y) in (("Mehmonxona", 315, 880), ("Oshxona", 765, 880), ("Bolalar xonasi", 315, 1330), ("Yotoqxona", 765, 1330)):
        d.text(P(x, y), lbl, font=font(30 * S, 600), fill=(170, 160, 150), anchor="mm")
    # boiler
    d.rounded_rectangle(P(100, 1160, 190, 1250), radius=12 * S, fill=(250, 250, 252), outline=INK, width=5 * S)
    d.ellipse(P(128, 1190, 162, 1224), outline=INK, width=4 * S)
    d.text(P(240, 1205), "Qozon", font=font(26 * S, 700), fill=INK, anchor="mm")
    # pipe (dark grey under the flowing water)
    pts = [c for p in PIPE for c in p]
    d.line(P(*pts), fill=(120, 124, 140), width=14 * S, joint="curve")
    return cv2.resize(np.asarray(im), (W, H), interpolation=cv2.INTER_AREA)


def path_len():
    seg = [math.dist(PIPE[k], PIPE[k + 1]) for k in range(len(PIPE) - 1)]
    return seg, sum(seg)


SEG, L = path_len()


def at(s):
    s %= L
    for k, l in enumerate(SEG):
        if s <= l:
            a, b = PIPE[k], PIPE[k + 1]
            u = s / l
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        s -= l
    return PIPE[-1]


def temp_col(h):
    """0 cold blue -> 1 hot red."""
    c0, c1 = np.array([110, 160, 230]), np.array([235, 70, 60])
    return tuple(int(v) for v in c0 + (c1 - c0) * max(0, min(1, h)))


def karaoke(d, words, t0, t, y=1760):
    idx = int((t - t0) / 0.36)
    idx = min(idx, len(words) - 1)
    g0 = (idx // 3) * 3
    group = words[g0:g0 + 3]
    f = font(62)
    ws = [d.textlength(w, font=f) for w in group]
    x = W / 2 - (sum(ws) + 22 * (len(group) - 1)) / 2
    for k, w in enumerate(group):
        cur = g0 + k == idx
        if cur:
            d.rounded_rectangle([x - 12, y - 44, x + ws[k] + 12, y + 44], radius=16, fill=(255, 205, 40))
        d.text((x, y), w, font=f, fill=(30, 24, 20) if cur else "white", anchor="lm", stroke_width=0 if cur else 5, stroke_fill=(20, 18, 30))
        x += ws[k] + 22


SCRIPT = [
    (0.3, "8 ta radiatordan 6 tasi issiq, 2 tasi sovuq. Nega?"),
    (3.6, "Qozon yaxshi ishlayapti — demak gap qozonda emas."),
    (7.6, "1-sabab: radiator ichida havo qolib ketgan."),
    (10.6, "Mayevskiy kranini ochib, havoni chiqaring."),
    (13.4, "Keyin qozon bosimini tekshiring, kamaysa — to'ldiring."),
    (16.6, "2-sabab: issiq suv yaqin radiatorlarda sovib qoladi."),
    (19.8, "Yaqin radiatorlar kranini biroz burab, oqimni kamaytiring."),
    (23.4, "Deraza tirqishini yoping, radiator orqasiga folga qo'ying."),
    (27.2, "Qiyin bo'lsa — ustani chaqiring!"),
]
T = 31.0


def main():
    plan = plan_layer()
    drops = [i * L / 90 for i in range(90)]
    rad_heat = [0.0] * 8
    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "/tmp/rad_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        t = i / FPS
        frame = plan.copy()
        flow_on = t > 3.6
        balanced = min(1, max(0, (t - 20.5) / 2.5))       # after valves are turned
        # target heat per radiator
        for k in range(8):
            target = 0 if not flow_on else (0.15 + 0.85 * balanced if k in COLD else 1)
            rad_heat[k] += (target - rad_heat[k]) * 0.04
        # flowing water: colour cools along the loop; less cooling once balanced
        if flow_on:
            for k in range(len(drops)):
                drops[k] = (drops[k] + 160 / FPS) % L
                s = drops[k]
                cool = (s / L) * (0.9 - 0.5 * balanced)
                x, y = at(s)
                cv2.circle(frame, (int(x), int(y)), 8, temp_col(1 - cool), -1, cv2.LINE_AA)
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im, "RGBA")
        # radiators + heat haze
        haze = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(haze)
        for k, (side, x) in enumerate(RADS):
            bx0, by0, bx1, by1 = rad_box(side, x)
            col = temp_col(rad_heat[k])
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=col, outline=INK, width=3)
            for fx in range(int(bx0) + 12, int(bx1) - 6, 14):
                d.line([fx, by0 + 3, fx, by1 - 3], fill=tuple(int(c * 0.8) for c in col), width=2)
            if rad_heat[k] > 0.3:
                cy = by1 + 40 if side == "t" else by0 - 40
                r = 60 + 10 * math.sin(t * 3 + k)
                hd.ellipse([x - r * 1.4, cy - r, x + r * 1.4, cy + r], fill=(255, 120, 60, int(70 * rad_heat[k])))
            if k in NEAR and 19.8 < t < 22.5:              # valve being turned
                vx, vy = bx1 + 12, (by0 + by1) / 2
                a = (t - 19.8) * 2.2
                d.ellipse([vx - 13, vy - 13, vx + 13, vy + 13], fill=(255, 205, 40), outline=INK, width=3)
                d.line([vx, vy, vx + 12 * math.cos(a), vy + 12 * math.sin(a)], fill=INK, width=4)
        haze = cv2.GaussianBlur(np.asarray(haze), (0, 0), 14)
        im = Image.alpha_composite(im.convert("RGBA"), Image.fromarray(haze))
        d = ImageDraw.Draw(im, "RGBA")
        # frost on the two bedroom windows (melts after the fix + tips)
        frost = 1 - min(1, max(0, (t - 23.6) / 2.5))
        for k in COLD:
            side, x = RADS[k]
            y = Y1
            for j in range(7):
                fx = x - 66 + j * 22
                al = int(230 * frost)
                d.line([fx, y - 8, fx + 10, y + 8], fill=(255, 255, 255, al), width=3)
                d.line([fx + 10, y - 8, fx, y + 8], fill=(255, 255, 255, al), width=3)
            if frost > 0.05 and 3.6 < t < 16:
                d.text((x, y + 48), "❄ muzlagan".replace("❄ ", ""), font=font(28, 700), fill=(80, 140, 220), anchor="mm")
        # inset: side view of a cold radiator, air at the top, bleeding with the Mayevsky valve
        if 7.6 < t < 16.4:
            a = min(1, (t - 7.6) * 4) * min(1, (16.4 - t) * 4)
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            cd = ImageDraw.Draw(card)
            cd.rounded_rectangle([90, 110, 990, 560], radius=36, fill=(255, 255, 255, int(245 * a)), outline=INK + (int(255 * a),), width=5)
            rx0, ry0, rx1, ry1 = 200, 190, 760, 470
            bled = min(1, max(0, (t - 11.4) / 2.0))
            air_h = (ry1 - ry0) * 0.45 * (1 - bled)
            for fx in range(rx0, rx1, 56):
                cd.rounded_rectangle([fx, ry0, fx + 48, ry1], radius=10, fill=temp_col(1) + (int(255 * a),), outline=INK + (int(255 * a),), width=3)
                cd.rounded_rectangle([fx + 3, ry0 + 3, fx + 45, ry0 + 3 + air_h], radius=8, fill=temp_col(0) + (int(255 * a),))
            for k in range(10):                                      # air bubbles in the cold top
                if air_h > 20:
                    bx = rx0 + 20 + (k * 53) % (rx1 - rx0 - 40)
                    by = ry0 + 12 + (k * 37 + t * 40) % max(1, air_h - 20)
                    cd.ellipse([bx - 7, by - 7, bx + 7, by + 7], outline=(255, 255, 255, int(220 * a)), width=3)
            vx, vy = rx1 + 22, ry0 + 20                              # Mayevsky valve + key
            cd.rectangle([rx1 - 4, vy - 10, vx, vy + 10], fill=(200, 204, 214, int(255 * a)), outline=INK + (int(255 * a),), width=3)
            if t > 10.6:
                ang = min(1, (t - 10.6) / 0.8) * math.pi
                kx, ky = vx + 10, vy
                cd.line([kx, ky, kx + 60 * math.cos(ang - math.pi / 2), ky + 60 * math.sin(ang - math.pi / 2)], fill=(255, 205, 40, int(255 * a)), width=12)
                if 11.0 < t < 13.6:                                   # hissing air puffs
                    for j in range(4):
                        ph = (t * 1.6 + j * 0.25) % 1
                        px, py = vx + 30 + ph * 120, vy - 10 - ph * 50
                        cd.ellipse([px - 10 - ph * 14, py - 10 - ph * 14, px + 10 + ph * 14, py + 10 + ph * 14], fill=(200, 220, 240, int(160 * (1 - ph) * a)))
            if t > 13.4:                                              # pressure gauge
                gx, gy = 880, 330
                cd.ellipse([gx - 70, gy - 70, gx + 70, gy + 70], fill=(250, 250, 252, int(255 * a)), outline=INK + (int(255 * a),), width=5)
                cd.arc([gx - 54, gy - 54, gx + 54, gy + 54], 140, 220, fill=(230, 80, 60, int(255 * a)), width=8)
                cd.arc([gx - 54, gy - 54, gx + 54, gy + 54], 250, 320, fill=(60, 180, 100, int(255 * a)), width=8)
                needle = math.radians(180 + min(1, (t - 13.8) / 1.2) * 110)
                cd.line([gx, gy, gx + 48 * math.cos(needle), gy + 48 * math.sin(needle)], fill=INK + (int(255 * a),), width=5)
                cd.text((gx, gy + 92), "1,5–2 bar", font=font(30, 700), fill=INK + (int(255 * a),), anchor="mm")
            lbl = "Mayevskiy krani" if t < 13.4 else "Qozon bosimi"
            cd.text((480, 520), lbl, font=font(36, 800), fill=INK + (int(255 * a),), anchor="mm")
            im = Image.alpha_composite(im, card)
            d = ImageDraw.Draw(im, "RGBA")
        # foil + window tip (23.4–27)
        if 23.4 < t < 27.2:
            for k in COLD:
                side, x = RADS[k]
                d.rectangle([x - 76, Y1 - 16, x + 76, Y1 - 10], fill=(220, 226, 236, 255), outline=(150, 156, 170))
            f = font(32, 800)
            d.rounded_rectangle([600, 1590, 1000, 1640], radius=14, fill=(20, 18, 30, 210))
            d.text((800, 1615), "folga + germetik", font=f, fill=(255, 214, 80), anchor="mm")
        # hook title
        if t < 3.6:
            sc = min(1, t * 4 + 0.6)
            d.text((W / 2, 250), "2 TA RADIATOR", font=ImageFont.truetype(ANTON, int(120 * sc)), fill="white", anchor="mm", stroke_width=8, stroke_fill=INK)
            d.text((W / 2, 390), "NEGA ISIMAYDI?", font=ImageFont.truetype(ANTON, int(130 * sc)), fill=(255, 214, 80), anchor="mm", stroke_width=8, stroke_fill=INK)
        elif t > 16.4 and t < 27.2:
            d.text((W / 2, 300), "6 ISSIQ / 2 SOVUQ" if balanced < 0.9 else "8 / 8 ISSIQ!", font=ImageFont.truetype(ANTON, 96),
                   fill=(255, 214, 80) if balanced < 0.9 else (120, 230, 140), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((W - 40, 60), "@taqqos_uzb", font=font(30, 700), fill="white", anchor="rm", stroke_width=3, stroke_fill=INK)
        for j, (t0, line) in enumerate(SCRIPT):
            t1 = SCRIPT[j + 1][0] if j + 1 < len(SCRIPT) else T - 1.6
            if t0 <= t < t1:
                karaoke(d, line.split(), t0, t)
        if t > T - 2.2:
            a = min(1, (t - (T - 2.2)) * 3)
            im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (16, 14, 30, int(205 * a))))
            d = ImageDraw.Draw(im)
            d.text((W / 2, 860), "TAQQOS", font=ImageFont.truetype(ANTON, 160), fill=(255, 214, 80), anchor="mm", stroke_width=8, stroke_fill=INK)
            d.text((W / 2, 1000), "Qanday ishlaydi?", font=font(64), fill="white", anchor="mm")
            d.rounded_rectangle([W / 2 - 230, 1100, W / 2 + 230, 1190], radius=45, fill=(255, 205, 40))
            d.text((W / 2, 1145), "OBUNA BO'LING", font=font(46), fill=(30, 24, 20), anchor="mm")
        out.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        for ts, name in ((5.5, "a"), (12.5, "b"), (24.5, "c")):
            if i == int(ts * FPS):
                im.convert("RGB").save(f"/home/claude/demo2/rad_{name}.png")
    out.stdin.close(); out.wait()
    sr = 44100; n = int(T * sr); r = np.random.default_rng(3)
    a = (r.normal(0, 1, n) * 0.004).astype(np.float32)              # soft room tone
    i0, i1 = int(11.0 * sr), int(13.6 * sr)                          # hiss while bleeding
    a[i0:i1] += (r.normal(0, 1, i1 - i0) * 0.08 * np.sin(np.linspace(0, np.pi, i1 - i0))).astype(np.float32)
    for t0, _ in SCRIPT:
        k = np.arange(int(0.25 * sr)) / sr; s0 = int(t0 * sr)
        a[s0:s0 + len(k)] += (r.normal(0, 1, len(k)) * np.sin(np.pi * k / k[-1]) * 0.05).astype(np.float32)[: n - s0]
    with wave.open("/tmp/rad_a.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/rad_v.mp4", "-i", "/tmp/rad_a.wav", "-c:v", "copy", "-c:a", "aac", "-shortest",
                    "/home/claude/demo2/radiator.mp4"], check=True)


if __name__ == "__main__":
    main()
