"""Build voice track + timeline.json for long_qozogiston_20261226.py (same mechanics as long_iqtisod_20261225_build.py).
Inputs in WORK (cwd): media.json {act: {words, stt}}, vo/00.mp3 .. vo/09.mp3 (one take per act)."""
import json, re, subprocess, sys, os, difflib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from long_qozogiston_20261226_script import L, SEG

SR = 48000
TAG = re.compile(r'^\[.*\]$')
UZC, KZC, GREY, GREEN, RED, BLUE = (40, 150, 200), (250, 190, 50), (200, 204, 220), (70, 180, 110), (230, 40, 45), (70, 140, 220)
S_AREA = "Manba: stat.gov.kz, stat.uz, Britannica — maydon"
S_POP = "Manba: stat.uz, uzdaily.uz (01.10.2026); stat.gov.kz, azattyq-ruhy.kz (01.11.2026)"
S_BIRTH = "Manba: stat.uz, kursiv.uz (879,6 ming); bes.media, bizmedia.kz (≈335 ming) — 2025"
S_OIL = "Manba: forbes.kz, inform.kz; kursiv.uz (stat.uz), spot.uz — 2025"
S_GDP = "Manba: stat.gov.kz (zakon.kz, inform.kz); stat.uz (kun.uz, spot.uz, 13.11.2026) — 2025"
S_PC = "Manba: stat.gov.kz/zakon.kz, IMF; stat.uz/spot.uz — 2025"
S_WAGE = "Manba: stat.gov.kz/kapital.kz (3-chorak 2026); stat.uz/kursiv.uz (9 oy 2026); 1 $ ≈ 456 tenge ≈ 12 120 so'm"
S_TRADE = "Manba: gov.uz (4,97 mlrd $), kapital.kz (4,7 mlrd $) — 2025"

CHAP = {4: ("1-RAQAM", "YER", "Kim katta?", "1 · YER", ((255, 214, 80), (255, 190, 40))),
        9: ("2-RAQAM", "ODAM", "Hammasi teskari", "2 · ODAM", ((160, 210, 240), (120, 186, 230))),
        17: ("3-RAQAM", "BOLALAR", "Kuniga nechta?", "3 · BOLALAR", ((250, 190, 210), (240, 160, 190))),
        25: ("4-RAQAM", "NEFT", "Yer ostidagi boylik", "4 · NEFT", ((200, 190, 170), (180, 166, 140))),
        31: ("5-RAQAM", "IQTISODIYOT", "Yalpi ichki mahsulot", "5 · IQTISODIYOT", ((150, 220, 170), (110, 196, 140))),
        35: ("6-RAQAM", "1 KISHIGA", "Pirog va uni bo'ladiganlar", "6 · 1 KISHIGA", ((255, 196, 140), (250, 170, 100))),
        39: ("7-RAQAM", "MAOSH", "Qo'lga qancha tegadi?", "7 · MAOSH", ((210, 180, 246), (186, 150, 236))),
        47: ("8-RAQAM", "SAVDO", "Ikki qo'shnini bog'laydi", "8 · SAVDO", ((160, 220, 200), (120, 200, 170))),
        52: ("FINAL", "8 TA RAQAM", "va 10 yildan keyin", "FINAL", ((255, 150, 140), (240, 110, 100)))}
YT_CHAPTERS = {0: "6 baravar katta, odami 2 baravar kam: nega?", 4: "Yer va odam", 17: "Bolalar", 25: "Neft va iqtisodiyot",
               39: "Maosh: o'rtacha va mediana", 47: "O'zaro savdo", 52: "8 raqam bitta jadvalda va 10 yildan keyin"}


def H(loc, **k):
    d = dict(loc=loc); d.update(k); return d


def duel(top, lv, lf, rv, rf, src, **k):
    d = dict(top=top, l=dict(v=lv, fmt=lf), r=dict(v=rv, fmt=rf), src=src)
    if 'l_sub' in k: d['l']['sub'] = k.pop('l_sub')
    if 'r_sub' in k: d['r']['sub'] = k.pop('r_sub')
    d.update(k); return d


