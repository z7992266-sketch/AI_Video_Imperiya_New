# Taqqos long 2026-12-03 — "Istig'for raqamlarda". Own PIL motion graphics + licensed photos.
# usage: python3 build.py timeline   -> timeline.json + voice.wav
#        python3 build.py preview t1,t2,...  -> prev/*.jpg
#        python3 build.py render <part> <nparts> -> part_<i>.mp4 (video only)
import json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
BG = (243, 233, 216); BG2 = (234, 220, 196); NAVY = (30, 42, 74); ORANGE = (232, 119, 46)
WHITE = (255, 252, 246); GREY = (150, 150, 160); RED = (196, 64, 44); GREEN = (46, 140, 92)
F = lambda n, s: ImageFont.truetype(os.path.join(D, 'fonts', n), s)
_fc = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fc:
        _fc[k] = F({'b': 'Inter-Bold.otf', 'x': 'InterDisplay-Black.otf', 'e': 'InterDisplay-ExtraBold.otf',
                    'ar': 'ist1203_Amiri-Regular.ttf', 'arb': 'ist1203_Amiri-Bold.ttf'}[kind], size)
    return _fc[k]

SEG = dict(json.load(open(os.path.join(D, 'segtimes.json'))))
AR = json.load(open(os.path.join(D, 'arabic.json')))
ORDER = ['hook', 'promise', 'word', 'h_muslim', 'h_bukhari', 'h_note', 'nuh_intro', 'nuh_text', 'nuh_five', 'nuh_note',
         'hud52', 'hud3', 'anfal', 'weak', 'weak2', 'weak3', 'daily1', 'daily_math', 'daily2', 'daily3', 'sayyid_intro',
         'sayyid_text', 'sayyid_parts', 'sayyid_reward', 'sayyid_two', 'outro', 'cta']
GAP = {'nuh_text': 3.2, 'nuh_five': 0.6, 'hud52': 1.0, 'anfal': 0.8, 'weak': 1.0, 'weak2': 0.5, 'daily1': 0.3,
       'sayyid_intro': 0.4, 'sayyid_text': 4.0, 'sayyid_parts': 0.6, 'sayyid_reward': 0.8, 'outro': 1.0, 'cta': 0.3}
END = 8.0

def build_timeline():
    # audio piece for each segment: from its first word (-0.04) to next segment's first word in the same chunk (or chunk end)
    durs = {1: 140.04, 2: 122.90, 3: 147.56, 4: 112.50}
    pieces = []; g = 0.0; gs = {}
    for i, k in enumerate(ORDER):
        s = SEG[k]; ch = s['chunk']
        a0 = max(0.0, s['s'] - 0.04)
        nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None
        a1 = (SEG[nxt]['s'] - 0.04) if nxt and SEG[nxt]['chunk'] == ch else durs[ch]
        g += GAP.get(k, 0.0)
        gs[k] = dict(t0=g, a0=a0, a1=a1, chunk=ch)
        pieces.append((ch, a0, a1, g))
        g += a1 - a0
    total = g + END
    # words in global time
    words = []
    for k in ORDER:
        o = gs[k]['t0'] - gs[k]['a0']
        for j, w in enumerate(SEG[k]['words']):
            words.append(dict(seg=k, i=j, w=w['w'], s=w['s'] + o, e=w['e'] + o))
    tl = dict(seg=gs, total=total, words=words, pieces=pieces)
    json.dump(tl, open(os.path.join(D, 'timeline.json'), 'w'), ensure_ascii=False)
    # voice track
    filt = []; inputs = []
    for n in range(1, 5): inputs += ['-i', os.path.join(D, 'ist1203_v%d.mp3' % n)]
    labels = []
    for idx, (ch, a0, a1, t0) in enumerate(pieces):
        filt.append('[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03,adelay=%d|%d[p%d]' % (
            ch - 1, a0, a1, max(0, a1 - a0 - 0.03), int(t0 * 1000), int(t0 * 1000), idx))
        labels.append('[p%d]' % idx)
    filt.append(''.join(labels) + 'amix=inputs=%d:normalize=0:dropout_transition=0,apad=whole_dur=%.3f[v]' % (len(labels), total))
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[v]',
                           '-ar', '48000', '-ac', '1', os.path.join(D, 'voice.wav')])
    print('total', total)
    return tl

TL = None
def T(seg, i=0):  # global start time of word i of seg
    return SEG_G[seg]['t0'] + SEG[seg]['words'][i]['s'] - SEG_G[seg]['a0']
def TE(seg, i=-1):
    return SEG_G[seg]['t0'] + SEG[seg]['words'][i]['e'] - SEG_G[seg]['a0']

# ---------------- drawing helpers ----------------
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eob(x):  # ease out back
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def wrap(text, fnt, maxw, d):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def wrap_ar(text, fnt, maxw, d):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt, direction='rtl', language='ar') <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_c(d, xy, s, fnt, fill, anchor='mm'):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)

def ar_block(d, cx, y, text, size, maxw, fill=NAVY, lh=1.55, maxlines=None, draw=True):
    fnt = font('ar', size)
    lines = wrap_ar(text, fnt, maxw, d)
    if maxlines:
        while len(lines) > maxlines and size > 30:
            size -= 2; fnt = font('ar', size); lines = wrap_ar(text, fnt, maxw, d)
    if len(lines) > 1:
        tot = d.textlength(text, font=fnt, direction='rtl', language='ar')
        bw = tot / len(lines) * 1.06
        while True:
            l2 = wrap_ar(text, fnt, bw, d)
            if len(l2) <= len(lines): lines = l2; break
            bw *= 1.04
    if not draw: return y + len(lines) * size * lh
    for i, ln in enumerate(lines):
        d.text((cx, y + i * size * lh), ln, font=fnt, fill=fill, anchor='ma', direction='rtl', language='ar')
    return y + len(lines) * size * lh

def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def shadow_card(img, box, r=34, fill=WHITE, alpha=255):
    x0, y0, x1, y1 = [int(v) for v in box]
    sh = Image.new('L', (x1 - x0 + 80, y1 - y0 + 80), 0)
    ImageDraw.Draw(sh).rounded_rectangle((40, 48, x1 - x0 + 40, y1 - y0 + 48), r, fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste((120, 90, 50), (x0 - 40, y0 - 40), sh)
    ov = Image.new('RGBA', (x1 - x0, y1 - y0), fill + (alpha,))
    m = Image.new('L', ov.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ov.size[0] - 1, ov.size[1] - 1), r, fill=alpha)
    img.paste(fill, (x0, y0), m)

