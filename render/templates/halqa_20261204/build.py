# Taqqos "Halqa" #1 — Allohning 99 go'zal ismi. Own PIL motion graphics (ring + pointer + card), no photos, no music.
# usage: python3 build.py timeline            -> timeline.json + voice.wav (+ mix.wav)
#        python3 build.py preview t1,t2,...    -> prev/*.jpg
#        python3 build.py render i n           -> part_i.mp4 (video only)
#        mode env HALQA_MODE=reel -> vertical 1080x1920 first 10 names
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
MODE = os.environ.get('HALQA_MODE', 'long')
REEL = MODE == 'reel'
W, H = (1080, 1920) if REEL else (1920, 1080)
FPS = 30
FM = '/home/claude/fm/fetch/out'
FONTS = {'b': '/home/claude/rw/render/fonts/Inter-Bold.otf', 'x': '/home/claude/rw/render/fonts/InterDisplay-Black.otf',
         'e': '/home/claude/rw/render/fonts/InterDisplay-ExtraBold.otf', 'ar': FM + '/ist1203_Amiri-Regular.ttf',
         'arb': FM + '/ist1203_Amiri-Bold.ttf'}
_fc = {}
def font(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FONTS[k], s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[(k, s)]

GOLD = (232, 193, 110); GOLD2 = (255, 226, 150); DIM = (150, 120, 80); WHITE = (250, 246, 238); LAV = (200, 186, 236)
BG0 = (12, 6, 32); BG1 = (38, 18, 74)

sys.path.insert(0, D)
from segtimes import CHUNKS, SUB
ITEMS = json.load(open(os.path.join(D, 'items.json')))
SEGS = json.load(open(os.path.join(D, 'segs.json')))
SEGTXT = {k: t for k, t in SEGS}
ORDER = [k for k, _ in SEGS]
CH_OF = {}
for ci, C in enumerate(CHUNKS):
    for k in C:
        if k != '_end': CH_OF[k] = ci
if REEL:
    ORDER = ['hook', 'ch1'] + ['n%d' % i for i in range(1, 11)]
END = 4.0 if REEL else 8.0

def gap_before(k):
    if k == 'hook': return 0.0
    if k.startswith('n'): return 0.45
    if k.startswith('ch'): return 0.7
    if k == 'outro1': return 1.2
    return 0.3

def build_timeline():
    seg = {}; g = 0.0; pieces = []
    for i, k in enumerate(ORDER):
        ci = CH_OF[k]; C = CHUNKS[ci]
        keys = [x for x in C if x != '_end']
        a0 = max(0.0, C[k] - 0.04)
        j = keys.index(k)
        nxt = keys[j + 1] if j + 1 < len(keys) else None
        if REEL and k == 'hook': nxt = 'promise'
        if REEL and k == 'n10': nxt = 'ch2'
        a1 = (C[nxt] - 0.04) if nxt else C['_end'] + 0.05
        g += gap_before(k)
        seg[k] = dict(t0=g, a0=a0, a1=a1, ch=ci, t1=g + a1 - a0)
        pieces.append((ci, a0, a1, g)); g += a1 - a0
    total = g + END
    sub = {}
    for name, (ci, t) in SUB.items():
        # find segment containing it
        for k in ORDER:
            s = seg[k]
            if s['ch'] == ci - 1 and s['a0'] <= t < s['a1']:
                sub[name] = s['t0'] + t - s['a0']
    tl = dict(seg=seg, total=total, sub=sub, order=ORDER)
    json.dump(tl, open(os.path.join(D, 'timeline_%s.json' % MODE), 'w'), indent=1)
    inputs = []
    for n in range(1, 5): inputs += ['-i', FM + '/halqa1204_v%d.mp3' % n]
    filt = []; labels = []
    for idx, (ci, a0, a1, t0) in enumerate(pieces):
        filt.append('[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st=%.3f:d=0.03,adelay=%d|%d[p%d]' % (
            ci, a0, a1, max(0, a1 - a0 - 0.03), int(t0 * 1000), int(t0 * 1000), idx))
        labels.append('[p%d]' % idx)
    filt.append(''.join(labels) + 'amix=inputs=%d:normalize=0:dropout_transition=0,apad=whole_dur=%.3f[v]' % (len(labels), total))
    vw = os.path.join(D, 'voice_%s.wav' % MODE)
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[v]', '-ar', '48000', '-ac', '1', vw])
    # very soft ambient pad (no melody, no beat) + loudnorm
    mix = os.path.join(D, 'mix_%s.wav' % MODE)
    pad = ('sine=f=110:d={T},volume=0.5[a];sine=f=164.8:d={T},volume=0.35[b];sine=f=220:d={T},volume=0.2[c];'
           '[a][b][c]amix=inputs=3:normalize=0,tremolo=f=0.12:d=0.4,lowpass=f=600,volume=0.012,afade=t=in:d=3,afade=t=out:st={F}:d=4[pad]').format(T=total, F=total - 4)
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', vw, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-filter_complex',
                           pad + ';[0:a][pad]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[o]',
                           '-map', '[o]', '-ar', '48000', '-ac', '2', '-t', '%.3f' % total, mix])
    print('total', total)

