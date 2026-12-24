"""Taqqos Shorts format test (owner 24 Dec 2026: "3 soniyada toping: qaysi biri qimmat — shu qiziq bo'larmikin").
Guessing game: two items, a 3-second countdown, then the answer. 3 rounds, last one is a surprise.
Rounds use comparisons whose answer does not depend on today's exact prices.
1080x1920, code-drawn, with synthesized tick/ding/whoosh sounds (free)."""
import math, subprocess, wave, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
INK = (40, 36, 60)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F = lambda n: ImageFont.truetype(ANTON, n)


def P(*v):
    return [x * S for x in v]


# ---------- item icons (drawn on a 420x420 box, 2x supersampled) ----------
def ic_bar(d, top, side, shine):
    d.polygon(P(70, 250, 350, 250, 300, 160, 120, 160), fill=top, outline=INK, width=6 * S)
    d.polygon(P(70, 250, 350, 250, 350, 300, 70, 300), fill=side, outline=INK, width=6 * S)
    d.line(P(140, 180, 200, 180), fill=shine, width=10 * S)


def ic_gold(d):
    ic_bar(d, (250, 204, 70), (214, 160, 40), (255, 240, 170))
    d.text(P(210, 345), "1 g oltin", font=F(48 * S), fill=INK, anchor="mm")


def ic_silver(d):
    ic_bar(d, (214, 220, 232), (170, 178, 196), (250, 252, 255))
    d.text(P(210, 345), "1 g kumush", font=F(48 * S), fill=INK, anchor="mm")


def ic_caviar(d):
    d.ellipse(P(80, 200, 340, 300), fill=(70, 80, 100), outline=INK, width=6 * S)
    d.ellipse(P(80, 170, 340, 270), fill=(40, 40, 48), outline=INK, width=6 * S)
    for k in range(60):
        a, r = k * 2.4, 12 + (k % 7) * 15
        x, y = 210 + math.cos(a) * r * 1.2, 220 + math.sin(a) * r * 0.45
        d.ellipse(P(x - 7, y - 7, x + 7, y + 7), fill=(30, 30, 34), outline=(90, 90, 100), width=1 * S)
    d.text(P(210, 345), "1 kg ikra", font=F(48 * S), fill=INK, anchor="mm")


def ic_meat(d):
    d.ellipse(P(80, 150, 330, 300), fill=(214, 90, 96), outline=INK, width=6 * S)
    d.ellipse(P(120, 180, 250, 260), fill=(236, 140, 140))
    d.ellipse(P(255, 190, 300, 235), fill=(246, 236, 226), outline=INK, width=4 * S)
    d.text(P(210, 345), "1 kg go'sht", font=F(48 * S), fill=INK, anchor="mm")


def ic_fuel(d):
    pts = []
    for k in range(41):
        a = math.radians(-38 + k * 256 / 40)
        pts += [210 + 80 * math.cos(a), 240 + 80 * math.sin(a)]
    d.polygon(P(210, 110, *pts), fill=(250, 196, 70), outline=INK, width=6 * S)
    d.ellipse(P(165, 225, 195, 255), fill=(255, 236, 170))
    d.text(P(210, 360), "1 litr benzin", font=F(46 * S), fill=INK, anchor="mm")


def ic_ink(d):
    d.rounded_rectangle(P(110, 140, 310, 300), radius=20 * S, fill=(60, 64, 80), outline=INK, width=6 * S)
    d.rectangle(P(130, 170, 290, 230), fill=(240, 240, 246), outline=INK, width=3 * S)
    for k, c in enumerate(((0, 180, 220), (220, 40, 140), (250, 220, 40))):
        d.rectangle(P(140 + k * 50, 250, 180 + k * 50, 285), fill=c, outline=INK, width=3 * S)
    d.text(P(210, 360), "1 litr printer siyohi", font=F(40 * S), fill=INK, anchor="mm")


