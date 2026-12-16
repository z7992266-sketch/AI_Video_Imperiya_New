# Taqqos long 2026-12-16 — "Insoniyat qurgan 10 ta aql bovar qilmas inshoot": licensed photos (Ken Burns) + own vector graphics, "blueprint" look.
# usage: python3 build.py info | still t1,t2 | render i n
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import script
W, H, FPS = 1920, 1080, 30
FD = '/usr/share/fonts/opentype/inter/'
BLK = FD + 'InterDisplay-Black.otf'; XB = FD + 'InterDisplay-ExtraBold.otf'; SB = FD + 'Inter-SemiBold.otf'
YEL = (255, 213, 79); WH = (246, 248, 252); GR = (176, 196, 214); CY = (64, 200, 235); OR = (255, 122, 48); INK = (6, 18, 32); NAVY = (10, 34, 58); RED = (232, 60, 60); GRN = (46, 190, 120)
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(4, int(s)))
    return _fc[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c1 = 1.5; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, t0, d=0.5): return cl((t - t0) / d)
# ---------- timeline
WORDS = json.load(open(os.path.join(D, 'words.json')))
CH = {c: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(D, 'a', 'c%d.mp3' % c)], capture_output=True, text=True).stdout) for c in range(1, 7)}
GAP = 0.5; TAIL = 7.0
OFF = {}; _t = 0.0
for c in range(1, 7): OFF[c] = _t; _t += CH[c] + (GAP if c < 6 else 0)
TOTAL = _t + TAIL
SEG = {}; _idx = {}; ALLW = []
for c, k, s in script.SEGS:
    i0 = _idx.get(c, 0); n = len(s.split()); SEG[k] = (c, i0, n); _idx[c] = i0 + n
    for j in range(n):
        w = WORDS[str(c)][i0 + j]; ALLW.append((OFF[c] + w[1], OFF[c] + w[2], w[0], k))
def ws(k, i=0):
    c, i0, n = SEG[k]; return OFF[c] + WORDS[str(c)][i0 + i][1]
def wf(k, sub, nth=0):
    c, i0, n = SEG[k]; m = 0
    for j in range(n):
        if WORDS[str(c)][i0 + j][0].lower().startswith(sub.lower()):
            if m == nth: return OFF[c] + WORDS[str(c)][i0 + j][1]
            m += 1
    raise KeyError((k, sub))
KEYS = [k for c, k, s in script.SEGS]; SCENES = []
for i, k in enumerate(KEYS):
    SCENES.append([0.0 if i == 0 else ws(k) - 0.10, TOTAL if i + 1 == len(KEYS) else ws(KEYS[i + 1]) - 0.10, k])
NAMES = {10: 'BURJ XALIFA', 9: "DANYAN–KUNSHAN KO'PRIGI", 8: 'LA-MANSH TUNNELI', 7: 'QAMCHIQ TUNNELI', 6: 'GIZA PIRAMIDASI', 5: 'PANAMA KANALI', 4: "KATTA FARG'ONA KANALI", 3: 'BUYUK XITOY DEVORI', 2: 'XALQARO KOSMIK STANSIYA', 1: "UCH DARA TO'G'ONI"}
PLACE = {10: 'Dubay, BAA', 9: 'Xitoy', 8: 'Angliya – Fransiya', 7: "O'zbekiston", 6: 'Misr', 5: 'Panama', 4: "O'zbekiston", 3: 'Xitoy', 2: 'Yer orbitasi', 1: 'Xitoy'}
TILE = {10: 'burj3', 9: 'dany2', 8: 'chan2', 7: 'qam4', 6: 'giza2', 5: 'pan1', 4: 'far3', 3: 'wall2', 2: 'iss5', 1: 'dam8'}
def rank_of(k):
    if k[0] != 'r': return 0
    if k.startswith('r10'): return 10
    return int(k[1])
