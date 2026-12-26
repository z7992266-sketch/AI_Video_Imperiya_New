"""Taqqos LONG "O'zbekiston va Qozog'iston 8 ta raqamda" (26 Dec 2026). Host AKMAL, 1920x1080 30 fps.

Usage:
  python3 long_qozogiston_20261226.py WORK --preview t1,t2,...   # WORK/prev_<t>.jpg
  python3 long_qozogiston_20261226.py WORK --render [parts]      # WORK/video_noaudio.mp4 (2 procs)
WORK/timeline.json comes from long_qozogiston_20261226_build.py.
Reuses long_iqtisod_20261225 (host shots, counters, bars, versus, pie, nega, chapter, city, subtitles) and adds:
  qoshni_joylar (steppe+oil, playground, office, border locations for Akmal),
  map scenes from Natural Earth public-domain shapes (render/out/oujen_20261122_geo_geo.json):
  hook_map, map_scale (Uzbekistan fits 6 times into Kazakhstan), duel (two flags + counters), dots (people per km2),
  babies (births per day), oil (barrel towers), percap (pie shared by people), trade (trucks between the two),
  table (8-number summary), question2, endscreen2.
"""
import math, os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import long_iqtisod_20261225 as M
import iqtisod_joylar as J
import qoshni_joylar as Q
from long_yoqilgi_20261223 import (tsp, pop, stamp, paste_c, grad, sunburst, counter, cached, cl, ease, eout, back,
                                   lerp, font, ANTON, FB, FI, YEL, RED, WHITE, Timeline, subtitle, chapter_tag)

W, H, FPS = 1920, 1080, 30
INK = M.INK
UZC, KZC = (40, 150, 200), (250, 190, 50)          # Uzbekistan = blue, Kazakhstan = gold (consistent all video)
UZC_L, KZC_L = (170, 220, 240), (255, 230, 160)
GREEN, BLUE, ORANGE, PURPLE, GOLD = M.GREEN, M.BLUE, M.ORANGE, M.PURPLE, M.GOLD
pastel_bg, plate, src_line, akmal = M.pastel_bg, M.plate, M.src_line, M.akmal

# new Akmal locations into the shared host() machinery
for _n in Q.LOCS:
    J.LOCS[_n] = Q.LOCS[_n]
    if _n in Q.ANIMS: J.ANIMS[_n] = Q.ANIMS[_n]
M.HOST_POS.update({'steppe': (1180, 1230, 0.95), 'playground': (1000, 1230, 0.95), 'office': (900, 1250, 1.0),
                   'border': (860, 1240, 0.95)})

# ------------------------------------------------------------------ geography (Natural Earth, public domain)
GEO = os.path.join(HERE, '..', 'out', 'oujen_20261122_geo_geo.json')
_geo = {}


def geo():
    if not _geo:
        for f in json.load(open(GEO)):
            if f['a3'] in ('KAZ', 'UZB', 'KGZ', 'TJK', 'TKM', 'AFG', 'RUS', 'CHN', 'IRN', 'MNG', 'AZE', 'PAK'):
                polys = [f['coordinates']] if f['type'] == 'Polygon' else f['coordinates']
                _geo[f['a3']] = [p[0] for p in polys]          # outer rings only
    return _geo


def proj(view):
    """view = (lon0, lat0, lon1, lat1, x0, y0, x1, y1) -> function lon,lat -> px (equirect, cos(mid lat))."""
    lo0, la0, lo1, la1, x0, y0, x1, y1 = view
    k = math.cos(math.radians((la0 + la1) / 2))
    sx = (x1 - x0) / ((lo1 - lo0) * k)
    sy = (y1 - y0) / (la1 - la0)
    s = min(sx, sy)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mlo, mla = (lo0 + lo1) / 2, (la0 + la1) / 2
    return lambda lo, la: (cx + (lo - mlo) * k * s, cy - (la - mla) * s)


VIEW_CA = (46, 35.5, 88, 56.5, 80, 60, 1840, 1020)