# background: warm beige with slowly drifting soft shapes + faint geometric pattern
_bgbase = None
def bg_base():
    global _bgbase
    if _bgbase is None:
        im = Image.new('RGB', (W + 400, H + 400), BG); d = ImageDraw.Draw(im)
        # faint 8-point star lattice (own pattern)
        for yy in range(0, H + 400, 160):
            for xx in range(0, W + 400, 160):
                cx, cy = xx + (80 if (yy // 160) % 2 else 0), yy
                pts = []
                for k in range(16):
                    rr = 34 if k % 2 == 0 else 16
                    a = math.pi * k / 8
                    pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
                d.polygon(pts, outline=(232, 218, 194), width=3)
        _bgbase = im
    return _bgbase

def background(t, tint=None):
    b = bg_base()
    ox = int(200 + 120 * math.sin(t * 0.05)); oy = int(200 + 80 * math.cos(t * 0.04))
    im = b.crop((ox, oy, ox + W, oy + H)).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    # soft glow blobs
    for k, (col, r) in enumerate([((232, 119, 46, 26), 520), ((30, 42, 74, 18), 600)]):
        cx = W * (0.2 + 0.6 * k) + 160 * math.sin(t * 0.07 + k * 2)
        cy = H * (0.75 - 0.5 * k) + 90 * math.cos(t * 0.06 + k)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    return im

_photo = {}
def photo_frame(name, t, dur, zoom=(1.04, 1.16), pan=(0.0, 0.0), dark=0.0, box=None):
    """Ken Burns of a photo, cover-fit into box (default full frame)."""
    if name not in _photo:
        _photo[name] = Image.open(os.path.join(D, 'img', 'ist1203_%s.jpg' % name)).convert('RGB')
    src = _photo[name]
    bw, bh = (W, H) if box is None else (box[2] - box[0], box[3] - box[1])
    p = max(0.0, min(1.0, t / max(dur, 0.1)))
    z = zoom[0] + (zoom[1] - zoom[0]) * p
    sc = max(bw / src.width, bh / src.height) * z
    cw, ch = bw / sc, bh / sc
    cx = src.width / 2 + pan[0] * (p - 0.5) * (src.width - cw)
    cy = src.height / 2 + pan[1] * (p - 0.5) * (src.height - ch)
    cx = min(max(cx, cw / 2), src.width - cw / 2); cy = min(max(cy, ch / 2), src.height - ch / 2)
    im = src.resize((bw, bh), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if dark > 0:
        im = Image.blend(im, Image.new('RGB', im.size, (20, 24, 40)), dark)
    return im

CREDITS = {}
for o in json.load(open(os.path.join(D, 'sel.json'))):
    a = re.sub(r'\s+', ' ', o['artist']).strip()
    if 'Unknown author' in a: a = "Muallif noma'lum"
    a = a.replace(' from Pakistan', '').replace(' (twanight.org)', '')
    CREDITS[o['name'][8:-4]] = 'Foto: %s · %s · Wikimedia Commons' % (a[:42], o['lic'])

def credit(d, name, y=None, dark_bg=True):
    s = CREDITS[name]; f = font('b', 30)
    y = 1046 if y is None else y
    col = (245, 240, 230) if dark_bg else NAVY
    m = re.search(r'[\u0600-\u06ff][\u0600-\u06ff ]*', s)
    if m:  # Arabic-script author name: draw that part with Amiri, RTL
        pre, ar, post = s[:m.start()], m.group().strip(), s[m.end():]
        fa = font('arb', 34)
        w1, w2, w3 = d.textlength(pre, font=f), d.textlength(ar, font=fa, direction='rtl', language='ar'), d.textlength(' ' + post.strip(), font=f)
        tw = w1 + w2 + w3
        rrect(d, (W - 40 - tw - 28, y - 24, W - 40, y + 22), 16, (20, 24, 40, 150) if dark_bg else (255, 255, 255, 170))
        x = W - 54 - tw
        d.text((x, y), pre, font=f, fill=col, anchor='lm'); x += w1
        d.text((x, y + 4), ar, font=fa, fill=col, anchor='lm', direction='rtl', language='ar'); x += w2
        d.text((x, y), ' ' + post.strip(), font=f, fill=col, anchor='lm')
        return
    tw = d.textlength(s, font=f)
    rrect(d, (W - 40 - tw - 28, y - 24, W - 40, y + 22), 16, (20, 24, 40, 150) if dark_bg else (255, 255, 255, 170))
    d.text((W - 54, y), s, font=f, fill=col, anchor='rm')

SECTIONS = {1: "Nuh surasi", 2: "Hud va Anfol", 3: "Zaif hadis", 4: "Qachon aytiladi", 5: "Sayyidul istig'for"}
def tracker(d, active, t_since):
    # top-right step tracker 1-2-3-4-5
    x0 = W - 80 - 4 * 92; y = 70
    d.line((x0, y, x0 + 4 * 92, y), fill=(210, 196, 172), width=6)
    if active > 1:
        d.line((x0, y, x0 + (active - 1) * 92 * ease(t_since / 0.8) + (active - 2) * 0, y), fill=ORANGE, width=6)
    for i in range(5):
        cx = x0 + i * 92; n = i + 1
        r = 30 if n != active else 30 + 6 * (1 - ease(t_since / 0.6))
        col = ORANGE if n <= active else WHITE
        d.ellipse((cx - r, y - r, cx + r, y + r), fill=col, outline=NAVY if n > active else ORANGE, width=3)
        d.text((cx, y + 1), str(n), font=font('x', 32), fill=WHITE if n <= active else NAVY, anchor='mm')
    lab = '%d-bo\'lim · %s' % (active, SECTIONS[active])
    d.text((70, 70), lab, font=font('e', 42), fill=NAVY, anchor='lm')

def subtitle(d, t, dark=False):
    w = WORDS_SUB
    # current phrase
    ph = None
    for p in PHRASES:
        if p['t0'] <= t < p['t1']: ph = p; break
    if not ph: return
    f = font('b', 44)
    txt = ph['text']
    lines = wrap(txt, f, 1500, d)[:2]
    hh = 64 * len(lines) + 26
    y0 = 1030 - hh
    wmax = max(d.textlength(l, font=f) for l in lines)
    rrect(d, (W / 2 - wmax / 2 - 30, y0, W / 2 + wmax / 2 + 30, y0 + hh), 22, (30, 42, 74, 225))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 13 + 32 + i * 64), l, font=f, fill=WHITE, anchor='mm')

def counter_ring(d, cx, cy, r, frac, num_txt, sub, numsize=200, col=ORANGE):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(226, 210, 184), width=30)
    if frac > 0:
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=col, width=30)
        a = math.radians(-90 + 360 * frac)
        d.ellipse((cx + r * math.cos(a) - 22, cy + r * math.sin(a) - 22, cx + r * math.cos(a) + 22, cy + r * math.sin(a) + 22), fill=NAVY)
    d.text((cx, cy - 18), num_txt, font=font('x', numsize), fill=NAVY, anchor='mm')
    if sub: d.text((cx, cy + numsize * 0.55), sub, font=font('e', 54), fill=ORANGE, anchor='mm')

