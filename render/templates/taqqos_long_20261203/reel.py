# Vertical Reel 1080x1920 (hook + Sayyidul istig'for) for Instagram.
import json, math, os, re, subprocess, sys
import build as B
from PIL import Image, ImageDraw
B.W, B.H = 1080, 1920
W, H, FPS = 1080, 1920, 30
D = B.D
S = json.load(open(os.path.join(D, 'segtimes.json')))
R = json.load(open(os.path.join(D, 'reel_tl.json')))
P = {p['n']: p for p in R['pieces']}
TOTAL = R['total']
font = B.font; NAVY = B.NAVY; ORANGE = B.ORANGE; WHITE = B.WHITE; GREEN = B.GREEN; RED = B.RED
SEGS = {'hook': ('hook', 0), 'intro': ('sayyid_intro', R['intro_i']), 'text': ('sayyid_text', 0), 'reward': ('sayyid_reward', 0), 'two': ('sayyid_two', 0)}
WORDS = []
for n, (seg, i0) in SEGS.items():
    p = P[n]
    for i, w in enumerate(S[seg]['words']):
        if i < i0: continue
        t = p['t0'] + w['s'] - p['a0']
        if w['s'] > p['a1']: continue
        WORDS.append(dict(n=n, i=i, w=w['w'], s=t, e=p['t0'] + w['e'] - p['a0']))
def T(n, i):
    return next(w['s'] for w in WORDS if w['n'] == n and w['i'] == i)
PHR = B.phrases(WORDS)
AR = B.AR
ease, eob = B.ease, B.eob

def captions(d, t):
    for p in PHR:
        if p['t0'] <= t < p['t1']:
            f = font('b', 50)
            lines = B.wrap(p['text'], f, 860, d)[:2]
            hh = 70 * len(lines) + 28; y0 = 1470 - hh
            wm = max(d.textlength(l, font=f) for l in lines)
            B.rrect(d, (W / 2 - wm / 2 - 30, y0, W / 2 + wm / 2 + 30, y0 + hh), 24, (30, 42, 74, 230))
            for i, l in enumerate(lines):
                d.text((W / 2, y0 + 14 + 35 + i * 70), l, font=f, fill=WHITE, anchor='mm')
            return