def map_layer(view, hi=('KAZ', 'UZB'), cols=None, ss=2):
    """Static pastel map; KAZ gold, UZB blue, neighbours grey. Cached."""
    key = ('map', view, hi)
    def mk():
        P = proj(view)
        im = Image.new('RGBA', (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W * ss, H * ss], fill=(214, 232, 246))
        g = geo()
        cc = cols or {'KAZ': KZC_L, 'UZB': UZC_L}
        for a3, rings in g.items():
            for r in rings:
                pts = [(P(lo, la)[0] * ss, P(lo, la)[1] * ss) for lo, la in r]
                if len(pts) > 2:
                    d.polygon(pts, fill=cc.get(a3, (236, 232, 222)) + (255,) if a3 in hi else (236, 232, 222, 255),
                              outline=INK + (255,), width=(5 if a3 in hi else 2) * ss)
        return im.resize((W, H), Image.LANCZOS)
    return cached(key, mk)


def silhouette(a3, scale_px, col, outline=INK):
    """Country silhouette sprite: a3 shape, `scale_px` = pixels per degree latitude (equal for all copies)."""
    def mk():
        rings = geo()[a3]
        lo0 = min(p[0] for r in rings for p in r); lo1 = max(p[0] for r in rings for p in r)
        la0 = min(p[1] for r in rings for p in r); la1 = max(p[1] for r in rings for p in r)
        k = math.cos(math.radians(46))
        w = int((lo1 - lo0) * k * scale_px) + 20; h = int((la1 - la0) * scale_px) + 20
        ss = 2
        im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for r in rings:
            pts = [((10 + (lo - lo0) * k * scale_px) * ss, (10 + (la1 - la) * scale_px) * ss) for lo, la in r]
            if len(pts) > 2:
                d.polygon(pts, fill=col + (235,), outline=outline + (255,), width=4 * ss)
        return im.resize((w, h), Image.LANCZOS)
    return cached(('sil', a3, scale_px, col), mk)


# ------------------------------------------------------------------ flags (simplified, drawn)
def star(d, cx, cy, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col)


