"""Taqqos LONG "IQTISOD: NEGA?" #1 — O'zbekiston nimadan pul topadi? (25 Dec 2026). Host AKMAL, 1920x1080 30 fps.

Usage:
  python3 long_iqtisod_20261225.py WORK --preview t1,t2,...   # WORK/prev_<t>.jpg
  python3 long_iqtisod_20261225.py WORK --render [parts]      # WORK/video_noaudio.mp4 (2 procs)
WORK/timeline.json comes from long_iqtisod_20261225_build.py.
Reuses: long_yoqilgi_20261223 (text sprites, stamp, counters, bars, checklist, subtitles, chapter tag),
akmal_tik (Akmal standing sprite), iqtisod_joylar (8 pastel locations + animations), shahar_tepadan (top-down city).
New B-scenes: hook_gold, gold_stacks, versus, flow (money arrows), wallet, tourists, train, chain (cotton->t-shirt),
pie, scale (import/export balance), future, city, endscreen.
"""
import math, os, sys, json, subprocess, random
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import long_yoqilgi_20261223 as Y
import akmal_tik as A
import iqtisod_joylar as J
from long_yoqilgi_20261223 import (tsp, pop, stamp, paste_c, grad, sunburst, panel_bg, counter, cached, cl, ease, eout, back,
                                   lerp, font, ANTON, FB, FI, YEL, RED, WHITE, Timeline, subtitle, chapter_tag)

W, H, FPS = 1920, 1080, 30
INK = A.INK
GOLD, GOLD_D = (250, 200, 60), (200, 150, 30)
GREEN, BLUE, ORANGE, PURPLE = (70, 180, 110), (70, 140, 220), (240, 140, 50), (150, 110, 200)
PASTEL_BG = ((244, 236, 222), (226, 232, 244))


def pastel_bg(t, top=(250, 240, 222), bot=(228, 234, 246)):
    """Light pastel background with drifting dots (variety vs the dark panels of earlier longs)."""
    top, bot = tuple(top), tuple(bot)
    img = cached(('pst', top, bot), lambda: grad(W, H, top, bot)).copy()
    d = ImageDraw.Draw(img, 'RGBA')
    off = (t * 30) % 90
    for y in range(-90, H + 90, 90):
        for x in range(-90, W + 90, 90):
            d.ellipse([x + off - 5, y + off * 0.5 - 5, x + off + 5, y + off * 0.5 + 5], fill=(60, 63, 92, 22))
    return img


def plate(img, txt, cx, cy, lt, t0=0.0, size=64, fill=YEL, bg=(24, 20, 40, 225)):
    """Yellow Anton caption plate (Akmal look)."""
    if lt < t0: return
    k = back((lt - t0) / 0.3)
    spr = tsp(txt, size, fill, (15, 12, 20), ANTON, sw=0, shadow=False)
    w_, h_ = spr.width + 50, spr.height + 10
    box = Image.new('RGBA', (w_, h_), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([0, 0, w_ - 1, h_ - 1], radius=20, fill=bg)
    box.alpha_composite(spr, (25, 5))
    paste_c(img, box, cx, cy, max(0.05, min(1.0, k)))


def src_line(img, txt, y=905):
    y = min(y, 915)
    paste_c(img, tsp(txt, 28, (60, 63, 92), (255, 255, 255), FI, sw=4, shadow=False), W / 2, y)


def coin(d, x, y, r, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (a,), outline=INK + (a,), width=max(2, int(r * 0.18)))
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], outline=GOLD_D + (a,), width=max(1, int(r * 0.12)))
    d.text((x, y), "$", fill=GOLD_D + (a,), anchor='mm', font=font(ANTON, max(8, int(r * 1.1))))


def gold_bar(d, x, y, s=1.0):
    d.polygon([(x - 70 * s, y), (x + 70 * s, y), (x + 50 * s, y - 40 * s), (x - 50 * s, y - 40 * s)], fill=GOLD, outline=INK, width=4)
    d.polygon([(x - 50 * s, y - 40 * s), (x + 50 * s, y - 40 * s), (x + 40 * s, y - 52 * s), (x - 40 * s, y - 52 * s)], fill=(255, 226, 120), outline=INK, width=3)


def akmal(img, x, y, sc, mood, talk, arm, t, flip=False):
    A.place_akmal(img, x, y + math.sin(t * 2.2) * 4, sc, mood, talk, arm, (t % 3.1) < 0.12, flip)


# ------------------------------------------------------------------ host shot at a location
HOST_POS = {  # loc: (x, feet_y, scale) for the wide shot
    'kitchen': (700, 1260, 1.05), 'bazaar': (980, 1220, 0.98), 'bank': (760, 1230, 1.0), 'railway': (520, 1160, 0.9),
    'cotton': (640, 1200, 0.95), 'factory': (1300, 1220, 0.98), 'oldcity': (1500, 1210, 0.92), 'build': (1640, 1200, 0.9),
}


def host(img, t, lt, dur, a, TL):
    loc = a['loc']
    img.alpha_composite(cached('loc_' + loc, J.LOCS[loc]))
    if loc in J.ANIMS:
        J.ANIMS[loc](img, t)
    x, y, sc = HOST_POS[loc]
    x += a.get('dx', 0)
    talk = TL.mouth(t)
    akmal(img, x, y, sc * a.get('sc', 1.0), a.get('mood', 'n'), talk, a.get('arm', 'down'), t, a.get('flip', False))
    if loc in J.FGS:
        img.alpha_composite(cached('fg_' + loc, J.FGS[loc]))
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], W * a.get('sx', 0.75), H * a.get('sy', 0.36), lt, a.get('st', 0.6), a.get('stsize', 130))
    return sh