def chip(d, xy, txt, fill, fg=WHITE, size=36, anchor='l'):
    f = font('e', size); tw = d.textlength(txt, font=f); x, y = xy
    if anchor == 'c': x -= (tw + 44) / 2
    if anchor == 'r': x -= tw + 44
    rrect(d, (x, y, x + tw + 44, y + size + 30), (size + 30) // 2, fill)
    d.text((x + 22, y + (size + 30) / 2), txt, font=f, fill=fg, anchor='lm')
    return x + tw + 44

def karaoke(d, seg, t, x, y, maxw, size=42, lh=1.42, quote_only=True, color_done=NAVY, color_todo=(150, 142, 132), align='c', draw=True):
    """Draw spoken text of a segment (only the «quote» part), words turn navy when spoken."""
    ws = WSEG[seg]
    if quote_only:
        i0 = next(i for i, w in enumerate(ws) if w['w'].startswith('«'))
        i1 = next(i for i, w in enumerate(ws) if '»' in w['w'] and i >= i0)
        ws = ws[i0:i1 + 1]
    f = font('b', size)
    lines = []; cur = []; cw = 0
    sp = d.textlength(' ', font=f)
    for w in ws:
        tw = d.textlength(w['w'], font=f)
        if cur and cw + sp + tw > maxw: lines.append((cur, cw)); cur = []; cw = 0
        cw = cw + (sp if cur else 0) + tw; cur.append((w, tw))
    if cur: lines.append((cur, cw))
    if not draw: return len(lines) * size * lh
    for li, (ln, lw) in enumerate(lines):
        xx = x - lw / 2 if align == 'c' else x
        yy = y + li * size * lh
        for w, tw in ln:
            spoken = t >= w['s'] - 0.05
            d.text((xx, yy), w['w'], font=f, fill=color_done if spoken else color_todo, anchor='la')
            xx += tw + sp
    return y + len(lines) * size * lh

def _card_body(d, t, y, arabic, arabic_lines, seg, size, maxlines, armaxw, ksize, draw):
    y0 = y
    if arabic_lines:
        for ln in arabic_lines:
            y = ar_block(d, W / 2, y, ln, size, armaxw, lh=1.7, draw=draw)
    elif arabic:
        y = ar_block(d, W / 2, y, arabic, size, armaxw, maxlines=maxlines, lh=1.7, draw=draw)
    y += size * 0.3
    if draw: d.line((W / 2 - 160, y, W / 2 + 160, y), fill=ORANGE, width=4)
    y += 36
    if seg:
        if draw: karaoke(d, seg, t, W / 2, y, 1540, size=ksize)
        else: y += karaoke(d, seg, t, W / 2, y, 1540, size=ksize, draw=False)
    return y - y0

def ayah_card(im, t, t0, arabic, seg, src, size=74, maxlines=3, armaxw=1520, ksize=46, top=150, arabic_lines=None):
    """Card with Arabic (RTL, diacritics) + Uzbek meaning (karaoke) + source line; content centred vertically."""
    a = ease((t - t0) / 0.6)
    y0 = top + 40 * (1 - a); y1 = 1040
    shadow_card(im, (130, y0, W - 130, y1), 36)
    d = ImageDraw.Draw(im, 'RGBA')
    h = _card_body(d, t, 0, arabic, arabic_lines, seg, size, maxlines, armaxw, ksize, False)
    y = y0 + max(30, (y1 - 80 - y0 - h) / 2)
    d.rectangle((130, y, 142, y + 160), fill=ORANGE)
    _card_body(d, t, y, arabic, arabic_lines, seg, size, maxlines, armaxw, ksize, True)
    d.text((W / 2, y1 - 46), src, font=font('e', 36), fill=ORANGE, anchor='mm')

def hadith_card(im, t, t0, coll, grade, grade_col, arabic, seg, size=74, top=170, ksize=48):
    a = ease((t - t0) / 0.6)
    y0 = top + 40 * (1 - a); y1 = 1040
    shadow_card(im, (130, y0, W - 130, y1), 36)
    d = ImageDraw.Draw(im, 'RGBA')
    x = chip(d, (180, y0 + 34), coll, NAVY, size=36)
    chip(d, (x + 18, y0 + 34), grade, grade_col, size=36)
    h = _card_body(d, t, 0, arabic, None, seg, size, 3, 1520, ksize, False)
    y = y0 + 110 + max(10, (y1 - 40 - (y0 + 110) - h) / 2)
    _card_body(d, t, y, arabic, None, seg, size, 3, 1520, ksize, True)

# ---------------- scenes ----------------
def S(t0, t1, fn, sub=True, **kw):
    return dict(t0=t0, t1=t1, fn=fn, sub=sub, kw=kw)

def sc_hook(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    p = t - s['t0']
    n = int(min(100, 37 + 63 * ease(p / 1.6)))
    frac = n / 100
    cx, cy = 960, 470
    d.text((960, 120), 'BIR KUNDA', font=font('x', 64), fill=NAVY, anchor='mm')
    counter_ring(d, cx, cy, 250, frac, str(n), 'MARTA', numsize=210)
    if n == 100:
        g = 1 - ease((p - 1.6) / 0.6)
        if g > 0: d.ellipse((cx - 250 - 40 * (1 - g), cy - 250 - 40 * (1 - g), cx + 250 + 40 * (1 - g), cy + 250 + 40 * (1 - g)), outline=(232, 119, 46, int(200 * g)), width=10)
    tn = T('hook', 12)
    if t >= tn:
        k = eob((t - tn) / 0.45)
        f = font('x', int(120 * max(0.2, k)))
        d.text((1560, 470), 'NEGA?', font=f, fill=ORANGE, anchor='mm')
    # left: source chips
    if p > 0.3:
        chip(d, (110, 400), 'Sahih Muslim 2702', NAVY, size=34)
        chip(d, (110, 480), "istig'for", ORANGE, size=34)

def sc_promise(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((960, 150), "Faqat ishonchli manbalar", font=font('x', 76), fill=NAVY, anchor='mm')
    items = [(T('promise', 13), "Qur'on nimani va'da qiladi", NAVY), (T('promise', 19), "Qaysi hadisning sanadi zaif", RED),
             (T('promise', 25), "Eng katta va'da — oxirida", ORANGE)]
    for i, (ti, txt, col) in enumerate(items):
        if t < ti - 0.2: continue
        a = eob((t - ti + 0.2) / 0.5)
        x0 = 260 + i * 480; y0 = 330 + 60 * (1 - a)
        shadow_card(im, (x0, y0, x0 + 420, y0 + 440), 30)
        d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse((x0 + 150, y0 + 50, x0 + 270, y0 + 170), fill=col)
        d.text((x0 + 210, y0 + 112), str(i + 1), font=font('x', 70), fill=WHITE, anchor='mm')
        for j, ln in enumerate(wrap(txt, font('e', 44), 360, d)):
            d.text((x0 + 210, y0 + 240 + j * 58), ln, font=font('e', 44), fill=NAVY, anchor='mm')
    # small manuscript strip (licensed photo) under title
    if t < items[0][0] - 0.2:
        ph = photo_frame('img07', t - s['t0'], 6, zoom=(1.1, 1.2), box=(0, 0, 1200, 500))
        m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 1199, 499), 30, fill=255)
        im.paste(ph, (360, 300), m); credit(ImageDraw.Draw(im, 'RGBA'), 'img07', y=830)

def sc_word(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    t15 = T('word', 15)
    if t < t15:
        a = ease((t - s['t0']) / 0.7)
        d.text((960, 300), AR['istighfar'], font=font('arb', int(150 + 20 * a)), fill=NAVY, anchor='mm', direction='rtl', language='ar')
        d.text((960, 440), "ISTIG'FOR", font=font('x', 64), fill=ORANGE, anchor='mm')
        tg = T('word', 5)
        if t > tg:
            letters = ['غ', 'ف', 'ر']  # root letters, right-to-left order: gh f r
            for i, L in enumerate(letters):
                ti = tg + i * 0.25; k = eob((t - ti) / 0.4)
                if k <= 0: continue
                cx = 1160 - i * 200; cy = 640
                r = 78 * k
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=NAVY)
                d.text((cx, cy - 8), L, font=font('arb', int(96 * k) + 1), fill=WHITE, anchor='mm', direction='rtl', language='ar')
            d.text((960, 780), "o'zak: «g'afara»", font=font('e', 48), fill=NAVY, anchor='mm')
        ty = T('word', 7)
        if t > ty:
            k = ease((t - ty) / 0.5)
            d.text((960, 860), "= yopmoq, berkitmoq", font=font('x', 64), fill=mix(BG, ORANGE, k), anchor='mm')
    else:
        a = ease((t - t15) / 0.5)
        for i, (title, body, col, ti) in enumerate([("ISTIG'FOR", "Allohdan kechirim so'rash", ORANGE, T('word', 22)),
                                                   ("TAVBA", "gunohga qaytmaslikka qaror qilib, Allohga yuzlanish", NAVY, T('word', 25))]):
            k = ease((t - ti + 0.6) / 0.5)
            x0 = 180 + i * 820; y0 = 300 + 40 * (1 - k)
            shadow_card(im, (x0, y0, x0 + 740, y0 + 420), 32)
            d = ImageDraw.Draw(im, 'RGBA')
            d.rectangle((x0, y0 + 60, x0 + 12, y0 + 200), fill=col)
            d.text((x0 + 370, y0 + 110), title, font=font('x', 72), fill=col, anchor='mm')
            for j, ln in enumerate(wrap(body, font('e', 48), 640, d)):
                d.text((x0 + 370, y0 + 240 + j * 66), ln, font=font('e', 48), fill=NAVY, anchor='mm')
        d.text((960, 210), "Qur'onda ko'pincha birga keladi", font=font('e', 52), fill=NAVY, anchor='mm')
        d.text((960, 510), "+", font=font('x', 110), fill=ORANGE, anchor='mm')

def sc_hmuslim(im, t, s):
    hadith_card(im, t, s['t0'], 'Sahih Muslim · 2702', 'Sahih', GREEN, AR['m2702'], 'h_muslim', top=180)
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((960, 110), "Manba: Al-Ag'arr al-Muzaniy (r.a.) rivoyati", font=font('e', 44), fill=NAVY, anchor='mm')
    t100 = WSEG['h_muslim'][-3]['s']
    if t >= t100:
        k = eob((t - t100) / 0.5)
        chip(d, (W - 190, 214), '100 marta', ORANGE, size=int(40 * max(0.3, k)), anchor='r')

def sc_hbukhari(im, t, s):
    td = T('h_bukhari', 29)
    if t < td:
        hadith_card(im, t, s['t0'], "Sahih al-Buxoriy · 6307", 'Sahih', GREEN, AR['b6307'], 'h_bukhari', top=180)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((960, 110), "Manba: Abu Hurayra (r.a.) rivoyati", font=font('e', 44), fill=NAVY, anchor='mm')
    else:
        d = ImageDraw.Draw(im, 'RGBA')
        p = t - td
        d.text((960, 140), "Ikki sahih rivoyat, ikki raqam", font=font('x', 64), fill=NAVY, anchor='mm')
        for i, (val, lab, src, col) in enumerate([(70, "70+ marta", "Buxoriy 6307", NAVY), (100, "100 marta", "Muslim 2702", ORANGE)]):
            k = ease((p - i * 0.5) / 1.0)
            y = 340 + i * 260
            d.text((200, y + 50), src, font=font('e', 46), fill=NAVY, anchor='lm')
            bw = 1000 * val / 100 * k
            rrect(d, (560, y, 560 + max(bw, 40), y + 100), 50, col)
            d.text((560 + max(bw, 40) + 30, y + 50), lab, font=font('x', 56), fill=col, anchor='lm')
        d.text((960, 900), "Bu — kundalik odat, «shart» emas", font=font('e', 50), fill=NAVY, anchor='mm')

def sc_hnote(im, t, s):
    tx = T('h_note', 26)
    if t < tx:
        d = ImageDraw.Draw(im, 'RGBA')
        p = t - s['t0']
        shadow_card(im, (330, 230, 1590, 560), 32)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((960, 330), "«N marta ayt — falon narsa", font=font('x', 64), fill=NAVY, anchor='mm')
        d.text((960, 430), "ochiladi»", font=font('x', 64), fill=NAVY, anchor='mm')
        k = ease((p - 1.2) / 0.6)
        if k > 0:
            d.line((400, 470 - 150 * 0 + 0, 400 + 1120 * k, 300), fill=RED, width=16)
            chip(d, (960, 600), "SHART EMAS", RED, size=56, anchor='c')
        tb = T('h_note', 12)
        if t > tb:
            k2 = ease((t - tb) / 0.5)
            d.text((960, 770), "Payg'ambarimizning kundalik odatlari", font=font('e', 54), fill=mix(BG, NAVY, k2), anchor='mm')
            d.text((960, 850), "bandalikni izhor qilish · ummatga o'rnak", font=font('b', 46), fill=mix(BG, ORANGE, k2), anchor='mm')
    else:
        ph = photo_frame('img05', t - tx, s['t1'] - tx, zoom=(1.02, 1.14), pan=(0.3, 0), dark=0.25)
        im.paste(ph, (0, 0))
        d = ImageDraw.Draw(im, 'RGBA')
        rrect(d, (360, 360, 1560, 600), 40, (30, 42, 74, 215))
        d.text((960, 440), "Qur'on istig'for haqida", font=font('x', 70), fill=WHITE, anchor='mm')
        d.text((960, 530), "nima deydi?", font=font('x', 70), fill=ORANGE, anchor='mm')
        credit(d, 'img05', y=60)

def sc_section_photo(im, t, s):
    kw = s['kw']
    ph = photo_frame(kw['img'], t - s['t0'], s['t1'] - s['t0'], zoom=kw.get('zoom', (1.03, 1.15)), pan=kw.get('pan', (0.4, 0)), dark=kw.get('dark', 0.35))
    im.paste(ph, (0, 0))
    d = ImageDraw.Draw(im, 'RGBA')
    a = eob((t - s['t0']) / 0.6)
    n = kw['n']
    cx, cy = 960, 400
    r = 110 * max(0.1, a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE)
    d.text((cx, cy), str(n), font=font('x', int(130 * max(0.1, a))), fill=WHITE, anchor='mm')
    d.text((960, 590), kw['title'], font=font('x', 86), fill=WHITE, anchor='mm')
    if kw.get('sub'): d.text((960, 690), kw['sub'], font=font('e', 52), fill=(255, 220, 190), anchor='mm')
    credit(d, kw['img'], y=60)

def sc_ayah(im, t, s):
    kw = s['kw']
    ayah_card(im, t, s['t0'], kw.get('ar'), kw.get('seg'), kw['src'], size=kw.get('size', 74), maxlines=kw.get('maxlines', 3),
              ksize=kw.get('ksize', 46), top=kw.get('top', 150), arabic_lines=kw.get('lines'))
    d = ImageDraw.Draw(im, 'RGBA')
    if kw.get('sec'): tracker(d, kw['sec'], t - s['t0'] + 5)

def icon(d, kind, cx, cy, r, col):
    if kind == 'drop':
        d.polygon([(cx, cy - r), (cx - r * 0.62, cy + r * 0.15), (cx + r * 0.62, cy + r * 0.15)], fill=col)
        d.ellipse((cx - r * 0.66, cy - r * 0.2, cx + r * 0.66, cy + r * 0.85), fill=col)
    elif kind == 'coin':
        for k in range(3):
            d.ellipse((cx - r * 0.8, cy + r * 0.35 - k * r * 0.35 - r * 0.3, cx + r * 0.8, cy + r * 0.35 - k * r * 0.35 + r * 0.3), fill=col, outline=WHITE, width=4)
    elif kind == 'people':
        for dx, sc in [(-0.45, 0.8), (0.45, 0.8), (0, 1.0)]:
            x = cx + dx * r; rr = r * 0.28 * sc
            d.ellipse((x - rr, cy - r * 0.55 * sc - rr, x + rr, cy - r * 0.55 * sc + rr), fill=col, outline=WHITE, width=3)
            d.rounded_rectangle((x - rr * 1.5, cy - r * 0.2 * sc, x + rr * 1.5, cy + r * 0.7), int(rr), fill=col, outline=WHITE, width=3)
    elif kind == 'tree':
        d.rectangle((cx - r * 0.1, cy + r * 0.1, cx + r * 0.1, cy + r * 0.8), fill=col)
        d.ellipse((cx - r * 0.7, cy - r * 0.8, cx + r * 0.7, cy + r * 0.4), fill=col)
    elif kind == 'waves':
        for k in range(3):
            y = cy - r * 0.45 + k * r * 0.45
            pts = [(cx - r * 0.85 + i * r * 0.17, y + math.sin(i * 1.1) * r * 0.13) for i in range(11)]
            d.line(pts, fill=col, width=int(r * 0.16), joint='curve')

def sc_five(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    tracker(d, 1, 9)
    d.text((960, 210), "Istig'fordan keyin sanalgan 5 ne'mat", font=font('x', 64), fill=NAVY, anchor='mm')
    items = [('drop', "Yomg'ir", 4), ('coin', "Mol-dunyo", 6), ('people', "Farzandlar", 7), ('tree', "Bog'lar", 8), ('waves', "Oqar daryolar", 11)]
    for i, (ic, lab, wi) in enumerate(items):
        ti = T('nuh_five', wi) - 0.15
        if t < ti: continue
        k = eob((t - ti) / 0.45)
        cx = 240 + i * 360; cy = 520
        shadow_card(im, (cx - 150, cy - 170 + 30 * (1 - k), cx + 150, cy + 230 + 30 * (1 - k)), 30)
        d = ImageDraw.Draw(im, 'RGBA')
        icon(d, ic, cx, cy - 30 + 30 * (1 - k), 85 * k, ORANGE if i % 2 == 0 else NAVY)
        d.text((cx, cy + 150), lab, font=font('e', 40), fill=NAVY, anchor='mm')
        d.text((cx, cy - 135), str(i + 1), font=font('x', 40), fill=ORANGE, anchor='mm')
    d.text((960, 880), "Nuh surasi, 71:11–12", font=font('e', 44), fill=ORANGE, anchor='mm')

def sc_photo_text(im, t, s):
    kw = s['kw']
    ph = photo_frame(kw['img'], t - s['t0'], s['t1'] - s['t0'], zoom=kw.get('zoom', (1.03, 1.15)), pan=kw.get('pan', (0.3, 0.1)), dark=kw.get('dark', 0.3))
    im.paste(ph, (0, 0))
    d = ImageDraw.Draw(im, 'RGBA')
    lines = kw['lines']
    for i, (ti, txt, col) in enumerate(lines):
        if t < ti: continue
        k = ease((t - ti) / 0.5)
        f = font('x', kw.get('size', 66))
        tw = d.textlength(txt, font=f)
        y = kw.get('y', 330) + i * 120
        rrect(d, (960 - tw / 2 - 40, y - 52, 960 + tw / 2 + 40, y + 52), 26, (30, 42, 74, int(220 * k)))
        d.text((960, y), txt, font=f, fill=mix((30, 42, 74), col, k), anchor='mm')
    credit(d, kw['img'], y=60)
    if kw.get('sec'): pass

def sc_anfal(im, t, s):
    t2 = T('anfal', 30)
    if t < t2:
        ayah_card(im, t, s['t0'], None, 'anfal', "Anfol surasi, 8:33 · ma'no tarjimasi: Alouddin Mansur", top=150, arabic_lines=[x.strip() for x in AR['anfal'].split('ۚ')])
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 2, 9)
    else:
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 2, 9)
        t3 = T('anfal', 41)
        if t < t3:
            d.text((960, 220), "Oyatda ikki narsa zikr qilingan", font=font('x', 62), fill=NAVY, anchor='mm')
            for i, (txt, wi) in enumerate([("Payg'ambar (s.a.v.) ular orasida", 35), ("Istig'for", 40)]):
                ti = T('anfal', wi) - 0.3
                if t < ti: continue
                k = eob((t - ti) / 0.5)
                x0 = 220 + i * 780; y0 = 380 + 40 * (1 - k)
                shadow_card(im, (x0, y0, x0 + 700, y0 + 360), 34)
                d = ImageDraw.Draw(im, 'RGBA')
                d.ellipse((x0 + 300, y0 + 40, x0 + 400, y0 + 140), fill=ORANGE if i else NAVY)
                d.text((x0 + 350, y0 + 90), str(i + 1), font=font('x', 60), fill=WHITE, anchor='mm')
                for j, ln in enumerate(wrap(txt, font('x', 54), 620, d)):
                    d.text((x0 + 350, y0 + 220 + j * 66), ln, font=font('x', 54) if not 'ﷺ' in ln else font('x', 54), fill=NAVY, anchor='mm')
        else:
            k = ease((t - t3) / 0.5)
            shadow_card(im, (300, 330, 1620, 700), 36)
            d = ImageDraw.Draw(im, 'RGBA')
            d.text((960, 440), "Ijtimoiy tarmoqlarda", font=font('e', 56), fill=NAVY, anchor='mm')
            d.text((960, 540), "eng ko'p tarqalgan hadis", font=font('x', 70), fill=ORANGE, anchor='mm')
            d.text((960, 630), "— halol tahlil", font=font('e', 48), fill=NAVY, anchor='mm')