PLAN = {
 0: [(0, 'hook_map', {}, {})],
 1: [(0, 'host', H('office', mood='think', arm='watch', sign="≈1000 $ vs ≈600 $"), {}), (20, 'nega', {'txt': "NEGA?!", 'mood': 'shock', 'arm': 'shrug'}, {})],
 2: [(0, 'host', H('steppe', mood='happy', arm='wave', sign="MEN — AKMAL"), {}), (4, 'host', H('kitchen', mood='think', arm='point', sign="8 RAQAM × 2 MANBA"), {})],
 3: [(0, 'mapview', {'top': "YER · ODAM · BOLALAR · NEFT · PUL · MAOSH · SAVDO"}, {}), (10, 'host', H('border', mood='happy', arm='point', sign="ENG QIZIG'I OXIRIDA"), {})],
 4: [],
 5: [(0, 'duel', duel("MAYDON (KM²)", 448.9, "{:,.0f} MING", 2724.9, "{:,.1f} MING", S_AREA, rfirst=1, gap=2.4), {}),
     (11, 'host', H('steppe', mood='happy', arm='point', sign="DUNYODA 9-O'RIN"), {}),
     (15, 'host', H('steppe', mood='n', arm='shrug', sign="DENGIZGA CHIQMAYDIGANLAR ICHIDA ENG KATTA"), {})],
 6: [(0, 'mapview', {'top': "O'ZBEKISTON ≈ 449 000 KM²", 'src': S_AREA}, {})],
 7: [(0, 'map_scale', {}, {'tons': [(7, 10), (7, 11), (7, 12), (7, 13), (7, 14), (7, 15)]})],
 8: [(0, 'host', H('steppe', mood='n', arm='point', sign="YER: QO'SHNI OLDINDA"), {}), (6, 'nega', {'txt': "LEKIN...", 'mood': 'think', 'arm': 'watch'}, {})],
 9: [],
 10: [(0, 'host', H('bazaar', mood='happy', arm='point', sign="01.10.2026"), {}),
      (8, 'duel', duel("AHOLI (MLN KISHI)", 39.5, "{:.1f} MLN", 20.6, "{:.1f} MLN", S_POP), {'gap': (11, 0)})],
 11: [],
 12: [(0, 'nega', {'txt': "2 BARAVAR KO'P!", 'mood': 'shock', 'arm': 'shrug'}, {}),
      (7, 'mapview', {'top': "YER: 6 BARAVAR KAM · ODAM: 2 BARAVAR KO'P", 'src': S_AREA + "; " + S_POP.replace('Manba: ', '')}, {})],
 13: [(0, 'dots', {}, {'gap': 12})],
 14: [(0, 'nega', {'txt': "NEGA BUNDAY?", 'mood': 'think', 'arm': 'watch'}, {}), (2, 'host', H('steppe', mood='n', arm='point', sign="DASHT VA CHALA CHO'L"), {}),
      (11, 'host', H('steppe', mood='worry', arm='shrug', sign="QISH QATTIQ"), {}), (16, 'host', H('steppe', mood='think', arm='point', sign="SHAHARLAR UZOQ-UZOQDA", dx=-500), {})],
 15: [(0, 'host', H('cotton', mood='happy', arm='point', sign="DARYO BO'YIDAGI VOHALAR"), {}), (8, 'host', H('oldcity', mood='happy', arm='wave', sign="FARG'ONA · TOSHKENT · SAMARQAND"), {}),
      (15, 'host', H('cotton', mood='happy', arm='point', sign="SUV BOR JOYDA ODAM BOR"), {})],
 16: [(0, 'host', H('playground', mood='think', arm='watch', sign="YANA BIR SABAB?"), {})],
 17: [],
 18: [(0, 'host', H('playground', mood='happy', arm='point', sign="2025-YIL"), {}),
      (5, 'duel', duel("2025: TUG'ILGAN CHAQALOQLAR", 879.6, "{:.1f} MING", 335, "≈{:.0f} MING", S_BIRTH), {'gap': (19, 0)})],
 19: [],
 20: [(0, 'babies', {}, {'gap': 12})],
 21: [(0, 'host', H('playground', mood='happy', arm='shrug', sign="1 : 2,6"), {})],
 22: [(0, 'host', H('playground', mood='think', arm='down', sign="HALOL AYTISH KERAK"), {}),
      (13, 'counter', {'top': "O'ZBEKISTON: TUG'ILISH 2025", 'v1': 5, 'fmt': "≈ −{:.0f}%", 'comma': False, 'col': RED, 'sub': "ikkala davlatda ham kamaymoqda",
                       'src': "Manba: stat.uz, kursiv.uz, anhor.uz (2025)"}, {})],
 23: [(0, 'host', H('build', mood='happy', arm='point', sign="ISHCHI QO'L KO'P"), {}), (8, 'host', H('build', mood='think', arm='shrug', sign="MAKTAB · SHIFOXONA · ISH O'RNI"), {})],
 24: [(0, 'host', H('steppe', mood='n', arm='point', sign="BOYLIK YER OSTIDA"), {})],
 25: [],
 26: [(0, 'host', H('steppe', mood='n', arm='point', sign="QOZOG'ISTON, 2025"), {}), (5, 'oil', {'kz_on': 0.3, 'uz_on': 99}, {}),
      (17, 'counter', {'top': "NEFT + GAZ KONDENSATI (2025)", 'v1': 99.4, 'fmt': "≈{:.0f} MLN T", 'col': (190, 130, 0), 'src': S_OIL}, {})],
 27: [(0, 'oil', {'kz_on': 0.0, 'kz_full': 1, 'uz_on': 0.4}, {})],
 28: [(0, 'nega', {'txt': "×130 DAN KO'P!", 'mood': 'shock', 'arm': 'shrug'}, {}),
      (6, 'oil', {'kz_on': 0.0, 'kz_full': 1, 'uz_on': 0.0, 'stamp': "×132", 'st': 0.6}, {})],
 29: [(0, 'host', H('cotton', mood='happy', arm='point', sign="GAZ · OLTIN · MIS · PAXTA"), {}), (12, 'host', H('steppe', mood='n', arm='point', sign="NEFT = KATTA PUL"), {})],
 30: [(0, 'host', H('bank', mood='think', arm='watch'), {})],
 31: [],
 32: [(0, 'duel', duel("2025: YALPI ICHKI MAHSULOT", 169, "{:.0f} MLRD $", 306, "{:.0f} MLRD $", S_GDP, gap=0.3), {})],
 33: [(0, 'host', H('bank', mood='happy', arm='point', sign="QAYTA HISOBLANDI: 169 MLRD $"), {})],
 34: [(0, 'versus', {'top': "IQTISODIYOT HAJMI (2025)", 'l': ["O'ZBEKISTON", 169, (40, 150, 200), "169 MLRD $"], 'r': ["QOZOG'ISTON", 306, (250, 190, 50), "306 MLRD $"],
                     'gap': 0.4, 'stamp': "×1,8", 'sy': 0.3, 'src': S_GDP}, {'st': 7})],
 35: [],
 36: [(0, 'duel', duel("2025: 1 KISHIGA YaIM", 4373, "{:,.0f} $", 15005, "≈{:,.0f} $", S_PC, rfirst=1), {'gap': (36, 10)})],
 37: [(0, 'nega', {'txt': "×3,4!", 'mood': 'shock', 'arm': 'shrug'}, {}), (5, 'percap', {}, {})],
 38: [(0, 'host', H('kitchen', mood='think', arm='down', sign="CHO'NTAKDAGI PUL EMAS"), {}), (6, 'host', H('office', mood='think', arm='watch', sign="QO'LGA QANCHA TEGADI?"), {})],
 39: [],
 40: [(0, 'host', H('office', mood='n', arm='point', sign="3-CHORAK 2026"), {}),
      (7, 'duel', duel("O'RTACHA OYLIK (2026)", 7.27, "{:.2f} MLN SO'M", 463834, "{:,.0f} TENGE", S_WAGE,
                       l_sub="≈600 $", r_sub="≈1 000 $", rfirst=1), {'gap': (41, 0)})],
 41: [],
 42: [(0, 'host', H('office', mood='think', arm='point', sign="O'RTACHA — HAMMA EMAS"), {}), (10, 'host', H('office', mood='happy', arm='point', sign="MEDIANA = O'RTADAGI ODAM"), {})],
 43: [(0, 'bars', {'top': "MEDIANA OYLIK (2026, $)", 'items': [["QOZOG'ISTON", 728, (250, 190, 50), "≈730 $"], ["O'ZBEKISTON", 344, (40, 150, 200), "≈345 $"]],
                   'vmax': 800, 'y0': 360, 'h': 120, 'step': 3.0, 'src': S_WAGE}, {})],
 44: [(0, 'host', H('bazaar', mood='think', arm='shrug', sign="NARXLAR HAM HAR XIL"), {}), (8, 'host', H('kitchen', mood='n', arm='point', sign="UY · KOMMUNAL · OZIQ-OVQAT"), {})],
 45: [(0, 'host', H('office', mood='happy', arm='point'), {}),
      (11, 'counter', {'top': "O'ZBEKISTON: OYLIK 1 YILDA", 'v1': 18, 'fmt': "+{:.0f}%", 'comma': False, 'col': GREEN, 'src': "Manba: stat.uz (kursiv.uz, spot.uz), 9 oy 2026"}, {})],
 46: [(0, 'host', H('border', mood='happy', arm='point', sign="OXIRGI RAQAM"), {})],
 47: [],
 48: [(0, 'trade', {'v': 5.0}, {})],
 49: [(0, 'host', H('border', mood='happy', arm='point', sign="YUK MASHINALARI · POYEZDLAR"), {}), (8, 'host', H('railway', mood='n', arm='point', sign="UN · BUG'DOY · MEVA · MASHINALAR"), {})],
 50: [(0, 'trade', {'v': 5.0, 'goal': 1}, {'goal_t': 4})],
 51: [(0, 'host', H('kitchen', mood='happy', arm='point', sign="BITTA JADVALDA"), {})],
 52: [(0, 'table', {}, {'tons': [(52, 0), (52, 5), (52, 10), (53, 0), (53, 6), (53, 13), (54, 0), (54, 10)]})],
 53: [],
 54: [],
 55: [(0, 'nega', {'txt': "10 YILDAN KEYIN?", 'mood': 'think', 'arm': 'watch'}, {})],
 56: [(0, 'host', H('kitchen', mood='think', arm='down', sign="ANIQ RAQAMNI HECH KIM BILMAYDI"), {}), (9, 'future2', {}, {})],
 57: [],
 58: [(0, 'host', H('build', mood='happy', arm='point', sign="ISH VA BILIM"), {}), (10, 'host', H('playground', mood='happy', arm='wave'), {})],
 59: [(0, 'question2', {}, {})],
 60: [(0, 'host', H('kitchen', mood='happy', arm='wave', sign="DO'STINGIZGA YUBORING"), {}), (7, 'endscreen2', {}, {})],
}