# ------------------------------------------------------------------ B scenes
def sc_hook_gold(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.5, (255, 214, 60), (255, 190, 30)))
    d = ImageDraw.Draw(img, 'RGBA')
    # gold bar stack on the right shrinking + red arrow down
    n = 10 - int(7 * ease((lt - 0.2) / 1.6))
    for i in range(n):
        gold_bar(d, 1300 + (i % 2) * 18, 900 - i * 40, 1.4)
    for i in range(10 - n):                                     # bars flying away
        p = cl((lt - 0.2 - i * 0.16) / 0.6)
        if 0 < p < 1:
            gold_bar(d, 1300 + p * 600, 900 - (n + i) * 40 - p * 300, 1.4 * (1 - p * 0.5))
    ay = 520 + 30 * math.sin(lt * 6)
    d.polygon([(1700, ay), (1780, ay), (1780, ay + 260), (1840, ay + 260), (1740, ay + 380), (1640, ay + 260), (1700, ay + 260)],
              fill=RED, outline=INK, width=6)
    akmal(img, 470, 1190, 1.02, 'shock', TLG.mouth(t) if TLG else 0, 'shrug', t)
    pop(img, a.get('l1', "OLTIN −71%"), 1180, 170, 200, lt, 0.0, RED, WHITE, start=0.9, maxw=1050)
    pop(img, a.get('l2', "PUL QAYERDAN?!"), 1180, 370, 150, lt, 0.0, WHITE, (15, 12, 20), start=0.9, maxw=1050)
    for i in range(7):                                          # coins popping
        st = 0.1 + i * 0.25
        if lt > st:
            p = ((lt - st) * 0.6) % 1
            coin(d, 200 + i * 230, 1080 - p * 900 + math.sin(i) * 40, 34, int(255 * (1 - p)))
    return (0.3 - lt) / 0.3 * 18 if lt < 0.3 else 0


def sc_five(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "5 TA MANBA", W / 2, 120, 110, lt, 0.0, RED, WHITE)
    items = [("OLTIN", GOLD, 'g'), ("MIGRANTLAR PULI", GREEN, 'm'), ("TURIZM", BLUE, 't'), ("BOZOR VA DALA", ORANGE, 'b'), ("FABRIKA", PURPLE, 'f')]
    step = min(0.9, (dur - 1.0) / 5)
    for i, (nm, col, ic) in enumerate(items):
        ton = 0.3 + i * step
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = 230 + i * 365; cy = 560
        r = 150 * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=7)
        if k > 0.8:
            icon(img, d, ic, cx, cy - 10, t)
            paste_c(img, tsp(nm, 46 if len(nm) < 12 else 38, WHITE, INK, ANTON, sw=5), cx, cy + 210)
            paste_c(img, tsp(str(i + 1), 60, YEL, INK, ANTON, sw=6), cx - 110, cy - 110)
    return 0


def icon(img, d, ic, cx, cy, t):
    if ic == 'g':
        gold_bar(d, cx, cy + 40, 1.0); gold_bar(d, cx - 40, cy - 6, 0.9); gold_bar(d, cx + 40, cy - 6, 0.9)
    elif ic == 'm':
        d.rounded_rectangle([cx - 70, cy - 40, cx + 70, cy + 50], radius=10, fill=WHITE, outline=INK, width=5)
        d.polygon([(cx - 70, cy - 40), (cx, cy + 10), (cx + 70, cy - 40)], fill=(240, 240, 240), outline=INK)
        coin(d, cx + 50, cy - 50 + math.sin(t * 4) * 8, 28)
    elif ic == 't':
        d.polygon([(cx - 90, cy), (cx + 90, cy - 8), (cx + 100, cy + 8), (cx - 90, cy + 18)], fill=WHITE, outline=INK)
        d.polygon([(cx - 10, cy + 4), (cx + 30, cy + 4), (cx - 30, cy + 70)], fill=(230, 232, 240), outline=INK)
        d.polygon([(cx - 10, cy), (cx + 26, cy), (cx - 26, cy - 60)], fill=(230, 232, 240), outline=INK)
    elif ic == 'b':
        for j, c in enumerate([(250, 160, 60), (150, 40, 70), (120, 170, 70)]):
            d.ellipse([cx - 80 + j * 50, cy - 20 - (j % 2) * 30, cx - 20 + j * 50, cy + 40 - (j % 2) * 30], fill=c, outline=INK, width=4)
    elif ic == 'f':
        J.tshirt(d, cx, cy + 10, 0.9, WHITE)