def sc_weak(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    hadith_card(im, t, s['t0'], "Abu Dovud 1518 · Ibn Moja 3819", "Sanadi: ?", GREY, AR['ad1518'], 'weak', top=170)
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 3, t - s['t0'] + 3)

def sc_weak2(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 3, 9)
    hadith_card(im, t, s['t0'] - 5, "Abu Dovud 1518 · Ibn Moja 3819", "ZA'IF", RED, AR['ad1518'], None, top=170)
    d = ImageDraw.Draw(im, 'RGBA')
    p = t - s['t0']
    k = eob(p / 0.5)
    # stamp
    st = Image.new('RGBA', (760, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((8, 8, 752, 252), 30, outline=RED + (235,), width=14)
    sd.text((380, 95), "SANADI ZA'IF", font=font('x', 82), fill=RED + (235,), anchor='mm')
    sd.text((380, 190), "Albaniy · Dorussalom", font=font('e', 46), fill=RED + (235,), anchor='mm')
    sc = 1.6 - 0.6 * k
    st = st.resize((int(760 * sc), int(260 * sc))).rotate(-8, expand=True, resample=Image.BICUBIC)
    im.paste(st, (int(1340 - st.width / 2), int(330 - st.height / 2)), st)
    d = ImageDraw.Draw(im, 'RGBA')
    tr = T('weak2', 10)
    if t > tr:
        kk = ease((t - tr) / 0.5)
        rrect(d, (300, 900, 1620, 990), 30, (30, 42, 74, int(230 * kk)))
        d.text((960, 945), "Roviylaridan biri noma'lum shaxs", font=font('e', 46), fill=WHITE, anchor='mm')

def sc_weak3(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 3, 9)
    t1 = T('weak3', 14)
    if t < t1:
        d.text((960, 300), "Istig'forning fazilati uchun yetarli:", font=font('x', 62), fill=NAVY, anchor='mm')
        for i, (txt, wi) in enumerate([("Qur'on oyatlari", 9), ("Sahih hadislar", 11)]):
            ti = T('weak3', wi) - 0.3
            if t < ti: continue
            k = eob((t - ti) / 0.5)
            x0 = 330 + i * 660
            shadow_card(im, (x0, 430, x0 + 600, 650), 30)
            d = ImageDraw.Draw(im, 'RGBA')
            d.ellipse((x0 + 40, 490, x0 + 140, 590), fill=GREEN)
            d.line([(x0 + 65, 540), (x0 + 85, 565), (x0 + 118, 512)], fill=WHITE, width=12, joint='curve')
            d.text((x0 + 170, 540), txt, font=font('x', 52), fill=NAVY, anchor='lm')
    else:
        d.text((960, 200), "Ehtiyot bo'ling", font=font('x', 76), fill=RED, anchor='mm')
        for i, (txt, wi) in enumerate([("10 000 marta ayt → mo'jiza", 16), ("40 000 marta → hayot o'zgaradi", 21)]):
            ti = T('weak3', wi) - 0.2
            if t < ti: continue
            k = ease((t - ti) / 0.4)
            y0 = 320 + i * 220
            shadow_card(im, (320, y0, 1600, y0 + 170), 30)
            d = ImageDraw.Draw(im, 'RGBA')
            d.text((960, y0 + 85), txt, font=font('x', 60), fill=NAVY, anchor='mm')
            ks = ease((t - ti - 0.9) / 0.4)
            if ks > 0: d.line((370, y0 + 92, 370 + 1180 * ks, y0 + 92), fill=RED + (200,), width=8)
        tz = T('weak3', 33)
        if t > tz:
            k = ease((t - tz) / 0.5)
            rrect(d, (260, 790, 1660, 900), 34, (30, 42, 74, int(235 * k)))
            d.text((960, 845), "Qur'onda ham, sahih hadisda ham — yo'q", font=font('x', 54), fill=WHITE, anchor='mm')

def sc_daily1(im, t, s):
    t1 = T('daily1', 10)
    if t < t1:
        ph = photo_frame('img10', t - s['t0'], t1 - s['t0'], zoom=(1.02, 1.12), pan=(0, 0.2), dark=0.3)
        im.paste(ph, (0, 0)); d = ImageDraw.Draw(im, 'RGBA')
        a = eob((t - s['t0']) / 0.6)
        r = 110 * max(0.1, a)
        d.ellipse((960 - r, 380 - r, 960 + r, 380 + r), fill=ORANGE)
        d.text((960, 380), '4', font=font('x', int(130 * max(0.1, a))), fill=WHITE, anchor='mm')
        d.text((960, 570), "Qachon aytiladi?", font=font('x', 86), fill=WHITE, anchor='mm')
        tv = T('daily1', 5)
        if t > tv:
            chip(d, (960, 660), "1) Har namozdan keyin", NAVY, size=48, anchor='c')
        credit(d, 'img10', y=60)
    else:
        d = ImageDraw.Draw(im, 'RGBA')
        a = ease((t - t1) / 0.6); y0 = 180 + 40 * (1 - a)
        shadow_card(im, (130, y0, W - 130, 1040), 36)
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 4, 9)
        x = chip(d, (180, y0 + 34), "Sahih Muslim · 591", NAVY, size=36); chip(d, (x + 18, y0 + 34), "Sahih", GREEN, size=36)
        d.text((W / 2, 380), AR['m591'], font=font('ar', 76), fill=NAVY, anchor='mm', direction='rtl', language='ar')
        d.text((960, 500), "Namozni tugatganda — 3 marta istig'for", font=font('x', 52), fill=NAVY, anchor='mm')
        for i in range(3):
            ti = T('daily1', 27) + i * 0.3
            k = eob((t - ti) / 0.4)
            if k <= 0: continue
            cx = 760 + i * 200
            d.ellipse((cx - 60 * k, 620 - 60 * k, cx + 60 * k, 620 + 60 * k), fill=ORANGE)
            d.text((cx, 620), str(i + 1), font=font('x', int(60 * k) + 1), fill=WHITE, anchor='mm')
        ta = T('daily1', 39)
        if t > ta:
            k = ease((t - ta) / 0.5)
            d.text((960, 780), AR['astag2'], font=font('arb', 76), fill=mix(WHITE, NAVY, k), anchor='mm', direction='rtl', language='ar')
            d.text((960, 875), "«Astag'firulloh, Astag'firulloh» — Imom Avzoiy", font=font('e', 44), fill=mix(WHITE, ORANGE, k), anchor='mm')

def sc_math(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 4, 9)
    p = t - s['t0']
    parts = [("5", "vaqt namoz", 0.0), ("×", "", 0.5), ("3", "marta", 0.9), ("=", "", 1.6), ("15", "kuniga", 2.2)]
    xs = [420, 680, 940, 1200, 1480]
    for (big, small, ti), x in zip(parts, xs):
        k = eob((p - ti) / 0.45)
        if k <= 0: continue
        col = ORANGE if big == '15' else NAVY
        d.text((x, 500), big, font=font('x', int(220 * max(0.1, k))), fill=col, anchor='mm')
        if small: d.text((x, 680), small, font=font('e', 46), fill=NAVY, anchor='mm')

def sc_daily2(im, t, s):
    t1 = T('daily2', 9)
    if t < t1 + 0.2:
        ph = photo_frame('img20', t - s['t0'], t1 - s['t0'] + 0.2, zoom=(1.03, 1.12), pan=(0.4, 0), dark=0.2)
        im.paste(ph, (0, 0)); d = ImageDraw.Draw(im, 'RGBA')
        chip(d, (960, 420), "2) Sahar", ORANGE, size=70, anchor='c')
        d.text((960, 600), "tong otishidan oldingi payt", font=font('x', 64), fill=WHITE, anchor='mm')
        credit(d, 'img20', y=60)
    else:
        ayah_card(im, t, t1 + 0.2, AR['imran'], 'daily2', "Oli Imron surasi, 3:17 · ma'no tarjimasi: Alouddin Mansur", top=150)
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 4, 9)