def frame(t):
    im = B.background(t)
    d = ImageDraw.Draw(im, 'RGBA')
    cap = True
    if t < P['intro']['t0'] - 0.25:  # hook
        n = int(min(100, 37 + 63 * ease(t / 1.6)))
        d.text((540, 380), 'BIR KUNDA', font=font('x', 84), fill=NAVY, anchor='mm')
        B.counter_ring(d, 540, 760, 290, n / 100, str(n), 'MARTA', numsize=230)
        tn = T('hook', 12)
        if t >= tn:
            k = eob((t - tn) / 0.45)
            d.text((540, 1170), 'NEGA?', font=font('x', int(130 * max(0.2, k))), fill=ORANGE, anchor='mm')
        else:
            B.chip(d, (540, 1135), 'Sahih Muslim 2702', NAVY, size=42, anchor='c')
    elif t < P['text']['t0'] - 2.0:  # intro
        t0 = P['intro']['t0'] - 0.25
        k = eob((t - t0) / 0.5)
        B.chip(d, (540, 300), "ENG KATTA VA'DA", ORANGE, size=46, anchor='c')
        d.text((540, 470), "Sayyidul", font=font('x', int(120 * max(0.3, k))), fill=NAVY, anchor='mm')
        d.text((540, 610), "istig'for", font=font('x', int(120 * max(0.3, k))), fill=ORANGE, anchor='mm')
        B.shadow_card(im, (90, 740, 990, 1240), 36)
        d = ImageDraw.Draw(im, 'RGBA')
        x = B.chip(d, (130, 780), "Sahih al-Buxoriy · 6306", NAVY, size=38)
        B.chip(d, (130, 860), "Sahih", GREEN, size=38)
        d.text((540, 1010), "Shaddod ibn Avs (r.a.)", font=font('x', 54), fill=NAVY, anchor='mm')
        d.text((540, 1090), "«istig'forning sayyidi»", font=font('e', 50), fill=ORANGE, anchor='mm')
        d.text((540, 1160), "= eng afzal istig'for", font=font('e', 46), fill=NAVY, anchor='mm')
    elif t < P['reward']['t0'] - 0.25:  # arabic text
        cap = False
        t0 = P['text']['t0'] - 2.0
        a = ease((t - t0) / 0.6)
        B.shadow_card(im, (50, 230 + 30 * (1 - a), 1030, 1560), 36)
        d = ImageDraw.Draw(im, 'RGBA')
        p = [x.strip() for x in AR['sayyid'].split('،')]
        groups = [p[0] + '، ' + p[1] + '،', p[2] + '،', p[3] + '،', p[4] + '،', p[5] + '،', p[6] + '، ' + p[7]]
        ws = [w for w in WORDS if w['n'] == 'text']
        sents = []; cur = []
        for w in ws:
            cur.append(w)
            if re.search(r'[.]$', w['w'].rstrip('»')) or w['w'].endswith('»'): sents.append(cur); cur = []
        if cur: sents.append(cur)
        smap = [0, 0, 1, 2, 3, 4, 5]
        si = 0
        for i, sn in enumerate(sents):
            if t >= sn[0]['s'] - 0.1: si = i
        active = smap[min(si, 6)] if t >= ws[0]['s'] - 0.1 else -1
        y = 275 + 30 * (1 - a)
        for gi, g in enumerate(groups):
            sz = 60
            while d.textlength(g, font=font('ar', sz), direction='rtl', language='ar') > 900: sz -= 2
            d.text((540, y), g, font=font('ar', sz), fill=ORANGE if gi == active else NAVY, anchor='ma', direction='rtl', language='ar')
            y += 60 * 1.6
        y += 26
        d.line((380, y, 700, y), fill=ORANGE, width=4); y += 34
        if t >= ws[0]['s'] - 0.1:
            txt = ' '.join(w['w'] for w in sents[si]).replace('«', '').replace('»', '')
            for j, ln in enumerate(B.wrap(txt, font('b', 48), 880, d)[:3]):
                d.text((540, y + j * 64), ln, font=font('b', 48), fill=NAVY, anchor='ma')
        else:
            d.text((540, y), "Ma'nosi pastda chiqadi", font=font('e', 44), fill=ORANGE, anchor='ma')
        d.text((540, 1515), "Sahih al-Buxoriy, 6306", font=font('e', 40), fill=ORANGE, anchor='mm')
    elif t < P['two']['t0'] - 0.2:  # reward
        d.text((540, 300), "Va'da", font=font('x', 96), fill=NAVY, anchor='mm')
        for i, (title, body, wi, col) in enumerate([("Kunduzi", "ishonib aytsa va kech kirmasdan vafot etsa", 5, ORANGE),
                                                    ("Kechasi", "ishonib aytsa va tong otmasdan vafot etsa", 21, NAVY)]):
            ti = T('reward', wi) - 0.4
            if t < ti: continue
            k = eob((t - ti) / 0.5)
            y0 = 420 + i * 470 + 40 * (1 - k)
            B.shadow_card(im, (90, y0, 990, y0 + 420), 34)
            d = ImageDraw.Draw(im, 'RGBA')
            d.text((540, y0 + 80), title, font=font('x', 80), fill=col, anchor='mm')
            for j, ln in enumerate(B.wrap(body, font('e', 46), 800, d)):
                d.text((540, y0 + 180 + j * 60), ln, font=font('e', 46), fill=NAVY, anchor='mm')
            tj = T('reward', 18 if i == 0 else 32) - 0.2
            if t > tj: B.chip(d, (540, y0 + 310), "→ jannat ahlidan", GREEN, size=46, anchor='c')
    elif t < TOTAL - 3.5:  # two
        p = t - P['two']['t0']
        d.text((540, 330), "ertalab 1 + kechqurun 1", font=font('x', 64), fill=NAVY, anchor='mm')
        B.counter_ring(d, 540, 800, 280, min(1, p / 1.2), '2', 'MARTA', numsize=int(300 * max(0.2, eob(p / 0.5))))
        for i, (txt, wi) in enumerate([("100", 9), ("40 000", 12)]):
            ti = T('two', wi)
            if t < ti: continue
            kk = ease((t - ti) / 0.35)
            x = 270 if i == 0 else 790
            d.text((x, 1200), txt, font=font('x', 90), fill=(170, 160, 150), anchor='mm')
            tw = d.textlength(txt, font=font('x', 90))
            d.line((x - tw / 2 - 16, 1235, x - tw / 2 - 16 + (tw + 32) * kk, 1165), fill=RED, width=12)
    else:  # end card
        cap = False
        k = eob((t - (TOTAL - 3.5)) / 0.5)
        B.shadow_card(im, (90, 520, 990, 1300), 40)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((540, 650), "To'liq video", font=font('x', 90), fill=NAVY, anchor='mm')
        d.text((540, 770), "YouTube:", font=font('e', 60), fill=NAVY, anchor='mm')
        B.chip(d, (540, 840), "@Taqqos_Uzb", ORANGE, size=int(64 * max(0.3, k)), anchor='c')
        d.text((540, 1080), "Saqlab qo'ying —", font=font('e', 52), fill=NAVY, anchor='mm')
        d.text((540, 1150), "yodlash uchun", font=font('e', 52), fill=NAVY, anchor='mm')
        d.text((540, 1250), "Ovoz AI yordamida", font=font('b', 40), fill=(110, 100, 90), anchor='mm')
    if cap: captions(d, t)
    return im

