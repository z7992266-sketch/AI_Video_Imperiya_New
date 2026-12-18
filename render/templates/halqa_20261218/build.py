# Taqqos "Halqa" #3 — Ashara mubashshara + 20 mashhur sahoba. Own PIL motion graphics (ring + pointer + card),
# no photos, no figures, no music (very soft ambient pad only).
# usage: python3 build.py timeline            -> timeline_<mode>.json + voice/mix wav
#        python3 build.py preview t1,t2,...    -> prev/*.jpg
#        python3 build.py render i n           -> <mode>_part_i.mp4 (video only)
#        env HALQA_MODE=reel -> vertical 1080x1920, hook + first 10 companions (name + fact)
import json, math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
MODE = os.environ.get('HALQA_MODE', 'long')
REEL = MODE == 'reel'
W, H = (1080, 1920) if REEL else (1920, 1080)
FPS = 30
MEDIA = '/home/claude/media'
FONTS = {'b': '/home/claude/rw/render/fonts/Inter-Bold.otf', 'x': '/home/claude/rw/render/fonts/InterDisplay-Black.otf',
         'e': '/home/claude/rw/render/fonts/InterDisplay-ExtraBold.otf', 'ar': '/home/claude/fonts/Amiri-Regular.ttf',
         'arb': '/home/claude/fonts/Amiri-Bold.ttf'}