def flag(code, w):
    def mk():
        h = int(w * 0.5)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if code == 'UZ':
            b = h / 3
            d.rectangle([0, 0, w, b], fill=(0, 153, 181)); d.rectangle([0, b, w, 2 * b], fill=(255, 255, 255))
            d.rectangle([0, 2 * b, w, h], fill=(30, 181, 58))
            d.rectangle([0, b - h * 0.02, w, b + h * 0.02], fill=(206, 17, 38)); d.rectangle([0, 2 * b - h * 0.02, w, 2 * b + h * 0.02], fill=(206, 17, 38))
            cx, cy, r = w * 0.12, b * 0.5, b * 0.34
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
            d.ellipse([cx - r + r * 0.38, cy - r * 0.95, cx + r * 1.2, cy + r * 0.95], fill=(0, 153, 181))
            rows = [(3, 0.2), (4, 0.5), (5, 0.8)]
            for n, yy in rows:
                for i in range(n):
                    star(d, w * 0.38 - i * w * 0.055, b * yy, b * 0.07, (255, 255, 255))
        else:
            d.rectangle([0, 0, w, h], fill=(0, 175, 202))
            cx, cy, r = w * 0.5, h * 0.42, h * 0.18
            for i in range(32):
                a = i * math.pi / 16
                d.polygon([(cx + math.cos(a - 0.05) * r * 1.15, cy + math.sin(a - 0.05) * r * 1.15),
                           (cx + math.cos(a) * r * 1.7, cy + math.sin(a) * r * 1.7),
                           (cx + math.cos(a + 0.05) * r * 1.15, cy + math.sin(a + 0.05) * r * 1.15)], fill=(254, 197, 12))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(254, 197, 12))
            ey = h * 0.74                                       # simplified soaring eagle
            d.polygon([(cx - w * 0.2, ey - h * 0.06), (cx, ey + h * 0.02), (cx + w * 0.2, ey - h * 0.06), (cx, ey + h * 0.09)], fill=(254, 197, 12))
            for i in range(8):                                  # ornament strip at the hoist
                y = h * (0.06 + i * 0.12)
                d.polygon([(w * 0.04, y), (w * 0.07, y + h * 0.05), (w * 0.04, y + h * 0.1), (w * 0.055, y + h * 0.05)], fill=(254, 197, 12))
        d.rectangle([0, 0, w - 1, h - 1], outline=INK, width=max(2, w // 60))
        return im
    return cached(('flag', code, w), mk)


def flag_wave(img, code, cx, cy, w, t):
    f = flag(code, w)
    arr = np.asarray(f)
    hgt = arr.shape[0]
    out = np.zeros((hgt + 30, arr.shape[1], 4), np.uint8)
    for x in range(0, arr.shape[1], 6):
        dy = int(8 * math.sin(t * 4 + x / 50) * x / arr.shape[1]) + 15
        out[dy:dy + hgt, x:x + 6] = arr[:, x:x + 6]
    paste_c(img, Image.fromarray(out), cx, cy)


def person(d, x, y, s, col):
    d.ellipse([x - 9 * s, y - 34 * s, x + 9 * s, y - 16 * s], fill=(238, 200, 172), outline=INK, width=max(1, int(2 * s)))
    d.rounded_rectangle([x - 12 * s, y - 16 * s, x + 12 * s, y + 14 * s], radius=int(6 * s), fill=col, outline=INK, width=max(1, int(2 * s)))


# ------------------------------------------------------------------ scenes
def sc_hook_map(img, t, lt, dur, a):
    img.alpha_composite(map_layer(VIEW_CA))
    d = ImageDraw.Draw(img, 'RGBA')
    P = proj(VIEW_CA)
    kx, ky = P(67, 48.3); ux, uy = P(63.8, 41.5)
    pul = 1 + 0.06 * math.sin(lt * 5)
    paste_c(img, tsp("QOZOG'ISTON", int(70 * pul), (150, 100, 10), WHITE, ANTON, sw=7), kx, ky)
    paste_c(img, tsp("O'ZBEKISTON", 52, (20, 90, 130), WHITE, ANTON, sw=6), ux, uy + 10)
    for i in range(18):                                          # people icons: many in UZ, few in KZ
        if lt > 0.2 + i * 0.05:
            if i < 12:
                person(d, ux - 150 + (i % 6) * 55, uy + 70 + (i // 6) * 60, 1.0, UZC)
            elif i < 18:
                person(d, kx - 360 + (i - 12) * 150, ky + 120 + ((i % 2) * 60), 1.0, (200, 140, 20))
    pop(img, a.get('l1', "6 BARAVAR KATTA"), 1230, 150, 124, lt, 0.0, KZC, INK, start=0.65, maxw=880)
    pop(img, a.get('l2', "ODAMI 2 BARAVAR KAM?!"), 1230, 300, 108, lt, 0.0, WHITE, INK, start=0.65, maxw=900)
    akmal(img, 260, 1280, 0.95, 'shock', M.TLG.mouth(t) if M.TLG else 0, 'shrug', t)
    return (0.3 - lt) / 0.3 * 16 if lt < 0.3 else 0


def sc_mapview(img, t, lt, dur, a):
    """Map with optional labels/arrows (establishing)."""
    img.alpha_composite(map_layer(VIEW_CA))
    P = proj(VIEW_CA)
    kx, ky = P(67, 48.3); ux, uy = P(63.8, 41.5)
    pop(img, "QOZOG'ISTON", kx, ky, 74, lt, 0.2, (150, 100, 10), WHITE)
    pop(img, "O'ZBEKISTON", ux, uy + 10, 56, lt, 0.5, (20, 90, 130), WHITE)
    if a.get('top'): pop(img, a['top'], W / 2, 120, 84, lt, 0.0, INK, WHITE)
    if a.get('src'): src_line(img, a['src'], 905)
    return 0


def sc_map_scale(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (236, 244, 250), (244, 236, 222)))
    spx = 44                                                     # px per degree latitude
    kz = silhouette('KAZ', spx, KZC_L)
    kx0, ky0 = 960 - kz.width / 2, 560 - kz.height / 2
    img.alpha_composite(kz, (int(kx0), int(ky0)))
    pop(img, "QOZOG'ISTON  2 724 900 KM²", W / 2, 105, 70, lt, 0.0, (150, 100, 10), WHITE)
    uz = silhouette('UZB', spx, UZC)
    # 6 target spots inside Kazakhstan (pixel offsets inside the KAZ sprite)
    spots = [(0.2, 0.3), (0.5, 0.3), (0.8, 0.3), (0.2, 0.72), (0.5, 0.72), (0.8, 0.72)]
    tons = a.get('tons') or [0.8 + i * 0.6 for i in range(6)]
    n = 0
    for i, (fx, fy) in enumerate(spots):
        if lt < tons[i]: continue
        n = i + 1
        p = eout((lt - tons[i]) / 0.45)
        tx, ty = kx0 + fx * kz.width, ky0 + fy * kz.height
        sx, sy = 260, 980
        paste_c(img, uz, lerp(sx, tx, p), lerp(sy, ty, p), lerp(0.5, 0.8, p))
        if p > 0.9:
            paste_c(img, tsp(str(i + 1), 64, WHITE, INK, ANTON, sw=6), tx, ty)
    if n:
        paste_c(img, tsp(f"×{n}", 200, RED, WHITE, ANTON, sw=12), 1700, 880, lerp(0.7, 1, back((lt - tons[n - 1]) / 0.3)))
    paste_c(img, uz, 260, 980, 0.5)
    paste_c(img, tsp("O'ZBEKISTON ≈449 000 KM²", 40, (20, 90, 130), WHITE, ANTON, sw=5), 300, 1040)
    src_line(img, "Manba: stat.gov.kz, stat.uz, Britannica (maydon); xarita: Natural Earth", 160)
    return 0


def sc_duel(img, t, lt, dur, a):
    """Left: Uzbekistan flag + value; right: Kazakhstan flag + value. a: top, l/r: {v, fmt, sub, v0}, stamp, src, unit."""
    img.alpha_composite(pastel_bg(t, *a.get('bg', ((246, 240, 226), (226, 236, 248)))))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, a['top'], W / 2, 96, 84, lt, 0.0, INK, WHITE, maxw=1800)
    for i, (side, code, col, name) in enumerate([('l', 'UZ', UZC, "O'ZBEKISTON"), ('r', 'KZ', KZC, "QOZOG'ISTON")]):
        cx = 500 + i * 920
        ton = 0.25 + ((1 - i) if a.get('rfirst') else i) * a.get('gap', 0.9)
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        d.rounded_rectangle([cx - 400 * k, 200, cx + 400 * k, 860], radius=36, fill=(255, 255, 255, 215), outline=col + (255,), width=8)
        if k < 0.85: continue
        flag_wave(img, code, cx, 330, 300, t + i)
        paste_c(img, tsp(name, 62, col if i == 0 else (170, 120, 10), WHITE, ANTON, sw=6), cx, 480)
        s = a[side]
        pat = s['fmt']
        cm = a.get('comma', True)
        fm = (lambda v, pat=pat: pat.format(v).replace(',', ' ').replace('.', ',')) if cm else (lambda v, pat=pat: pat.format(v))
        counter(img, cx, 620, lt, ton + 0.2, s.get('v0', 0), s['v'], fm, s.get('size', 120), col if i == 0 else (200, 140, 10), s.get('dur', 1.2))
        if s.get('sub'):
            pop(img, s['sub'], cx, 770, 46, lt, ton + 1.0, INK, WHITE, fpath=FB)
    pop(img, "VS", W / 2, 540, 110, lt, 0.5, RED, WHITE)
    if a.get('src'): src_line(img, a['src'], 905)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * a.get('sx', 0.5), H * a.get('sy', 0.3), lt, a.get('st', 2.4), a.get('ssize', 120), tuple(a.get('scol', RED)))
    return 0


def sc_dots(img, t, lt, dur, a):
    """People per 1 km2: 88 vs ~8 (grid squares filling with person icons)."""
    img.alpha_composite(pastel_bg(t, (236, 246, 236), (246, 240, 226)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "HAR 1 KM² GA NECHA KISHI?", W / 2, 100, 84, lt, 0.0, INK, WHITE)
    for i, (n, col, name, x0, txt) in enumerate([(88, UZC, "O'ZBEKISTON", 170, "88 KISHI"), (8, (200, 140, 10), "QOZOG'ISTON", 1090, "7–8 KISHI")]):
        ton = 0.3 + i * a.get('gap', 1.6)
        d.rounded_rectangle([x0, 200, x0 + 660, 860], radius=20, fill=(255, 255, 255, 220), outline=col + (255,), width=7)
        paste_c(img, tsp(name, 56, col, WHITE, ANTON, sw=5), x0 + 330, 250)
        if lt < ton: continue
        m = int(n * eout((lt - ton) / 1.4) + 0.5)
        rng = np.random.default_rng(5 + i)
        pts = rng.uniform([x0 + 50, 340], [x0 + 610, 790], (n, 2))
        for j in range(m):
            person(d, pts[j][0], pts[j][1] + math.sin(t * 3 + j) * 3, 1.0, col)
        if m == n:
            pop(img, txt, x0 + 330, 820, 64, lt, ton + 1.4, col, WHITE)
    src_line(img, "Hisob: aholi ÷ maydon (stat.uz 01.10.2026; stat.gov.kz 01.11.2026)", 905)
    return 0


def baby(d, x, y, s):
    d.rounded_rectangle([x - 22 * s, y - 10 * s, x + 22 * s, y + 22 * s], radius=int(12 * s), fill=(250, 236, 240), outline=INK, width=max(1, int(2 * s)))
    d.ellipse([x - 13 * s, y - 32 * s, x + 13 * s, y - 6 * s], fill=(242, 206, 180), outline=INK, width=max(1, int(2 * s)))


def sc_babies(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (250, 238, 244), (236, 240, 252)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "HAR KUNI TUG'ILADIGAN BOLALAR (2025)", W / 2, 96, 76, lt, 0.0, INK, WHITE)
    for i, (n, v, col, name, x0) in enumerate([(24, 2410, UZC, "O'ZBEKISTON", 120), (9, 918, (200, 140, 10), "QOZOG'ISTON", 1040)]):
        ton = 0.3 + i * a.get('gap', 1.4)
        d.rounded_rectangle([x0, 190, x0 + 760, 860], radius=24, fill=(255, 255, 255, 220), outline=col + (255,), width=7)
        flag_wave(img, 'UZ' if i == 0 else 'KZ', x0 + 130, 270, 160, t)
        paste_c(img, tsp(name, 52, col, WHITE, ANTON, sw=5), x0 + 470, 262)
        if lt < ton: continue
        m = int(n * eout((lt - ton) / 1.6) + 0.5)
        for j in range(m):
            bx = x0 + 100 + (j % 6) * 112; by = 420 + (j // 6) * 90
            baby(d, bx, by + math.sin(t * 4 + j) * 3, 1.2)
        counter(img, x0 + 380, 790, lt, ton, 0, v, lambda q: "≈" + f"{int(q):,}".replace(',', ' ') + " / KUN", 76, col, 1.6)
    paste_c(img, tsp("1 belgi = 100 bola", 34, INK, WHITE, FB, sw=3), W / 2, 162)
    src_line(img, "Manba: stat.uz (879,6 ming), bes.media/stat.gov.kz (≈335 ming) — 2025; kuniga = yil ÷ 365", 960)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.5, H * 0.5, lt, a.get('st', 3.4), 110)
    return 0


def barrel(d, x, y, s, col=(60, 64, 84)):
    d.rounded_rectangle([x - 26 * s, y - 70 * s, x + 26 * s, y], radius=int(8 * s), fill=col, outline=INK, width=max(1, int(3 * s)))
    for yy in (y - 52 * s, y - 20 * s):
        d.line([(x - 26 * s, yy), (x + 26 * s, yy)], fill=(140, 146, 170), width=max(1, int(3 * s)))


def sc_oil(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (250, 240, 220), (236, 232, 226)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "XOM NEFT, 2025 (TONNA)", W / 2, 96, 80, lt, 0.0, INK, WHITE)
    # KZ: big tower of barrels (each = 1 mln t), UZ: one small barrel
    ton = a.get('kz_on', 0.4)
    if lt > ton:
        full = a.get('kz_full')
        m = 86 if full else int(86 * eout((lt - ton) / 2.2))
        for j in range(m):
            col_, row = j % 12, j // 12
            barrel(d, 760 + col_ * 70, 880 - row * 66, 0.9, (200, 140, 10))
        if full:
            paste_c(img, tsp("86,7 MLN T", 96, (190, 130, 0)), 1145, 230)
        else:
            counter(img, 1145, 230, lt, ton, 0, 86.7, lambda q: f"{q:.1f}".replace('.', ',') + " MLN T", 96, (190, 130, 0), 2.2)
        flag_wave(img, 'KZ', 1560, 230, 170, t)
    ton2 = a.get('uz_on', 2.0)
    if lt > ton2:
        k = back((lt - ton2) / 0.4)
        barrel(d, 330, 860, 0.66 * k + 0.01, UZC)
        if k > 0.9:
            paste_c(img, tsp("0,66 MLN T", 70, (20, 90, 130), WHITE, ANTON, sw=6), 330, 700)
            flag_wave(img, 'UZ', 330, 590, 160, t)
    paste_c(img, tsp("1 bochka = 1 mln t", 34, INK, WHITE, FB, sw=3), 330, 230)
    src_line(img, "Manba: forbes.kz, inform.kz (Qozog'iston); kursiv.uz/stat.uz, spot.uz (O'zbekiston)", 960)
    if a.get('stamp'):
        return stamp(img, a['stamp'], W * 0.24, H * 0.36, lt, a.get('st', 3.5), 130)
    return 0


def pie_people(img, d, cx, cy, R, n_people, col, val, t, k):
    d.ellipse([cx - R * k, cy - R * k, cx + R * k, cy + R * k], fill=col + (255,), outline=INK + (255,), width=6)
    if k > 0.95:
        for i in range(n_people):                     # slice lines
            ang = i * 2 * math.pi / n_people
            d.line([(cx, cy), (cx + math.cos(ang) * R, cy + math.sin(ang) * R)], fill=INK, width=2)
        for i in range(n_people):                     # people around
            ang = i * 2 * math.pi / n_people + t * 0.1
            person(d, cx + math.cos(ang) * (R + 40), cy + math.sin(ang) * (R + 40) + 14, 0.9, col)


def sc_percap(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (246, 240, 230), (232, 240, 248)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "PIROG VA UNI BO'LADIGANLAR", W / 2, 96, 80, lt, 0.0, INK, WHITE)
    rows = [(0, 'KZ', 306, 20, (200, 140, 10), KZC, 1400, "306 MLRD $ ÷ 20,6 MLN", "≈15 000 $"),
            (1, 'UZ', 169, 39, (20, 90, 130), UZC, 520, "169 MLRD $ ÷ 39,5 MLN", "4 373 $")]
    for i, code, gdp, ppl, tcol, col, cx, l1, l2 in rows:
        ton = 0.3 + i * a.get('gap', 1.2)
        if lt < ton: continue
        k = back((lt - ton) / 0.4)
        R = 210 * math.sqrt(gdp / 306)
        pie_people(img, d, cx, 450, R, 20 if code == 'KZ' else 39, col, gdp, t, k)
        if k > 0.9:
            paste_c(img, tsp(l1, 44, INK, WHITE, ANTON, sw=5), cx, 745)
            pop(img, l2 + " / KISHI", cx, 830, 70, lt, ton + 0.8, tcol, WHITE)
    src_line(img, "Manba: stat.gov.kz/zakon.kz, IMF (Qozog'iston); stat.uz/spot.uz, kun.uz (O'zbekiston) — 2025", 905)
    return 0


def truck_icon(d, x, y, s, col, flip=False):
    sg = -1 if flip else 1
    d.rounded_rectangle([x - 40 * s, y - 26 * s, x + 16 * s, y], radius=4, fill=col, outline=INK, width=2)
    d.rounded_rectangle([x + 16 * s if not flip else x - 60 * s, y - 20 * s, x + 36 * s if not flip else x - 40 * s, y], radius=4, fill=(236, 236, 240), outline=INK, width=2)
    for wx in (x - 28 * s, x + 4 * s):
        d.ellipse([wx - 6 * s, y - 4 * s, wx + 6 * s, y + 8 * s], fill=(60, 64, 84))


def sc_trade(img, t, lt, dur, a):
    view = (55, 37, 82, 49, 80, 140, 1840, 1000)
    img.alpha_composite(map_layer(view))
    d = ImageDraw.Draw(img, 'RGBA')
    P = proj(view)
    tash, shym, alma = P(69.24, 41.3), P(69.6, 42.32), P(76.9, 43.24)
    nuk, aktau = P(59.6, 42.46), P(51.2, 43.65)
    for (ax, ay), (bx, by) in [(tash, shym), (tash, alma), (nuk, P(60.5, 44.5))]:
        d.line([(ax, ay), (bx, by)], fill=(120, 120, 140, 200), width=8)
    for i in range(14):                                         # trucks flowing both ways
        p = ((t * 0.12) + i / 14) % 1
        (ax, ay), (bx, by) = [(tash, alma), (tash, shym)][i % 2]
        if i % 3 == 0: p = 1 - p
        x, y = lerp(ax, bx, p), lerp(ay, by, p)
        truck_icon(d, x, y, 1.7, [(230, 120, 90), (90, 150, 220), (120, 180, 120)][i % 3])
    for (x, y), nm in [(tash, "TOSHKENT"), (alma, "OLMAOTA"), (shym, "CHIMKENT")]:
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=RED, outline=INK, width=3)
        paste_c(img, tsp(nm, 40, INK, WHITE, ANTON, sw=4), x, y + 42)
    d.rounded_rectangle([560, 60, 1360, 300], radius=30, fill=(255, 255, 255, 230), outline=INK, width=6)
    paste_c(img, tsp("O'ZARO SAVDO, 2025", 54, INK, WHITE, ANTON, sw=5), 960, 110)
    counter(img, 960, 210, lt, 0.4, 0, a.get('v', 5.0), lambda q: "≈" + f"{q:.1f}".replace('.', ',') + " MLRD $", 104, GREEN, 1.6)
    if a.get('goal'):
        pop(img, "MAQSAD: 10 MLRD $", 960, 360, 80, lt, a.get('goal_t', 2.0), RED, WHITE)
    src_line(img, "Manba: gov.uz (4,97 mlrd $), kapital.kz (4,7 mlrd $); maqsad 10 mlrd $ — daryo.uz, kapital.kz", 1040)
    return 0


ROWS = [("YER (KM²)", "449 000", "2 724 900", 1), ("AHOLI", "39,5 MLN", "20,6 MLN", 0), ("TUG'ILISH (2025)", "879,6 MING", "≈335 MING", 0),
        ("XOM NEFT (2025)", "0,66 MLN T", "86,7 MLN T", 1), ("YaIM (2025)", "169 MLRD $", "306 MLRD $", 1),
        ("1 KISHIGA YaIM", "4 373 $", "≈15 000 $", 1), ("O'RTACHA OYLIK", "≈600 $", "≈1 000 $", 1), ("O'ZARO SAVDO", "≈5 MLRD $", "≈5 MLRD $", 2)]


def sc_table(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (240, 244, 250), (250, 244, 232)))
    d = ImageDraw.Draw(img, 'RGBA')
    flag_wave(img, 'UZ', 560, 115, 150, t); flag_wave(img, 'KZ', 1360, 115, 150, t)
    paste_c(img, tsp("8 TA RAQAM", 66, RED, WHITE, ANTON, sw=6), 960, 112)
    tons = a.get('tons') or [0.4 + i * 0.9 for i in range(8)]
    for i, (lab, u, k_, win) in enumerate(ROWS):
        if lt < tons[i]: continue
        p = eout((lt - tons[i]) / 0.3)
        y = 222 + i * 96
        x0 = 140 - (1 - p) * 300
        d.rounded_rectangle([x0, y - 42, x0 + 1640, y + 42], radius=20, fill=(255, 255, 255, 235), outline=INK, width=4)
        if win == 0: d.rounded_rectangle([x0 + 4, y - 38, x0 + 520, y + 38], radius=18, fill=UZC_L + (255,))
        if win == 1: d.rounded_rectangle([x0 + 1120, y - 38, x0 + 1636, y + 38], radius=18, fill=KZC_L + (255,))
        paste_c(img, tsp(u, 52, (20, 90, 130), WHITE, ANTON, sw=5), x0 + 260, y)
        paste_c(img, tsp(lab, 46, INK, WHITE, ANTON, sw=4), x0 + 820, y)
        paste_c(img, tsp(k_, 52, (170, 110, 0), WHITE, ANTON, sw=5), x0 + 1380, y)
    return 0