def audio(out):
    inputs = []
    for n in range(1, 5): inputs += ['-i', os.path.join(D, 'ist1203_v%d.mp3' % n)]
    filt = []; labels = []
    for idx, p in enumerate(R['pieces']):
        filt.append('[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.05,adelay=%d|%d[p%d]' % (
            p['ch'] - 1, p['a0'], p['a1'], max(0, p['a1'] - p['a0'] - 0.05), int(p['t0'] * 1000), int(p['t0'] * 1000), idx))
        labels.append('[p%d]' % idx)
    filt.append(''.join(labels) + 'amix=inputs=%d:normalize=0,apad=whole_dur=%.3f[v]' % (len(labels), TOTAL))
    filt.append('[4:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,volume=-22.6dB,afade=t=out:st=%.3f:d=2[b]' % (TOTAL, TOTAL - 2))
    filt.append('[v][b]amix=inputs=2:normalize=0:duration=first,volume=5.6dB,alimiter=limit=0.70:attack=2:release=50:level=false[o]')
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-i', os.path.join(D, 'amb_raw.wav'), '-filter_complex', ';'.join(filt), '-map', '[o]', '-ar', '48000', '-ac', '2', out])

if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        os.makedirs(os.path.join(D, 'rprev'), exist_ok=True)
        for x in sys.argv[2].split(','): frame(float(x)).save(os.path.join(D, 'rprev', 'r_%05.1f.jpg' % float(x)), quality=85)
    elif sys.argv[1] == 'render':
        audio(os.path.join(D, 'reel_audio.wav'))
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                              '-i', os.path.join(D, 'reel_audio.wav'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', os.path.join(D, 'reel.mp4')], stdin=subprocess.PIPE)
        for f in range(int(TOTAL * FPS)):
            p.stdin.write(frame(f / FPS).tobytes())
        p.stdin.close(); p.wait()