def sc_gold_stacks(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (252, 242, 214), (240, 232, 210)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "OLTIN EKSPORTI: 9 OY", W / 2, 110, 90, lt, 0.0, INK, WHITE)
    for side, (lab, v, n, x) in enumerate([("2025", "9,8 MLRD $", 14, 640), ("2026", "2,8 MLRD $", 4, 1280)]):
        ton = 0.3 + side * 1.2
        if lt < ton: continue
        m = int(n * eout((lt - ton) / 0.9) + 0.999)
        for i in range(m):
            gold_bar(d, x + (i % 2) * 14 - 7, 820 - i * 38, 1.5)
        paste_c(img, tsp(lab, 66, INK, WHITE, ANTON, sw=6), x, 872)
        if lt > ton + 0.9:
            paste_c(img, tsp(v, 80, RED if side else GOLD_D, WHITE, ANTON, sw=7), x, 820 - m * 38 - 70)
    src_line(img, "Manba: Milliy statistika qo'mitasi — kun.uz, uzdaily.uz (2026)", 1040)
    return stamp(img, "−71%", W * 0.82, H * 0.42, lt, a.get('st', 2.8), 170)


def sc_versus(img, t, lt, dur, a):
    """Two vertical bars growing: a[left], a[right] = (label, value, color, text)."""
    img.alpha_composite(pastel_bg(t, *a.get('bg', PASTEL_BG)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, a['top'], W / 2, 100, 82, lt, 0.0, INK, WHITE)
    vmax = a.get('vmax', max(a['l'][1], a['r'][1]))
    for i, (lab, v, col, vt) in enumerate((a['l'], a['r'])):
        ton = 0.3 + i * a.get('gap', 1.0)
        if lt < ton: continue
        k = eout((lt - ton) / 1.0)
        x = 640 + i * 640
        hgt = 540 * v / vmax * k
        d.rounded_rectangle([x - 150, 820 - hgt, x + 150, 820], radius=18, fill=tuple(col), outline=INK, width=6)
        paste_c(img, tsp(lab, 54, INK, WHITE, ANTON, sw=5), x, 868)
        if k > 0.3:
            paste_c(img, tsp(vt, 78, tuple(col) if col != WHITE else INK, WHITE, ANTON, sw=7), x, 820 - hgt - 60)
    if a.get('src'): src_line(img, a['src'], 1030)
    sh = 0
    if a.get('stamp'):
        sh = stamp(img, a['stamp'], W * a.get('sx', 0.5), H * a.get('sy', 0.42), lt, a.get('st', 2.4), a.get('ssize', 120))
    return sh


def sc_flow(img, t, lt, dur, a):
    """Money flow: small senders on the right send coins along curved arrows into homes on the left."""
    img.alpha_composite(pastel_bg(t, (232, 244, 236), (222, 236, 246)))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([60, 300, 700, 860], radius=40, fill=(255, 255, 255, 170), outline=INK, width=5)
    paste_c(img, tsp("O'ZBEKISTON", 60, INK, WHITE, ANTON, sw=5), 380, 350)
    for i in range(6):
        Y.house_icon(d, 160 + (i % 3) * 200, 560 + (i // 3) * 220, 1.1, col=[(230, 150, 110), (236, 206, 130), (170, 200, 230)][i % 3])
    d.rounded_rectangle([1300, 300, 1860, 860], radius=40, fill=(255, 255, 255, 120), outline=INK, width=5)
    paste_c(img, tsp("CHETDA ISHLAYOTGANLAR", 44, INK, WHITE, ANTON, sw=4), 1580, 350)
    cols = [(240, 120, 110), (110, 160, 230), (250, 210, 90), (140, 200, 150), (200, 150, 220)]
    for i in range(10):
        x = 1380 + (i % 5) * 105; y = 560 + (i // 5) * 220
        A_ = 0.6 * math.sin(t * 6 + i)
        d.ellipse([x - 22, y - 120, x + 22, y - 76], fill=(238, 200, 172), outline=INK, width=4)
        d.rounded_rectangle([x - 30, y - 78, x + 30, y + 10], radius=14, fill=cols[i % 5], outline=INK, width=4)
    for j in range(14):                                         # coins along arcs
        p = (lt * 0.45 + j / 14) % 1
        x = lerp(1320, 700, p)
        y = 560 - math.sin(p * math.pi) * 260 + (j % 3) * 60
        coin(d, x, y, 26)
    for k_ in range(3):
        yy = 470 + k_ * 60
        d.line([(1290, yy + 60), (720, yy + 60)], fill=(60, 63, 92, 60), width=6)
        d.polygon([(720, yy + 40), (690, yy + 60), (720, yy + 80)], fill=(60, 63, 92, 90))
    pop(img, a.get('top', "PUL O'TKAZMALARI"), W / 2, 95, 80, lt, 0.0, GREEN, WHITE)
    if a.get('v1'):
        counter(img, W / 2, 235, lt, 0.5, 0, a['v1'], lambda v: f"{v:.1f} MLRD $".replace('.', ','), 110, RED, 1.6)
    if a.get('src'): src_line(img, a['src'], 1045)
    return 0


def sc_tourists(img, t, lt, dur, a):
    img.alpha_composite(cached('loc_oldcity', J.loc_oldcity))
    J.anim_oldcity(img, t)
    d = ImageDraw.Draw(img, 'RGBA')
    cols = [(240, 120, 110), (110, 160, 230), (250, 210, 90), (140, 200, 150), (200, 150, 220)]
    n = int(6 + 30 * eout(lt / 3.0))
    for i in range(n):                                          # crowd grows
        x = 80 + (i * 137) % 1760
        y = 760 + (i * 53) % 260
        J.tourist(d, x + math.sin(t * 2 + i) * 6, y, 0.55 + (y - 760) / 900, cols[i % 5], t * 6 + i)
    d.rounded_rectangle([W / 2 - 600, 150, W / 2 + 600, 420], radius=30, fill=(255, 255, 255, 215), outline=INK, width=5)
    pop(img, a.get('top', "2026, 10 OY: CHET ELLIK MEHMONLAR"), W / 2, 205, 58, lt, 0.0, INK, WHITE)
    counter(img, W / 2, 330, lt, 0.3, 0, a.get('v1', 11.6), lambda v: f"{v:.1f} MLN".replace('.', ','), 130, BLUE, 1.6)
    src_line(img, a.get('src', "Manba: Turizm qo'mitasi (gov.uz), kun.uz — 11.2026"), 455)
    return 0


def sc_train(img, t, lt, dur, a):
    img.alpha_composite(cached('loc_railway', J.loc_railway))
    J.anim_railway(img, t, 220, a.get('labels', ["O'RIK", "UZUM", "QOVUN", "SABZAVOT", "MOSH", "GILOS"]))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([W / 2 - 560, 40, W / 2 + 560, 300], radius=30, fill=(255, 255, 255, 220), outline=INK, width=5)
    pop(img, a.get('top', "2025: MEVA-SABZAVOT EKSPORTI"), W / 2, 92, 58, lt, 0.0, INK, WHITE)
    counter(img, W / 2, 210, lt, 0.3, 0, a.get('v1', 2.2), a.get('fmtf', lambda v: f"{v:.1f} MLN TONNA".replace('.', ',')), 110, ORANGE, 1.4)
    if a.get('src'): src_line(img, a['src'], 330)
    return 0


def sc_chain(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (244, 238, 250), (230, 236, 248)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, a.get('top', "XOM ASHYO → TAYYOR MAHSULOT"), W / 2, 110, 80, lt, 0.0, INK, WHITE)
    steps = [("PAXTA", 'c'), ("IP", 'y'), ("MATO", 'm'), ("FUTBOLKA", 'f')]
    for i, (nm, ic) in enumerate(steps):
        ton = 0.3 + i * 0.9
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = 280 + i * 450; cy = 520
        d.rounded_rectangle([cx - 160 * k, cy - 160 * k, cx + 160 * k, cy + 160 * k], radius=30, fill=WHITE, outline=INK, width=6)
        if k > 0.8:
            if ic == 'c':
                for j in range(5):
                    ang = j * 1.256
                    d.ellipse([cx + math.cos(ang) * 50 - 40, cy + math.sin(ang) * 50 - 40, cx + math.cos(ang) * 50 + 40, cy + math.sin(ang) * 50 + 40],
                              fill=(252, 252, 250), outline=INK, width=4)
            elif ic == 'y':
                d.rounded_rectangle([cx - 50, cy - 90, cx + 50, cy + 90], radius=16, fill=(240, 120, 110), outline=INK, width=5)
                for j in range(8):
                    yy = cy - 80 + ((j * 22 + lt * 60) % 160)
                    d.line([(cx - 48, yy), (cx + 48, yy - 8)], fill=(0, 0, 0, 60), width=3)
            elif ic == 'm':
                for j in range(3):
                    d.rounded_rectangle([cx - 100 + j * 12, cy - 70 + j * 30, cx + 100 + j * 12, cy - 20 + j * 30], radius=8,
                                        fill=[(110, 160, 230), (250, 210, 90), (140, 200, 150)][j], outline=INK, width=4)
            else:
                J.tshirt(d, cx, cy + 10, 1.3, (110, 160, 230))
            paste_c(img, tsp(nm, 58, INK, WHITE, ANTON, sw=5), cx, cy + 220)
            for j in range(i + 1):                               # value grows: more coins
                coin(d, cx - (i * 30) + j * 60, cy - 220 - math.sin(t * 4 + j) * 6, 26)
        if i and lt > ton:
            d.polygon([(cx - 290, cy - 20), (cx - 220, cy - 20), (cx - 220, cy - 45), (cx - 180, cy), (cx - 220, cy + 45), (cx - 220, cy + 20), (cx - 290, cy + 20)],
                      fill=YEL, outline=INK, width=4)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.8, H * 0.86, lt, a.get('st', 3.6), 110, GREEN)
    return 0


def sc_pie(img, t, lt, dur, a):
    """Growing donut chart; a['parts'] = [(label, pct, color)], slices appear one by one."""
    img.alpha_composite(pastel_bg(t, (250, 242, 226), (232, 236, 248)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, a.get('top', "2025 EKSPORT TARKIBI (33,8 MLRD $)"), W / 2, 90, 74, lt, 0.0, INK, WHITE)
    cx, cy, R = 560, 540, 330
    parts = a['parts']
    n = len(parts)
    step = a.get('step', min(1.6, (dur - 1.0) / n))
    ang = -90
    rot = math.sin(t * 0.5) * 2
    tons = a.get('tons') or [0.3 + i * step for i in range(n)]
    for i, (lab, pct, col) in enumerate(parts):
        ton = tons[i]
        if lt < ton:
            break
        k = eout((lt - ton) / 0.6)
        sweep = 360 * pct / 100 * k
        nxt = tons[i + 1] if i + 1 < n else ton + 99
        pull = 24 if lt < nxt else 0
        mid = math.radians(ang + sweep / 2)
        ox, oy = math.cos(mid) * pull, math.sin(mid) * pull
        d.pieslice([cx - R + ox, cy - R + oy, cx + R + ox, cy + R + oy], ang + rot, ang + sweep + rot, fill=tuple(col), outline=INK, width=6)
        ly = 240 + i * 104
        if k > 0.5:
            d.rounded_rectangle([1000, ly - 36, 1046, ly + 36], radius=10, fill=tuple(col), outline=INK, width=4)
            paste_c(img, tsp(lab, 50, INK, WHITE, ANTON, sw=5), 1070 + tsp(lab, 50, INK, WHITE, ANTON, sw=5).width / 2, ly)
            pv = f"{pct:.1f}%".replace('.', ',').replace(',0%', '%')
            paste_c(img, tsp(("≈" if a.get('approx', {}).get(i) else "") + pv, 56, tuple(col) if sum(col) < 600 else INK, WHITE, ANTON, sw=6), 1640, ly)
        ang += sweep
    d.ellipse([cx - R * 0.45, cy - R * 0.45, cx + R * 0.45, cy + R * 0.45], fill=(255, 255, 255), outline=INK, width=6)
    paste_c(img, tsp(a.get('center', "100%"), 70, INK, WHITE, ANTON, sw=0, shadow=False), cx, cy)
    if a.get('src'): src_line(img, a['src'], 1040)
    return 0


def sc_scale(img, t, lt, dur, a):
    """Balance scale: IMPORT 47,4 vs EKSPORT 33,8; then O'TKAZMALAR 18,9 lands on the export side."""
    img.alpha_composite(pastel_bg(t, (236, 240, 250), (246, 236, 226)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "2025: HAMYONNING IKKI TOMONI", W / 2, 90, 80, lt, 0.0, INK, WHITE)
    drop = a.get('drop', 3.0)
    tilt_t = 12 * ease(lt / 0.8)
    tilt = tilt_t - 16 * ease((lt - drop - 0.4) / 0.8)
    th = math.radians(tilt)
    cx, cy = W / 2, 430
    d.polygon([(cx - 120, 960), (cx + 120, 960), (cx + 20, cy), (cx - 20, cy)], fill=(160, 140, 120), outline=INK, width=6)
    L = 620
    lx, ly = cx - math.cos(th) * L, cy - math.sin(th) * L        # left end goes down when tilt > 0 (import heavier on the left)
    rx, ry = cx + math.cos(th) * L, cy + math.sin(th) * L
    lx, ly, rx, ry = cx - math.cos(th) * L, cy + math.sin(th) * L, cx + math.cos(th) * L, cy - math.sin(th) * L
    d.line([(lx, ly), (rx, ry)], fill=INK, width=16)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=GOLD, outline=INK, width=5)
    for (px, py, lab, val, col, extra) in ((lx, ly, "IMPORT", "47,4 MLRD $", (220, 90, 80), False), (rx, ry, "EKSPORT", "33,8 MLRD $", BLUE, True)):
        d.line([(px - 150, py + 200), (px, py), (px + 150, py + 200)], fill=INK, width=5)
        d.chord([px - 200, py + 140, px + 200, py + 260], 0, 180, fill=(200, 200, 210), outline=INK, width=6)
        hb = 150
        d.rounded_rectangle([px - 150, py + 200 - hb, px + 150, py + 200], radius=14, fill=col, outline=INK, width=5)
        paste_c(img, tsp(lab, 50, WHITE, INK, ANTON, sw=5), px, py + 200 - hb + 45)
        paste_c(img, tsp(val, 46, WHITE, INK, ANTON, sw=5), px, py + 200 - 45)
        if extra and lt > drop:
            p = eout((lt - drop) / 0.5)
            by = lerp(-200, py + 200 - hb - 10, p)
            d.rounded_rectangle([px - 150, by - 130, px + 150, by], radius=14, fill=GREEN, outline=INK, width=5)
            paste_c(img, tsp("O'TKAZMALAR", 42, WHITE, INK, ANTON, sw=4), px, by - 88)
            paste_c(img, tsp("18,9 MLRD $", 46, WHITE, INK, ANTON, sw=5), px, by - 38)
    if lt > 1.2:
        pop(img, "FARQ ≈ 13,5 MLRD $", W / 2, 200, 66, lt, 1.2, RED, WHITE)
    src_line(img, "Manba: Milliy statistika qo'mitasi (stat.uz), Markaziy bank — kun.uz (01.2026)", 1052)
    if lt > drop:
        return stamp(img, "YOPILDI!", W * 0.5, H * 0.3, lt, drop + 0.5, 120, GREEN)
    return 0


def sc_wallet(img, t, lt, dur, a):
    """Wallet in the middle, five source icons around, coins fly in."""
    img.alpha_composite(pastel_bg(t, (250, 244, 228), (236, 240, 250)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, a.get('top', "O'ZBEKISTON HAMYONI"), W / 2, 90, 90, lt, 0.0, INK, WHITE)
    cx, cy = W / 2, 690
    pulse = 1 + 0.03 * math.sin(t * 5)
    d.rounded_rectangle([cx - 220 * pulse, cy - 140 * pulse, cx + 220 * pulse, cy + 140 * pulse], radius=40, fill=(150, 100, 70), outline=INK, width=8)
    d.rounded_rectangle([cx + 70, cy - 46, cx + 240 * pulse, cy + 46], radius=24, fill=(120, 80, 56), outline=INK, width=6)
    d.ellipse([cx + 140, cy - 18, cx + 176, cy + 18], fill=GOLD, outline=INK, width=4)
    items = [("OLTIN", GOLD, 'g'), ("O'TKAZMALAR", GREEN, 'm'), ("TURIZM", BLUE, 't'), ("DALA", ORANGE, 'b'), ("FABRIKA", PURPLE, 'f')]
    POS5 = [(260, 600), (560, 330), (960, 270), (1360, 330), (1660, 600)]
    for i, (nm, col, ic) in enumerate(items):
        ton = 0.2 + i * 0.3
        if lt < ton: continue
        ix, iy = POS5[i]
        k = back((lt - ton) / 0.35)
        d.ellipse([ix - 100 * k, iy - 100 * k, ix + 100 * k, iy + 100 * k], fill=col, outline=INK, width=6)
        if k > 0.8:
            icon(img, d, ic, ix, iy, t)
            paste_c(img, tsp(nm, 40, WHITE, INK, ANTON, sw=4), ix, iy + 135)
            p = (lt * 0.8 + i * 0.2) % 1
            coin(d, lerp(ix, cx, p), lerp(iy, cy, p) - math.sin(p * math.pi) * 80, 24)
    return 0


def sc_future(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (226, 240, 250), (240, 232, 250)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "10 YILDAN KEYIN?", W / 2, 110, 130, lt, 0.0, RED, WHITE)
    items = [("TURIZM", "+50% / yil", BLUE, "↑"), ("XIZMATLAR", "+31% / yil", GREEN, "↑"), ("OLTIN", "narxga bog'liq", GOLD, "↕")]
    step = min(1.6, (dur - 1.5) / 3)
    for i, (nm, sub, col, ar) in enumerate(items):
        ton = 0.5 + i * step
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = W * (0.2 + i * 0.3)
        d.rounded_rectangle([cx - 250 * k, 300, cx + 250 * k, 800], radius=34, fill=col, outline=INK, width=7)
        if k > 0.8:
            paste_c(img, tsp(ar, 150, WHITE, INK, FB, sw=6), cx, 430 + math.sin(t * 4 + i) * 12)
            paste_c(img, tsp(nm, 66, WHITE, INK, ANTON, sw=6), cx, 600)
            paste_c(img, tsp(sub, 46, INK, WHITE, FB, sw=5), cx, 700)
    src_line(img, "Turizm: 2026, 10 oy +49,5%; xizmatlar: 2026, 9 oy +31% (gov.uz, kun.uz, uzdaily.uz)", 880)
    return 0


def sc_question(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.3, (255, 226, 120), (255, 206, 80)))
    akmal(img, 420, 1300, 1.2, 'happy' if (lt % 4) < 2 else 'think', TLG.mouth(t) if TLG else 0, 'point', t)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([860, 220, 1840, 820], radius=40, fill=(255, 255, 255, 235), outline=INK, width=7)
    pop(img, "IZOHDA YOZING:", 1350, 300, 80, lt, 0.1, RED, WHITE)
    opts = ["OLTIN?", "TURIZM?", "DASTURLASH?", "BOSHQA?"]
    for i, o in enumerate(opts):
        pop(img, o, 1350, 420 + i * 100, 72, lt, 0.5 + i * 0.5, INK, WHITE)
    return 0


def sc_endscreen(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.25, (60, 70, 120), (80, 92, 150)))
    akmal(img, 330, 1200, 1.0, 'happy', 0, 'wave', t)
    pop(img, "KEYINGI VIDEO:", W / 2 + 200, 180, 80, lt, 0.1, YEL)
    d = ImageDraw.Draw(img, 'RGBA')
    k = back((lt - 0.5) / 0.4)
    if lt > 0.5:
        d.rounded_rectangle([W / 2 + 200 - 560 * k, 280, W / 2 + 200 + 560 * k, 280 + 400 * k], radius=30, fill=(10, 10, 20, 210), outline=YEL, width=6)
        if k > 0.9:
            paste_c(img, tsp("MIGRANTLAR YUBORGAN PUL:", 58, WHITE), W / 2 + 200, 380)
            paste_c(img, tsp("QANCHASI QAYERDAN KELADI?", 64, YEL), W / 2 + 200, 480)
            paste_c(img, tsp("IQTISOD: NEGA? #2", 50, WHITE, fpath=FB, sw=4), W / 2 + 200, 590)
    pop(img, "OBUNA BO'LING!", W / 2 + 200, 860, 90, lt, 1.2, RED, WHITE)
    return 0


def sc_nega(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.5))
    sc = lerp(1.3, 1.7, back(lt / 0.35))
    akmal(img, W / 2, 1080 + 980 * (sc - 1.0), sc, a.get('mood', 'shock'), TLG.mouth(t) if TLG else 0, a.get('arm', 'shrug'), t)
    pop(img, a.get('txt', "NEGA?!"), W / 2, 130, 140, lt, 0.05, RED, WHITE)
    for i in range(5):
        st = 0.25 + i * 0.18
        if lt > st:
            ang = i * 1.3
            paste_c(img, tsp("?", 100), W / 2 + math.cos(ang) * 640, H * 0.5 + math.sin(ang) * 300, back((lt - st) / 0.25))
    return (0.25 - lt) / 0.25 * 18 if lt < 0.25 else 0


def sc_chapter(img, t, lt, dur, a):
    c1, c2 = a.get('c', ((255, 214, 80), (255, 190, 40)))
    img.alpha_composite(sunburst(lt * 0.3, tuple(c1), tuple(c2)))
    pop(img, a['n'], W / 2, H * 0.28, 96, lt, 0.0, WHITE, INK)
    pop(img, a['title'], W / 2, H * 0.47, 200, lt, 0.12, INK, WHITE)
    if a.get('q'):
        pop(img, a['q'], W / 2, H * 0.68, 70, lt, 0.4, WHITE, INK, fpath=FB)
    return (0.2 - lt) / 0.2 * 14 if lt < 0.2 else 0


# --- city top-down (reuse shahar_tepadan) -------------------------------------------------
_city = {}


def _city_init():
    import shahar_tepadan as ST
    ST.S = 2
    base = np.asarray(ST.static_layer())
    base = cv2.resize(base, (ST.CW, ST.CH), interpolation=cv2.INTER_AREA)
    ST.S = 1
    rng = np.random.default_rng(5)
    cars = []
    for i, ly in enumerate([ST.HY0 + 20, ST.HY0 + 60, ST.HY0 + 100, ST.HY0 + 140]):
        x = -60.0
        while x < ST.CW + 100:
            cars.append([x, ly, 1 if i < 2 else -1, ST.CARCOLS[rng.integers(len(ST.CARCOLS))]])
            x += rng.uniform(84, 110)
    peds = [[rng.uniform(0, ST.CW), rng.choice([ST.HY0 - 22, ST.HY1 + 22]), rng.choice([-1, 1]) * rng.uniform(16, 26),
             [(236, 120, 120), (120, 160, 226), (240, 210, 120), (150, 200, 160)][i % 4]] for i in range(40)]
    _city.update(ST=ST, base=Image.fromarray(base), cars=cars, peds=peds)


def sc_city(img, t, lt, dur, a):
    if not _city: _city_init()
    ST = _city['ST']
    im = _city['base'].copy()
    d = ImageDraw.Draw(im)
    go = 30 + 20 * math.sin(t * 1.3)
    for x, y, dr, col in _city['cars']:
        xx = (x + dr * go * t) % (ST.CW + 200) - 100
        ST.draw_car(d, xx, y, True, col, go < 15, flip=dr < 0)
    for x, y, vx, col in _city['peds']:
        ST.draw_person(d, (x + vx * t) % ST.CW, y, 0 if vx > 0 else math.pi, col, (46, 38, 44), t * 9 + x)
    fr = np.asarray(im)
    e = ease(lt / max(dur, 0.1))
    z = 1.45 - 0.35 * e
    cx, cy = ST.CW * (0.5 - 0.05 * e), ST.CH * (0.5 - 0.02 * e)
    sc = W / (ST.CW / z)
    M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
    fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img.alpha_composite(Image.fromarray(fr).convert('RGBA'))
    return 0


def sc_counter(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, *a.get('bg', PASTEL_BG)))
    pop(img, a['top'], W / 2, H * 0.17, 80, lt, 0.0, INK, WHITE)
    pat, cm = a['fmt'], a.get('comma', True)
    fm = (lambda v: pat.format(v).replace('.', ',')) if cm else (lambda v: pat.format(v))
    counter(img, W / 2, H * 0.45, lt, 0.2, a.get('v0', 0), a['v1'], fm, a.get('size', 200), tuple(a.get('col', RED)))
    if a.get('sub'):
        pop(img, a['sub'], W / 2, H * 0.66, 62, lt, 0.9, INK, WHITE, fpath=FB)
    if a.get('icon'):
        d = ImageDraw.Draw(img, 'RGBA')
        for i in range(6):
            p = ((lt * 0.5) + i / 6) % 1
            coin(d, 160 + i * 320, 1000 - p * 120, 30, int(200 * (1 - p)))
    if a.get('src'): src_line(img, a['src'], H * 0.8)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * a.get('sx', 0.8), H * a.get('sy', 0.3), lt, a.get('st', 1.6), a.get('ssize', 120), tuple(a.get('scol', RED)))
    return 0