# ---------- photos
CRED = json.load(open(os.path.join(D, 'credits.json')))
_im = {}
CONTAIN = {'far5', 'far6', 'pan9', 'far8', 'dam6'}
CROP = {'pan5': (.04, .07, .96, .88), 'pan7': (.05, .1, .95, .93), 'far5': (0, 0, 1, 1), 'dany2': (0, 0, 1, 1)}
def photo(k):
    if k in _im: return _im[k]
    p = [x for x in ('img/%s.jpg' % k, 'img/%s.png' % k) if os.path.exists(os.path.join(D, x))][0]
    a = np.array(Image.open(os.path.join(D, p)).convert('RGB'))
    if k in CROP:
        x0, y0, x1, y1 = CROP[k]; h, w = a.shape[:2]; a = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    h, w = a.shape[:2]
    if k in CONTAIN:
        bg = cv2.resize(a, (W, H)); bg = cv2.GaussianBlur(bg, (0, 0), 40); bg = (bg * 0.45).astype(np.uint8)
        s = min(760 / h, 1000 / w); b = cv2.resize(a, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        x = 1290 - b.shape[1] // 2; y = 520 - b.shape[0] // 2; bg[y:y + b.shape[0], x:x + b.shape[1]] = b; a = bg
    h, w = a.shape[:2]; s = max(W / w, H / h) * 1.02
    a = cv2.resize(a, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    _im[k] = a
    if len(_im) > 14: _im.pop(next(iter(_im)))
    return a
MOVES = [(1.02, 1.14, .5, .5, .5, .42), (1.13, 1.03, .45, .5, .55, .5), (1.1, 1.1, .1, .5, .9, .5), (1.1, 1.14, .9, .45, .2, .5), (1.04, 1.16, .5, .7, .5, .35)]
def kb(k, p, seed):
    a = photo(k); h, w = a.shape[:2]; z0, z1, x0, y0, x1, y1 = MOVES[seed % len(MOVES)]
    p = cl(p); z = z0 + (z1 - z0) * p; fx = x0 + (x1 - x0) * p; fy = y0 + (y1 - y0) * p
    if k in CONTAIN: z = 1.0 + .05 * p; fx = fy = .5
    sw = W / z; sh = H / z; ox = (w - sw) * fx; oy = (h - sh) * fy
    return cv2.warpAffine(a, np.float32([[z, 0, -ox * z], [0, z, -oy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
SHADE = (1 - 0.72 * np.clip((_yy - 700) / 330, 0, 1) - 0.40 * np.clip((230 - _yy) / 230, 0, 1)) * (1 - 0.42 * np.clip((1000 - _xx) / 1000, 0, 1))
SHADE = np.clip(SHADE, .12, 1)[..., None]
# blueprint background
_r = np.sqrt(((_xx / W - .5) * 1.5) ** 2 + ((_yy / H - .45) * 1.2) ** 2).clip(0, 1)[..., None]
BP = np.array((16, 58, 96), np.float32) * (1 - _r) + np.array((5, 20, 38), np.float32) * _r
STAR = np.zeros((H, W, 3), np.float32) + np.array((4, 8, 20), np.float32)
_rs = np.random.RandomState(7)
for _ in range(420):
    x, y, b = _rs.randint(0, W), _rs.randint(0, H), _rs.randint(60, 230); cv2.circle(STAR, (int(x), int(y)), int(_rs.randint(1, 3)), (b, b, b), -1)
def blueprint(t):
    a = BP.copy().astype(np.uint8); o = int(t * 12) % 48; o2 = int(t * 12) % 240
    a[(48 - o) % 48::48, :] = np.minimum(a[(48 - o) % 48::48, :].astype(np.int16) + 10, 255).astype(np.uint8)
    a[:, (48 - o) % 48::48] = np.minimum(a[:, (48 - o) % 48::48].astype(np.int16) + 10, 255).astype(np.uint8)
    for s in (0, 1): a[(240 - o2 + s) % 240::240, :] = np.minimum(a[(240 - o2 + s) % 240::240, :].astype(np.int16) + 18, 255).astype(np.uint8)
    for s in (0, 1): a[:, (240 - o2 + s) % 240::240] = np.minimum(a[:, (240 - o2 + s) % 240::240].astype(np.int16) + 18, 255).astype(np.uint8)
    return a
# ---------- globe (orthographic projection of NASA Blue Marble)
_bm = None; _gg = {}
def globe(arr, cx, cy, R, lon0, lat0=18.):
    global _bm
    if _bm is None: _bm = np.array(Image.open(os.path.join(D, 'img/bm.png')).convert('RGB'))
    R = int(R)
    if R not in _gg:
        y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32) / R; r2 = x * x + y * y; z = np.sqrt(np.clip(1 - r2, 0, 1)); _gg[R] = (x, -y, z, np.clip((1 - np.sqrt(r2)) * R, 0, 1))
    x, y, z, m = _gg[R]; la = math.radians(lat0)
    Y = y * math.cos(la) + z * math.sin(la); Z = z * math.cos(la) - y * math.sin(la)
    lat = np.arcsin(np.clip(Y, -1, 1)); lon = np.arctan2(x, Z) + math.radians(lon0); h, w = _bm.shape[:2]
    u = ((lon / (2 * math.pi) + .5) % 1.0) * (w - 1); v = (0.5 - lat / math.pi) * (h - 1)
    g = cv2.remap(_bm, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)
    li = np.clip(0.25 + 0.95 * (z * .75 - x * .35 + y * .35), .12, 1.15)[..., None]
    g = np.clip(g * li * 1.25 + (1 - z[..., None]) ** 3 * np.array((60, 120, 200), np.float32), 0, 255)
    x0, y0 = int(cx) - R, int(cy) - R; X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + 2 * R + 1), min(H, y0 + 2 * R + 1)
    s = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); mm = m[s][..., None]
    arr[Y0:Y1, X0:X1] = (arr[Y0:Y1, X0:X1] * (1 - mm) + g[s] * mm).astype(np.uint8)
def gpt(lon, lat, cx, cy, R, lon0, lat0):
    lo = math.radians(lon - lon0); la = math.radians(lat); l0 = math.radians(lat0)
    x = math.cos(la) * math.sin(lo); y = math.cos(l0) * math.sin(la) - math.sin(l0) * math.cos(la) * math.cos(lo); z = math.sin(l0) * math.sin(la) + math.cos(l0) * math.cos(la) * math.cos(lo)
    return cx + R * x, cy - R * y, z
# ---------- draw helpers
def T(d, xy, s, f, fill=WH, anchor='mm', alpha=255, stroke=0, sh=3):
    if alpha <= 2: return
    if stroke: d.text(xy, s, font=f, fill=fill + (int(alpha),), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha)))
    else:
        if sh: d.text((xy[0] + sh, xy[1] + sh), s, font=f, fill=(0, 0, 0, int(alpha * .6)), anchor=anchor)
        d.text(xy, s, font=f, fill=fill + (int(alpha),), anchor=anchor)
def fit(d, s, p, size, mw):
    while size > 20 and d.textlength(s, font=font(p, size)) > mw: size -= 2
    return font(p, size)
def pill(d, xy, s, f, bg=YEL, fg=INK, anchor='mm', pad=24, alpha=255, r=14):
    if alpha <= 2: return
    bb = d.textbbox(xy, s, font=f, anchor=anchor); d.rounded_rectangle((bb[0] - pad, bb[1] - pad * .65, bb[2] + pad, bb[3] + pad * .65), r, fill=bg + (int(alpha),)); d.text(xy, s, font=f, fill=fg + (int(alpha),), anchor=anchor)
def panel(d, box, a=215, col=(6, 20, 36), outline=None, r=20, ow=4):
    if a > 2: d.rounded_rectangle(box, r, fill=col + (int(a),), outline=(outline + (int(min(255, a * 1.2)),)) if outline else None, width=ow if outline else 0)
def pop(d, t, t0, xy, s, size, **kw):
    b = back(ramp(t, t0, .4))
    if b > .05: pill(d, xy, s, font(BLK, size * b), alpha=255 * min(1, b * 2), **kw)
def fmt(v, dec=0): return ('{:,.%df}' % dec).format(v).replace(',', ' ').replace('.', ',')
def source(d, s): T(d, (36, H - 62), 'Manba: ' + s, font(SB, 25), fill=(214, 222, 234), anchor='lm', alpha=225, sh=2)
def title(d, s, y=215, size=76, a=255): T(d, (W // 2, y), s, fit(d, s, BLK, size, 1480), fill=YEL, stroke=6, alpha=a)
def stat(d, t, t0, row, val, label, dec=0, pre='', suf='', dur=1.1, col=YEL, x=80, y0=250, w=860, final=None):
    """stacked stat card with counter"""
    a = eout(ramp(t, t0 - .25, .35))
    if a <= 0: return
    y = y0 + row * 218; X = x - int(60 * (1 - a)); panel(d, (X, y, X + w, y + 196), 205 * a); d.rectangle((X, y + 18, X + 12, y + 178), fill=col + (int(255 * a),))
    if isinstance(val, str): s = val
    else:
        p = eout(ramp(t, t0, dur)); s = pre + (final if final and p >= 1 else fmt(val * p, dec)) + suf
    T(d, (X + 46, y + 76), s, fit(d, s, BLK, 112, w - 80), fill=col, anchor='lm', alpha=255 * a, sh=4)
    T(d, (X + 48, y + 158), label, fit(d, label, XB, 44, w - 80), anchor='lm', alpha=255 * a, sh=0)
def question(d, t, lt, txt, t2=None):
    s = back(ramp(lt, 0, .5))
    if s > .05: T(d, (W // 2, 320), '?', font(BLK, 300 * s), fill=YEL, stroke=8)
    for i, l in enumerate(txt.split('\n')): T(d, (W // 2, 575 + i * 100), l, fit(d, l, BLK, 84, 1700), alpha=255 * eout(ramp(lt, .15, .4)), stroke=6)
    r = 46; d.arc((W // 2 - r, 830 - r, W // 2 + r, 830 + r), -90, -90 + 360 * cl(lt / 3.5), fill=YEL + (255,), width=11)
def flag_uz(d, x, y, w):
    h = w * .6; s = h / 3
    for i, c in enumerate(((0, 153, 181), (255, 255, 255), (30, 181, 58))): d.rectangle((x, y + i * s, x + w, y + (i + 1) * s), fill=c + (255,))
    for i in (1, 2): d.rectangle((x, y + i * s - 1, x + w, y + i * s + 1), fill=(206, 17, 38, 255))
    r = s * .36; c = (x + w * .13, y + s * .5); d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(255, 255, 255, 255)); d.ellipse((c[0] - r * .55, c[1] - r * .9, c[0] + r * 1.4, c[1] + r * .9), fill=(0, 153, 181, 255))
def tiles(ov, d, t, t0, hl=(), step=.16, qmark=()):
    for i, n in enumerate(range(10, 0, -1)):
        b = back(ramp(t, t0 + i * step, .4))
        if b < .05: continue
        x = 70 + (i % 5) * 360; y = 190 + (i // 5) * 380; w, h = 340, 340
        a = photo_tile(TILE[n]); ww, hh = max(2, int(w * min(b, 1.06))), max(2, int(h * min(b, 1.06))); im = a if (ww, hh) == a.size else a.resize((ww, hh))
        if n in qmark: im = Image.eval(im, lambda v: v // 4)
        ov.paste(im, (x + (w - ww) // 2, y + (h - hh) // 2))
        on = n in hl; d.rectangle((x, y, x + w, y + h), outline=(YEL if on else CY) + (255,), width=10 if on else 3)
        d.rectangle((x, y, x + (110 if n == 10 else 84), y + 84), fill=(YEL if on else INK) + (255,)); T(d, (x + (55 if n == 10 else 42), y + 43), str(n), font(BLK, 62), fill=INK if on else YEL, sh=0)
        if n in qmark: T(d, (x + w // 2, y + h // 2), '?', font(BLK, 190), fill=YEL, stroke=6)
        if on and n in (7, 4): flag_uz(d, x + w - 110, y + 14, 96)
_tl = {}
def photo_tile(k):
    if k not in _tl:
        a = photo(k); h, w = a.shape[:2]; cx = {'burj3': .72, 'dam8': .45, 'far3': .5, 'iss5': .5}.get(k, .5); s = h; x = int(min(max(0, w * cx - s / 2), w - s)); _tl[k] = Image.fromarray(a[:, x:x + s]).resize((340, 340), Image.LANCZOS).convert('RGBA')
    return _tl[k]
def bars(d, t, items, y0=330, dy=230, x0=120, mw=1320, dec=0, mx=None):
    mx = mx or max(i[1] for i in items)
    for i, (lab, v, txt, col, t0) in enumerate(items):
        a = eout(ramp(t, t0 - .3, .4)); y = y0 + i * dy; T(d, (x0, y), lab, font(XB, 52), anchor='lm', alpha=255 * a)
        p = eout(ramp(t, t0, 1.2)); bw = int(mw * v / mx * p)
        if a > 0: d.rounded_rectangle((x0, y + 42, x0 + mw, y + 126), 12, fill=(255, 255, 255, int(22 * a)))
        if p > 0: bw = max(bw, 14)
        if bw > 4: d.rounded_rectangle((x0, y + 42, x0 + bw, y + 126), 12, fill=col + (255,))
        if p > .6: T(d, (x0 + bw + 28, y + 84), txt, font(BLK, 64), anchor='lm', alpha=255 * ramp(p, .6, .3), stroke=4)
# ---------- scene specs: photos per segment
V = {
 'r10': ['burj3'], 'r10b': ['burj5', 'burj6', 'burj7'], 'r10b2': ['burj2'], 'r10c': ['burj4', 'burj8'],
 'r9': ['dany1'], 'r9q': ['dany2'], 'r9b': ['dany2', 'dany3', 'dany4'], 'r9c': ['dany1', 'dany2'],
 'r8': ['chan2'], 'r8q': ['chan3'], 'r8c': ['chan6', 'chan1', 'chan4'],
 'r7': ['qam4'], 'r7a': ['qam1', 'qam5'], 'r7b': ['qam2', 'qam3'], 'r7c': ['qam5', 'qam4'],
 'r6': ['giza2'], 'r6a': ['giza3', 'giza6'], 'r6a2': ['giza4'], 'r6b': ['giza1', 'giza2'], 'r6d': ['giza5', 'giza6', 'pan3'],
 'r5': ['pan1'], 'r5b': ['pan6', 'pan7', 'pan5'], 'r5c': ['pan10', 'pan9', 'pan2'],
 'r4': ['far3'], 'r4q': ['far4'], 'r4c': ['far1', 'far3'], 'r4c2': ['far4', 'far8'], 'r4d': ['far3', 'far4', 'far1'],
 'r3': ['wall2'], 'r3a2': ['wall3', 'wall6'], 'r3b': ['wall5', 'dam2', 'iss3'], 'r3c': ['wall1', 'wall4'],
 'r2': ['iss5'], 'r2a': ['iss1', 'iss2'], 'r2b': ['iss4', 'iss6', 'iss8'], 'r2c2': ['iss7', 'iss3'], 'r2d': ['iss5', 'dam8'],
 'r1': ['dam8'], 'r1a': ['dam16', 'dam9', 'dam13'], 'r1b2': ['dam4', 'dam5'], 'r1c': ['dam12', 'dam15', 'dam10'], 'r1d': ['dam7', 'dam11'],
 'prom2': ['dam8'], 'h2': None, 'r1g': None}
def base(k, t, lt, dur):
    if k == 'hook':
        a = (kb('dam8', t / 4, 0) * SHADE * 0.8).astype(np.uint8); globe(a, 1440, 470, 400, 112 - 46 * (1 - math.exp(-t * .55)) / .55, 15); return a, 'dam8'
    if k in ('h2', 'r1f', 'r1g', 'r2c', 'r3a', 'r5a2'):
        a = STAR.copy().astype(np.uint8)
        if k == 'h2': globe(a, 1440, 500, 400, 43 - 8 * lt, 15)
        if k == 'r1f': globe(a, 1440, 520, 380, 100 - 14 * lt, 18)
        if k == 'r1g': globe(a, 960, 560 - 20 * ease(lt / dur), 420 + int(10 * ease(lt / dur)) * 4, 100 - 14 * lt, 20)
        if k == 'r2c': globe(a, 960, 1140, 560, 60 - 12 * lt, 30)
        if k == 'r3a': globe(a, 1400, 540, 350, 104 - 4 * lt, 25)
        if k == 'r5a2': globe(a, 1330, 560, 400, -82, 0)
        return a, 'NASA'
    if V.get(k):
        L = V[k]; n = len(L); i = min(n - 1, int(lt / dur * n)); sd = dur / n; ph = L[i]
        a = kb(ph, (lt - i * sd) / sd, KEYS.index(k) + i * 2)
        e = (lt - i * sd) / .3
        if i and e < 1: a = cv2.addWeighted(kb(L[i - 1], 1, KEYS.index(k) + (i - 1) * 2), 1 - e, a, e, 0)
        return (a * SHADE).astype(np.uint8), ph
    return blueprint(t), None
def boat(d, cx, y, s, col=OR):
    d.polygon([(cx - s, y - s * .35), (cx + s, y - s * .35), (cx + s * .78, y + s * .12), (cx - s * .85, y + s * .12)], fill=col + (255,)); d.rectangle((cx - s * .8, y - s * .72, cx - s * .4, y - s * .35), fill=WH + (255,))
    for i in range(4): d.rectangle((cx - s * .3 + i * s * .28, y - s * .6, cx - s * .05 + i * s * .28, y - s * .35), fill=((CY, YEL, GRN, RED)[i]) + (255,))
def sc(k, t, lt, dur, ov, d):
    n = rank_of(k)
    if k == 'r%d' % n:   # rank title card
        b = back(ramp(lt, 0, .45)); s = str(n)
        if b > .05: T(d, (330, 520), s, font(BLK, 520 * b), fill=YEL, stroke=14)
        a = eout(ramp(lt, .35, .4)); x = 640 + (70 if n == 10 else -60); T(d, (x - int(50 * (1 - a)), 410), "%d-O'RIN" % n, font(BLK, 76), fill=CY, anchor='lm', alpha=255 * a, stroke=4)
        T(d, (x - int(50 * (1 - a)), 530), NAMES[n], fit(d, NAMES[n], BLK, 120, W - x - 60), anchor='lm', alpha=255 * a, stroke=7)
        pill(d, (x + 24, 660), PLACE[n], font(XB, 52), bg=INK, fg=WH, anchor='lm', alpha=255 * ramp(lt, .7, .3)); return
    if k == 'hook':
        pu = 1 + .02 * math.sin(t * 6)
        T(d, (70, 330), "BITTA TO'G'ON", font(BLK, 136 * pu), fill=YEL, anchor='lm', stroke=11); T(d, (70, 480), "YERNI", font(BLK, 136 * pu), fill=YEL, anchor='lm', stroke=11)
        T(d, (70, 630), "SEKINLASHTIRADI!", font(BLK, 118 * pu), fill=YEL, anchor='lm', stroke=11)
        a0 = -60 - 120 * (1 - math.exp(-t * .55)); d.arc((1440 - 445, 470 - 445, 1440 + 445, 470 + 445), a0, a0 + 100, fill=OR + (255,), width=16)
        return
    if k == 'h2':
        T(d, (80, 330), 'NASA OLIMI', font(BLK, 120), anchor='lm', stroke=7); T(d, (80, 460), 'HISOBLAGAN', font(BLK, 120), fill=YEL, anchor='lm', stroke=7, alpha=255 * ramp(lt, .3, .3))
        pop(d, t, wf('h2', 'Raqam'), (104, 630), "KUN QANCHA UZAYADI?", 64, anchor='lm'); source(d, 'NASA / JPL, 2005'); return
    if k == 'prom':
        th = wf('prom', 'ikkitasi'); tb = wf('prom', 'Bittasini'); title(d, "10 TA AQL BOVAR QILMAS INSHOOT", 110, 70)
        tiles(ov, d, t, ws('prom') + .1, hl=(7, 4) if th <= t < tb else ((4,) if t >= tb else ()), qmark=(1,)); return
    if k == 'prom2':
        T(d, (W // 2, 330), "1-O'RIN", font(BLK, 190), fill=YEL, stroke=10); T(d, (W // 2, 520), 'VIDEO OXIRIDA', font(BLK, 120), stroke=7, alpha=255 * ramp(t, wf('prom2', 'video'), .3))
        pop(d, t, wf('prom2', 'Rozi'), (W // 2, 740), "ROZI EMASMISIZ? IZOHDA YOZING", 64); return
    if k in ('r10a', 'r10d'):
        base_y = 880; sc_ = .62
        d.line((260, base_y, 1700, base_y), fill=CY + (255,), width=5)
        for m_ in range(0, 1001, 200):
            y = base_y - m_ * sc_; d.line((260, y, 1700, y), fill=CY + (60,), width=2); T(d, (235, y), '%d m' % m_, font(SB, 34), fill=GR, anchor='rm', sh=0)
        def burj(x, hgt, p, col):
            hh = hgt * sc_ * p
            for i, (w_, f_) in enumerate(((120, .30), (92, .48), (66, .66), (40, .82), (12, 1.0))):
                if hh * f_ > 2: d.rectangle((x - w_ / 2, base_y - hh * f_, x + w_ / 2, base_y), fill=tuple(int(c * (.62 + .09 * i)) for c in col) + (255,))
        if k == 'r10a':
            p = eout(ramp(t, ws(k) + .2, 1.6)); burj(700, 828, p, CY); T(d, (810, 420), fmt(828 * p) + ' m', font(BLK, 120), fill=YEL, anchor='lm', stroke=6); T(d, (812, 510), 'BURJ XALIFA', font(XB, 50), anchor='lm')
            q = eout(ramp(t, wf(k, 'Toshkent') - .2, .9)); x = 1350
            if q > 0:
                hh = 375 * sc_ * q; d.polygon([(x - 60, base_y), (x - 12, base_y - hh * .45), (x + 12, base_y - hh * .45), (x + 60, base_y)], fill=OR + (255,)); d.rectangle((x - 10, base_y - hh * .75, x + 10, base_y - hh * .4), fill=OR + (255,)); d.ellipse((x - 28, base_y - hh * .62, x + 28, base_y - hh * .52), fill=WH + (255,)); d.rectangle((x - 4, base_y - hh, x + 4, base_y - hh * .7), fill=WH + (255,))
                T(d, (x, base_y - hh - 100), fmt(375 * q) + ' m', font(BLK, 76), fill=YEL, stroke=5); T(d, (x, base_y - hh - 40), 'TOSHKENT TELEMINORASI', font(XB, 36))
            source(d, 'The National; Burj Xalifa 828 m; Toshkent teleminorasi 375 m')
        else:
            T(d, (330, 200), "REKORD XAVF OSTIDA", font(BLK, 76), fill=YEL, anchor='lm', stroke=5)
            burj(600, 828, 1, CY); T(d, (600, 300), '828 m', font(BLK, 64), fill=YEL, stroke=5)
            T(d, (690, 840), 'BURJ XALIFA', font(XB, 40), anchor='lm')
            x = 1250; p = eout(ramp(t, wf(k, 'Jidda'), 1.3)); q = ramp(t, wf(k, 'kilometrdan'), .5)
            if p > 0:
                top = base_y - 1008 * sc_; pts = [(x - 75, base_y), (x - 5, top), (x + 5, top), (x + 75, base_y)]
                d.polygon(pts, outline=WH + (int(90 + 165 * q),), width=4)
                hh = 502 * p; f = hh / 1008; wl = 75 - 70 * f; d.polygon([(x - 75, base_y), (x - wl, base_y - hh * sc_), (x + wl, base_y - hh * sc_), (x + 75, base_y)], fill=OR + (255,))
                T(d, (x + 100, 840), 'JIDDA MINORASI', font(XB, 40), anchor='lm')
            a = ramp(t, wf(k, 'yuz'), .3); T(d, (x + 100, 560), '125-qavat', font(BLK, 72), fill=YEL, anchor='lm', alpha=255 * a, stroke=5); T(d, (x + 102, 625), '2026-yil dekabr', font(XB, 40), anchor='lm', alpha=255 * a)
            T(d, (x + 60, 290), '1 km+ (reja)', font(BLK, 64), anchor='lm', alpha=255 * q, stroke=5); source(d, 'Gulf Business 05.10.2026; Journal Arta 09.12.2026 (125-qavat, 502 m)')
        return
    if k == 'r10b':
        stat(d, t, wf(k, "o'n"), 0, 12000, 'ishchi', suf='+'); stat(d, t, wf(k, 'olti'), 1, 6, 'yil qurilgan'); stat(d, t, wf(k, 'uch'), 2, 330000, 'm³ beton'); source(d, 'The National 04.01.2025; Construction Review'); return
    if k == 'r10b2': stat(d, t, wf(k, 'bir'), 0, 192, 'ustun ushlab turadi'); stat(d, t, wf(k, 'ellik'), 1, 50, 'chuqurlikda', suf=' m'); source(d, 'The National 04.01.2025'); return
    if k == 'r10c': stat(d, t, wf(k, 'olti'), 0, 6, 'pasti va tepasi orasidagi farq', suf=' °C', pre='~'); source(d, 'The National 04.01.2025 (6 °C gacha)'); return
    if k == 'r9q': question(d, t, lt, 'ENG UZUN KO\'PRIK NECHA KILOMETR?\n10?   50?'); return
    if k == 'r9a':
        title(d, '164 KILOMETR KO\'PRIK', 215, 110); y = 520
        p = eout(ramp(t, wf(k, 'Toshkentdan'), 1.2)); x0, x1 = 200, 1720
        # bridge vector
        q = eout(ramp(t, ws(k) + .1, 1.6)); xe = x0 + (x1 - x0) * .478 * q
        for i in range(0, 60):
            x = x0 + i * 26
            if x < xe: d.rectangle((x - 4, y, x + 4, y + 70), fill=CY + (255,))
        d.rectangle((x0, y - 16, xe, y + 4), fill=YEL + (255,))
        tx = x0 + ((t * 260) % max(60, xe - x0 - 90)); 
        if q > .5: d.rounded_rectangle((tx, y - 50, tx + 130, y - 18), 12, fill=WH + (255,)); d.rectangle((tx + 10, y - 42, tx + 108, y - 32), fill=INK + (255,))
        T(d, ((x0 + xe) / 2, y - 110), fmt(164 * q) + ' km', font(BLK, 92), fill=YEL, stroke=6)
        if p > 0:
            yy = 760; d.line((x0, yy, x0 + (x1 - x0) * p, yy), fill=OR + (255,), width=14)
            for xx, nm, an in ((x0, 'TOSHKENT', 'lm'), (x1, 'SAMARQAND', 'rm')):
                if p > .95 or xx == x0: d.ellipse((xx - 18, yy - 18, xx + 18, yy + 18), fill=WH + (255,)); T(d, (xx, yy + 58), nm, font(BLK, 52), anchor=an)
            T(d, ((x0 + x1) / 2, yy + 58), "temir yo'l ~344 km", font(XB, 50), alpha=255 * ramp(p, .6, .3))
            if t > wf(k, 'qariyb'): d.line((x0 + (x1 - x0) * .478, y + 80, x0 + (x1 - x0) * .478, yy), fill=WH + (200,), width=4); T(d, (x0 + (x1 - x0) * .478 + 24, 670), '~yarmi', font(BLK, 56), fill=YEL, anchor='lm')
        source(d, 'Guinness World Records (164 km); masofa taxminiy'); return
    if k == 'r9b': stat(d, t, wf(k, "o'n"), 0, 10000, 'ishchi'); stat(d, t, wf(k, "to'rt"), 1, 4, 'yil ichida'); stat(d, t, wf(k, 'Pekin'), 2, 'Pekin – Shanxay', "tezyurar temir yo'li"); source(d, "Vikipediya: Danyang–Kunshan Grand Bridge; Guinness"); return
    if k == 'r9c': stat(d, t, wf(k, 'sholi'), 0, "Dalalar, daryolar", "ko'prik ostida"); stat(d, t, wf(k, "To'qqiz"), 1, 9, 'suv ustidan', suf=' km'); source(d, 'Vikipediya: Danyang–Kunshan Grand Bridge'); return
    if k in ('r8a', 'r8a2', 'r8b'):
        sea = 330; bed = 560; tun = 760; xL, xR = 300, 1620
        d.polygon([(0, 270), (200, 270), (xL, sea), (xL + 130, bed), (xR - 130, bed), (xR, sea), (W - 200, 270), (W, 270), (W, 900), (0, 900)], fill=(116, 84, 58, 255))
        d.polygon([(xL, sea), (xR, sea), (xR - 130, bed), (xL + 130, bed)], fill=(22, 110, 170, 255))
        for i in range(0, 26):
            x = xL + 20 + i * 50; yy = sea + 5 * math.sin(t * 3 + i); d.arc((x, yy - 8, x + 50, yy + 14), 180, 360, fill=WH + (200,), width=4)
        boat(d, 700 + 40 * math.sin(t * .5), sea + 4, 70)
        T(d, (110, 225), 'ANGLIYA', font(BLK, 50), anchor='lm'); T(d, (W - 190, 225), 'FRANSIYA', font(BLK, 50), anchor='rm')
        tp = [(120, 440), (xL + 150, tun), (xR - 150, tun), (W - 120, 440)]
        if k != 'r8b':
            d.line(tp, fill=(20, 20, 24, 255), width=56, joint='curve'); d.line(tp, fill=YEL + (255,), width=4)
            x = xL + 150 + ((t * 230) % (xR - xL - 480)); d.rounded_rectangle((x, tun - 20, x + 190, tun + 18), 14, fill=WH + (255,)); d.rectangle((x + 12, tun - 10, x + 170, tun), fill=CY + (255,))
        if k == 'r8a':
            p = eout(ramp(t, wf(k, 'ellik') - .1, .8))
            if p > 0: T(d, (W // 2, 180), fmt(50.45 * p, 2).replace('50,45', '50,45') + ' km', font(BLK, 120), fill=YEL, stroke=7)
            q = eout(ramp(t, wf(k, "o'ttiz"), .8))
            if q > 0:
                y = 660; d.line((W // 2 - 530 * q, y, W // 2 + 530 * q, y), fill=WH + (255,), width=6); pill(d, (W // 2, y), '37,9 km — DENGIZ TAGIDA', font(BLK, 56), alpha=255 * q)
            source(d, 'Institution of Civil Engineers (ICE)')
        elif k == 'r8a2':
            q = eout(ramp(t, wf(k, 'qirq') - .1, .6))
            if q > 0: d.line((1150, bed, 1150, bed + (tun - 30 - bed) * q), fill=WH + (255,), width=8); T(d, (1180, 650), '~45 m', font(BLK, 92), fill=YEL, anchor='lm', stroke=6, alpha=255 * q)
            q = ramp(t, wf(k, "o'n"), .4); 
            if q: pill(d, (W // 2, 190), fmt(13000 * eout(ramp(t, wf(k, "o'n"), 1))) + '+ ISHCHI', font(BLK, 80), alpha=255 * q)
            source(d, 'ICE; LeShuttle')
        else:
            p = ease(ramp(t, ws(k), max(.5, wf(k, 'uchrashdi') - ws(k)))); mid = W // 2; a0 = xL + 150; a1 = xR - 150; e1 = a0 + (mid - 60 - a0) * p; e2 = a1 - (a1 - mid - 60) * p
            d.line([(120, 440), (a0, tun), (e1, tun)], fill=(20, 20, 24, 255), width=56, joint='curve'); d.line([(W - 120, 440), (a1, tun + 12), (e2, tun + 12)], fill=(20, 20, 24, 255), width=56, joint='curve')
            for e, yy, sg in ((e1, tun, 1), (e2, tun + 12, -1)):
                d.rounded_rectangle((min(e - sg * 110, e), yy - 28, max(e - sg * 110, e), yy + 28), 8, fill=OR + (255,))
                d.ellipse((e - 16, yy - 34, e + 16, yy + 34), fill=WH + (255,)); an = t * 9
                for j in range(3): d.line((e, yy, e + 14 * math.cos(an + j * 2.1), yy + 32 * math.sin(an + j * 2.1)), fill=INK + (255,), width=5)
            T(d, (W // 2, 170), '1990-YIL: UCHRASHUV', font(BLK, 76), fill=YEL, stroke=6)
            pop(d, t, wf(k, 'atigi'), (W // 2, 650), 'XATO: ATIGI 36 SM', 84); source(d, 'ICE (gorizontal farq 358 mm)')
        return
    if k == 'r8q': question(d, t, lt, 'DENGIZ OSTIDA BIR-BIRINI\nQANDAY TOPISHGAN?'); return
    if k == 'r8c': stat(d, t, wf(k, 'qirq'), 0, 39999, 'internet auksionda sotilgan (2004)', pre='£'); stat(d, t, wf(k, 'Yana'), 1, 'Yana biri', "hali ham dengiz ostida"); source(d, 'ICE: eBay, £39 999'); return
    if k == 'r7a': stat(d, t, wf(k, "o'n"), 0, 19.2, "temir yo'l tunneli", dec=1, suf=' km'); stat(d, t, wf(k, 'Markaziy'), 1, '№1', 'Markaziy Osiyoda eng uzun'); source(d, 'Railway Gazette; CGTN'); return
    if k == 'r7b':
        stat(d, t, wf(k, "to'qqiz"), 0, 900, 'tunnel qazilgan', suf=' KUN', y0=300); stat(d, t, wf(k, "to'qqiz", 1), 1, 900, "poyezd o'tadi", suf=' SONIYA', y0=300, col=CY); source(d, "Xitoy TIV (mfa.gov.cn); CGTN: birinchi poyezd — 16 daqiqa"); return
    if k == 'r7a2' or k == 'r7b2':
        title(d, 'QAMCHIQ VA GOTARD', 200, 84)
        bars(d, t, (('Qamchiq (O\'zbekiston)', 19.2, '19,2 km', CY, ws(k) + .3), ('Gotard (Shveytsariya)', 57, '57 km', OR, wf(k, 'uch'))), y0=340, dy=210, mw=1180)
        pop(d, t, wf(k, "o'n"), (W // 2, 830), '3 YIL   VA   17 YIL', 76); source(d, 'CGTN (qurilish: 3 yil / 17 yil)'); return
    if k == 'r7c': stat(d, t, wf(k, 'Ikki'), 0, '2016', "yildan beri yo'l tog' ichidan"); source(d, "Railway Gazette; uza.uz 23.06.2016"); return
    if k == 'r6a': stat(d, t, wf(k, 'ikki'), 0, 2300000, 'tosh blok (taxminan)', pre='~'); stat(d, t, wf(k, "o'rtacha") + .2, 1, 2.5, "bitta blokning o'rtacha og'irligi", dec=1, suf=' t'); source(d, 'EBSCO; History Collection'); return
    if k == 'r6a2': stat(d, t, wf(k, 'besh'), 0, 5000000, "umumiy og'irlik", suf=' t+'); source(d, 'EBSCO Research Starters (5,5 mln qisqa tonna)'); return
    if k == 'r6b': stat(d, t, wf(k, 'bir'), 0, 147, "dastlabki balandligi", pre='~', suf=' m'); stat(d, t, wf(k, 'uch'), 1, 3800, "eng baland inshoot bo'lgan", pre='~', suf=' YIL'); source(d, 'History Collection; WorldAtlas'); return
    if k == 'r6c':
        title(d, 'ENG BALAND INSHOOT UNVONI', 200, 80); bars(d, t, (('Giza piramidasi', 3800, '~3 800 yil', YEL, ws(k) + .2), ('Burj Xalifa', 16, '16 yil (2010 – 2026)', CY, wf(k, 'Burj'))), y0=370, dy=240, mw=1180); source(d, 'History Collection; The National'); return
    if k == 'r6d':
        if t < wf(k, 'Lekin') - .1: T(d, (W // 2, 330), '?', font(BLK, 300), fill=YEL, stroke=9); T(d, (W // 2, 590), 'QANDAY KO\'TARISHGAN?', font(BLK, 100), stroke=7)
        else: pop(d, t, wf(k, 'Lekin'), (W // 2, 480), "KEYINGISI: KEMALAR TOG'GA CHIQADI", 76)
        return
    if k == 'r5a':
        # lock staircase
        T(d, (W // 2, 180), '~80 KM  •  2 OKEAN', font(BLK, 92), fill=YEL, stroke=6)
        xs = [100, 480, 720, 960, 1440, 1620, 1820]; lv = [800, 690, 580, 470, 635, 800]
        for i in range(6): d.rectangle((xs[i], lv[i], xs[i + 1], 900), fill=(22, 110, 170, 255)); d.line((xs[i], lv[i], xs[i + 1], lv[i]), fill=WH + (220,), width=5)
        for i in range(1, 6): y = min(lv[i - 1], lv[i]); d.rectangle((xs[i] - 10, y - 46, xs[i] + 10, 900), fill=(150, 160, 172, 255))
        T(d, (290, 860), 'ATLANTIKA', font(XB, 40), sh=0); T(d, (1720, 860), 'TINCH', font(XB, 40), sh=0); T(d, (1070, 860), "KO'L", font(XB, 44), sh=0)
        p = cl((t - wf(k, 'Kemalar') + .6) / (SCENES[KEYS.index(k)][1] - wf(k, 'Kemalar') + .2)) * 5; i = min(4, int(p)); f = p - i; cen = [(xs[j] + xs[j + 1]) / 2 for j in range(6)]
        mv = ease(cl(f / .55)); up = ease(cl((f - .55) / .45)); g = cl((f - .0) / .55)
        x = cen[i] + (cen[i + 1] - cen[i]) * mv; y = lv[i] if f < .3 else lv[i] + (lv[i + 1] - lv[i]) * ease(cl((f - .3) / .6)); boat(d, x, y - 4, 88)
        q = eout(ramp(t, wf(k, 'yigirma'), .7))
        if q > 0: d.line((1200, 800, 1200, 800 - 330 * q), fill=YEL + (255,), width=8); T(d, (1225, 630 - 20), '26 m', font(BLK, 96), fill=YEL, anchor='lm', stroke=6, alpha=255 * q)
        source(d, 'History.com (85 fut ≈ 26 m, ~50 mil ≈ 80 km)'); return
    if k == 'r5a2':
        cx, cy, R, lo, la = 1330, 560, 400, -82, 0
        def path(pts, p, col, wd):
            q = []
            for (a, b), (c, e) in zip(pts, pts[1:]):
                for j in range(14): q.append((a + (c - a) * j / 14, b + (e - b) * j / 14))
            q.append(pts[-1]); m = int(len(q) * p); xy = [gpt(a, b, cx, cy, R, lo, la)[:2] for a, b in q[:max(m, 1)]]
            if len(xy) > 1: d.line(xy, fill=col + (255,), width=wd, joint='curve')
            if 1 < len(xy): x, y = xy[-1]; d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=WH + (255,))
        far = [(-73, 40), (-60, 20), (-35, 0), (-32, -10), (-40, -25), (-55, -42), (-65, -56), (-76, -50), (-78, -30), (-86, 0), (-108, 18), (-123, 37)]; near = [(-73, 40), (-74, 20), (-79.9, 9.3), (-79.5, 8.5), (-90, 11), (-108, 18), (-123, 37)]
        path(far, ease(ramp(t, ws(k) + .2, dur * .55)), RED, 10); path(near, ease(ramp(t, wf(k, 'Bu'), 1.6)), YEL, 12)
        T(d, (80, 330), 'KANALSIZ', font(BLK, 90), fill=RED, anchor='lm', stroke=6); T(d, (80, 420), "butun Janubiy Amerika atrofidan", font(XB, 46), anchor='lm')
        a = ramp(t, wf(k, 'Bu'), .3); T(d, (80, 580), 'KANAL BILAN', font(BLK, 90), fill=YEL, anchor='lm', alpha=255 * a, stroke=6); T(d, (80, 670), 'minglab kilometr qisqa', font(XB, 46), anchor='lm', alpha=255 * a); source(d, "Panama kanali ma'muriyati (pancanal.com); yo'nalish sxematik"); return
    if k == 'r5b': stat(d, t, wf(k, 'yigirma'), 0, 25000, 'ishchi halok bo\'lgan (ikki davrda)', pre='~', col=WH); source(d, 'History.com: ~20 000 (1881–1889) + 5 855 (1904–1913)'); return
    if k == 'r5c': stat(d, t, wf(k, 'Ming'), 0, '1928', 'Richard Halliburton'); stat(d, t, wf(k, "o'ttiz"), 1, 36, "kanalni suzib o'tish narxi", suf=' SENT'); source(d, 'Guinness World Records'); return
    if k == 'r4a':
        stat(d, t, ws(k) + .2, 0, '1939', 'yil, avgust'); stat(d, t, wf(k, 'Bir'), 1, 160000, 'kishi'); stat(d, t, wf(k, 'ketmon'), 2, 'Ketmon', 'va belkurak bilan'); source(d, 'Tashkent Times 01.08.2019; Great Fergana Canal (Vikipediya)')
        m = int(160 * ramp(t, wf(k, 'Bir') - .1, 1.8))
        for i in range(160):
            x = 1030 + (i % 16) * 50; y = 285 + (i // 16) * 60; c = YEL if i < m else (40, 84, 120); sw = math.sin(t * 5 + i) * 6 if i < m else 0
            d.ellipse((x - 9, y - 22, x + 9, y - 4), fill=c + (255,)); d.rounded_rectangle((x - 12, y - 2, x + 12, y + 24), 6, fill=c + (255,)); d.line((x + 8, y + 10, x + 22, y - 10 + sw), fill=(WH if i < m else c) + (255,), width=3)
        T(d, (1405, 215), '1 belgi = 1 000 kishi', font(XB, 44)); return
    if k == 'r4q': question(d, t, lt, '270 KM KANAL — NECHA KUNDA?\n1 YIL?   3 YIL?'); return
    if k == 'r4b':
        p = ramp(t, ws(k) - .05, 1.0); m = int(round(45 * p))
        for i in range(45):
            x = 130 + (i % 9) * 100; y = 235 + (i // 9) * 126; on = i < m; d.rounded_rectangle((x, y, x + 88, y + 112), 12, fill=(YEL if on else (30, 70, 104)) + (255,)); T(d, (x + 44, y + 58), str(i + 1), font(BLK, 46), fill=INK if on else GR, sh=0)
        T(d, (1430, 400), '%d KUN!' % m, font(BLK, 190), fill=YEL, stroke=10); q = ramp(t, wf(k, 'kuniga'), .3); T(d, (1430, 590), 'kuniga ~6 km', font(BLK, 92), alpha=255 * q, stroke=6); T(d, (1430, 690), '270 km / 45 kun', font(XB, 50), fill=GR, alpha=255 * q); source(d, 'Tashkent Times 01.08.2019; kun.uz 06.04.2021 (45 kun)'); return
    if k == 'r4c': stat(d, t, wf(k, "O'n"), 0, 18, "m³ tuproq, asosan qo'lda", suf=' mln', pre='~'); stat(d, t, wf(k, "o'n", 1), 1, 14, 'ta ekskavator, xolos'); source(d, 'Tashkent Times 01.08.2019'); return
    if k == 'r4c2': stat(d, t, wf(k, 'mingdan'), 0, 1000, 'suv inshooti', suf='+'); stat(d, t, wf(k, 'bir'), 1, 101, "ko'prik"); source(d, 'Tashkent Times 01.08.2019'); return
    if k == 'r4d': pop(d, t, wf(k, 'Balki'), (W // 2, 430), "BOBONGIZ HAM U YERDA ISHLAGANMI?", 76); pop(d, t, wf(k, 'Izohda'), (W // 2, 590), "IZOHDA YOZING", 76, bg=CY); return
    if k == 'r3a':
        stat(d, t, wf(k, 'yigirma'), 0, 21196, 'barcha qismlari jami (2012)', suf=' km', dur=2.2, y0=300); q = eout(ramp(t, wf(k, 'Bu'), 1.5)); cx, cy, R = 1400, 540, 400
        d.arc((cx - R, cy - R, cx + R, cy + R), 0, 360, fill=WH + (70,), width=14)
        if q > 0: d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * .529 * q, fill=YEL + (255,), width=22)
        stat(d, t, wf(k, 'Bu'), 1, 53, 'Yer aylanasidan (40 075 km)', pre='~', suf='%', y0=300, col=CY); source(d, "Xitoy Madaniy meros boshqarmasi, 2012 (Live Science, Bloomberg)"); return
    if k == 'r3a2': stat(d, t, wf(k, "o'n"), 0, 15, 'viloyat hududidan o\'tadi'); source(d, 'Live Science'); return
    if k == 'r3b':
        T(d, (W // 2, 300), "KOSMOSDAN KO'RINADIMI?", font(BLK, 110), fill=YEL, stroke=8); b = back(ramp(t, wf(k, 'Aslida'), .4))
        if b > .05: pill(d, (W // 2, 500), 'DEYARLI YO\'Q', font(BLK, 130 * b), bg=RED, fg=WH)
        a = ramp(t, wf(k, 'Xitoyning'), .4); pill(d, (W // 2, 700), "Yan Livey ham devorni ko'rmagan", font(XB, 60), bg=INK, fg=WH, alpha=235 * a); source(d, 'Scientific American; Al Jazeera 17.10.2003'); return
    if k == 'r3c': stat(d, t, wf(k, 'uzun,'), 0, 'UZUN', 'minglab kilometr'); stat(d, t, wf(k, 'ingichka'), 1, 'INGICHKA', "rangi yerga juda o'xshash", col=CY); source(d, 'Scientific American'); return
    if k == 'r2a': stat(d, t, wf(k, 'Ginnes'), 0, 'GINNES REKORDI', 'eng qimmat buyum'); stat(d, t, wf(k, 'yuz'), 1, 100, 'umumiy narxi', pre='$', suf=' mlrd+'); source(d, 'Guinness World Records'); return
    if k == 'r2b': stat(d, t, wf(k, 'qirqdan'), 0, 42, "yig'ish parvozi"); stat(d, t, wf(k, 'bir'), 1, 109, 'uzunligi — futbol maydonidek', suf=' m'); source(d, 'NASA: Space Station Facts and Figures'); return
    if k == 'r2c2': stat(d, t, wf(k, "to'rt"), 0, 420, "og'irligi", suf=' t', pre='~'); stat(d, t, wf(k, 'Ikki'), 1, '2000', "yil noyabrdan beri doim odam bor"); source(d, 'NASA (419 725 kg)'); return
    if k == 'r2c':
        T(d, (W // 2, 190), '1 SONIYADA 8 KM', font(BLK, 100), fill=YEL, stroke=6); an = -2.6 + lt * .16; x = 960 + 640 * math.cos(an); y = 1140 + 640 * math.sin(an)
        d.arc((320, 500, 1600, 1780), 180, 360, fill=CY + (130,), width=4); d.rectangle((x - 52, y - 5, x + 52, y + 5), fill=WH + (255,))
        for s in (-48, -24, 24, 48): d.rectangle((x + s - 9, y - 34, x + s + 9, y + 34), fill=YEL + (255,))
        t0 = wf(k, "o'n"); m = int(16 * ramp(t, t0 - .3, 1.3))
        for i in range(m):
            xx = 210 + i * 100; d.ellipse((xx - 34, 296, xx + 34, 364), fill=(255, 176, 40, 255)); T(d, (xx, 330), str(i + 1), font(BLK, 36), fill=INK, sh=0)
        pop(d, t, t0 + .7, (W // 2, 440), '16 MARTA QUYOSH CHIQISHI', 56); source(d, 'NASA: sutkada 16 marta aylanadi'); return
    if k == 'r2d':
        if t < wf(k, 'Endi') - .1: T(d, (W // 2, 350), 'BIZ: 1 TONG', font(BLK, 120), stroke=8); T(d, (W // 2, 520), 'ULAR: 16 TONG', font(BLK, 150), fill=YEL, stroke=9, alpha=255 * ramp(t, wf(k, 'ular'), .3))
        else: T(d, (W // 2, 450), "ENDI — 1-O'RIN!", font(BLK, 170 * back(ramp(t, wf(k, 'Endi'), .4)) + 4), fill=YEL, stroke=10)
        return
    if k == 'r1a': stat(d, t, wf(k, 'ikki'), 0, 2335, 'uzunligi', suf=' m'); stat(d, t, wf(k, 'bir'), 1, 181, 'balandligi', suf=' m'); stat(d, t, wf(k, 'Bu'), 2, 22500, 'dunyodagi eng katta elektr stansiya', suf=' MVt'); source(d, 'USGS; Three Gorges Dam (Vikipediya)'); return
    if k == 'r1b':
        title(d, "1 YILDA QANCHA ELEKTR? (MLRD kVt·soat)", 190, 70); bars(d, t, (("Uch dara to'g'oni (2020)", 111.8, '111,8', YEL, wf(k, 'bir')), ("Butun O'zbekiston (2025)", 86.7, '86,7', CY, wf(k, 'sakson'))), y0=330, dy=220, mw=1340)
        pop(d, t, wf(k, 'Bitta'), (W // 2, 845), "1 TO'G'ON BUTUN DAVLATDAN KO'P!", 72); source(d, 'China Daily 01.01.2021; spot.uz 03.01.2026'); return
    if k == 'r1b2': stat(d, t, wf(k, 'uch'), 0, 3000, 'gacha bo\'lgan kemalar', suf=' TONNA'); stat(d, t, wf(k, 'bir'), 1, 113, "balandga ko'taradi", suf=' m'); source(d, 'Three Gorges Dam ship lift (Vikipediya); rasmda: kema shlyuzi'); return
    if k == 'r1c': stat(d, t, wf(k, 'bir'), 0, 1.13, "odam ko'chirilgan (1,13–1,4 mln)", dec=2, suf=' mln+', col=WH); source(d, 'National Geographic (~1,3 mln); Vikipediya (1,13–1,4 mln)'); return
    if k == 'r1d': stat(d, t, wf(k, 'qirq'), 0, 40, 'tonna suv (to\'la bo\'lganda)', suf=' MLRD', pre='~'); source(d, 'NASA / JPL (40 km³). Rasm: NASA, 1987 va 2006'); return
    if k == 'r1e':
        tw = wf(k, "Qo'lini"); te = wf(k, 'Yer'); op = ease(ramp(t, tw, .7)); cx, gy = 520, 850
        # spin phase: fast -> slow
        ph = 9 * min(lt, tw - ws(k) + .1) + (3.2 * max(0, t - tw)); L = 190 * op + 40; c = math.cos(ph)
        d.ellipse((cx - 250, gy - 24, cx + 250, gy + 34), fill=(150, 210, 235, 255)); d.line((cx, gy - 5, cx, gy - 150), fill=WH + (255,), width=26); d.line((cx - 26 * c, gy, cx, gy - 160), fill=WH + (255,), width=20)
        d.polygon([(cx - 90 * abs(c) - 34, gy - 150), (cx + 90 * abs(c) + 34, gy - 150), (cx, gy - 260)], fill=OR + (255,)); d.line((cx, gy - 160, cx, gy - 350), fill=OR + (255,), width=52); d.ellipse((cx - 44, gy - 460, cx + 44, gy - 372), fill=(255, 214, 180, 255))
        yy = gy - 330; hand = 70 * (1 - op)
        for s in (-1, 1): d.line((cx, yy, cx + s * L * c, yy - hand), fill=(255, 214, 180, 255), width=22); d.ellipse((cx + s * L * c - 15, yy - hand - 15, cx + s * L * c + 15, yy - hand + 15), fill=YEL + (255,))
        T(d, (cx, 225), 'TEZ' if op < .5 else 'SEKINROQ', font(BLK, 92), fill=CY if op < .5 else YEL, stroke=6)
        a = ramp(t, te, .4)
        T(d, (1370, 225), 'YER HAM SHUNDAY', font(BLK, 76), alpha=255 * a, stroke=6)
        if t >= wf(k, "Og'irlik"):
            q = ease(ramp(t, wf(k, "Og'irlik"), 1.5)); x, y = 1370 + 250 + 110 * q, 560 - 60 * q; d.line((1370, 560, x, y), fill=YEL + (255,), width=8); d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=CY + (255,)); T(d, (x, y), 'SUV', font(BLK, 28), fill=INK, sh=0)
        pop(d, t, wf(k, 'aylanish'), (1370, 875), 'AYLANISH SEKINLASHADI', 60); return
    if k == 'r1f':
        T(d, (80, 250), '1 KUN UZAYADI:', font(BLK, 92), anchor='lm', stroke=6); b = back(ramp(t, wf(k, 'soniyaning'), .4))
        if b > .05: T(d, (80, 420), '0,06', font(BLK, 210 * b), fill=YEL, anchor='lm', stroke=10); T(d, (80, 570), 'MIKROSONIYA', font(BLK, 96), fill=YEL, anchor='lm', stroke=6)
        T(d, (80, 690), '= 0,000 000 06 soniya', font(XB, 62), anchor='lm', alpha=255 * ramp(t, wf(k, 'milliarddan'), .4)); source(d, 'NASA / JPL, 10.01.2005 (Benjamin F. Chao), suv ombori to\'la bo\'lganda'); return
    if k == 'r1g':
        T(d, (W // 2, 190), "BITTA TO'G'ON", font(BLK, 110), fill=YEL, stroke=8, alpha=255 * ramp(t, wf(k, 'Inson'), .3)); T(d, (W // 2, 860), 'BUTUN SAYYORA', font(BLK, 110), stroke=8, alpha=255 * ramp(t, wf(k, 'butun'), .3)); return
    if k == 'o1':
        title(d, 'SIZNINGCHA, QAYSI BIRI №1?', 110, 76); tiles(ov, d, t, ws(k) - .1, step=.05, hl=(int(t * 3) % 10 + 1,)); return
    if k == 'o2':
        title(d, 'KEYINGI VIDEO', 180, 84); panel(d, (420, 260, 1500, 840), 240, outline=YEL, ow=7); T(d, (W // 2, 420), "O'ZBEKISTON", font(BLK, 120), fill=CY, stroke=6); T(d, (W // 2, 560), 'VA TURKIYA', font(BLK, 120), fill=WH, stroke=6); T(d, (W // 2, 690), '8 TA RAQAMDA', font(BLK, 76), fill=YEL, stroke=5)
        y = 775 + 6 * math.sin(t * 5); d.polygon([(W // 2 - 26, y - 34), (W // 2 - 26, y + 34), (W // 2 + 36, y)], fill=OR + (255,)); pill(d, (W // 2, 905), "OBUNA BO'LING — TAQQOS", font(BLK, 56), bg=OR, fg=INK, alpha=255 * ramp(lt, 1, .4)); return
    raise KeyError(k)
# ---------- HUD / captions
def hud(d, t, n, k):
    s = NAMES[n]; f = font(BLK, 40); w = d.textlength(s, font=f); bw = 92 if n == 10 else 74
    panel(d, (36, 34, 36 + bw + w + 46, 100), 205, r=14); d.rounded_rectangle((36, 34, 36 + bw, 100), 14, fill=YEL + (255,)); T(d, (36 + bw / 2, 68), str(n), font(BLK, 48), fill=INK, sh=0); T(d, (36 + bw + 22, 68), s, f, anchor='lm', sh=0)
    for i in range(10): d.rounded_rectangle((38 + i * 52, 112, 82 + i * 52, 122), 5, fill=(YEL if 10 - i >= n else (120, 140, 160)) + (255 if 10 - i >= n else 130,))
PHR = []; cur = []
for i, w in enumerate(ALLW):
    if cur and w[3] != ALLW[cur[-1]][3]: PHR.append(cur); cur = []
    cur.append(i)
    if len(cur) >= 6 or (w[2][-1] in '.!?:,' and len(cur) >= 3) or w[2][-1] in '.!?': PHR.append(cur); cur = []
if cur: PHR.append(cur)
SPAN = [(ALLW[p[0]][0] - .05, min(ALLW[p[-1]][1] + .25, (ALLW[PHR[i + 1][0]][0] - .05) if i + 1 < len(PHR) else 1e9), p) for i, p in enumerate(PHR)]
def captions(d, t):
    for a, b, p in SPAN:
        if a <= t < b: break
    else: return
    f = font(XB, 46); ww = [ALLW[i][2] for i in p]; wd = [d.textlength(w + ' ', font=f) for w in ww]; tw = sum(wd); x = W // 2 - tw / 2; y = 968
    d.rounded_rectangle((x - 22, y - 36, x + tw + 8, y + 36), 14, fill=(0, 0, 0, 185))
    for i, w, q in zip(p, ww, wd):
        on = ALLW[i][0] - .03 <= t < max(ALLW[i][1], ALLW[i][0] + .12); d.text((x, y), w, font=f, fill=(YEL if on else WH) + (255,), anchor='lm'); x += q
def cred(k):
    if k == 'NASA': return 'Rasm: NASA Blue Marble (PD)'
    c = CRED[k]; a = ("noma'lum" if 'Unknown' in c['artist'] else c['artist']).split(' from ')[0].split(',')[0].split('(')[0].strip()[:30] or "noma'lum"; l = c['lic'].replace('Public domain', 'PD'); return 'Foto: %s / %s' % (a, l)
def frame(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s; arr, ph = base(k, t, lt, e - s)
    if k == 'r1e': globe(arr, 1370, 560, 270, 100 - 60 * min(lt, wf('r1e', "Og'irlik") - ws(k)) - 25 * max(0, t - wf('r1e', "Og'irlik")), 18)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); sc(k, t, lt, e - s, ov, d)
    n = rank_of(k)
    if n and k != 'r%d' % n: hud(d, t, n, k)
    if t > 3.2: captions(d, t)
    T(d, (W - 36, H - 24), 'TAQQOS', font(BLK, 30), anchor='rm', alpha=200, sh=0)
    if ph: T(d, (36, H - 26), cred(ph), font(SB, 24), fill=(205, 214, 228), anchor='lm', alpha=215, sh=2)
    d.rectangle((0, H - 6, int(W * t / TOTAL), H), fill=YEL + (255,))
    im = Image.fromarray(arr).convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
def main():
    cmd = sys.argv[1]
    if cmd == 'info':
        print('TOTAL', round(TOTAL, 2))
        for s, e, k in SCENES: print('%7.2f %5.2f %s' % (s, e - s, k))
        json.dump({'total': TOTAL, 'scenes': SCENES, 'off': OFF}, open(os.path.join(D, 'timeline.json'), 'w'), indent=0)
    elif cmd == 'still':
        os.makedirs(os.path.join(D, 'prev'), exist_ok=True)
        for x in sys.argv[2].split(','): frame(float(x)).save(os.path.join(D, 'prev', 'p_%06.2f.jpg' % float(x)), quality=85)
    elif cmd == 'render':
        i, n = int(sys.argv[2]), int(sys.argv[3]); N = int(math.ceil(TOTAL * FPS)); a = N * i // n; b = N * (i + 1) // n
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', os.path.join(D, 'part_%d.mp4' % i)], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(frame(f / FPS).tobytes())
            if (f - a) % 600 == 0: print('part', i, f - a, '/', b - a, flush=True)
        p.stdin.close(); p.wait()
if __name__ == '__main__': main()
