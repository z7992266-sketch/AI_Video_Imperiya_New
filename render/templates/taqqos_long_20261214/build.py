# Taqqos long 2026-12-14 — "O'zbekiston va Turkiya: 8 ta raqamda". Own PIL motion graphics only (flags drawn, no photos/logos).
# usage: python3 build.py info | audio | still t1,t2 | render i n
import json, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import script
W, H, FPS = 1920, 1080, 30
FD = '/usr/share/fonts/opentype/inter/'
BLK = FD + 'InterDisplay-Black.otf'; XB = FD + 'InterDisplay-ExtraBold.otf'; BD = FD + 'Inter-Bold.otf'; SB = FD + 'Inter-SemiBold.otf'
YEL = (255, 213, 79); WH = (246, 248, 252); GR = (165, 170, 200); BLACK = (0, 0, 0)
TRC = (227, 10, 23); UZB = (0, 153, 181); UZG = (30, 181, 58)
BG0 = (8, 6, 26); BG1 = (34, 22, 78)
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(4, int(s)))
    return _fc[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, t0, d=0.5): return cl((t - t0) / d)

# ---------------- timeline from voice word timings ----------------
WORDS = json.load(open(os.path.join(D, 'words.json')))
CH = {c: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                               os.path.join(D, 'a', 'c%d.mp3' % c)], capture_output=True, text=True).stdout) for c in range(1, 7)}
GAP = 0.6; TAIL = 8.0
OFF = {}; _t = 0.0
for c in range(1, 7): OFF[c] = _t; _t += CH[c] + (GAP if c < 6 else 0)
TOTAL = _t + TAIL
SEG = {}  # key -> (chunk, first word index, n words)
_idx = {}
for c, k, s in script.SEGS:
    i0 = _idx.get(c, 0); n = len(s.split()); SEG[k] = (c, i0, n); _idx[c] = i0 + n
ALLW = []  # (abs start, abs end, text, key)
for c, k, s in script.SEGS:
    cc, i0, n = SEG[k]
    for j in range(n):
        w = WORDS[str(c)][i0 + j]; ALLW.append((OFF[c] + w[1], OFF[c] + w[2], w[0], k))
def ws(k, i=0):
    c, i0, n = SEG[k]; return OFF[c] + WORDS[str(c)][i0 + min(i, n - 1)][1]
def we(k, i=-1):
    c, i0, n = SEG[k]; i = n - 1 if i < 0 else i; return OFF[c] + WORDS[str(c)][i0 + i][2]
def wf(k, sub, nth=0):
    c, i0, n = SEG[k]; m = 0
    for j in range(n):
        if sub.lower() in WORDS[str(c)][i0 + j][0].lower():
            if m == nth: return OFF[c] + WORDS[str(c)][i0 + j][1]
            m += 1
    raise KeyError((k, sub))
KEYS = [k for c, k, s in script.SEGS]
SCENES = []
for i, k in enumerate(KEYS):
    s = 0.0 if i == 0 else ws(k) - 0.12
    e = TOTAL if i + 1 == len(KEYS) else ws(KEYS[i + 1]) - 0.12
    SCENES.append([s, e, k])

# score timeline: (abs time, tr, uz)
SCORE = [(0, 0, 0)]
for k, sc_ in (('t1s', (1, 0)), ('t2s', (2, 0)), ('t3s', (3, 0)), ('t4s', (4, 0)), ('t5s', (5, 0)), ('t6s', (5, 1)), ('t7s', (5, 2)), ('t8s', (5, 3))):
    SCORE.append((wf(k, 'isob') + 0.35, sc_[0], sc_[1]))
PT = {int(k[1]): wf(k, 'chko') for k in ('t1s','t2s','t3s','t4s','t5s','t6s','t7s','t8s')}
def score_at(t):
    s = SCORE[0]
    for x in SCORE:
        if t >= x[0]: s = x
    return s

# ---------------- background ----------------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx / W - 0.5) * 1.4) ** 2 + ((_yy / H - 0.45) * 1.2) ** 2).clip(0, 1)[..., None]
BASE = (np.array(BG1, np.float32) * (1 - _r) + np.array(BG0, np.float32) * _r)
GL = np.exp(-(((_xx - W * 0.12) / (W * 0.33)) ** 2 + ((_yy - H * 0.5) / (H * 0.7)) ** 2))[..., None] * np.array(TRC, np.float32) * 0.5
GRR = np.exp(-(((_xx - W * 0.88) / (W * 0.33)) ** 2 + ((_yy - H * 0.5) / (H * 0.7)) ** 2))[..., None] * np.array(UZB, np.float32) * 0.55
del _yy, _xx, _r
_dots = Image.new('RGBA', (W + 120, H + 120), (0, 0, 0, 0)); _dd = ImageDraw.Draw(_dots)
for y in range(0, H + 120, 40):
    for x in range(0, W + 120, 40):
        rr = 2.2 if (x // 40 + y // 40) % 3 else 3.2
        _dd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(160, 150, 255, 38))
def background(t, k):
    a = 0.75 + 0.25 * math.sin(t * 0.5); b = 0.75 + 0.25 * math.sin(t * 0.5 + 2.2)
    arr = BASE + GL * a + GRR * b
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
    ox = int((t * 14) % 40); oy = int((t * 9) % 40)
    im.alpha_composite(_dots.crop((ox, oy, ox + W, oy + H)))
    return im

# ---------------- helpers ----------------
def T(d, xy, s, f, fill=WH, anchor='mm', alpha=255, stroke=0, sc=(0, 0, 0), sh=3):
    if alpha <= 0: return
    fl = fill + (int(alpha),)
    if stroke:
        d.text(xy, s, font=f, fill=fl, anchor=anchor, stroke_width=stroke, stroke_fill=sc + (int(alpha),))
    else:
        if sh: d.text((xy[0] + sh, xy[1] + sh), s, font=f, fill=(0, 0, 0, int(alpha * 0.55)), anchor=anchor)
        d.text(xy, s, font=f, fill=fl, anchor=anchor)
def pill(d, xy, s, f, bg=YEL, fg=BG0, anchor='mm', pad=22, alpha=255, r=16):
    if alpha <= 0: return
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    d.rounded_rectangle((bb[0] - pad, bb[1] - pad * 0.62, bb[2] + pad, bb[3] + pad * 0.62), r, fill=bg + (int(alpha),))
    d.text(xy, s, font=f, fill=fg + (int(alpha),), anchor=anchor)