def sc_bars(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, *a.get('bg', PASTEL_BG)))
    pop(img, a['top'], W / 2, H * 0.13, 76, lt, 0.0, INK, WHITE)
    n = len(a['items'])
    step = a.get('step', min(1.4, max(0.5, (dur - 1.5) / max(1, n))))
    d = ImageDraw.Draw(img, 'RGBA')
    vmax = a.get('vmax') or max(v for _, v, _, _ in a['items'])
    y0, hh, gap = a.get('y0', 300), a.get('h', 100), a.get('gap', 50)
    for i, (lab, v, col, vt) in enumerate(a['items']):
        ton = 0.3 + i * step
        if lt < ton: continue
        k = eout((lt - ton) / 0.8)
        y = y0 + i * (hh + gap)
        paste_c(img, tsp(lab, 54, INK, WHITE, ANTON, sw=5), 330, y + hh / 2)
        bx = 560; bw = 1000 * v / vmax * k
        d.rounded_rectangle([bx, y, bx + max(bw, 12), y + hh], radius=16, fill=tuple(col), outline=INK, width=5)
        if k > 0.95:
            spr = tsp(vt, 56, tuple(col) if sum(col) < 560 else INK, WHITE, ANTON, sw=6)
            paste_c(img, spr, min(bx + bw + spr.width / 2 + 24, W - 40 - spr.width / 2), y + hh / 2)
    if a.get('src'): src_line(img, a['src'], H * 0.88)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * a.get('sx', 0.8), H * a.get('sy', 0.78), lt, a.get('st', 0.3 + n * step), a.get('ssize', 120), tuple(a.get('scol', RED)))
    return 0