def sc_daily3(im, t, s):
    te = T('daily3', 17)
    if t < te:
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 4, 9)
        chip(d, (960, 170), "3) Kun davomida", NAVY, size=56, anchor='c')
        for i, (txt, wi) in enumerate([("yo'lda", 6), ("ishda", 7), ("navbatda", 8)]):
            ti = T('daily3', wi) - 0.1
            if t < ti: continue
            k = eob((t - ti) / 0.4)
            chip(d, (560 + i * 400, 330), txt, ORANGE, size=int(46 * max(0.3, k)), anchor='c')
        tq = T('daily3', 9)
        if t > tq:
            k = ease((t - tq) / 0.6)
            shadow_card(im, (360, 450, 1560, 900), 40)
            d = ImageDraw.Draw(im, 'RGBA')
            d.text((960, 600), AR['astag1'], font=font('arb', int(120 + 10 * k)), fill=NAVY, anchor='mm', direction='rtl', language='ar')
            d.text((960, 750), "Astag'firulloh", font=font('x', 72), fill=ORANGE, anchor='mm')
            d.text((960, 840), "«Allohdan mag'firat so'rayman»", font=font('e', 46), fill=NAVY, anchor='mm')
    else:
        ph = photo_frame('img08', t - te, s['t1'] - te, zoom=(1.05, 1.2), pan=(0.3, 0.2), dark=0.45)
        im.paste(ph, (0, 0)); d = ImageDraw.Draw(im, 'RGBA')
        d.text((960, 420), "Endi — eng katta va'da", font=font('x', 86), fill=WHITE, anchor='mm')
        ts = T('daily3', 26)
        if t > ts:
            k = eob((t - ts) / 0.5)
            chip(d, (960, 560), "Sayyidul istig'for", ORANGE, size=int(70 * max(0.3, k)), anchor='c')
            d.text((960, 730), "= istig'forning eng afzali", font=font('e', 54), fill=WHITE, anchor='mm')
        credit(d, 'img08', y=60)