def panel(d, box, col=(14, 12, 40), a=215, r=26, outline=None, ow=4):
    if a <= 0: return
    d.rounded_rectangle(box, r, fill=col + (int(a),), outline=(outline + (int(min(255, a * 1.2)),)) if outline else None, width=ow if outline else 0)
def star(d, cx, cy, r, col, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        an = math.radians(rot + i * 36); pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
    d.polygon(pts, fill=col)
def flag(im, code, cx, cy, w, alpha=1.0, t=0.0):
    """draw flag centred at cx,cy with width w on image im (RGBA), with a gentle wave"""
    if alpha <= 0.02 or w < 8: return
    h = int(w * 2 / 3); w = int(w)
    f = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    if code == 'TR':
        d.rectangle((0, 0, w, h), fill=TRC + (255,))
        R = h * 0.25; c1 = (w * 0.333, h / 2)
        d.ellipse((c1[0] - R, c1[1] - R, c1[0] + R, c1[1] + R), fill=(255, 255, 255, 255))
        R2 = h * 0.2; c2 = (c1[0] + h * 0.0625, h / 2)
        d.ellipse((c2[0] - R2, c2[1] - R2, c2[0] + R2, c2[1] + R2), fill=TRC + (255,))
        star(d, c1[0] + h * 0.33, h / 2, h * 0.125, (255, 255, 255, 255), rot=180)
    else:
        s = h / 3
        d.rectangle((0, 0, w, s), fill=UZB + (255,)); d.rectangle((0, s, w, 2 * s), fill=(255, 255, 255, 255))
        d.rectangle((0, 2 * s, w, h), fill=UZG + (255,))
        lw = max(1, int(h * 0.02)); d.rectangle((0, s - lw, w, s + lw), fill=(206, 17, 38, 255)); d.rectangle((0, 2 * s - lw, w, 2 * s + lw), fill=(206, 17, 38, 255))
        R = s * 0.36; c = (w * 0.12, s * 0.5)
        d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(255, 255, 255, 255))
        d.ellipse((c[0] - R + R * 0.35, c[1] - R * 0.92, c[0] + R + R * 0.35, c[1] + R * 0.92), fill=UZB + (255,))
        sr = s * 0.06; x0 = w * 0.2; dx = s * 0.17
        for row, n in enumerate((3, 4, 5)):
            for j in range(n):
                xx = x0 + (5 - n + j) * dx; yy = s * 0.22 + row * s * 0.27
                star(d, xx, yy, sr, (255, 255, 255, 255))
    # wave: shift columns vertically
    arr = np.array(f); out = np.zeros_like(arr)
    for x in range(0, w, 4):
        dy = int(h * 0.025 * math.sin(x / w * 2 * math.pi * 1.2 - t * 3))
        out[max(0, dy):h + min(0, dy), x:x + 4] = arr[max(0, -dy):h - max(0, dy), x:x + 4]
    f = Image.fromarray(out)
    if alpha < 1: f.putalpha(Image.fromarray((np.array(f)[..., 3] * alpha).astype(np.uint8)))
    sh = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((8, 8, w + 8, h + 8), 10, fill=(0, 0, 0, int(110 * alpha)))
    im.alpha_composite(sh, (int(cx - w / 2) + 4, int(cy - h / 2) + 4))
    im.alpha_composite(f, (int(cx - w / 2), int(cy - h / 2)))
def person(d, cx, cy, s, col, a=255):
    d.ellipse((cx - s * 0.32, cy - s, cx + s * 0.32, cy - s * 0.36), fill=col + (int(a),))
    d.rounded_rectangle((cx - s * 0.5, cy - s * 0.28, cx + s * 0.5, cy + s * 0.75), int(s * 0.3), fill=col + (int(a),))
def plane(d, cx, cy, s, col, a=255, ang=0):
    pts = [(1.0, 0), (0.55, 0.08), (0.1, 0.62), (-0.05, 0.62), (0.18, 0.08), (-0.55, 0.08), (-0.75, 0.32), (-0.85, 0.32),
           (-0.72, 0), (-0.85, -0.32), (-0.75, -0.32), (-0.55, -0.08), (0.18, -0.08), (-0.05, -0.62), (0.1, -0.62), (0.55, -0.08)]
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca)) for x, y in pts], fill=col + (int(a),))
def source(d, s, alpha=210):
    T(d, (36, H - 40), 'Manba: ' + s, font(SB, 25), fill=(205, 208, 228), anchor='lm', alpha=alpha, sh=2)
def fmt(v, dec=0):
    s = ('{:,.%df}' % dec).format(v).replace(',', ' ').replace('.', ',')
    return s
NAMES = {'TR': 'TURKIYA', 'UZ': "O'ZBEKISTON"}
COL = {'TR': TRC, 'UZ': UZB}