HEAD = {'kitchen': (700, 330), 'bazaar': (980, 330), 'bank': (760, 340), 'railway': (520, 360), 'cotton': (640, 350),
        'factory': (1300, 340), 'oldcity': (1500, 380), 'build': (1640, 390), 'steppe': (1180, 346), 'playground': (1000, 346),
        'office': (900, 320), 'border': (860, 356)}


def norm(s):
    s = s.lower().replace('ʻ', "'").replace('‘', "'").replace('’', "'").replace('`', "'")
    return re.sub(r"[^a-z0-9']", '', s)


def tokens_of(text):
    return [w for w in text.split() if not TAG.match(w) and re.search(r'[A-Za-z0-9]', w)]


def timed_tokens(act, media):
    """Script tokens of an act with (t0, t1) from TTS words; if missing, align STT words (difflib) and interpolate."""
    text = " ".join(t for a, t in L if a == act)
    toks = tokens_of(text)
    tts = [w for w in media[act].get('words', []) if not TAG.match(w['text']) and re.search(r'[A-Za-z0-9]', w['text'])]
    if len(tts) == len(toks):
        return [(tok, w['start'], w['end']) for tok, w in zip(toks, tts)]
    stt = media[act]['stt']
    a = [norm(x) for x in toks]; b = [norm(w['text']) for w in stt]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    T = [None] * len(toks)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            T[blk.a + k] = (stt[blk.b + k]['start'], stt[blk.b + k]['end'])
    # interpolate gaps
    i = 0
    n = len(toks)
    while i < n:
        if T[i] is None:
            j = i
            while j < n and T[j] is None: j += 1
            t_a = T[i - 1][1] if i > 0 else 0.0
            t_b = T[j][0] if j < n else stt[-1]['end']
            m = j - i
            for k in range(m):
                T[i + k] = (t_a + (t_b - t_a) * k / m, t_a + (t_b - t_a) * (k + 0.9) / m)
            i = j
        else:
            i += 1
    return [(tok, t[0], t[1]) for tok, t in zip(toks, T)]