def sc_sayyid_intro(im, t, s):
    tt = T('sayyid_intro', 7)
    if t < tt:
        sc_section_photo(im, t, dict(s, kw=dict(img='img07', n=5, title="Sayyidul istig'for", sub="Sahih al-Buxoriy · 6306", dark=0.45)))
    else:
        d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 5, 9)
        shadow_card(im, (300, 250, 1620, 820), 40)
        d = ImageDraw.Draw(im, 'RGBA')
        x = chip(d, (360, 290), "Sahih al-Buxoriy · 6306", NAVY, size=40)
        chip(d, (x + 20, 290), "Sahih", GREEN, size=40)
        d.text((960, 470), "Shaddod ibn Avs (r.a.) rivoyati", font=font('x', 60), fill=NAVY, anchor='mm')
        d.text((960, 580), "«Istig'forning sayyidi —", font=font('e', 54), fill=ORANGE, anchor='mm')
        d.text((960, 660), "banda bunday desin»", font=font('e', 54), fill=ORANGE, anchor='mm')
        ta = T('sayyid_intro', -3)
        if t > ta:
            k = ease((t - ta) / 0.5)
            d.text((960, 930), "Arabcha matn — keyingi ekranda", font=font('e', 46), fill=mix(BG, NAVY, k), anchor='mm')

def sc_sayyid_text(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 5, 9)
    a = ease((t - s['t0']) / 0.7)
    y0 = 120 + 30 * (1 - a)
    shadow_card(im, (90, y0, W - 90, 1060), 36)
    d = ImageDraw.Draw(im, 'RGBA')
    p = [x.strip() for x in AR['sayyid'].split('،')]
    lines = [p[0] + '، ' + p[1] + '،', p[2] + '، ' + p[3] + '،', p[4] + '،', p[5] + '، ' + p[6] + '،', p[7]]
    # Uzbek sentences of the meaning (from word timings)
    ws = WSEG['sayyid_text']; sents = []; cur = []
    for w in ws:
        cur.append(w)
        if re.search(r'[.»]$', w['w'].rstrip('»')) or w['w'].endswith('»'): sents.append(cur); cur = []
    if cur: sents.append(cur)
    smap = [0, 0, 1, 1, 2, 3, 4]
    si = 0
    for i, sn in enumerate(sents):
        if t >= sn[0]['s'] - 0.1: si = i
    active = smap[min(si, len(smap) - 1)] if t >= ws[0]['s'] - 0.1 else -1
    y = y0 + 34
    for i, ln in enumerate(lines):
        col = ORANGE if i == active else NAVY
        d.text((W / 2, y), ln, font=font('ar', 64), fill=col, anchor='ma', direction='rtl', language='ar')
        y += 64 * 1.62
    y += 34
    d.line((W / 2 - 160, y, W / 2 + 160, y), fill=ORANGE, width=4)
    y += 30
    if t >= ws[0]['s'] - 0.1:
        sn = sents[si]
        f = font('b', 48)
        txt = ' '.join(w['w'] for w in sn).replace('«', '').replace('»', '')
        for j, ln in enumerate(wrap(txt, f, 1600, d)[:2]):
            d.text((W / 2, y + j * 64), ln, font=f, fill=NAVY, anchor='ma')
    else:
        d.text((W / 2, y + 10), "Arabcha matnni o'qing — ma'nosi pastda chiqadi", font=font('e', 44), fill=ORANGE, anchor='ma')
    d.text((W / 2, 1060 - 34), "Sahih al-Buxoriy, 6306 · o'zbekcha ma'nosi", font=font('e', 36), fill=ORANGE, anchor='mm')