# ---------------- metric definitions (left = Turkiya, right = O'zbekiston) ----------------
M = {
 1: dict(title='MAYDON', tr=783562, uz=448978, dec=0, unit='km²', win='TR', key='t1a', trw=('t1a', 'Turkiyaniki'), uzw=('t1a', "O'zbekiston"),
         punch=('TURKIYA ~75% KATTA', ('t1a', 'yetmish')), src='Britannica; CIA World Factbook'),
 2: dict(title='AHOLI', tr=86.09, uz=39.54, dec=1, unit='mln', win='TR', key='t2a', trw=('t2a', 'Turkiyada'), uzw=('t2a', "O'zbekistonda"),
         trsub='31.12.2025', uzsub='01.10.2026', punch=None, src="TÜİK (31.12.2025: 86 092 168); stat.uz (01.10.2026: 39 535 225)"),
 3: dict(title='ENG KATTA SHAHAR', tr=15.75, uz=3.28, dec=2, unit='mln', win='TR', key='t3a', trw=('t3a', 'Istanbulda'), uzw=('t3a', 'Toshkentda'),
         trn='ISTANBUL', uzn='TOSHKENT', punch=('~5 BARAVAR KO\'P', ('t3a', 'besh')), src='TÜİK 2025 (15 754 053); stat.uz 01.10.2026 (3 278 512)'),
 4: dict(title='XORIJLIK SAYYOHLAR, 2025', tr=52.8, uz=11.7, dec=1, unit='mln', win='TR', key='t4a', trw=('t4a', 'Turkiyaga'), uzw=('t4b', "O'zbekistonga"),
         punch=None, src="Turkiya Madaniyat va turizm vazirligi (Daily Sabah); stat.uz, kun.uz 20.01.2026"),
 5: dict(title="YaIM HAR BIR KISHIGA, 2025", tr=18103, uz=4373, dec=0, unit='$', win='TR', key='t5a', trw=('t5a', 'Turkiyada'), uzw=('t5a', "O'zbekistonda"),
         punch=('~4 BARAVAR FARQ', ('t5b', 'qariyb')), src="TÜİK 31.08.2026 (dunya.com); Statistika qo'mitasi (spot.uz 13.11.2026)"),
 6: dict(title="IQTISODIY O'SISH, 2025", tr=3.7, uz=7.8, dec=1, unit='%', win='UZ', key='t6a', trw=('t6a', 'Turkiya'), uzw=('t6a', "O'zbekiston"),
         punch=("2 BARAVARDAN TEZROQ", ('t6b', 'ikki')), src="Statistika qo'mitasi (spot.uz 13.11.2026); TÜİK (dunya.com 31.08.2026)"),
 7: dict(title='YILLIK INFLYATSIYA, NOYABR 2026', tr=30.08, uz=7.0, dec=2, unit='%', win='UZ', key='t7a', trw=('t7a', 'Turkiyada'), uzw=('t7a', "O'zbekistonda"),
         lower=True, punch=None, src="TÜİK / TCMB 04.12.2026 (30,08%); Statistika qo'mitasi / spot.uz 07.12.2026 (7%)"),
 8: dict(title="TUG'ILGAN CHAQALOQLAR, 2025", tr=895374, uz=880000, dec=0, unit='', win='UZ', key='t8a', trw=('t8a', 'Turkiyada'), uzw=('t8a', "O'zbekistonda"),
         uzpre='~', punch=None, src="TÜİK 21.05.2026 (895 374); stat.uz / anhor.uz (879,6–884,5 ming)"),
}
def cnt(m, side, t):
    """counting text for side at abs time t"""
    k, w = m[side + 'w']; t0 = wf(k, w)
    p = eout(ramp(t, t0, 1.1)); v = m[side] * p
    if p <= 0: return None, 0
    s = fmt(v, m['dec']); pre = m.get(side + 'pre', '') if p >= 1 else ''
    u = m['unit']
    return (pre + s + (' ' + u if u and u != '%' and u != '$' else ('%' if u == '%' else (' $' if u == '$' else '')))), p