def sc_question2(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.3, (255, 226, 120), (255, 206, 80)))
    akmal(img, 420, 1300, 1.2, 'happy' if (lt % 4) < 2 else 'think', M.TLG.mouth(t) if M.TLG else 0, 'point', t)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([860, 200, 1840, 840], radius=40, fill=(255, 255, 255, 235), outline=INK, width=7)
    pop(img, "IZOHDA YOZING:", 1350, 280, 80, lt, 0.1, RED, WHITE)
    for i, o in enumerate(["QAYSI RAQAM HAYRON QOLDIRDI?", "QOZOG'ISTONDA BO'LGANMISIZ?", "U YERDA ISHLAGANMISIZ?"]):
        pop(img, o, 1350, 420 + i * 120, 60, lt, 0.5 + i * 0.6, INK, WHITE, maxw=920)
    return 0


def sc_future2(img, t, lt, dur, a):
    img.alpha_composite(pastel_bg(t, (226, 240, 250), (240, 232, 250)))
    d = ImageDraw.Draw(img, 'RGBA')
    pop(img, "10 YILDAN KEYIN?", W / 2, 110, 130, lt, 0.0, RED, WHITE)
    items = [("UZ", "YOSH ODAM KO'P", "YaIM 2025: +7,7%", UZC, "↑"), ("KZ", "NEFT BOYLIGI", "NARX DUNYO BOZORIDA", KZC, "↕")]
    for i, (code, nm, sub, col, ar) in enumerate(items):
        ton = 0.5 + i * 1.4
        if lt < ton: continue
        k = back((lt - ton) / 0.35)
        cx = W * (0.3 + i * 0.4)
        d.rounded_rectangle([cx - 340 * k, 260, cx + 340 * k, 840], radius=34, fill=col, outline=INK, width=7)
        if k > 0.8:
            flag_wave(img, code, cx, 360, 200, t)
            paste_c(img, tsp(ar, 140, WHITE, INK, FB, sw=6), cx, 530 + math.sin(t * 4 + i) * 12)
            paste_c(img, tsp(nm, 64, WHITE, INK, ANTON, sw=6), cx, 680)
            paste_c(img, tsp(sub, 42, INK, WHITE, FB, sw=5), cx, 770)
    src_line(img, "YaIM o'sishi 2025: stat.uz, fergana.agency (+7,7%)", 905)
    return 0