def sc_sayyid_parts(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 5, 9)
    d.text((960, 190), "Duodagi 5 qadam", font=font('x', 72), fill=NAVY, anchor='mm')
    items = [("Allohning yagonaligini tan olish", 5), ("Uning bandasi ekanini bo'yniga olish", 10), ("Ahdga sodiqlik — qodir bo'lganicha", 16),
             ("Ne'matni ham, gunohni ham e'tirof etish", 21), ("Faqat Undan kechirim so'rash", 28)]
    for i, (txt, wi) in enumerate(items):
        ti = T('sayyid_parts', wi) - 0.2
        y = 300 + i * 136
        on = t >= ti
        k = ease((t - ti) / 0.4) if on else 0
        rrect(d, (300, y, 1620, y + 112), 56, mix(WHITE, (255, 236, 220), k), outline=mix((220, 206, 182), ORANGE, k), width=4)
        d.ellipse((316, y + 12, 404, y + 100), fill=ORANGE if on else (210, 196, 172))
        d.text((360, y + 56), str(i + 1), font=font('x', 50), fill=WHITE, anchor='mm')
        d.text((440, y + 56), txt, font=font('e', 46), fill=NAVY if on else (170, 160, 150), anchor='lm')

def sc_reward(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 5, 9)
    d.text((960, 175), "Va'da (Sahih al-Buxoriy, 6306)", font=font('x', 60), fill=NAVY, anchor='mm')
    for i, (title, body, wi, col, img) in enumerate([("Kunduzi", "ishonib aytsa va kech kirmasdan vafot etsa", 5, ORANGE, 'img04'),
                                                     ("Kechasi", "ishonib aytsa va tong otmasdan vafot etsa", 21, NAVY, 'img19')]):
        ti = T('sayyid_reward', wi) - 0.5
        if t < ti: continue
        k = eob((t - ti) / 0.5)
        x0 = 170 + i * 820; y0 = 270 + 40 * (1 - k)
        shadow_card(im, (x0, y0, x0 + 760, y0 + 640), 34)
        ph = photo_frame(img, t - ti, 14, zoom=(1.05, 1.15), box=(0, 0, 760, 250))
        m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 759, 290), 34, fill=255)
        im.paste(ph, (x0, int(y0)), m)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((x0 + 380, y0 + 320), title, font=font('x', 70), fill=col, anchor='mm')
        for j, ln in enumerate(wrap(body, font('e', 42), 660, d)):
            d.text((x0 + 380, y0 + 410 + j * 56), ln, font=font('e', 42), fill=NAVY, anchor='mm')
        tj = T('sayyid_reward', 18 if i == 0 else 32) - 0.2
        if t > tj:
            chip(d, (x0 + 380, y0 + 540), "→ jannat ahlidan", GREEN, size=44, anchor='c')
    if t < T('sayyid_reward', 5) - 0.5:
        d.text((960, 560), AR['sayyid_reward'].split('،')[0], font=font('arb', 70), fill=NAVY, anchor='mm', direction='rtl', language='ar')
    # tiny credits for the two small photos
    dd = ImageDraw.Draw(im, 'RGBA')
    if t > T('sayyid_reward', 21) - 0.5:
        dd.text((W / 2, 1052), 'Foto: Michal Klajban CC BY-SA 4.0; CTIO/NOIRLab/NSF/AURA/B. Tafreshi CC BY 4.0 (Wikimedia Commons)', font=font('b', 24), fill=NAVY, anchor='mm')
    elif t > T('sayyid_reward', 5) - 0.5:
        dd.text((W / 2, 1052), 'Foto: Michal Klajban, CC BY-SA 4.0, Wikimedia Commons', font=font('b', 24), fill=NAVY, anchor='mm')