def sc_rows(img, t, lt, dur, a):
    """Ranked rows (e.g. what was exported most) sliding in."""
    img.alpha_composite(pastel_bg(t, (246, 240, 226), (232, 240, 230)))
    pop(img, a['top'], W / 2, 110, 76, lt, 0.0, INK, WHITE)
    d = ImageDraw.Draw(img, 'RGBA')
    step = min(1.3, (dur - 1.0) / len(a['rows']))
    for i, (nm, val, col) in enumerate(a['rows']):
        ton = 0.3 + i * step
        if lt < ton: continue
        k = eout((lt - ton) / 0.35)
        y = 270 + i * 150
        x0 = 260 - (1 - k) * 400
        d.rounded_rectangle([x0, y - 58, x0 + 1400, y + 58], radius=24, fill=(255, 255, 255, 230), outline=tuple(col) + (255,), width=6)
        paste_c(img, tsp("●", 50, tuple(col), WHITE, FB, sw=4), x0 + 60, y)
        paste_c(img, tsp(nm, 58, INK, WHITE, ANTON, sw=5), x0 + 500, y)
        paste_c(img, tsp(val, 50, tuple(col), WHITE, ANTON, sw=5), x0 + 1150, y)
    if a.get('src'): src_line(img, a['src'], H * 0.9)
    return 0