def sc_endscreen2(img, t, lt, dur, a):
    img.alpha_composite(sunburst(lt * 0.25, (60, 70, 120), (80, 92, 150)))
    akmal(img, 330, 1200, 1.0, 'happy', 0, 'wave', t)
    pop(img, "KEYINGI VIDEO:", W / 2 + 200, 180, 80, lt, 0.1, YEL)
    d = ImageDraw.Draw(img, 'RGBA')
    k = back((lt - 0.5) / 0.4)
    if lt > 0.5:
        d.rounded_rectangle([W / 2 + 200 - 560 * k, 280, W / 2 + 200 + 560 * k, 280 + 400 * k], radius=30, fill=(10, 10, 20, 210), outline=YEL, width=6)
        if k > 0.9:
            paste_c(img, tsp("O'ZBEKISTON VA TURKIYA", 66, WHITE), W / 2 + 200, 390)
            paste_c(img, tsp("8 TA RAQAMDA", 80, YEL), W / 2 + 200, 500)
            paste_c(img, tsp("kanalda — ko'ring!", 46, WHITE, fpath=FB, sw=4), W / 2 + 200, 600)
    pop(img, "OBUNA BO'LING!", W / 2 + 200, 860, 90, lt, 1.2, RED, WHITE)
    return 0