ROUNDS = [
    (ic_gold, ic_silver, 0, "OLTIN!", "Oltin kumushdan o'nlab barobar qimmat"),
    (ic_caviar, ic_meat, 0, "IKRA!", "Qora ikra — dunyodagi eng qimmat taomlardan"),
    (ic_fuel, ic_ink, 1, "SIYOH!", "Original kartrij siyohi litr hisobida benzindan yuzlab barobar qimmat!"),
]


def card(draw_fn, state):
    """state: 0 normal, 1 winner (green), 2 loser (grey)."""
    bg = {0: (255, 255, 255), 1: (210, 250, 220), 2: (226, 226, 232)}[state]
    edge = {0: INK, 1: (20, 160, 80), 2: (150, 150, 160)}[state]
    im = Image.new("RGBA", (440 * S, 440 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(6, 16, 434, 434), radius=40 * S, fill=(0, 0, 0, 70))
    d.rounded_rectangle(P(0, 0, 428, 420), radius=40 * S, fill=bg, outline=edge, width=8 * S)
    sub = Image.new("RGBA", (420 * S, 420 * S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(sub))
    if state == 2:
        g = np.asarray(sub).copy()
        lum = (g[..., :3].mean(axis=2, keepdims=True) * 0.6 + 90).astype(np.uint8)
        g[..., :3] = np.repeat(lum, 3, axis=2)
        sub = Image.fromarray(g)
    im.alpha_composite(sub, (4 * S, 0))
    if state == 1:
        d.ellipse(P(330, -10, 430, 90), fill=(20, 170, 90), outline=INK, width=6 * S)
        d.line(P(355, 40, 375, 62, 410, 16), fill="white", width=12 * S, joint="curve")
    return im.resize((440, 440), Image.LANCZOS)


def background():
    a = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        t = y / H
        a[y] = (int(64 + 60 * t), int(40 + 30 * t), int(120 + 40 * t))
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(14):  # soft sunburst
        ang = k * math.pi / 7
        d.polygon([(W / 2, 880), (W / 2 + math.cos(ang) * 1600, 880 + math.sin(ang) * 1600),
                   (W / 2 + math.cos(ang + 0.18) * 1600, 880 + math.sin(ang + 0.18) * 1600)], fill=(255, 255, 255, 14))
    return im


def text_plate(d, txt, y, size, fill=(255, 214, 80), bg=(20, 16, 34, 220), maxw=980):
    f = F(size)
    while d.textlength(txt, font=f) > maxw - 60:
        size -= 4; f = F(size)
    w = d.textlength(txt, font=f) + 60
    d.rounded_rectangle([W / 2 - w / 2, y, W / 2 + w / 2, y + size * 1.45], radius=24, fill=bg)
    d.text((W / 2, y + size * 0.72), txt, font=f, fill=fill, anchor="mm")


def ease_back(t):
    t = min(1, max(0, t)); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def main():
    bg = background()
    cards = [[card(r[0], s) for s in (0, 1, 2)] + [card(r[1], s) for s in (0, 1, 2)] for r in ROUNDS]
    INTRO, RT, OUTRO = 1.2, 6.2, 2.8
    T = INTRO + RT * len(ROUNDS) + OUTRO
    n = int(T * FPS)
    sr = 44100
    audio = np.zeros(int(T * sr) + sr, np.float32)

    def add(t0, sig):
        i = int(t0 * sr); audio[i:i + len(sig)] += sig[:len(audio) - i]
    tt = np.arange(int(0.06 * sr)) / sr
    tick = (np.sin(2 * np.pi * 1300 * tt) * np.exp(-tt * 70) * 0.5).astype(np.float32)
    td = np.arange(int(0.7 * sr)) / sr
    ding = ((np.sin(2 * np.pi * 880 * td) + 0.6 * np.sin(2 * np.pi * 1320 * td)) * np.exp(-td * 5) * 0.35).astype(np.float32)
    tw = np.arange(int(0.25 * sr)) / sr
    whoosh = (np.random.default_rng(1).normal(0, 1, len(tw)) * np.sin(np.pi * tw / tw[-1]) * 0.12).astype(np.float32)

    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "/tmp/qq_video.mp4"], stdin=subprocess.PIPE)
    add(0.0, whoosh)
    for r in range(len(ROUNDS)):
        t0 = INTRO + r * RT
        add(t0, whoosh)
        for k in range(3):
            add(t0 + 0.5 + k, tick)
        add(t0 + 3.5, ding)
    add(T - OUTRO, whoosh)

    for i in range(n):
        t = i / FPS
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        pop = ease_back(t / 0.35)
        f = F(int(96 * max(0.6, pop)))
        d.text((W / 2, 200), "3 SONIYADA TOP:", font=f, fill="white", anchor="mm", stroke_width=6, stroke_fill=INK)
        d.text((W / 2, 320), "QAYSI QIMMAT?", font=F(int(120 * max(0.6, pop))), fill=(255, 214, 80), anchor="mm", stroke_width=7, stroke_fill=INK)
        if t < INTRO:
            text_plate(d, "Nechtasini topasiz? 🤔".replace(" 🤔", ""), 900, 76)
        elif t < T - OUTRO:
            r = min(len(ROUNDS) - 1, int((t - INTRO) / RT))
            tr = t - INTRO - r * RT
            win = ROUNDS[r][2]
            reveal = tr >= 3.5
            for side in (0, 1):
                st = 0 if not reveal else (1 if side == win else 2)
                c = cards[r][side * 3 + st]
                slide = ease_back(tr / 0.45)
                x = (60 if side == 0 else W - 500) + (1 - slide) * (-700 if side == 0 else 700)
                y = 560
                if reveal and side == win:
                    s = 1 + 0.08 * ease_back((tr - 3.5) / 0.3)
                    c = c.resize((int(440 * s), int(440 * s)), Image.LANCZOS)
                    x -= (c.width - 440) / 2; y -= (c.height - 440) / 2
                im.paste(c, (int(x), int(y)), c)
            text_plate(d, f"{r + 1}/{len(ROUNDS)}", 450, 54, fill="white")
            d.text((W / 2, 780), "VS", font=F(110), fill="white", anchor="mm", stroke_width=6, stroke_fill=INK)
            if 0.5 <= tr < 3.5:  # countdown ring
                left = 3.5 - tr
                num = int(math.ceil(left))
                cx, cy, R = W / 2, 1300, 150
                d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(20, 16, 34, 200))
                d.arc([cx - R + 10, cy - R + 10, cx + R - 10, cy + R - 10], -90, -90 + 360 * (left / 3), fill=(255, 214, 80), width=22)
                sc = 1 + 0.25 * max(0, 1 - (num - left) * 4)
                d.text((cx, cy), str(num), font=F(int(170 * sc)), fill="white", anchor="mm")
            if reveal:
                a = min(1, (tr - 3.5) * 4)
                text_plate(d, ROUNDS[r][3], 1180, int(120 * (0.7 + 0.3 * a)), fill=(120, 255, 160))
                text_plate(d, ROUNDS[r][4], 1420, 50, fill="white")
        else:
            to = t - (T - OUTRO)
            text_plate(d, "NECHTASINI TOPDINGIZ?", 860, int(86 * max(0.6, ease_back(to / 0.4))))
            text_plate(d, "Izohga yozing: 0, 1, 2 yoki 3 👇".replace(" 👇", ""), 1060, 60, fill="white")
            text_plate(d, "@taqqos_uzb", 1560, 56, fill=(255, 214, 80))
        out.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        if i == int((INTRO + 2 * RT + 4.0) * FPS):
            im.convert("RGB").save("/home/claude/demo2/qaysi_qimmat_kadr.png")
    out.stdin.close(); out.wait()
    a = np.clip(audio[: int(T * sr)], -1, 1)
    with wave.open("/tmp/qq_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/qq_video.mp4", "-i", "/tmp/qq_audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                    "-shortest", "/home/claude/demo2/qaysi_qimmat.mp4"], check=True)


if __name__ == "__main__":
    main()