SCENES = {k[3:]: v for k, v in globals().items() if k.startswith('sc_')}
TLG = None


# ------------------------------------------------------------------ frame
def frame_at(t, TL):
    s = TL.shot_at(t)
    lt = t - s['t0'] + s.get('lt0', 0.0)
    dur = s.get('dur0', s['t1'] - s['t0'])
    slt = t - s['t0']; sdur = s['t1'] - s['t0']
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if s['kind'] == 'host':
        shake = host(img, t, lt, dur, s['a'], TL)
    else:
        shake = SCENES[s['kind']](img, t, lt, dur, s['a']) or 0
    if slt < 0.12 and s.get('flash', True) and s['t0'] > 0.05:      # white flash cut
        img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - slt / 0.12) * 0.85))))
    frame = np.asarray(img.convert('RGB'))
    dz, dfoc = ((1.0, 1.07), (W / 2, H / 2)) if s['kind'] == 'host' else ((1.0, 1.04), (W / 2, H * 0.55))
    z0, z1 = s.get('z', dz)
    z = lerp(z0, z1, ease(slt / max(sdur, 0.1)))
    fx, fy = s.get('focus', dfoc)
    fx += s.get('pan', 0) * ease(slt / max(sdur, 0.1))
    dx = math.sin(t * 90) * shake; dy = math.cos(t * 70) * shake
    if abs(z - 1) > 1e-3 or shake:
        M = np.float32([[z, 0, (1 - z) * fx + dx], [0, z, (1 - z) * fy + dy]])
        frame = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img2 = Image.fromarray(frame).convert('RGBA')
    if s['kind'] in ('host', 'city') and s['a'].get('sign'):
        plate(img2, s['a']['sign'], W / 2, 96, lt, 0.1, s['a'].get('ssize', 66))
    chapter_tag(img2, t, TL)
    subtitle(img2, t, TL)
    return np.asarray(img2.convert('RGB'))