def sc_two(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA'); tracker(d, 5, 9)
    p = t - s['t0']
    k = eob(p / 0.5)
    d.text((960, 160), "ertalab 1 + kechqurun 1", font=font('x', 64), fill=NAVY, anchor='mm')
    counter_ring(d, 960, 520, 230, min(1, p / 1.2), '2', 'MARTA', numsize=int(260 * max(0.2, k)))
    for i, (txt, wi) in enumerate([("100", 9), ("40 000", 12)]):
        ti = T('sayyid_two', wi)
        if t < ti: continue
        kk = ease((t - ti) / 0.35)
        x = 330 if i == 0 else 1590
        d.text((x, 520), txt, font=font('x', 96), fill=(170, 160, 150), anchor='mm')
        tw = d.textlength(txt, font=font('x', 96))
        d.line((x - tw / 2 - 20, 560, x - tw / 2 - 20 + (tw + 40) * kk, 480), fill=RED, width=14)
    tl = T('sayyid_two', 18)
    if t > tl:
        k2 = ease((t - tl) / 0.5)
        rrect(d, (480, 790, 1440, 880), 40, mix(BG, NAVY, k2))
        d.text((960, 835), "lekin ishonch bilan", font=font('x', 56), fill=mix(BG, WHITE, k2), anchor='mm')

def sc_outro(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((960, 150), "Xulosa", font=font('x', 80), fill=NAVY, anchor='mm')
    t2 = T('outro', 18)
    if t < t2:
        shadow_card(im, (300, 260, 1620, 760), 36)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((960, 340), "Qur'on istig'forni bog'laydi:", font=font('x', 56), fill=NAVY, anchor='mm')
        for i, (ic, lab, wi) in enumerate([('drop', "yomg'ir", 3), ('people', "quvvat", 4), ('tree', "ne'matlar", 6)]):
            ti = T('outro', wi) - 0.1
            if t < ti: continue
            k = eob((t - ti) / 0.4)
            cx = 640 + i * 320
            icon(d, ic, cx, 500, 70 * k, ORANGE if i != 1 else NAVY)
            d.text((cx, 630), lab, font=font('e', 46), fill=NAVY, anchor='mm')
        tf = T('outro', 11)
        if t > tf:
            k = ease((t - tf) / 0.5)
            rrect(d, (360, 790, 1560, 885), 40, mix(BG, NAVY, k))
            d.text((960, 837), "Allohning fazli — sehrli formula emas", font=font('x', 50), fill=mix(BG, WHITE, k), anchor='mm')
    else:
        d.text((960, 240), "Sahih hadislar — amal:", font=font('e', 52), fill=ORANGE, anchor='mm')
        items = [("Namozdan keyin — 3 marta", 23), ("Saharlarda", 27), ("Kun davomida", 28), ("Ertalab va kechqurun — Sayyidul istig'for", 31)]
        for i, (txt, wi) in enumerate(items):
            ti = T('outro', wi) - 0.2
            k = ease((t - ti) / 0.4)
            y = 310 + i * 150
            rrect(d, (300, y, 1620, y + 120), 60, WHITE, outline=mix((220, 206, 182), ORANGE, k), width=4)
            d.ellipse((320, y + 15, 410, y + 105), fill=mix((210, 196, 172), GREEN, k))
            d.line([(343, y + 62), (360, y + 82), (390, y + 38)], fill=WHITE, width=10, joint='curve')
            d.text((450, y + 60), txt, font=font('e', 48), fill=mix((170, 160, 150), NAVY, k), anchor='lm')

def sc_cta(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    p = t - s['t0']
    k = eob(p / 0.5)
    shadow_card(im, (260, 180, 1660, 620), 40)
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((960, 300), "Bugun nechta istig'for", font=font('x', 76), fill=NAVY, anchor='mm')
    d.text((960, 400), "aytdingiz?", font=font('x', 76), fill=NAVY, anchor='mm')
    chip(d, (960, 480), "Izohda yozing", ORANGE, size=int(54 * max(0.3, k)), anchor='c')
    ts = T('cta', 6)
    if t > ts:
        kk = eob((t - ts) / 0.5)
        chip(d, (960, 700), "Saqlab qo'ying — yodlash uchun", NAVY, size=int(50 * max(0.3, kk)), anchor='c')
    tx = T('cta', 15)
    if t > tx:
        d.text((960, 880), "Xato ko'rsangiz — izohda yozing", font=font('e', 46), fill=NAVY, anchor='mm')

def sc_end(im, t, s):
    d = ImageDraw.Draw(im, 'RGBA')
    p = t - s['t0']
    d.text((960, 140), "Keyingi videoni ko'ring", font=font('x', 72), fill=NAVY, anchor='mm')
    # placeholder zones for YouTube end-screen elements (video left, subscribe right)
    rrect(d, (200, 270, 1000, 720), 30, NAVY)
    d.text((600, 450), "Makka 10 ta", font=font('x', 64), fill=WHITE, anchor='mm')
    d.text((600, 540), "raqamda", font=font('x', 64), fill=ORANGE, anchor='mm')
    r = 170
    d.ellipse((1380 - r, 495 - r, 1380 + r, 495 + r), outline=ORANGE, width=10)
    d.text((1380, 495), "TAQQOS", font=font('x', 58), fill=NAVY, anchor='mm')
    d.text((1380, 730), "Obuna bo'ling", font=font('e', 48), fill=NAVY, anchor='mm')
    d.text((960, 900), "Manbalar va rasm mualliflari — tavsifda", font=font('e', 44), fill=NAVY, anchor='mm')
    d.text((960, 980), "Ovoz sun'iy intellekt (AI) yordamida yaratilgan", font=font('b', 40), fill=(110, 100, 90), anchor='mm')

def make_scenes():
    g = SEG_G
    def st(k): return g[k]['t0'] - GAP.get(k, 0.0)
    sc = []
    sc.append(S(0, st('promise'), sc_hook))
    sc.append(S(st('promise'), st('word'), sc_promise))
    sc.append(S(st('word'), st('h_muslim'), sc_word))
    sc.append(S(st('h_muslim'), st('h_bukhari'), sc_hmuslim, sub=False))
    sc.append(S(st('h_bukhari'), T('h_bukhari', 29) - 0.01, sc_hbukhari, sub=False))
    sc.append(S(T('h_bukhari', 29) - 0.01, st('h_note'), sc_hbukhari))
    sc.append(S(st('h_note'), st('nuh_intro'), sc_hnote))
    sc.append(S(st('nuh_intro'), st('nuh_text'), sc_section_photo, img='img04', n=1, title="Nuh surasi", sub="71-sura, 10–12-oyatlar"))
    sc.append(S(st('nuh_text'), st('nuh_five'), sc_ayah, sub=False, lines=AR['nuh'], seg='nuh_text', size=70,
                src="Nuh surasi, 71:10–12 · ma'no tarjimasi: Alouddin Mansur", sec=1, ksize=44))
    sc.append(S(st('nuh_five'), st('nuh_note'), sc_five))
    sc.append(S(st('nuh_note'), st('hud52'), sc_photo_text, img='img01', lines=[(T('nuh_note', 0), "Allohning fazli", WHITE), (T('nuh_note', 18), "umid — hisob-kitob emas", (255, 200, 160))]))
    sc.append(S(st('hud52'), T('hud52', 9) - 0.2, sc_section_photo, img='img13', n=2, title="Hud surasi", sub="11-sura, 52-oyat"))
    sc.append(S(T('hud52', 9) - 0.2, st('hud3'), sc_ayah, sub=False, ar=AR['hud52'], seg='hud52', size=72,
                src="Hud surasi, 11:52 · ma'no tarjimasi: Alouddin Mansur", sec=2, ksize=44))
    sc.append(S(st('hud3'), st('anfal'), sc_ayah, sub=False, ar=AR['hud3'], seg='hud3', size=72,
                src="Hud surasi, 11:3 (oyat boshi) · ma'no tarjimasi: Alouddin Mansur", sec=2, ksize=44))
    sc.append(S(st('anfal'), T('anfal', 30) - 0.01, sc_anfal, sub=False))
    sc.append(S(T('anfal', 30) - 0.01, st('weak'), sc_anfal))
    sc.append(S(st('weak'), st('weak2'), sc_weak, sub=False))
    sc.append(S(st('weak2'), st('weak3'), sc_weak2, sub=False))
    sc.append(S(st('weak3'), st('daily1'), sc_weak3))
    sc.append(S(st('daily1'), st('daily_math'), sc_daily1))
    sc.append(S(st('daily_math'), st('daily2'), sc_math))
    sc.append(S(st('daily2'), T('daily2', 9) + 0.2, sc_daily2))
    sc.append(S(T('daily2', 9) + 0.2, st('daily3'), sc_daily2, sub=False))
    sc.append(S(st('daily3'), st('sayyid_intro'), sc_daily3))
    sc.append(S(st('sayyid_intro'), st('sayyid_text'), sc_sayyid_intro))
    sc.append(S(st('sayyid_text'), st('sayyid_parts'), sc_sayyid_text, sub=False))
    sc.append(S(st('sayyid_parts'), st('sayyid_reward'), sc_sayyid_parts))
    sc.append(S(st('sayyid_reward'), st('sayyid_two'), sc_reward))
    sc.append(S(st('sayyid_two'), st('outro'), sc_two))
    sc.append(S(st('outro'), st('cta'), sc_outro))
    sc.append(S(st('cta'), TOTAL - END, sc_cta))
    sc.append(S(TOTAL - END, TOTAL + 1, sc_end, sub=False))
    # merge identical-function continuation scenes for transitions: mark 'cont' when same fn as previous
    for a, b in zip(sc, sc[1:]):
        b['cont'] = (a['fn'] is b['fn'])
    return sc

def phrases(words):
    out = []; cur = []
    for w in words:
        cur.append(w)
        end = re.search(r'[.?!:;,»]$', w['w']) and len(cur) >= 3
        if len(cur) >= 7 or (end and len(cur) >= 4) or re.search(r'[.?!]$', w['w']):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, p in enumerate(out):
        t1 = out[i + 1][0]['s'] if i + 1 < len(out) else p[-1]['e'] + 0.6
        t1 = min(t1, p[-1]['e'] + 0.9)
        res.append(dict(t0=p[0]['s'], t1=t1, text=' '.join(x['w'] for x in p).replace('«', '').replace('»', '')))
    return res

def setup():
    global TL, SEG_G, WSEG, PHRASES, TOTAL, SCENES, WORDS_SUB
    TL = json.load(open(os.path.join(D, 'timeline.json')))
    SEG_G = TL['seg']; TOTAL = TL['total']
    WSEG = {}
    for w in TL['words']: WSEG.setdefault(w['seg'], []).append(w)
    WORDS_SUB = TL['words']
    PHRASES = phrases(TL['words'])
    SCENES = make_scenes()

def scene_at(t):
    for i, s in enumerate(SCENES):
        if s['t0'] <= t < s['t1']: return i
    return len(SCENES) - 1

def draw_scene(i, t):
    s = SCENES[i]
    im = background(t)
    s['fn'](im, t, s)
    return im

def frame(t):
    i = scene_at(t)
    s = SCENES[i]
    im = draw_scene(i, t)
    # crossfade from previous scene (0.4 s) unless continuation
    if i > 0 and t - s['t0'] < 0.4 and not s.get('cont'):
        prev = draw_scene(i - 1, t)
        im = Image.blend(prev, im, ease((t - s['t0']) / 0.4))
    d = ImageDraw.Draw(im, 'RGBA')
    if s['sub']:
        subtitle(d, t)
    # thin progress bar (bottom)
    d.rectangle((0, H - 6, W * t / TOTAL, H), fill=ORANGE)
    return im

def render(part, nparts):
    nf = int(round(TOTAL * FPS))
    a = nf * part // nparts; b = nf * (part + 1) // nparts
    out = os.path.join(D, 'part_%d.mp4' % part)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(frame(f / FPS).tobytes())
        if f % 900 == 0: print('part', part, f, '/', b, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'timeline':
        build_timeline()
    elif cmd == 'preview':
        setup(); os.makedirs(os.path.join(D, 'prev'), exist_ok=True)
        for x in sys.argv[2].split(','):
            frame(float(x)).save(os.path.join(D, 'prev', 'p_%07.2f.jpg' % float(x)), quality=85)
    elif cmd == 'scenes':
        setup()
        for s in SCENES: print('%7.2f %7.2f %s' % (s['t0'], s['t1'], s['fn'].__name__))
        print('TOTAL', TOTAL)
    elif cmd == 'render':
        setup(); render(int(sys.argv[2]), int(sys.argv[3]))