_fc = {}
def font(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FONTS[k], s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[(k, s)]

GOLD = (232, 193, 110); GOLD2 = (255, 226, 150); WHITE = (250, 246, 238); LAV = (200, 186, 236); SOFT = (170, 160, 205)
BG0 = (5, 16, 34); BG1 = (40, 20, 78)

ST = json.load(open(os.path.join(D, 'segtimes.json')))
CHUNKS = ST['CHUNKS']; SUB = {k: tuple(v) for k, v in ST['SUB'].items()}
ITEMS = json.load(open(os.path.join(D, 'items.json')))
if REEL: ITEMS = ITEMS[:10]
N = len(ITEMS)
SEGS = json.load(open(os.path.join(D, 'segs.json')))
ORDER = [k for k, _ in SEGS]
CH_OF = {}
for ci, C in enumerate(CHUNKS):
    for k in C:
        if k != '_end': CH_OF[k] = ci
if REEL:
    ORDER = ['hook'] + sum([['n%d' % i, 'f%d' % i] for i in range(1, 11)], [])
END = 3.0 if REEL else 8.0

def is_item(k): return k is not None and k[0] in 'nf' and k[1:].isdigit()
def item_no(k): return int(k[1:])

def gap_before(k):
    if k == 'hook': return 0.0
    if k[0] == 'n' and k[1:].isdigit(): return 0.12 if REEL else 1.1
    if k[0] == 'f' and k[1:].isdigit(): return 0.0
    if k.startswith('ch'): return 1.5
    if k == 'outro1': return 1.5
    return 0.3

def build_timeline():
    seg = {}; g = 0.0; pieces = []
    for k in ORDER:
        ci = CH_OF[k]; C = CHUNKS[ci]
        keys = [x for x in C if x != '_end']
        a0 = max(0.0, C[k] - 0.04)
        j = keys.index(k)
        nxt = keys[j + 1] if j + 1 < len(keys) else None
        a1 = (C[nxt] - 0.04) if nxt else C['_end'] + 0.08
        g += gap_before(k)
        seg[k] = dict(t0=g, a0=a0, a1=a1, ch=ci, t1=g + a1 - a0)
        pieces.append((ci, a0, a1, g)); g += a1 - a0
    total = g + END
    sub = {}
    for name, (ci, t) in SUB.items():
        for k in ORDER:
            s = seg[k]
            if s['ch'] == ci - 1 and s['a0'] <= t < s['a1']:
                sub[name] = s['t0'] + t - s['a0']
    tl = dict(seg=seg, total=total, sub=sub, order=ORDER)
    json.dump(tl, open(os.path.join(D, 'timeline_%s.json' % MODE), 'w'), indent=1)
    inputs = []
    for n in range(1, len(CHUNKS) + 1): inputs += ['-i', MEDIA + '/halqa1218_v%d.mp3' % n]
    filt = []; labels = []
    for idx, (ci, a0, a1, t0) in enumerate(pieces):
        filt.append('[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st=%.3f:d=0.03,adelay=%d|%d[p%d]' % (
            ci, a0, a1, max(0, a1 - a0 - 0.03), int(t0 * 1000), int(t0 * 1000), idx))
        labels.append('[p%d]' % idx)
    filt.append(''.join(labels) + 'amix=inputs=%d:normalize=0:dropout_transition=0,apad=whole_dur=%.3f[v]' % (len(labels), total))
    vw = os.path.join(D, 'voice_%s.wav' % MODE)
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[v]', '-ar', '48000', '-ac', '1', vw])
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

def rich(d, x, yc, ln, f, col):
    """centered line; the salawat ligature is drawn with Amiri"""
    if '\ufdfa' not in ln:
        d.text((x, yc), ln, font=f, fill=col, anchor='mm'); return
    fa = font('ar', int(f.size * 1.25)); parts = re.split('(\ufdfa)', ln)
    ws = [d.textlength(p, font=fa if p == '\ufdfa' else f) for p in parts]
    cx = x - sum(ws) / 2
    for p, w in zip(parts, ws):
        if p == '\ufdfa':
            bb = d.textbbox((0, 0), p, font=fa, anchor='ls')
            d.text((cx, yc - (bb[1] + bb[3]) / 2), p, font=fa, fill=col, anchor='ls')
        else: d.text((cx, yc), p, font=f, fill=col, anchor='lm')
        cx += w

def text_layer(lines_spec, width):
    rows = []
    for (txt, fk, sz, col, gapa, ar) in lines_spec:
        f = font(fk, sz)
        if ar:
            while ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f, direction='rtl', language='ar') > width - 30: sz -= 3; f = font(fk, sz)
            rows.append((txt, f, col, int(sz * 1.95), gapa, True))
        else:
            for ln in wrap(txt, f, width - 20):
                rows.append((ln, f, col, int(sz * 1.24), 0, False))
            rows[-1] = rows[-1][:4] + (gapa, False)
    h = sum(r[3] + r[4] for r in rows) + 20
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 10
    for (ln, f, col, lh, gapa, ar) in rows:
        if ar:
            d.text((width // 2, y + int(lh * 0.54)), ln, font=f, fill=col + (255,), anchor='mm', direction='rtl', language='ar')
        else:
            rich(d, width // 2, y + lh // 2, ln, f, col + (255,))
        y += lh + gapa
    glow = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste((90, 80, 200, 255), (0, 0), glow)
    out.alpha_composite(im)
    return out

# ---------------- geometry ----------------
if REEL:
    CX, CY, R = 540, 612, 222
    PTR = 90.0
    PANEL_X, PANEL_W, PANEL_C = 520, 900, 1225
else:
    CX, CY, R = 600, 560, 410
    PTR = 0.0
    PANEL_X, PANEL_W, PANEL_C = 1485, 760, 560
STEP = 360.0 / N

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
        im.paste((60, 70, 160), (0, 0), glow)
        _bg = im
        rnd = random.Random(18)
        for _ in range(300):
            x_, y_ = rnd.uniform(0, W), rnd.uniform(0, H)
            if (not REEL and x_ > 1080) or (REEL and (200 < y_ < 350 or y_ > 900)): continue
            STARS.append((x_, y_, rnd.uniform(0.6, 2.0), rnd.uniform(0, 6.28), rnd.uniform(0.3, 1.2)))
    return _bg

LBL_MAXW = 132
_ring = None
def ring_layer():
    global _ring
    if _ring is None:
        S = 2 * R + 120; c = S / 2
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for rr, wdt, a in [(R + 30, 3, 230), (R + 18, 1, 120), (R - 118, 2, 200), (R - 130, 1, 100)]:
            d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=GOLD + (a,), width=wdt)
        lblS = 30 if not REEL else 34
        for i, it in enumerate(ITEMS):
            a = math.radians(i * STEP)
            x0, y0 = c + (R + 22) * math.cos(a), c + (R + 22) * math.sin(a)
            x1, y1 = c + (R + 30) * math.cos(a), c + (R + 30) * math.sin(a)
            d.line([(x0, y0), (x1, y1)], fill=GOLD + (220,), width=3)
            sz = lblS; f = font('ar', sz)
            tw = d.textlength(it['lab'], font=f, direction='rtl', language='ar')
            while tw > LBL_MAXW and sz > 14:
                sz -= 1; f = font('ar', sz); tw = d.textlength(it['lab'], font=f, direction='rtl', language='ar')
            lab = Image.new('RGBA', (170, 64), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((85, 32), it['lab'], font=f, fill=(225, 205, 160, 220), anchor='mm', direction='rtl', language='ar')
            lab = lab.rotate(-i * STEP, resample=Image.BICUBIC, expand=True)
            rl = R - 50
            px, py = c + rl * math.cos(a), c + rl * math.sin(a)
            im.alpha_composite(lab, (int(px - lab.size[0] / 2), int(py - lab.size[1] / 2)))
            b = math.radians((i + 0.5) * STEP)
            dx, dy = c + (R + 8) * math.cos(b), c + (R + 8) * math.sin(b)
            d.regular_polygon((dx, dy, 4), 4, rotation=45, fill=GOLD + (170,))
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
        pts = []
        for t in range(0, 101):
            u = t / 100
            ang = math.radians(180 - 60 * u)
            pts.append(P(110 + 220 * math.cos(ang), 120 - 220 * math.sin(ang) * 1.05))
        right = [(2 * c - x, y) for (x, y) in reversed(pts)]
        d.line(pts + right[1:], fill=col, width=lw, joint='curve')
        d.line([P(-110, 120), P(-110, 190)], fill=col, width=lw); d.line([P(110, 120), P(110, 190)], fill=col, width=lw)
        d.line([P(-150, 190), P(150, 190)], fill=col, width=lw)
        # hanging lantern (own drawing)
        d.line([P(0, -70), P(0, -28)], fill=col, width=lw)
        d.polygon([P(0, -28), P(-34, 4), P(34, 4)], outline=col, width=lw)
        d.polygon([P(-40, 10), P(40, 10), P(26, 92), P(-26, 92)], outline=col, width=lw)
        d.line([P(0, 10), P(0, 92)], fill=GOLD + (130,), width=max(1, lw // 2))
        d.polygon([P(0, 30), P(14, 52), P(0, 74), P(-14, 52)], fill=GOLD2 + (230,))
        d.line([P(-34, 100), P(34, 100)], fill=col, width=lw)
        d.line([P(0, 100), P(0, 118)], fill=col, width=lw)
        cx_, cy_ = c, c - 190 * k
        r1 = 34 * k
        d.ellipse((cx_ - r1, cy_ - r1, cx_ + r1, cy_ + r1), fill=GOLD + (240,))
        d.ellipse((cx_ - r1 + 14 * k, cy_ - r1 - 6 * k, cx_ + r1 + 14 * k, cy_ + r1 - 6 * k), fill=(0, 0, 0, 0))
        for sx in (-150, 150):
            d.regular_polygon((c + sx * k, c - 120 * k, 9 * k), 4, rotation=0, fill=GOLD + (200,))
            d.regular_polygon((c + sx * k, c - 120 * k, 9 * k), 4, rotation=45, fill=GOLD + (200,))
        glow = im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5))
        out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste((255, 200, 120, 255), (0, 0), glow); out.alpha_composite(im)
        _emb = out
    return _emb

def current_index(t):
    names = [k for k in TL['order'] if k[0] == 'n' and k[1:].isdigit()]
    first = SEG[names[0]]['t0']
    if t < first - 0.9:
        p = t / max(1.0, first - 0.9)
        return -6.0 * (1 - eio(p))
    idx = 0.0; prev = 0
    for k in names:
        n = int(k[1:]) - 1
        s = SEG[k]['t0']
        if t >= s - 0.9:
            tr = (t - (s - 0.9)) / 0.9
            idx = prev + (n - prev) * eio(tr) if tr < 1 else n
            prev = n
        else:
            break
    if t >= TOTAL - END and not REEL:
        idx = (N - 1) + (t - (TOTAL - END)) * 0.35
    return idx

def active_seg(t):
    cur = None
    for k in TL['order']:
        if t >= SEG[k]['t0'] - (0.15 if is_item(k) else 0.0): cur = k
    if t >= TOTAL - END: cur = 'END'
    return cur

_tl = {}
def layer(key, spec, width=None):
    if key not in _tl: _tl[key] = text_layer(spec, width or PANEL_W)
    return _tl[key]

def card_layers(n):
    it = ITEMS[n - 1]
    top = layer('t%d' % n, [(it['ar'], 'arb', 126 if not REEL else 100, GOLD2, 0, True), (it['uz'], 'e', 62 if not REEL else 58, WHITE, 0, False),
                            (it['duo'], 'b', 40 if not REEL else 40, GOLD, 0, False)])
    fact = layer('f%d' % n, [(it['m'], 'b', 44 if not REEL else 48, LAV, 0, False)])
    ref = layer('r%d' % n, [(it['ref'], 'b', 40, SOFT, 0, False)])
    return top, fact, ref

def stack(layers_alpha, gap=16):
    """layers_alpha: [(L, alpha)] -> [(L, alpha, y_top)] vertically centered on PANEL_C"""
    tot = sum(L.size[1] for L, _ in layers_alpha) + gap * (len(layers_alpha) - 1)
    y = PANEL_C - tot // 2; out = []
    for L, a in layers_alpha:
        out.append((L, a, y)); y += L.size[1] + gap
    return out

def appear(t, t0, d=0.35): return ease((t - t0 + 0.1) / d)

def panel_for(k, t):
    """returns [(layer, alpha, y_top)]"""
    if k is None: return []
    if k in ('hook', 'hookb'):
        L = [(layer('h1', [("10 kishiga", 'x', 92 if REEL else 100, GOLD2, 0, False), ("jannat tirikligidayoq", 'x', 62 if REEL else 62, WHITE, 0, False),
                           ("bashorat qilingan", 'x', 62 if REEL else 62, WHITE, 0, False)]), 1.0)]
        if REEL: return stack(L, 16)
        a2 = appear(t, SEG['hookb']['t0']) if k == 'hookb' else 0.0
        L.append((layer('h2', [("Yana bir sahobaning nomi", 'b', 44, LAV, 0, False), ("Samarqand bilan bog'liq", 'x', 60, GOLD2, 0, False)]), a2))
        L.append((layer('h3', [("Kim ekanini bilasizmi?", 'e', 52, WHITE, 0, False)]), appear(t, SUBT['hook_3'])))
        return stack(L, 30)
    if k == 'promise':
        L = [(layer('p1', [("30 sahoba", 'x', 84, GOLD2, 10, False), ("avval o'sha 10 kishi, keyin yana 20 mashhur sahoba", 'b', 44, WHITE, 14, False),
                           ("ismi arabcha yozuvi bilan · hadis raqami ekranda", 'b', 40, LAV, 0, False)]), appear(t, SEG[k]['t0']))]
        L.append((layer('p2', [("Samarqand bilan bog'langan sahoba — eng oxirida", 'e', 46, GOLD2, 0, False)]), appear(t, SUBT['prom_2'])))
        return stack(L, 40)
    if k.startswith('ch'):
        big, small = {1: ("Jannat bashorati berilgan 10 sahoba", "1 – 10"), 2: ("Mashhur sahobalar: ikkinchi o'nta", "11 – 20"), 3: ("Oxirgi o'nta sahoba", "21 – 30")}[int(k[2:])]
        return stack([(layer(k, [(big, 'x', 70, GOLD2, 10, False), (small, 'b', 46, LAV, 0, False)]), appear(t, SEG[k]['t0'], 0.4))])
    if is_item(k):
        n = item_no(k)
        top, fact, ref = card_layers(n)
        a = appear(t, SEG['n%d' % n]['t0'] + 0.15)
        af = appear(t, SEG['f%d' % n]['t0']) if t >= SEG['f%d' % n]['t0'] - 0.1 else 0.0
        L = [(top, a), (fact, af)]
        L.append((ref, af))
        out = stack(L, 14)
        if not REEL:
            top_, bot_ = out[0][2], out[-1][2] + out[-1][0].size[1]
            dy = max(0, 186 - top_) - max(0, bot_ + max(0, 186 - top_) - 946)
            out = [(Lx, al, y + dy) for (Lx, al, y) in out]
        else:
            dy = max(0, 908 - out[0][2]); out = [(Lx, al, y + dy) for (Lx, al, y) in out]
        return [(Lx, al, y + int(18 * (1 - a))) for (Lx, al, y) in out]
    if k == 'outro1':
        s = SEG[k]['t0']
        L = [(layer('o1', [("Qur'onda birinchi muhojir va ansorlar haqida:", 'e', 46, LAV, 0, False)]), appear(t, s))]
        L.append((layer('o2', [("«Alloh ulardan rozi bo'ldi, ular ham Undan rozi bo'ldilar»", 'x', 56, GOLD2, 0, False)]), appear(t, SUBT['o_quote'])))
        L.append((layer('o3', [("Tavba surasi, 100-oyat", 'e', 42, GOLD, 0, False)]), appear(t, SUBT['o_ref'])))
        return stack(L, 34)
    if k == 'outro2':
        s = SEG[k]['t0']
        L = [(layer('q1', [("Qaysi sahobaning hayoti sizga eng ibratli?", 'x', 60, GOLD2, 0, False)]), appear(t, s))]
        L.append((layer('q2', [("Izohda yozing", 'e', 48, WHITE, 0, False)]), appear(t, SUBT['izoh'])))
        L.append((layer('q3', [("Keyingi juma:", 'b', 42, LAV, 6, False), ("Mashhur tobe'inlar", 'e', 56, GOLD2, 0, False)]), appear(t, SUBT['keyingi'])))
        return stack(L, 34)
    if k == 'END':
        s = TOTAL - END
        if REEL:
            return stack([(layer('r_end', [("To'liq video — YouTube:", 'b', 50, LAV, 8, False), ("Taqqos_Uz", 'x', 84, GOLD2, 0, False)]), appear(t, s, 0.4))])
        return stack([(layer('e1', [("Keyingi juma, 18:00", 'b', 44, LAV, 10, False), ("Mashhur tobe'inlar", 'x', 72, GOLD2, 0, False)]), appear(t, s, 0.5)),
                      (layer('e2', [("Obuna bo'ling — Taqqos", 'e', 50, WHITE, 0, False)]), appear(t, s + 0.6, 0.5))], 60)
    return []

def frame(t):
    im = bg().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    for (x, y, r, ph, sp) in STARS:
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(ph + t * sp))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 225, int(190 * a)))
    idx = current_index(t)
    rot = PTR - idx * STEP
    rl = ring_layer()
    rr = rl.rotate(-rot, resample=Image.BICUBIC)
    im.paste(rr, (int(CX - rl.size[0] / 2), int(CY - rl.size[1] / 2)), rr)
    em = emblem()
    eb = 0.85 + 0.15 * math.sin(t * 0.9)
    e2 = em.copy(); e2.putalpha(e2.split()[3].point(lambda v: int(v * eb)))
    im.paste(e2, (int(CX - em.size[0] / 2), int(CY - em.size[1] / 2 + 10)), e2)
    a = math.radians(PTR)
    seg = active_seg(t)
    on_item = is_item(seg)
    settle = 1.0 - min(1.0, abs(idx - round(idx)) * 3)
    hl = (0.6 + 0.4 * math.sin(t * 3.0)) * settle
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    px, py = CX + (R - 50) * math.cos(a), CY + (R - 50) * math.sin(a)
    gd.ellipse((px - 85, py - 42, px + 85, py + 42) if not REEL else (px - 42, py - 85, px + 42, py + 85), fill=(255, 210, 120, int(110 * hl)))
    gl = gl.filter(ImageFilter.GaussianBlur(22))
    im.paste(gl, (0, 0), gl)
    d = ImageDraw.Draw(im, 'RGBA')
    tipr, baser = R + 36, R + 76
    tx, ty = CX + tipr * math.cos(a), CY + tipr * math.sin(a)
    n_ = (-math.sin(a), math.cos(a))
    bx, by = CX + baser * math.cos(a), CY + baser * math.sin(a)
    d.polygon([(tx, ty), (bx + 20 * n_[0], by + 20 * n_[1]), (bx - 20 * n_[0], by - 20 * n_[1])], fill=GOLD2 + (255,))
    k_idx = int(round(idx)) % N
    if settle > 0.05 and (on_item or seg == 'END' or (seg and seg.startswith('ch'))):
        it = ITEMS[k_idx]
        f = font('arb', 34 if not REEL else 30)
        tw = d.textlength(it['lab'], font=f, direction='rtl', language='ar'); sz = 34 if not REEL else 30
        while tw > LBL_MAXW + 6 and sz > 16:
            sz -= 1; f = font('arb', sz); tw = d.textlength(it['lab'], font=f, direction='rtl', language='ar')
        lab = Image.new('RGBA', (180, 70), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((90, 35), it['lab'], font=f, fill=(255, 236, 180, int(255 * settle)), anchor='mm', direction='rtl', language='ar')
        lab = lab.rotate(-PTR, resample=Image.BICUBIC, expand=True)
        lx, ly = CX + (R - 50) * math.cos(a), CY + (R - 50) * math.sin(a)
        im.paste(lab, (int(lx - lab.size[0] / 2), int(ly - lab.size[1] / 2)), lab)
    n_cur = item_no(seg) if on_item else None
    if not REEL:
        hdr = layer('hdr1' if t < SEG['ch2']['t0'] else 'hdr2', [("10 SAHOBA — JANNAT BASHORATI" if t < SEG['ch2']['t0'] else "MASHHUR SAHOBALAR", 'e', 40, GOLD, 0, False)], 860)
        im.paste(hdr, (PANEL_X - hdr.size[0] // 2, 52), hdr)
        if n_cur:
            sec = "1 – 10" if n_cur <= 10 else ("11 – 20" if n_cur <= 20 else "21 – 30")
            cnt = layer('cnt%d' % n_cur, [("%d / %d" % (n_cur, N), 'x', 54, WHITE, 0, False)], 300)
            im.paste(cnt, (PANEL_X - cnt.size[0] // 2, 104), cnt)
    else:
        hdr = layer('hdr', [("JANNAT BASHORATI BERILGAN", 'e', 48, GOLD, 0, False), ("10 SAHOBA", 'x', 54, GOLD2, 0, False)], 1000)
        im.paste(hdr, (540 - hdr.size[0] // 2, 206), hdr)
    for (L, al, y) in panel_for(seg, t):
        if al <= 0: continue
        L2 = L
        if al < 0.999:
            L2 = L.copy(); L2.putalpha(L2.split()[3].point(lambda v: int(v * al)))
        im.paste(L2, (PANEL_X - L.size[0] // 2, int(y)), L2)
    if REEL:
        if n_cur:
            cnt = layer('rcnt%d' % n_cur, [("%d / 10" % n_cur, 'x', 48, WHITE, 0, False)], 200)
            im.paste(cnt, (CX + 90, CY + R + 14), cnt)
        return im
    n_done = 0
    for k in TL['order']:
        if k[0] == 'n' and k[1:].isdigit() and t >= SEG[k]['t0']: n_done = int(k[1:])
    bx0, bx1, by_ = PANEL_X - 330, PANEL_X + 380, 962
    lbl = layer('qx', [("Qalb xotirjamligi", 'b', 40, SOFT, 0, False)], 500)
    im.paste(lbl, ((bx0 + bx1) // 2 - lbl.size[0] // 2, by_ + 20), lbl)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((bx0, by_, bx1, by_ + 14), 7, fill=(255, 255, 255, 40))
    fw = (bx1 - bx0) * n_done / N
    if fw > 4: d.rounded_rectangle((bx0, by_, bx0 + fw, by_ + 14), 7, fill=GOLD + (255,))
    for c in (10, 20):
        xx = bx0 + (bx1 - bx0) * c / N
        d.line([(xx, by_ - 3), (xx, by_ + 17)], fill=(255, 255, 255, 90), width=2)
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
        setup(); os.makedirs(os.path.join(D, os.environ.get('PREVDIR','prev')), exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).save(os.path.join(D, os.environ.get('PREVDIR','prev'), '%s_%07.2f.jpg' % (MODE, float(s))), quality=85)
    elif cmd == 'render':
        setup(); render_part(int(sys.argv[2]), int(sys.argv[3]))