def render_range(args):
    global TLG
    work, i0, i1, idx = args
    TL = Timeline(os.path.join(work, 'timeline.json'))
    TLG = TL
    out = os.path.join(work, f'part_{idx:02d}.mp4')
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame_at(i / FPS, TL).tobytes())
    p.stdin.close(); p.wait()
    return out


if __name__ == '__main__':
    work = sys.argv[1]
    if '--preview' in sys.argv:
        TL = Timeline(os.path.join(work, 'timeline.json'))
        TLG = TL
        ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
        for t in ts:
            Image.fromarray(frame_at(t, TL)).save(os.path.join(work, f'prev_{t:07.2f}.jpg'), quality=85)
        print('ok')
    elif '--render' in sys.argv:
        from multiprocessing import Pool
        TL = Timeline(os.path.join(work, 'timeline.json'))
        n = int(math.ceil(TL.dur * FPS))
        k = int(sys.argv[sys.argv.index('--render') + 1]) if len(sys.argv) > sys.argv.index('--render') + 1 else 8
        b = [int(n * i / k) for i in range(k + 1)]
        with Pool(2) as pool:
            parts = pool.map(render_range, [(work, b[i], b[i + 1], i) for i in range(k)])
        with open(os.path.join(work, 'parts.txt'), 'w') as f:
            for p in parts: f.write(f"file '{os.path.abspath(p)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, 'parts.txt'),
                        "-c", "copy", os.path.join(work, 'video_noaudio.mp4')], check=True)
        print('rendered', n)