def load(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def build():
    media = json.load(open('media.json'))
    out = np.zeros(int(SR * 900), np.float32)
    lines, shots, chapters, allwords, ytch = [], [], [], [], []
    cur = 0.10
    line_words = {}
    li = 0
    for si, act in enumerate(SEG):
        audio = load(f'vo/{si:02d}.mp3')
        tt = timed_tokens(act, media)
        idx = 0
        act_lines = [(i, t) for i, (a, t) in enumerate(L) if a == act]
        # place each line: line audio = [first word t0 - pre, last word t1 + post] of the take
        for (i, text) in act_lines:
            n = len(tokens_of(text))
            ws = tt[idx: idx + n]; idx += n
            if i in CHAP:
                n_, title, q, tag, cols = CHAP[i]
                cstart = cur + 0.05
                shots.append(dict(t0=cstart, kind='chapter', a={'n': n_, 'title': title, 'q': q, 'c': cols}))
                chapters.append(dict(t=cstart, tag=tag))
                cur = cstart + 2.0
            if i in YT_CHAPTERS:
                ytch.append((cur if i else 0.0, YT_CHAPTERS[i]))
            a0 = max(0.0, ws[0][1] - 0.06)
            # tail: until next word of the take (or end), capped
            nxt = tt[idx][1] if idx < len(tt) else len(audio) / SR
            a1 = min(nxt - 0.02, ws[-1][2] + 0.45)
            off = cur - ws[0][1]
            seg = audio[int(a0 * SR): int(a1 * SR)].copy()
            fade = min(len(seg), int(0.012 * SR))
            if fade:
                seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
            pos = int((a0 + off) * SR)
            out[pos: pos + len(seg)] += seg
            abs_ws = [dict(w=w, t0=round(t0 + off, 3), t1=round(t1 + off, 3), k=k) for k, (w, t0, t1) in enumerate(ws)]
            lines.append(dict(i=i, t0=abs_ws[0]['t0'], t1=abs_ws[-1]['t1'], words=abs_ws))
            line_words[i] = abs_ws
            allwords += abs_ws
            gap = 0.80 if text.rstrip().endswith(('?', '!')) else 0.64
            cur = abs_ws[-1]['t1'] + gap
    end_t = cur + 0.4
    # ---- shots from PLAN
    def wt(line, k):
        ws = line_words[line]
        return ws[min(k, len(ws) - 1)]['t0']
    for i in range(len(L)):
        for j, (wk, kind, args, tw) in enumerate(PLAN.get(i, [])):
            st = (line_words[i][0]['t0'] - 0.12) if (j == 0 and wk == 0) else wt(i, wk) - 0.15
            if i == 0 and j == 0: st = 0.0
            args = json.loads(json.dumps(args))
            for an, v in tw.items():
                if an == 'tons':
                    args['tons'] = [round(wt(*x) - st, 3) for x in v]
                elif isinstance(v, (list, tuple)):
                    args[an] = round(max(0.05, wt(*v) - st), 3)
                else:
                    args[an] = round(max(0.05, wt(i, v) - st), 3)
            shots.append(dict(t0=round(st, 3), kind=kind, a=args))
    es = [x['t0'] for x in shots if x['kind'] == 'endscreen2']
    if es:
        dur = max(end_t + 1.5, es[0] + 8.5)
    else:
        shots.append(dict(t0=round(end_t, 3), kind='endscreen2', a={}))
        dur = end_t + 8.0
    shots.sort(key=lambda s: s['t0'])
    for a_, b_ in zip(shots, shots[1:]):
        a_['t1'] = b_['t0']
    shots[-1]['t1'] = dur
    shots[0]['t0'] = 0.0
    keep = []
    for s_ in shots:                               # merge too-short host shots into the previous one
        if keep and s_['t1'] - s_['t0'] < 0.9 and s_['kind'] == 'host':
            keep[-1]['t1'] = s_['t1']; continue
        keep.append(s_)
    shots = keep
    fin = []
    for s in shots:
        L_ = s['t1'] - s['t0']
        if s['kind'] == 'host' and L_ > 3.0:       # alternate wide / face punch-in / pan every ~2.5 s
            n = max(2, int(L_ / 2.5 + 0.5))
            edges = [s['t0'] + L_ * k / n for k in range(n + 1)]
            loc = s['a']['loc']
            hx, hy = HEAD[loc]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['flash'] = (k == 0)
                ss['lt0'] = edges[k] - s['t0']; ss['dur0'] = L_
                if k % 3 == 1:
                    ss['z'] = (1.24, 1.30); ss['focus'] = (hx + s['a'].get('dx', 0), hy + 230)
                elif k % 3 == 2:
                    ss['z'] = (1.12, 1.16); ss['focus'] = (960, 560); ss['pan'] = 160 if k % 2 else -160
                else:
                    ss['z'] = (1.0, 1.08)
                fin.append(ss)
        elif s['kind'] not in ('host', 'endscreen2', 'chapter', 'hook_map', 'map_scale') and L_ > 4.6:
            n = int(L_ / 3.0 + 0.5)
            edges = [s['t0'] + L_ * k / n for k in range(n + 1)]
            focs = [(960, 560), (760, 520), (1160, 560), (960, 620)]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['lt0'] = edges[k] - s['t0']; ss['dur0'] = L_
                if k: ss['flash'] = False
                ss['z'] = (1.0, 1.04) if k % 2 == 0 else (1.07, 1.11)
                ss['focus'] = focs[k % 4]
                if s['kind'] in ('table', 'trade', 'map_scale'):
                    ss['z'] = (1.0, 1.025) if k % 2 == 0 else (1.025, 1.045); ss['focus'] = (960, 560)
                fin.append(ss)
        elif s['kind'] == 'hook_map' and L_ > 3.0:
            n = int(L_ / 2.4 + 0.5)
            edges = [s['t0'] + L_ * k / n for k in range(n + 1)]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['lt0'] = edges[k] - s['t0']; ss['dur0'] = L_; ss['flash'] = False
                ss['z'] = [(1.0, 1.05), (1.08, 1.12), (1.04, 1.08)][k % 3]
                ss['focus'] = [(960, 540), (700, 560), (1100, 560)][k % 3]
                fin.append(ss)
        else:
            fin.append(s)
    out = out[:int(dur * SR)]
    out.astype(np.float32).tofile('voice.f32')
    json.dump(dict(shots=fin, words=allwords, lines=lines, chapters=chapters, dur=dur, yt_chapters=ytch, end_t=end_t),
              open('timeline.json', 'w'), indent=0)
    print('dur', round(dur, 2), 'shots', len(fin), 'endscreen at', round(end_t, 2))
    for t, c in ytch:
        print(f"{int(t // 60)}:{int(t % 60):02d} {c}")


if __name__ == '__main__':
    build()