SCENES = dict(M.SCENES)
SCENES.update({k[3:]: v for k, v in list(globals().items()) if k.startswith('sc_')})


# ------------------------------------------------------------------ frame (same camera/flash/plate logic as the iqtisod renderer)
def frame_at(t, TL):
    s = TL.shot_at(t)
    lt = t - s['t0'] + s.get('lt0', 0.0)
    dur = s.get('dur0', s['t1'] - s['t0'])
    slt = t - s['t0']; sdur = s['t1'] - s['t0']
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if s['kind'] == 'host':
        shake = M.host(img, t, lt, dur, s['a'], TL)
    else:
        shake = SCENES[s['kind']](img, t, lt, dur, s['a']) or 0
    if slt < 0.12 and s.get('flash', True) and s['t0'] > 0.05:
        img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - slt / 0.12) * 0.85))))
    frame = np.asarray(img.convert('RGB'))
    dz, dfoc = ((1.0, 1.07), (W / 2, H / 2)) if s['kind'] == 'host' else ((1.0, 1.04), (W / 2, H * 0.55))
    z0, z1 = s.get('z', dz)
    z = lerp(z0, z1, ease(slt / max(sdur, 0.1)))
    fx, fy = s.get('focus', dfoc)
    fx += s.get('pan', 0) * ease(slt / max(sdur, 0.1))
    dx = math.sin(t * 90) * shake; dy = math.cos(t * 70) * shake
    if abs(z - 1) > 1e-3 or shake:
        Mt = np.float32([[z, 0, (1 - z) * fx + dx], [0, z, (1 - z) * fy + dy]])
        frame = cv2.warpAffine(frame, Mt, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img2 = Image.fromarray(frame).convert('RGBA')
    if s['kind'] in ('host', 'city') and s['a'].get('sign'):
        plate(img2, s['a']['sign'], W / 2, 96, lt, 0.1, s['a'].get('ssize', 66))
    chapter_tag(img2, t, TL)
    subtitle(img2, t, TL)
    return np.asarray(img2.convert('RGB'))


def render_range(args):
    work, i0, i1, idx = args
    TL = Timeline(os.path.join(work, 'timeline.json'))
    M.TLG = TL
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
        M.TLG = TL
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