TL = None
def setup():
    global TL, SEG, TOTAL, SUBT
    TL = json.load(open(os.path.join(D, 'timeline_%s.json' % MODE)))
    SEG = TL['seg']; TOTAL = TL['total']; SUBT = TL['sub']

# ---------------- helpers ----------------
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eio(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def mixc(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def wrap(text, fnt, maxw):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_layer(lines_spec, width):
    """lines_spec: list of (text, fontkey, size, color, gap_after, is_ar). Returns RGBA image width x h, centered lines."""
    rows = []
    for (txt, fk, sz, col, gapa, ar) in lines_spec:
        f = font(fk, sz)
        if ar:
            rows.append((txt, f, col, int(sz * 1.75), gapa, True))
        else:
            for ln in wrap(txt, f, width - 20):
                rows.append((ln, f, col, int(sz * 1.22), 0, False))
            rows[-1] = rows[-1][:4] + (gapa, False)
    h = sum(r[3] + r[4] for r in rows) + 20
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 10
    for (ln, f, col, lh, gapa, ar) in rows:
        if ar:
            d.text((width // 2, y + lh // 2), ln, font=f, fill=col + (255,), anchor='mm', direction='rtl', language='ar')
        else:
            d.text((width // 2, y + lh // 2), ln, font=f, fill=col + (255,), anchor='mm')
        y += lh + gapa
    # soft glow
    glow = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste((120, 70, 200, 255), (0, 0), glow)
    out.alpha_composite(im)
    return out

# ---------------- geometry ----------------
if REEL:
    CX, CY, R = 540, 735, 290
    PTR = 90.0   # pointer angle (deg, clockwise from +x): bottom
    PANEL_X, PANEL_W, PANEL_Y = 540, 960, 1320
else:
    CX, CY, R = 600, 560, 410
    PTR = 0.0
    PANEL_X, PANEL_W, PANEL_Y = 1485, 760, 0
STEP = 360.0 / 99

# background
_bg = None; STARS = []
def bg():
    global _bg
    if _bg is None:
        im = Image.new('RGB', (W, H), BG0); d = ImageDraw.Draw(im)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=mixc(BG0, BG1, (y / H) ** 1.2))
        glow = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(glow)
        gd.ellipse((CX - R - 160, CY - R - 160, CX + R + 160, CY + R + 160), fill=120)
        glow = glow.filter(ImageFilter.GaussianBlur(160))
        im.paste((90, 50, 160), (0, 0), glow)
        _bg = im
        rnd = random.Random(7)
        for _ in range(260 if not REEL else 300):
            x_, y_ = rnd.uniform(0, W), rnd.uniform(0, H)
            if (not REEL and x_ > 1080 and (y_ < 250 or y_ > 900)) or (REEL and (230 < y_ < 380)): continue
            STARS.append((x_, y_, rnd.uniform(0.6, 2.0), rnd.uniform(0, 6.28), rnd.uniform(0.3, 1.2)))
    return _bg

_ring = None
def ring_layer():
    global _ring
    if _ring is None:
        S = 2 * R + 120; c = S / 2
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for rr, wdt, a in [(R + 30, 3, 230), (R + 18, 1, 120), (R - 118, 2, 200), (R - 130, 1, 100)]:
            d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=GOLD + (a,), width=wdt)
        lblS = 15 if REEL else 19
        for i, it in enumerate(ITEMS):
            a = math.radians(i * STEP)
            # tick
            x0, y0 = c + (R + 22) * math.cos(a), c + (R + 22) * math.sin(a)
            x1, y1 = c + (R + 28) * math.cos(a), c + (R + 28) * math.sin(a)
            d.line([(x0, y0), (x1, y1)], fill=GOLD + (200,), width=2)
            # label: radial
            f = font('ar', lblS)
            tw = d.textlength(it['ar'], font=f, direction='rtl', language='ar')
            sz = lblS
            while tw > (110 if REEL else 128) and sz > 11:
                sz -= 1; f = font('ar', sz); tw = d.textlength(it['ar'], font=f, direction='rtl', language='ar')
            lab = Image.new('RGBA', (150, 44), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((75, 22), it['ar'], font=f, fill=(225, 200, 150, 215), anchor='mm', direction='rtl', language='ar')
            lab = lab.rotate(-i * STEP, resample=Image.BICUBIC, expand=True)
            rl = R - 50
            px, py = c + rl * math.cos(a), c + rl * math.sin(a)
            im.alpha_composite(lab, (int(px - lab.size[0] / 2), int(py - lab.size[1] / 2)))
            # dot between labels
            b = math.radians((i + 0.5) * STEP)
            dx, dy = c + (R + 8) * math.cos(b), c + (R + 8) * math.sin(b)
            d.ellipse((dx - 1.6, dy - 1.6, dx + 1.6, dy + 1.6), fill=GOLD + (150,))
        _ring = im
    return _ring

_emb = None
def emblem():
    """mosque-arch + dome + crescent line art (own drawing, no figures)"""
    global _emb
    if _emb is None:
        S = 2 * (R - 140); c = S / 2
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        k = S / 540.0
        col = GOLD + (235,)
        def P(x, y): return (c + x * k, c + y * k)
        lw = max(3, int(4 * k))
        # outer pointed arch
        pts = []
        for t in range(0, 101):
            u = t / 100
            # left side from base to apex (pointed arch: two arcs)
            ang = math.radians(180 - 60 * u)
            pts.append(P(110 + 220 * math.cos(ang), 120 - 220 * math.sin(ang) * 1.05))
        right = [(2 * c - x, y) for (x, y) in reversed(pts)]
        d.line(pts + right[1:], fill=col, width=lw, joint='curve')
        d.line([P(-110, 120), P(-110, 190)], fill=col, width=lw); d.line([P(110, 120), P(110, 190)], fill=col, width=lw)
        d.line([P(-150, 190), P(150, 190)], fill=col, width=lw)
        # dome inside
        d.arc((c - 70 * k, c - 10 * k, c + 70 * k, c + 130 * k), 180, 360, fill=col, width=lw)
        d.line([P(-70, 60), P(-70, 150)], fill=col, width=lw); d.line([P(70, 60), P(70, 150)], fill=col, width=lw)
        d.line([P(-70, 150), P(70, 150)], fill=col, width=lw)
        d.line([P(0, -10), P(0, -40)], fill=col, width=lw)
        # crescent on top of arch apex
        cx_, cy_ = c, c - 190 * k
        r1 = 34 * k
        d.ellipse((cx_ - r1, cy_ - r1, cx_ + r1, cy_ + r1), fill=GOLD + (240,))
        d.ellipse((cx_ - r1 + 14 * k, cy_ - r1 - 6 * k, cx_ + r1 + 14 * k, cy_ + r1 - 6 * k), fill=(0, 0, 0, 0))
        # small 8-point star rows
        for sx in (-150, 150):
            d.regular_polygon((c + sx * k, c - 120 * k, 9 * k), 4, rotation=0, fill=GOLD + (200,))
            d.regular_polygon((c + sx * k, c - 120 * k, 9 * k), 4, rotation=45, fill=GOLD + (200,))
        glow = im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5))
        out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste((255, 200, 120, 255), (0, 0), glow); out.alpha_composite(im)
        _emb = out
    return _emb

# ---------------- state ----------------
def item_seg_start(n):
    return SEG['n%d' % n]['t0']

def current_index(t):
    """returns float ring index (0-based) incl. transitions"""
    idx = 0.0
    names = [k for k in TL['order'] if k.startswith('n')]
    # hook/promise: drift toward item 0
    first = SEG[names[0]]['t0']
    if t < first - 0.6:
        p = t / max(1.0, first - 0.6)
        return -14.0 * (1 - eio(p))  # rotates 14 slots
    prev = 0
    for k in names:
        n = int(k[1:]) - 1
        s = SEG[k]['t0']
        if t >= s - 0.6:
            prev_val = prev
            tr = (t - (s - 0.6)) / 0.6
            idx = prev_val + (n - prev_val) * eio(tr) if tr < 1 else n
            prev = n
        else:
            break
    if t >= TOTAL - END and not REEL:
        # end screen: slow continuous rotation
        idx = 98 + (t - (TOTAL - END)) * 0.6
    return idx

def active_seg(t):
    cur = None
    for k in TL['order']:
        if t >= SEG[k]['t0'] - (0.15 if k.startswith('n') else 0.0): cur = k
    if t >= TOTAL - END: cur = 'END'
    return cur

# cached text layers
_tl = {}
def layer(key, spec, width=None):
    if key not in _tl: _tl[key] = text_layer(spec, width or PANEL_W)
    return _tl[key]

def chapter_of(n): return (n - 1) // 10 + 1

def item_layer(n):
    it = ITEMS[n - 1]
    big = 150 if not REEL else 112
    if len(it['ar']) > 14: big = 104 if not REEL else 84
    spec = [(it['ar'], 'arb', big, GOLD2, 6, True),
            (it['uz'], 'e', 78 if not REEL else 70, WHITE, 10, False),
            (it['m'], 'b', 46 if not REEL else 46, LAV, 0, False)]
    return layer('n%d' % n, spec)

def panel_for(k, t):
    """return list of (layer, alpha, yoffset)"""
    out = []
    if k is None: return out
    if k == 'hook':
        a = 1.0
        out.append((layer('h1', [("99 ism —", 'x', 92, GOLD2, 0, False), ("jannat va'dasi", 'x', 76, WHITE, 0, False)]), a, -250 if not REEL else -40))
        tq = SUBT.get('hook_quote', 6.8)
        if t >= tq - 0.2:
            out.append((layer('h2', [("«Allohning to'qson to'qqizta, yuzdan bitta kam ismi bor. Kim ularni yod olsa, jannatga kiradi»", 'b', 42 if not REEL else 38, LAV, 0, False)]), ease((t - tq + 0.2) / 0.5), 0 if not REEL else 190))
        ts = SUBT.get('hook_src', 14.1)
        if t >= ts - 0.1:
            out.append((layer('h3', [("Imom Buxoriy (2736) · Imom Muslim (2677)", 'b', 34, GOLD, 0, False)]), ease((t - ts + 0.1) / 0.4), 190 if not REEL else 400))
        return out
    if k == 'promise':
        a = ease((t - SEG[k]['t0']) / 0.4)
        out.append((layer('p1', [("Har bir ism:", 'e', 56, GOLD2, 18, False), ("arabcha yozuvi · talaffuzi · ma'nosi", 'b', 44, WHITE, 0, False)]), a, -200))
        tc = SUBT.get('prom_ch', 1e9)
        if t >= tc - 0.1:
            out.append((layer('p2', [("10 ta bo'lim — birga takrorlang", 'b', 44, LAV, 0, False)]), ease((t - tc + 0.1) / 0.4), 10))
        te = SUBT.get('prom_end', 1e9)
        if t >= te - 0.1:
            out.append((layer('p3', [("«Yod olish» nima? — oxirida", 'e', 50, GOLD2, 0, False)]), ease((t - te + 0.1) / 0.4), 170))
        return out
    if k.startswith('ch'):
        c = int(k[2:])
        a = ease((t - SEG[k]['t0'] + 0.3) / 0.4)
        lo, hi = (c - 1) * 10 + 1, min(99, c * 10)
        out.append((layer(k, [("%d-o'ntalik" % c if c < 10 else "Oxirgi to'qqizta", 'x', 96, GOLD2, 10, False),
                              ("%d – %d ismlar" % (lo, hi), 'b', 46, LAV, 0, False)]), a, -40))
        if c == 6:
            out.append((layer('half', [("Yarmidan o'tdik", 'b', 40, WHITE, 0, False)]), a, -230))
        return out
    if k.startswith('n'):
        n = int(k[1:]); s = SEG[k]['t0']
        a = ease((t - s + 0.15) / 0.35)
        out.append((item_layer(n), a, int(18 * (1 - a))))
        return out
    if k == 'outro1':
        s = SEG[k]['t0']
        out.append((layer('o1', [("«Yod olish» nima?", 'x', 74, GOLD2, 0, False)]), ease((t - s) / 0.4), -340))
        ta = SUBT.get('ahsoho', 1e9)
        if t >= ta - 0.1:
            out.append((layer('o2', [("أَحْصَاهَا", 'arb', 92, GOLD2, 0, True), ("«ahsoho»", 'b', 40, LAV, 0, False)]), ease((t - ta + 0.1) / 0.4), -140))
        for j, (key, txt) in enumerate([('lv1', "1. Yod olish"), ('lv2', "2. Ma'nosini tushunish"), ('lv3', "3. Shu ismlar bilan duo qilish")]):
            tt = SUBT.get(key, 1e9)
            if t >= tt - 0.1:
                out.append((layer('o3' + key, [(txt, 'e', 48, WHITE, 0, False)]), ease((t - tt + 0.1) / 0.35), 40 + j * 72))
        tm = SUBT.get('razzoq', 1e9)
        if t >= tm - 0.1:
            out.append((layer('o4', [("«Yo Razzoq» · «Yo G'affor»", 'e', 48, GOLD2, 0, False)]), ease((t - tm + 0.1) / 0.35), 290))
        return out
    if k == 'outro2':
        s = SEG[k]['t0']
        out.append((layer('q1', [("Tartib: Imom Termiziy rivoyati (3507)", 'b', 40, LAV, 0, False)]), ease((t - s) / 0.4), -280))
        tq = SUBT.get('savol', 1e9)
        if t >= tq - 0.1:
            out.append((layer('q2', [("Qaysi ism sizga eng yaqin?", 'x', 68, GOLD2, 12, False), ("Izohda yozing 🤍" if False else "Izohda yozing", 'b', 44, WHITE, 0, False)]), ease((t - tq + 0.1) / 0.4), -60))
        tk = SUBT.get('keyingi', 1e9)
        if t >= tk - 0.1:
            out.append((layer('q3', [("Keyingi juma:", 'b', 40, LAV, 6, False), ("Qur'onda nomi zikr qilingan 25 payg'ambar", 'e', 50, WHITE, 0, False)]), ease((t - tk + 0.1) / 0.4), 200))
        return out
    if k == 'END':
        s = TOTAL - END
        if REEL:
            out.append((layer('r_end', [("To'liq video — YouTube:", 'b', 46, LAV, 8, False), ("Taqqos_Uz", 'x', 84, GOLD2, 0, False)]), ease((t - s) / 0.4), 0))
        else:
            out.append((layer('e1', [("Keyingi juma, 18:00", 'b', 44, LAV, 10, False), ("Qur'onda nomi zikr qilingan 25 payg'ambar", 'x', 62, GOLD2, 0, False)]), ease((t - s) / 0.5), -160))
            out.append((layer('e2', [("Obuna bo'ling — Taqqos", 'e', 50, WHITE, 0, False)]), ease((t - s - 0.6) / 0.5), 130))
        return out
    return out

def frame(t):
    im = bg().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    # stars
    for (x, y, r, ph, sp) in STARS:
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(ph + t * sp))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 225, int(190 * a)))
    # ring
    idx = current_index(t)
    rot = PTR - idx * STEP
    rl = ring_layer()
    rr = rl.rotate(-rot, resample=Image.BICUBIC)
    breathe = 1.0
    im.paste(rr, (int(CX - rl.size[0] / 2), int(CY - rl.size[1] / 2)), rr)
    # emblem
    em = emblem()
    eb = 0.85 + 0.15 * math.sin(t * 0.9)
    e2 = em.copy(); e2.putalpha(e2.split()[3].point(lambda v: int(v * eb)))
    im.paste(e2, (int(CX - em.size[0] / 2), int(CY - em.size[1] / 2 + 10)), e2)
    # pointer + highlight at PTR angle
    a = math.radians(PTR)
    seg = active_seg(t)
    on_item = seg is not None and seg.startswith('n')
    settle = 1.0 - min(1.0, abs(idx - round(idx)) * 3)
    hl = (0.6 + 0.4 * math.sin(t * 3.0)) * settle
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    px, py = CX + (R - 50) * math.cos(a), CY + (R - 50) * math.sin(a)
    gd.ellipse((px - 78, py - 40, px + 78, py + 40) if not REEL else (px - 40, py - 78, px + 40, py + 78), fill=(255, 210, 120, int(110 * hl)))
    gl = gl.filter(ImageFilter.GaussianBlur(22))
    im.paste(gl, (0, 0), gl)
    d = ImageDraw.Draw(im, 'RGBA')
    # pointer triangle outside the ring pointing inward
    tipr, baser = R + 36, R + 76
    tx, ty = CX + tipr * math.cos(a), CY + tipr * math.sin(a)
    n_ = (-math.sin(a), math.cos(a))
    bx, by = CX + baser * math.cos(a), CY + baser * math.sin(a)
    tri = [(tx, ty), (bx + 20 * n_[0], by + 20 * n_[1]), (bx - 20 * n_[0], by - 20 * n_[1])]
    d.polygon(tri, fill=GOLD2 + (255,))
    # bright current label redraw at pointer (when settled on an item)
    k_idx = int(round(idx)) % 99
    if settle > 0.05 and (on_item or seg == 'END' or (seg and seg.startswith('ch'))):
        it = ITEMS[k_idx]
        f = font('arb', 24 if not REEL else 22)
        lab = Image.new('RGBA', (170, 50), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((85, 25), it['ar'], font=f, fill=(255, 236, 180, int(255 * settle)), anchor='mm', direction='rtl', language='ar')
        lab = lab.rotate(-PTR, resample=Image.BICUBIC, expand=True)
        lx, ly = CX + (R - 50) * math.cos(a), CY + (R - 50) * math.sin(a)
        im.paste(lab, (int(lx - lab.size[0] / 2), int(ly - lab.size[1] / 2)), lab)
    # header / counter
    if not REEL:
        n_cur = int(seg[1:]) if on_item else None
        hdr = layer('hdr', [("ALLOHNING 99 GO'ZAL ISMI", 'e', 30, GOLD, 0, False)], 760)
        im.paste(hdr, (PANEL_X - hdr.size[0] // 2, 52), hdr)
        if n_cur:
            cnt = layer('cnt%d' % n_cur, [("%d / 99" % n_cur, 'x', 54, WHITE, 0, False), ("%d-o'ntalik" % chapter_of(n_cur), 'b', 28, LAV, 0, False)], 300)
            im.paste(cnt, (PANEL_X - cnt.size[0] // 2, 118), cnt)
    else:
        hdr = layer('hdr', [("ALLOHNING 99 GO'ZAL ISMI", 'e', 40, GOLD, 0, False)], 1000)
        im.paste(hdr, (540 - hdr.size[0] // 2, 250), hdr)
        if on_item:
            n_cur = int(seg[1:])
            cnt = layer('cnt%d' % n_cur, [("%d / 99" % n_cur, 'x', 46, WHITE, 0, False)], 300)
            im.paste(cnt, (540 - cnt.size[0] // 2, 318), cnt)
    # panel layers
    items = panel_for(seg, t)
    # fade-out of item card during the gap before next
    for (L, al, yo) in items:
        if al <= 0: continue
        L2 = L if al >= 0.999 else L.copy()
        if al < 0.999: L2.putalpha(L2.split()[3].point(lambda v: int(v * al)))
        if REEL:
            x = 540 - L.size[0] // 2; y = PANEL_Y - L.size[1] // 2 + yo
            if seg == 'hook':
                y = {-40: 1105, 190: 1335, 400: 318}.get(yo, 1105)
        else:
            x = PANEL_X - L.size[0] // 2; y = 560 - L.size[1] // 2 + yo
        im.paste(L2, (x, y), L2)
    # progress bar "Qalb xotirjamligi" (fills with names)
    n_done = 0
    for k in TL['order']:
        if k.startswith('n') and t >= SEG[k]['t0']: n_done = int(k[1:])
    prog_tgt = n_done / 99.0
    if REEL:
        return im
    if REEL:
        bx0, bx1, by_ = 140, 940, 1560
    else:
        bx0, bx1, by_ = PANEL_X - 380, PANEL_X + 380, 960
    lbl = layer('qx', [("Qalb xotirjamligi", 'b', 26 if not REEL else 32, LAV, 0, False)], 400)
    im.paste(lbl, (bx0 - 12 - (400 - lbl.size[0]) // 2 + 0, by_ - 58), lbl) if False else im.paste(lbl, (bx0 - 110, by_ - 52), lbl)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((bx0, by_, bx1, by_ + 14), 7, fill=(255, 255, 255, 40))
    fw = (bx1 - bx0) * prog_tgt
    if fw > 4: d.rounded_rectangle((bx0, by_, bx0 + fw, by_ + 14), 7, fill=GOLD + (255,))
    for c in range(1, 10):
        xx = bx0 + (bx1 - bx0) * (c * 10) / 99.0
        d.line([(xx, by_ - 3), (xx, by_ + 17)], fill=(255, 255, 255, 90), width=2)
    if not REEL:
        foot = layer('foot', [("Arabcha matn: Termiziy 3507 (sunnah.com) · ma'nolar — ma'no tarjimasi", 'b', 22, (160, 150, 190), 0, False)], 900)
        im.paste(foot, (PANEL_X - foot.size[0] // 2, 1010), foot)
    return im

def render_part(i, n):
    nf = int(round(TOTAL * FPS)); a = nf * i // n; b = nf * (i + 1) // n
    out = os.path.join(D, '%s_part_%d.mp4' % (MODE, i))
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(a, b):
        enc.stdin.write(frame(f / FPS).tobytes())
        if (f - a) % 900 == 0: print(MODE, i, f - a, '/', b - a, flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'timeline': build_timeline()
    elif cmd == 'preview':
        setup(); os.makedirs(os.path.join(D, 'prev'), exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).save(os.path.join(D, 'prev', '%s_%07.2f.jpg' % (MODE, float(s))), quality=85)
    elif cmd == 'render':
        setup(); render_part(int(sys.argv[2]), int(sys.argv[3]))