def duel(im, d, m, n, t, lt):
    """main 2-column comparison layout"""
    T(d, (W // 2, 200), m['title'], font(BLK, 74), fill=YEL, stroke=5)
    for side, x in (('tr', 480), ('uz', W - 480)):
        code = side.upper(); col = COL[code]
        a = eout(ramp(lt, 0.0, 0.5))
        panel(d, (x - 400, 270, x + 400, 860), col=(14, 12, 40), a=200 * a, outline=col)
        nm = m.get(side + 'n', NAMES[code])
        T(d, (x, 520), nm, font(XB, 52), alpha=255 * a)
        txt, p = cnt(m, side, t)
        if txt:
            win = (m['win'] == code) and n != 8 and t >= max(wf(*m['trw']), wf(*m['uzw'])) + 1.2
            T(d, (x, 650), txt, font(BLK, 92 if len(txt) < 11 else 76), fill=YEL if win else WH, stroke=4)
            if m.get(side + 'sub'): T(d, (x, 730), m[side + 'sub'] + ' holatiga', font(SB, 34), fill=GR, sh=0)
            # bar
            mx = max(m['tr'], m['uz']); bw = int(640 * (m[side] / mx) * eout(p))
            d.rounded_rectangle((x - 320, 790, x - 320 + max(bw, 6), 820), 12, fill=col + (255,))
    for side, x in (('tr', 480), ('uz', W - 480)):
        flag(im, side.upper(), x, 385, 230, alpha=eout(ramp(lt, 0.0, 0.5)), t=t)
    s = back(ramp(lt, 0.15, 0.5))
    if s > 0.03: T(d, (W // 2, 560), 'VS', font(BLK, 110 * s), fill=YEL, stroke=6)
    if m.get('punch'):
        txt, (k, w) = m['punch']; b = back(ramp(t, wf(k, w), 0.45))
        if b > 0.03: pill(d, (W // 2, 910), txt, font(BLK, 56 * b), alpha=255 * min(1, b * 2))
    source(d, m['src'])

def title_card(im, d, n, name, lt, sub=None):
    s = back(ramp(lt, 0.0, 0.55))
    if s > 0.03:
        T(d, (W // 2, 360), '%d / 8' % n, font(BLK, 150 * s), fill=YEL, stroke=7)
    a = eout(ramp(lt, 0.3, 0.5))
    T(d, (W // 2 - int(60 * (1 - a)), 540), name, font(BLK, 120), alpha=255 * a, stroke=6)
    w = int(900 * eout(ramp(lt, 0.5, 0.7)))
    if w:
        d.rectangle((W // 2 - w // 2, 630, W // 2, 642), fill=TRC + (255,)); d.rectangle((W // 2, 630, W // 2 + w // 2, 642), fill=UZB + (255,))
    flag(im, 'TR', 330, 540, 240, alpha=a, t=lt); flag(im, 'UZ', W - 330, 540, 240, alpha=a, t=lt)
    if sub: pill(d, (W // 2, 760), sub, font(XB, 52), bg=(0, 0, 0), fg=WH, alpha=255 * ramp(lt, 0.9, 0.4))

def question(im, d, txt, lt, n=None):
    s = back(ramp(lt, 0.0, 0.5))
    if s > 0.03: T(d, (W // 2, 330), '?', font(BLK, 300 * s), fill=YEL, stroke=8)
    a = eout(ramp(lt, 0.2, 0.5))
    lines = txt.split('\n')
    for i, ln in enumerate(lines): T(d, (W // 2, 580 + i * 92), ln, font(BLK, 76), alpha=255 * a, stroke=5)
    # countdown ring (pause feel)
    p = cl(lt / 2.2); r = 46
    d.arc((W // 2 - r, 820 - r, W // 2 + r, 820 + r), -90, -90 + 360 * p, fill=YEL + (255,), width=10)

def score_card(im, d, t, lt, tr, uz, who, extra=None, n=0):
    """big scoreboard update: who gets point"""
    a = eout(ramp(lt, 0.0, 0.45))
    panel(d, (W // 2 - 800, 330, W // 2 + 800, 610), a=225 * a, r=34)
    flag(im, 'TR', W // 2 - 680, 470, 170, alpha=a, t=t); flag(im, 'UZ', W // 2 + 680, 470, 170, alpha=a, t=t)
    T(d, (W // 2 - 575, 470), 'TURKIYA', font(XB, 50), anchor='lm', alpha=255 * a)
    T(d, (W // 2 + 575, 470), "O'ZBEKISTON", font(XB, 50), anchor='rm', alpha=255 * a)
    st = score_at(t); fl = max(0., 1 - abs(t - st[0]) * 2.5) if st[0] > 0 else 0
    fc = tuple(int(YEL[i] * (1 - fl) + 255 * fl) for i in range(3))
    d.rounded_rectangle((W // 2 - 150, 395, W // 2 + 150, 545), 20, fill=fc + (int(255 * a),))
    T(d, (W // 2, 472), '%d : %d' % (st[1], st[2]), font(BLK, 104), fill=BG0, alpha=255 * a, sh=0)
    b = back(ramp(t, PT.get(n, 0), 0.5))
    if b > 0.03:
        pill(d, (W // 2, 230), '+1  ' + NAMES[who], font(BLK, 64 * b), bg=COL[who], fg=WH, alpha=255 * min(1, b * 2))
    if extra:
        txt, t0 = extra; c = ramp(t, t0, 0.4)
        pill(d, (W // 2, 760), txt, font(BLK, 54), bg=(0, 0, 0), fg=YEL, alpha=255 * c)

def hud(im, d, t):
    """persistent mini scoreboard + chip"""
    st = score_at(t)
    x0, x1, y0, y1 = W // 2 - 330, W // 2 + 330, 22, 104
    panel(d, (x0, y0, x1, y1), a=200, r=20)
    flag(im, 'TR', x0 + 60, 63, 78, t=t); flag(im, 'UZ', x1 - 60, 63, 78, t=t)
    T(d, (x0 + 112, 63), 'TUR', font(BLK, 38), anchor='lm', sh=0)
    T(d, (x1 - 112, 63), "O'ZB", font(BLK, 38), anchor='rm', sh=0)
    fl = max(0., 1 - abs(t - st[0]) * 2) if st[0] > 0 else 0
    fc = tuple(int(YEL[i] * (1 - fl) + 255 * fl) for i in range(3))
    d.rounded_rectangle((W // 2 - 62, 32, W // 2 + 62, 94), 12, fill=fc + (255,))
    T(d, (W // 2, 63), '%d : %d' % (st[1], st[2]), font(BLK, 44), fill=BG0, sh=0)

# ---------------- captions ----------------
PHR = []  # list of lists of word idx
cur = []
for i, w in enumerate(ALLW):
    if cur and (w[3] != ALLW[cur[-1]][3]): PHR.append(cur); cur = []
    cur.append(i)
    if len(cur) >= 6 or w[2][-1] in '.!?:,' and len(cur) >= 3 or w[2][-1] in '.!?':
        PHR.append(cur); cur = []
if cur: PHR.append(cur)
def captions(d, t):
    ph = None
    for p in PHR:
        a, b = ALLW[p[0]][0] - 0.05, ALLW[p[-1]][1] + 0.25
        if a <= t < b: ph = p; break
    if not ph: return
    f = font(XB, 44)
    words = [ALLW[i][2] for i in ph]
    widths = [d.textlength(w + ' ', font=f) for w in words]; tw = sum(widths)
    x = W // 2 - tw / 2; y = 988
    d.rounded_rectangle((x - 22, y - 34, x + tw + 6, y + 34), 14, fill=(0, 0, 0, 165))
    for i, w, wd in zip(ph, words, widths):
        on = ALLW[i][0] - 0.03 <= t < max(ALLW[i][1], ALLW[i][0] + 0.12)
        d.text((x, y), w, font=f, fill=(YEL if on else WH) + (255,), anchor='lm')
        x += wd

# ---------------- scenes ----------------
def sc(k, t, lt, dur, im, d):
    # ---- intro
    if k == 'hook':
        pulse = 1 + 0.025 * math.sin(t * 6)
        # moving planes (visual from frame 0)
        for i in range(7):
            ph = (t * (0.18 + 0.03 * i) + i * 0.17) % 1.0
            x = -150 + (W + 300) * ph; y = 150 + i * 120 + 30 * math.sin(t + i)
            plane(d, x, y, 46 + 6 * (i % 3), (255, 255, 255), a=70 + 20 * (i % 3), ang=-0.08)
        T(d, (W // 2, 290), 'TURKIYAGA YILIGA', font(BLK, 128 * pulse), fill=YEL, stroke=9)
        T(d, (W // 2, 450), '52 MLN SAYYOH!', font(BLK, 150 * pulse), fill=YEL, stroke=10)
        v = 20e6 + 32.8e6 * eout(ramp(t, 0.0, 3.0))
        pill(d, (W // 2, 640), (fmt(v, 0) + ' XORIJLIK SAYYOH') if v < 52.79e6 else '52 800 000 XORIJLIK SAYYOH (2025)', font(BLK, 64), bg=(0, 0, 0), fg=WH)
        flag(im, 'TR', W // 2, 830, 230, t=t)
        return
    if k == 'h2':
        T(d, (W // 2, 200), "BUTUN O'ZBEKISTON AHOLISIDAN KO'P!", font(BLK, 76), fill=YEL, stroke=5)
        for i, (lab, v, col, code) in enumerate((("Turkiyaga kelgan sayyohlar (2025)", 52.8, TRC, 'TR'), ("O'zbekiston aholisi (2026)", 39.5, UZB, 'UZ'))):
            y = 430 + i * 220; a = eout(ramp(lt, 0.1 + i * 0.35, 0.6))
            flag(im, code, 300, y, 160, alpha=a, t=t)
            T(d, (420, y - 55), lab, font(XB, 44), anchor='lm', alpha=255 * a)
            bw = int(1100 * v / 52.8 * a)
            d.rounded_rectangle((420, y - 10, 420 + bw, y + 50), 14, fill=col + (255,))
            T(d, (440 + bw, y + 20), fmt(v * a, 1) + ' mln', font(BLK, 52), anchor='lm', alpha=255 * a)
        source(d, 'Turkiya Madaniyat va turizm vazirligi 2025; stat.uz 01.10.2026'); return
    if k == 'teaser':
        a = eout(ramp(lt, 0, 0.5))
        flag(im, 'TR', 520, 430, 420, alpha=a, t=t); flag(im, 'UZ', W - 520, 430, 420, alpha=a, t=t)
        T(d, (520, 650), '86,1 mln', font(BLK, 90), stroke=5, alpha=255 * a); T(d, (W - 520, 650), '39,5 mln', font(BLK, 90), stroke=5, alpha=255 * a)
        T(d, (520, 730), 'aholi', font(SB, 40), fill=GR, sh=0, alpha=255 * a); T(d, (W - 520, 730), 'aholi', font(SB, 40), fill=GR, sh=0, alpha=255 * a)
        s = back(ramp(lt, 0.2, 0.5))
        if s > 0.03: T(d, (W // 2, 440), 'VS', font(BLK, 130 * s), fill=YEL, stroke=7)
        b = ramp(t, wf('teaser', 'Lekin'), 0.4)
        pill(d, (W // 2, 860), "LEKIN BA'ZI RAQAMLARDA O'ZBEKISTON OLDINDA", font(BLK, 50), alpha=255 * b)
        source(d, "TÜİK 31.12.2025; stat.uz 01.10.2026"); return
    if k == 'promise':
        T(d, (W // 2, 200), '8 TA RAQAM', font(BLK, 96), fill=YEL, stroke=6)
        items = [('YER', 'yer,'), ('AHOLI', 'aholi'), ('SHAHARLAR', 'shaharlar'), ('SAYYOHLAR', 'sayyohlar'), ('DAROMAD', 'daromad'),
                 ("O'SISH", "o'sish"), ('NARXLAR', 'narxlar'), ('?', 'kutilmagan')]
        for i, (lab, w) in enumerate(items):
            a = back(ramp(t, wf('promise', w), 0.4))
            if a <= 0.03: continue
            col_, row = i % 4, i // 4
            x = 300 + col_ * 440; y = 400 + row * 190
            panel(d, (x - 205, y - 70, x + 205, y + 70), col=(255, 255, 255), a=28 * min(1, a), r=20, outline=YEL if lab == '?' else (90, 80, 170))
            T(d, (x - 178, y), str(i + 1), font(BLK, 50), fill=YEL, anchor='lm', alpha=255 * min(1, a))
            T(d, (x + 22, y), lab, font(BLK, 42 * min(1.1, a) if lab != '?' else 80 * min(1.15, a)), fill=YEL if lab == '?' else WH, alpha=255 * min(1, a))
        b = back(ramp(t, wf('promise', 'hayratlanarlisi'), 0.5))
        if b > 0.03: pill(d, (W // 2, 880), 'ENG HAYRATLANARLISI — OXIRIDA', font(BLK, 64 * b), alpha=255 * min(1, b * 2))
        return
    if k == 'guess':
        score_card(im, d, t, lt, 0, 0, 'TR') if False else None
        a = eout(ramp(lt, 0, 0.4))
        panel(d, (W // 2 - 800, 330, W // 2 + 800, 610), a=225 * a, r=34)
        flag(im, 'TR', W // 2 - 680, 470, 170, alpha=a, t=t); flag(im, 'UZ', W // 2 + 680, 470, 170, alpha=a, t=t)
        T(d, (W // 2 - 575, 470), 'TURKIYA', font(XB, 50), anchor='lm', alpha=255 * a)
        T(d, (W // 2 + 575, 470), "O'ZBEKISTON", font(XB, 50), anchor='rm', alpha=255 * a)
        d.rounded_rectangle((W // 2 - 150, 395, W // 2 + 150, 545), 20, fill=YEL + (int(255 * a),))
        T(d, (W // 2, 472), '? : ?', font(BLK, 104), fill=BG0, alpha=255 * a, sh=0)
        T(d, (W // 2, 230), 'TAXMIN QILING!', font(BLK, 90), fill=YEL, stroke=6)
        pill(d, (W // 2, 760), 'JAVOBINGIZNI IZOHDA YOZING 👇'.replace(' 👇', ''), font(BLK, 54), bg=(0, 0, 0), fg=WH, alpha=255 * ramp(t, wf('guess', 'Javobingizni'), 0.4))
        return
    # ---- metrics
    if k in ('t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8'):
        n = int(k[1]); names = {1: 'MAYDON', 2: 'AHOLI', 3: 'ENG KATTA SHAHAR', 4: 'SAYYOHLAR', 5: 'DAROMAD', 6: "O'SISH", 7: 'NARXLAR', 8: "TUG'ILISH"}
        title_card(im, d, n, names[n], lt, sub='ENG HAYRATLANARLI RAQAM' if n == 8 else None); return
    if k == 't1q': question(im, d, "TURKIYA O'ZBEKISTONDAN\nQANCHA KATTA?", lt); return
    if k == 't7q': question(im, d, 'QAYERDA NARXLAR\nTEZROQ OSHYAPTI?', lt); return
    if k == 't8q':
        question(im, d, "QAYSI DAVLATDA KO'PROQ\nCHAQALOQ TUG'ILADI?", lt)
        a = ramp(lt, 0.4, 0.4)
        pill(d, (W // 2, 160), "ESLATMA: TURKIYADA ODAM 2,2 BARAVAR KO'P", font(BLK, 46), bg=(0, 0, 0), fg=YEL, alpha=255 * a); return
    if k in ('t1a', 't2a', 't3a', 't4a', 't4b', 't5a', 't5b', 't6a', 't6b', 't7a', 't8a'):
        n = int(k[1]); m = M[n]
        # keep reveal layout continuous across sub-segments
        lt0 = t - (ws(m['key']) - 0.12)
        duel(im, d, m, n, t, lt0)
        if k == 't4b':
            b = back(ramp(t, wf('t4b', 'rekord'), 0.45))
            if b > 0.03: pill(d, (W - 480, 910), "REKORD: +47% (1 YILDA)", font(BLK, 50 * b), bg=UZG, fg=WH, alpha=255 * min(1, b * 2))
        if k == 't8a':
            pass
        return
    if k == 't1f':
        T(d, (W // 2, 190), 'DENGIZ', font(BLK, 84), fill=YEL, stroke=5)
        a = eout(ramp(lt, 0, 0.5))
        panel(d, (120, 280, 920, 860), a=200 * a, outline=UZB); panel(d, (1000, 280, 1800, 860), a=200 * a, outline=TRC)
        flag(im, 'UZ', 520, 380, 170, alpha=a, t=t); flag(im, 'TR', 1400, 380, 170, alpha=a, t=t)
        # UZ chain: UZ -> border -> border -> sea
        p = ramp(t, wf('t1f', 'dengizga'), 2.2)
        xs = [220, 420, 620, 820]; labs = ["O'ZB", '1-CHEGARA', '2-CHEGARA', 'DENGIZ']
        for i, x in enumerate(xs):
            on = p >= i / 3
            if i < 3 and p > i / 3: d.line((x + 40, 560, x + 40 + 200 * cl((p - i / 3) * 3), 560), fill=YEL + (255,), width=8)
            d.ellipse((x - 40, 520, x + 40, 600), fill=((UZB if i == 0 else (60, 120, 230) if i == 3 else (120, 120, 150)) + (int(255 * a),)),
                      outline=YEL + (255,) if on else None, width=5)
            T(d, (x, 650), labs[i], font(XB, 30), alpha=255 * a)
        T(d, (520, 760), 'DUNYODA BUNDAY DAVLAT — 2 TA', font(BLK, 40), fill=YEL, alpha=255 * ramp(t, wf('t1f', 'ikkita'), 0.4))
        seas = ['QORA DENGIZ', "O'RTA YER DENGIZI", 'EGEY DENGIZI', 'MARMARA DENGIZI']
        for i, s in enumerate(seas):
            w_ = ['Qora', "O'rta", 'Egey', 'Marmara'][i]
            b = back(ramp(t, wf('t1f', w_), 0.4))
            if b > 0.03: pill(d, (1400, 565 + i * 78), s, font(BLK, 42 * b), bg=(40, 110, 220), fg=WH, alpha=255 * min(1, b * 2))
        T(d, (1400, 482), '4 TA DENGIZ', font(BLK, 48), fill=YEL, alpha=255 * ramp(t, wf('t1f', "to'rtta"), 0.4))
        source(d, "Britannica (Uzbekistan: doubly landlocked; Turkey)"); return
    if k == 't2g':
        T(d, (W // 2, 190), "AHOLI O'SISHI", font(BLK, 84), fill=YEL, stroke=5)
        for i, (code, big, lab, w_) in enumerate((('TR', "+427 224", "2025-yilda (1 yilda)", 'Turkiya'), ('UZ', "+17,6 mln", "mustaqillik yillarida (1991–2026)", "O'zbekiston"))):
            x = 480 if i == 0 else W - 480; a = eout(ramp(t, wf('t2g', w_), 0.5))
            panel(d, (x - 400, 300, x + 400, 820), a=200 * a, outline=COL[code])
            flag(im, code, x, 410, 200, alpha=a, t=t)
            T(d, (x, 600), big, font(BLK, 96), fill=YEL, stroke=4, alpha=255 * a)
            T(d, (x, 700), lab, font(SB, 38), fill=GR, sh=0, alpha=255 * a)
        source(d, "TÜİK 2025; stat.uz (mustaqillik yillarida +17,6 mln)"); return
    if k == 't2b':
        T(d, (W // 2, 190), "1 BELGI = 2 MILLION ODAM", font(BLK, 64), fill=YEL, stroke=4)
        for i, (code, v) in enumerate((('TR', 86.1), ('UZ', 39.5))):
            y = 380 + i * 260; flag(im, code, 210, y + 40, 150, t=t)
            nfull = int(round(v / 2))
            for j in range(nfull):
                a = ramp(lt, 0.02 * j, 0.25)
                if a <= 0: continue
                xx = 360 + (j % 22) * 66; yy = y + (j // 22) * 100
                person(d, xx, yy + 40, 34, COL[code], a=255 * a)
            T(d, (W - 120, y + 40), fmt(v, 1) + ' mln', font(BLK, 54), anchor='rm', stroke=3)
        b = back(ramp(t, wf('t2b', 'eslab'), 0.45))
        if b > 0.03: pill(d, (W // 2, 905), "BU RAQAMNI ESLAB QOLING!", font(BLK, 60 * b), alpha=255 * min(1, b * 2))
        return
    if k == 't3g':
        T(d, (W // 2, 190), 'ISTANBUL: 2 QIT\'ADA', font(BLK, 84), fill=YEL, stroke=5)
        a = eout(ramp(lt, 0, 0.6))
        # schematic: Europe left, Asia right, Bosphorus strait wave line
        d.rounded_rectangle((180, 330, 900, 820), 40, fill=(70, 90, 160, int(200 * a)))
        d.rounded_rectangle((1020, 330, 1740, 820), 40, fill=(150, 90, 70, int(200 * a)))
        pts = [(960 + 40 * math.sin(y / 60 + t), y) for y in range(320, 840, 10)]
        d.line(pts, fill=(80, 170, 255, int(255 * a)), width=34)
        T(d, (540, 575), 'YEVROPA', font(BLK, 80), alpha=255 * ramp(t, wf('t3g', 'Yevropa'), 0.3), stroke=4)
        T(d, (1380, 575), 'OSIYO', font(BLK, 80), alpha=255 * ramp(t, wf('t3g', 'Osiyoda'), 0.3), stroke=4)
        pill(d, (960, 880), "BOSFOR BO'G'OZI", font(XB, 40), bg=(0, 0, 0), fg=WH, alpha=255 * a)
        source(d, 'Britannica (Istanbul)'); return
    if k == 't3b':
        T(d, (W // 2, 190), 'MAMLAKAT AHOLISIDAGI ULUSHI', font(BLK, 70), fill=YEL, stroke=5)
        for i, (code, nm, pct, w_) in enumerate((('TR', 'ISTANBUL', 18.3, 'Istanbul'), ('UZ', 'TOSHKENT', 8.3, 'Toshkent'))):
            x = 520 if i == 0 else W - 520; t0 = wf('t3b', w_); p = eout(ramp(t, t0, 1.2))
            r = 220; cy = 560
            d.ellipse((x - r, cy - r, x + r, cy + r), fill=(40, 36, 80, 230))
            if p > 0: d.pieslice((x - r, cy - r, x + r, cy + r), -90, -90 + 360 * pct / 100 * p, fill=COL[code] + (255,))
            d.ellipse((x - r * 0.62, cy - r * 0.62, x + r * 0.62, cy + r * 0.62), fill=(14, 12, 40, 255))
            if p > 0: T(d, (x, cy), '%s%%' % fmt(pct * p if i == 0 else 8 * p, 0), font(BLK, 90), fill=YEL, sh=0)
            T(d, (x, cy + r + 60), nm, font(BLK, 56))
        source(d, 'TÜİK 2025 (18,3%); stat.uz 01.10.2026 (3,28 / 39,5 mln)'); return
    if k == 't4c':
        for i in range(16):
            ph = (t * 0.35 + i * 0.37) % 1
            x = 160 + (i * 389) % 1600; y = 980 - ph * 700
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 200, 60, int(110 * (1 - ph))))
        T(d, (W // 2, 190), 'TURIZMDAN DAROMAD, 2025', font(BLK, 76), fill=YEL, stroke=5)
        p = ramp(t, wf('t4c', 'oltmish') - 0.3, 1.5); v = 65.2 * eout(p)
        T(d, (W // 2, 520), ('$%s MLRD' % fmt(v, 1)) if p > 0 else '$ ? MLRD', font(BLK, 190), fill=YEL if p >= 1 else WH, stroke=8)
        flag(im, 'TR', W // 2, 760, 200, t=t)
        source(d, 'TÜİK / Daily Sabah, Hürriyet Daily News (65,23 mlrd $)'); return
    if k in ('t1s', 't2s', 't3s', 't4s', 't5s', 't6s', 't7s', 't8s'):
        n = int(k[1]); who = M[n]['win'].upper()
        st = score_at(t)
        extra = None
        if k == 't2s': extra = ("KEYINGI RAQAMLAR BOSHQACHA...", wf('t2s', 'Lekin'))
        if k == 't4s': extra = ("ENDI VAZIYAT O'ZGARADI...", wf('t4s', 'Ammo'))
        if k == 't8s': extra = ("YAKUNIY HISOB: 5 : 3", wf('t8s', 'Yakuniy'))
        score_card(im, d, t, lt, st[1], st[2], who, extra, n); return
    if k == 't6b':
        pass
    if k == 't7b':
        T(d, (W // 2, 190), '1 YILDA NARX QANCHA OSHDI?', font(BLK, 76), fill=YEL, stroke=5)
        for i, (code, v0, v1, cur_, w_) in enumerate((('TR', 100, 130, 'lira', 'yuz'), ('UZ', 100, 107, "so'm", 'Ochko'))):
            x = 520 if i == 0 else W - 520
            t0 = wf('t7b', 'bugun') if i == 0 else wf('t7b', 'bugun') + 0.8
            p = eout(ramp(t, t0, 1.3))
            val = v0 + (v1 - v0) * p
            a = eout(ramp(lt, 0.1 + 0.2 * i, 0.5))
            # price tag
            d.polygon([(x - 260, 420), (x + 200, 420), (x + 280, 560), (x + 200, 700), (x - 260, 700)], fill=COL[code] + (int(235 * a),))
            d.ellipse((x + 150, 540, x + 190, 580), fill=(14, 12, 40, int(255 * a)))
            T(d, (x - 40, 520), '%d' % round(val), font(BLK, 130), stroke=5, alpha=255 * a)
            T(d, (x - 40, 640), (cur_ if i == 0 else "birlik"), font(XB, 44), alpha=255 * a)
            flag(im, code, x, 330, 140, alpha=a, t=t)
            T(d, (x, 790), ('+30% (30,08%)' if i == 0 else '+7%') if p > 0.98 else '', font(BLK, 60), fill=YEL, stroke=4)
        b = back(ramp(t, wf('t7b', "to'rt"), 0.45))
        if b > 0.03: pill(d, (W // 2, 905), 'TURKIYADA NARXLAR ~4 BARAVAR TEZ OSHYAPTI', font(BLK, 50 * b), alpha=255 * min(1, b * 2))
        source(d, 'TÜİK / TCMB 04.12.2026; stat.uz / spot.uz 07.12.2026 (misol: 100 birlik narx 1 yildan keyin)'); return
    if k == 't8b':
        T(d, (W // 2, 180), "DEYARLI TENG!", font(BLK, 96), fill=YEL, stroke=6)
        t0 = wf('t8b', 'Har')
        if t < t0 - 0.2:
            for i, (code, v, lab) in enumerate((('TR', 895, "895 ming"), ('UZ', 880, "~880 ming"))):
                y = 400 + i * 220; flag(im, code, 260, y + 20, 160, t=t)
                bw = int(1200 * v / 895)
                d.rounded_rectangle((400, y - 20, 400 + bw, y + 60), 16, fill=COL[code] + (255,))
                T(d, (420 + bw - 30, y + 20), lab, font(BLK, 56), anchor='rm', sh=0)
            T(d, (W // 2, 860), "aholisi 2,2 baravar ko'p davlat bilan bir xil!", font(XB, 50), fill=WH, alpha=255 * ramp(t, wf('t8b', 'Aholisi'), 0.4))
        else:
            T(d, (W // 2, 300), "HAR 1000 KISHIGA, 2025", font(BLK, 60), stroke=4)
            for i, (code, n_) in enumerate((('UZ', 22), ('TR', 10))):
                x0 = 260 if i == 0 else 1060; flag(im, code, x0 + 300, 430, 140, t=t)
                tt = wf('t8b', 'Har') + 1.0 if i == 0 else wf('t8b', "o'nta")
                for j in range(n_):
                    a = ramp(t, tt - 0.8 + j * 0.05, 0.2)
                    if a <= 0: continue
                    xx = x0 + 60 + (j % 8) * 68; yy = 560 + (j // 8) * 90
                    d.ellipse((xx - 22, yy - 22, xx + 22, yy + 22), fill=(255, 205, 170, int(255 * a)))
                    d.ellipse((xx - 30, yy + 14, xx + 30, yy + 50), fill=COL[code] + (int(255 * a),))
                T(d, (x0 + 300, 860), '%d TA CHAQALOQ' % n_, font(BLK, 58), fill=YEL, stroke=4, alpha=255 * ramp(t, tt, 0.3))
        source(d, "TÜİK 21.05.2026; stat.uz 2025 (879,6 ming), anhor.uz (884,5 ming); hisob: tug'ilish / o'rtacha aholi"); return
    if k == 't8c':
        T(d, (W // 2, 190), "O'RTACHA YOSH (MEDIANA)", font(BLK, 76), fill=YEL, stroke=5)
        p = eout(ramp(t, wf('t8c', "o'ttiz"), 1.2))
        flag(im, 'TR', W // 2, 380, 220, t=t)
        T(d, (W // 2, 590), '%s YOSH' % fmt(34.9 * p, 1), font(BLK, 160), stroke=7)
        T(d, (W // 2, 720), 'Turkiya, 2025 (2024: 34,4)', font(SB, 42), fill=GR, sh=0)
        b = back(ramp(t, wf('t8c', 'yosh', 2) if True else 0, 0.4))
        if b > 0.03: pill(d, (W // 2, 880), "O'ZBEKISTON — YOSH XALQ", font(BLK, 60 * b), bg=UZB, fg=WH, alpha=255 * min(1, b * 2))
        source(d, 'TÜİK, Adrese dayalı nüfus 2025'); return
    # ---- outro
    if k == 'o1':
        T(d, (W // 2, 170), 'YAKUNIY HISOB  5 : 3', font(BLK, 86), fill=YEL, stroke=6)
        cols = (('TR', ['KATTAROQ', 'BOYROQ', 'SAYYOHLAR SEVGAN'], ['kattaroq', 'boyroq', 'sayyohlar']),
                ('UZ', ["TEZROQ O'SMOQDA", 'NARXLAR BARQARORROQ', 'YOSH'], ["o'smoqda", 'barqarorroq', 'yosh.']))
        for i, (code, labs, wsx) in enumerate(cols):
            x = 520 if i == 0 else W - 520
            a = eout(ramp(lt, 0.1 * i, 0.5))
            panel(d, (x - 420, 270, x + 420, 880), a=200 * a, outline=COL[code])
            flag(im, code, x, 380, 180, alpha=a, t=t)
            for j, (lab, w_) in enumerate(zip(labs, wsx)):
                b = back(ramp(t, wf('o1', w_), 0.4))
                if b > 0.03: pill(d, (x, 540 + j * 110), '✓ ' .replace('✓ ', '') + lab, font(BLK, 50 * b), bg=COL[code], fg=WH, alpha=255 * min(1, b * 2))
        return
    if k == 'o2':
        T(d, (W // 2, 250), '10 YILDAN KEYIN?', font(BLK, 130), fill=YEL, stroke=7)
        a = eout(ramp(lt, 0.3, 0.5))
        T(d, (W // 2, 470), "QAYSI RAQAMDA O'ZBEKISTON", font(BLK, 74), alpha=255 * a, stroke=5)
        T(d, (W // 2, 560), "TURKIYAGA BIRINCHI YETIB OLADI?", font(BLK, 74), alpha=255 * a, stroke=5)
        pill(d, (W // 2, 760), 'IZOHDA YOZING', font(BLK, 70), alpha=255 * ramp(t, wf('o2', 'Izohda'), 0.4))
        return
    if k == 'o3':
        T(d, (W // 2, 170), 'KEYINGI VIDEO', font(BLK, 80), fill=YEL, stroke=5)
        a = eout(ramp(lt, 0.0, 0.6))
        x0, y0, x1, y1 = 460, 260, 1460, 820
        panel(d, (x0, y0, x1, y1), col=(30, 24, 70), a=240 * a, outline=YEL, ow=6)
        T(d, (W // 2, 420), 'MAKKA', font(BLK, 150), fill=WH, stroke=6, alpha=255 * a)
        T(d, (W // 2, 560), '10 TA RAQAMDA', font(BLK, 80), fill=YEL, alpha=255 * a, stroke=4)
        T(d, (W // 2, 680), 'bir yilda 35 million kishi', font(XB, 50), alpha=255 * a)
        # play triangle
        d.polygon([(W // 2 - 40, 740), (W // 2 - 40, 800), (W // 2 + 20, 770)], fill=YEL + (int(255 * a),))
        pill(d, (W // 2, 882), "OBUNA BO'LING — TAQQOS", font(BLK, 56), bg=TRC, fg=WH, alpha=255 * ramp(lt, 1.0, 0.4))
        return

def frame(tabs):
    for s, e, k in SCENES:
        if s <= tabs < e: break
    lt = tabs - s
    im = background(tabs, k)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sc(k, tabs, lt, e - s, ov, d)
    p = ramp(lt, 0, 0.25)
    if p < 1 and tabs > 0.5:
        z = 1.05 - 0.05 * eout(p); ow, oh = int(W * z), int(H * z)
        ov = ov.resize((ow, oh), Image.BILINEAR).crop(((ow - W) // 2, (oh - H) // 2, (ow - W) // 2 + W, (oh - H) // 2 + H))
    im.alpha_composite(ov)
    d2 = ImageDraw.Draw(im)
    if tabs >= ws('t1') - 0.12 and k not in ('o3',) and not k.endswith('s'):
        hud(im, d2, tabs)
    if k != 'hook' or tabs > 4.2: captions(d2, tabs)
    T(d2, (W - 36, H - 40), 'TAQQOS', font(BLK, 30), fill=(255, 255, 255), anchor='rm', alpha=150, sh=0)
    d2.rectangle((0, H - 6, int(W * tabs / TOTAL), H), fill=YEL + (255,))
    return im.convert('RGB')

def main():
    cmd = sys.argv[1]
    if cmd == 'info':
        print('TOTAL', round(TOTAL, 2))
        for s, e, k in SCENES: print('%7.2f %7.2f %s' % (s, e, k))
        for x in SCORE: print('score', x)
        json.dump({'total': TOTAL, 'scenes': SCENES, 'off': OFF}, open(os.path.join(D, 'timeline.json'), 'w'), indent=0)
    elif cmd == 'still':
        os.makedirs(os.path.join(D, 'prev'), exist_ok=True)
        for x in sys.argv[2].split(','):
            frame(float(x)).save(os.path.join(D, 'prev', 'p_%06.2f.jpg' % float(x)), quality=85)
    elif cmd == 'render':
        i, n = int(sys.argv[2]), int(sys.argv[3])
        N = int(math.ceil(TOTAL * FPS)); a = N * i // n; b = N * (i + 1) // n
        out = os.path.join(D, 'part_%d.mp4' % i)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(frame(f / FPS).tobytes())
            if (f - a) % 900 == 0: print('part', i, f - a, '/', b - a, flush=True)
        p.stdin.close(); p.wait()
main()
