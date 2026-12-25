"""Build voice track + timeline.json for long_iqtisod_20261225.py.
Inputs in WORK (cwd): media.json {act: {words:[TTS words], stt:[STT words]}}, vo/00.mp3 .. vo/06.mp3 (one take per act).
Each act take is split into the script lines; scene PLAN is per line (word index -> scene). Word index counts script tokens
without [tags] and without pure punctuation tokens ("—")."""
import json, re, subprocess, sys, os, difflib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from long_iqtisod_20261225_script import L, SEG

SR = 48000
TAG = re.compile(r'^\[.*\]$')
GOLD, BLUE, GREEN, ORANGE, PURPLE, GREY, RED = (250, 200, 60), (70, 140, 220), (70, 180, 110), (240, 140, 50), (150, 110, 200), (200, 204, 220), (230, 40, 45)
S_EXP = "Manba: Milliy statistika qo'mitasi (stat.uz), kun.uz — 2025 yil yakuni"
S_REM = "Manba: Markaziy bank — kun.uz, daryo.uz (29.01.2026)"
S_2026 = "Manba: Milliy statistika qo'mitasi — kun.uz, uzdaily.uz (2026, 9–10 oy)"
S_TUR = "Manba: Turizm qo'mitasi (gov.uz), kun.uz — 2026, 10 oy"
S_MEVA = "Manba: Milliy statistika qo'mitasi (stat.uz), uzdaily.uz — 2025"
S_TEX = "Manba: ADLI (gov.uz), stat.uz — 2025 (11 oyda 2,3 mlrd $)"

CHAP = {4: ("1-MANBA", "OLTIN", "Hamma o'ylagan narsa", "1 · OLTIN", ((255, 214, 80), (255, 190, 40))),
        12: ("2-MANBA", "MIGRANTLAR PULI", "Eng katta oqim", "2 · MIGRANTLAR PULI", ((150, 220, 170), (110, 196, 140))),
        20: ("3-MANBA", "TURIZM", "Eng tez o'sayotgani", "3 · TURIZM", ((160, 200, 250), (120, 170, 236))),
        27: ("4-MANBA", "BOZOR VA DALA", "O'rik ham dollar keltiradi", "4 · BOZOR VA DALA", ((255, 196, 140), (250, 170, 100))),
        35: ("5-MANBA", "FABRIKA", "Paxtadan futbolkagacha", "5 · FABRIKA", ((210, 180, 246), (186, 150, 236))),
        40: ("FINAL", "BITTA RASMDA", "va 10 yildan keyin", "FINAL", ((255, 150, 140), (240, 110, 100)))}
YT_CHAPTERS = {0: "Oltin 71% kamaydi: pul qayerdan?", 12: "Migrantlar puli va turizm", 27: "Bozor, dala va fabrika",
               40: "Hamyon bitta rasmda va 10 yildan keyin"}


def H(loc, **k):
    d = dict(loc=loc); d.update(k); return d


PLAN = {
 0: [(0, 'hook_gold', {}, {})],
 1: [(8, 'city', {'sign': "DOLLAR BOR, PUL AYLANYAPTI"}, {}), (12, 'host', H('bazaar', mood='happy', arm='point'), {}),
     (15, 'host', H('oldcity', mood='happy', arm='wave'), {})],
 2: [(0, 'host', H('kitchen', mood='happy', arm='wave', sign="MEN — AKMAL"), {}), (6, 'host', H('kitchen', mood='think', arm='watch', sign="1 HAFTA, RAQAMLAR TEKSHIRILDI"), {})],
 3: [(0, 'five', {}, {}), (12, 'wallet', {'top': "ENG QIZIG'I OXIRIDA"}, {}), (22, 'host', H('kitchen', mood='happy', arm='point'), {})],
 4: [(0, 'host', H('bank', mood='n', arm='point', sign="1. OLTIN"), {})],
 5: [(0, 'host', H('bank', mood='n', arm='point', sign="2025-YIL"), {}),
     (9, 'counter', {'top': "2025: JAMI EKSPORT", 'v1': 33.8, 'fmt': "{:.1f} MLRD $", 'col': BLUE, 'sub': "tovar + xizmat, +24%", 'src': S_EXP, 'icon': 1}, {})],
 6: [(0, 'counter', {'top': "SHUNDAN OLTIN", 'v1': 9.9, 'fmt': "≈{:.1f} MLRD $", 'col': GOLD, 'src': S_EXP}, {}),
     (7, 'pie', {'top': "HAR 100 $ EKSPORTDAN", 'parts': [["OLTIN", 29, GOLD], ["QOLGANI", 71, GREY]], 'center': "29 $", 'step': 1.2, 'src': S_EXP}, {})],
 7: [(0, 'host', H('bank', mood='happy', arm='point', sign="OLTIN QIMMATLADI"), {}),
     (6, 'counter', {'top': "OLTIN EKSPORTI: 1 YILDA (2025)", 'v1': 32, 'fmt': "+{:.0f}%", 'comma': False, 'col': GREEN, 'src': "Manba: kun.uz (23.01.2026), stat.uz"}, {})],
 8: [(0, 'host', H('bank', mood='think', arm='watch', sign="ENDI QIZIQ JOYI"), {}), (3, 'gold_stacks', {}, {'st': 29})],
 9: [(0, 'nega', {'txt': "−71%!", 'mood': 'shock', 'arm': 'shrug'}, {}), (4, 'host', H('kitchen', mood='worry', arm='down', sign="HAMYON BO'SHARMIDI?"), {})],
 10: [(0, 'host', H('kitchen', mood='happy', arm='point', sign="YO'Q!"), {}),
      (3, 'bars', {'top': "2026, 9 OY: OLTINSIZ EKSPORT O'SISHI", 'items': [["TOVARLAR", 31.6, ORANGE, "+31,6%"], ["XIZMATLAR", 31.1, BLUE, "+31,1%"]],
                   'vmax': 40, 'y0': 360, 'h': 120, 'step': 2.6, 'src': S_2026}, {})],
 11: [(0, 'host', H('bank', mood='n', arm='point', sign="OLTIN — YAGONA EMAS"), {}), (6, 'nega', {'txt': "QOLGAN PUL QAYERDAN?", 'mood': 'think', 'arm': 'watch'}, {})],
 12: [(0, 'host', H('build', mood='n', arm='point', sign="2. MIGRANTLAR PULI"), {})],
 13: [(0, 'host', H('build', mood='happy', arm='down'), {}), (9, 'flow', {'top': "BIR KISHI — BIR NECHA YUZ $"}, {})],
 14: [(0, 'host', H('bank', mood='n', arm='point', sign="MARKAZIY BANK"), {}), (4, 'flow', {'top': "2025: PUL O'TKAZMALARI", 'v1': 18.9, 'src': S_REM}, {})],
 15: [(0, 'bars', {'top': "PUL O'TKAZMALARI", 'items': [["2024", 14.8, GREY, "14,8 MLRD $"], ["2025", 18.9, GREEN, "18,9 MLRD $"]],
                   'vmax': 21, 'y0': 360, 'h': 120, 'step': 1.6, 'stamp': "+27%", 'scol': GREEN, 'src': S_REM}, {'st': 4})],
 16: [(0, 'versus', {'top': "SOLISHTIRING: 2025", 'l': ["EKSPORT", 33.8, BLUE, "33,8 MLRD $"], 'r': ["O'TKAZMALAR", 18.9, GREEN, "18,9 MLRD $"],
                     'stamp': "YARMIDAN KO'P!", 'sy': 0.3, 'src': S_EXP + "; Markaziy bank"}, {'st': 18, 'gap': 10})],
 17: [(0, 'host', H('bank', mood='n', arm='down', sign="EKSPORT EMAS, LEKIN DOLLAR"), {}),
      (9, 'host', H('build', mood='happy', arm='point', sign="UY, TO'Y, MASHINA"), {}), (16, 'host', H('bazaar', mood='happy', arm='shrug', sign="PUL AYLANADI"), {})],
 18: [(0, 'host', H('kitchen', mood='think', arm='down'), {}), (10, 'host', H('kitchen', mood='happy', arm='point', sign="KEYINGI VIDEODA!"), {})],
 19: [(0, 'host', H('oldcity', mood='n', arm='point', sign="ENG TEZ O'SAYOTGANI?"), {})],
 20: [(0, 'host', H('oldcity', mood='happy', arm='wave', sign="3. TURIZM"), {}), (7, 'nega', {'txt': "HAYRON QOLDIM!", 'mood': 'shock', 'arm': 'shrug'}, {})],
 21: [(0, 'tourists', {'v1': 11.6}, {})],
 22: [(0, 'host', H('oldcity', mood='n', arm='point'), {}), (9, 'host', H('bazaar', mood='happy', arm='shrug', sign="XIZMAT EKSPORTI"), {})],
 23: [(0, 'counter', {'top': "2026, 10 OY: TURIZM EKSPORTI", 'v1': 6.08, 'fmt': "{:.2f} MLRD $", 'col': BLUE, 'stamp': "+49,5%", 'scol': GREEN,
                     'src': S_TUR, 'icon': 1}, {'st': 14})],
 24: [(0, 'versus', {'top': "TAQQOSLANG", 'l': ["OLTIN 2025 (YIL)", 9.9, GOLD, "9,9 MLRD $"], 'r': ["TURIZM 2026 (10 OY)", 6.08, BLUE, "6,08 MLRD $"],
                     'gap': 0.8, 'src': S_EXP + "; " + S_TUR.replace('Manba: ', '')}, {}),
      (9, 'host', H('oldcity', mood='happy', arm='wave', sign="HAR YILI QAYTADI"), {})],
 25: [(0, 'pie', {'top': "2026, 10 OY: EKSPORTDA TURIZM", 'parts': [["TURIZM", 20, BLUE], ["QOLGAN EKSPORT", 80, GREY]], 'center': "≈20%",
                  'approx': {0: 1}, 'step': 1.0, 'src': S_TUR}, {})],
 26: [(0, 'city', {'sign': "HAMMA PUL SHAHARDA EMAS"}, {}), (5, 'host', H('cotton', mood='n', arm='point'), {})],
 27: [(0, 'host', H('bazaar', mood='happy', arm='point', sign="4. BOZOR VA DALA"), {}), (7, 'host', H('bazaar', mood='n', arm='shrug'), {})],
 28: [(0, 'host', H('bazaar', mood='n', arm='point'), {}),
      (1, 'counter', {'top': "2025: MEVA-SABZAVOT EKSPORTI", 'v1': 2.1, 'fmt': "{:.1f} MLRD $", 'col': ORANGE, 'src': S_MEVA, 'icon': 1}, {})],
 29: [(0, 'train', {'v1': 2.2, 'src': S_MEVA}, {})],
 30: [(0, 'counter', {'top': "1 YILDA O'SISH", 'v1': 36.9, 'fmt': "+{:.1f}%", 'col': GREEN, 'stamp': "O'SDI!", 'scol': GREEN, 'src': S_MEVA}, {'st': 4})],
 31: [(0, 'rows', {'top': "ENG KO'P KETGANI (2025, TONNA)", 'rows': [["MEVA VA REZAVORLAR", "628 MING T", ORANGE], ["SABZAVOTLAR", "583 MING T", GREEN],
                  ["QOVUN-TARVUZ", "234 MING T", (220, 170, 40)], ["MOSH", "148 MING T", PURPLE]], 'src': S_MEVA}, {})],
 32: [(0, 'host', H('bazaar', mood='happy', arm='wave', sign="O'RIK HAM DOLLAR KELTIRADI"), {})],
 33: [(0, 'pie', {'top': "2025: EKSPORTDA OZIQ-OVQAT", 'parts': [["OZIQ-OVQAT", 8.7, ORANGE], ["QOLGANI", 91.3, GREY]], 'center': "8,7%",
                  'step': 1.0, 'src': S_EXP}, {})],
 34: [(0, 'host', H('cotton', mood='think', arm='point', sign="5-MANBA?"), {})],
 35: [(0, 'host', H('cotton', mood='n', arm='down', sign="5. FABRIKA"), {}), (7, 'host', H('factory', mood='happy', arm='point', sign="IP → MATO → KIYIM"), {})],
 36: [(0, 'counter', {'top': "2025: TO'QIMACHILIK EKSPORTI", 'v1': 2.6, 'fmt': "{:.1f} MLRD $", 'col': PURPLE, 'src': S_TEX, 'icon': 1}, {})],
 37: [(0, 'host', H('factory', mood='n', arm='point'), {}),
      (9, 'bars', {'top': "2025: EKSPORTDAGI ULUSH", 'items': [["SANOAT", 11.8, PURPLE, "11,8%"], ["KIMYO", 6.3, BLUE, "6,3%"]],
                   'vmax': 14, 'y0': 360, 'h': 120, 'step': 2.0, 'src': S_EXP}, {})],
 38: [(0, 'chain', {'stamp': "ISH O'RNI!"}, {'st': 17})],
 39: [(0, 'host', H('kitchen', mood='happy', arm='point', sign="BITTA RASMDA"), {})],
 40: [(0, 'pie', {'top': "2025 EKSPORT TARKIBI (33,8 MLRD $)", 'center': "100%", 'approx': {0: 1, 1: 1},
                  'parts': [["OLTIN", 29, GOLD], ["XIZMATLAR", 28.9, BLUE], ["SANOAT", 11.8, PURPLE], ["OZIQ-OVQAT", 8.7, ORANGE],
                            ["KIMYO", 6.3, GREEN], ["BOSHQA TOVARLAR", 15.3, GREY]], 'src': S_EXP + " (xizmatlar = 100% − tovarlar 71,1%)"},
      {'tons': [(40, 10), (40, 15), (41, 0), (41, 6), (41, 11), (41, 15)]})],
 41: [],
 42: [(0, 'scale', {}, {'drop': (43, 9)})],
 43: [],
 44: [(0, 'wallet', {}, {})],
 45: [(0, 'nega', {'txt': "10 YILDAN KEYIN?", 'mood': 'think', 'arm': 'watch'}, {})],
 46: [(0, 'host', H('kitchen', mood='think', arm='down', sign="ANIQ RAQAMNI HECH KIM BILMAYDI"), {}), (5, 'future', {}, {})],
 47: [(0, 'host', H('oldcity', mood='happy', arm='point'), {}), (11, 'host', H('factory', mood='happy', arm='wave', sign="BILIM, MEHMONDO'STLIK, MEHNAT"), {})],
 48: [(0, 'question', {}, {})],
 49: [(0, 'host', H('kitchen', mood='happy', arm='wave', sign="DO'STINGIZGA YUBORING"), {}), (9, 'endscreen', {}, {})],
}

# head positions for punch-ins (feet x, head y) per host location
HEAD = {'kitchen': (700, 330), 'bazaar': (980, 330), 'bank': (760, 340), 'railway': (520, 360), 'cotton': (640, 350),
        'factory': (1300, 340), 'oldcity': (1500, 380), 'build': (1640, 390)}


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
                cur = cstart + 1.7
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
            gap = 0.55 if text.rstrip().endswith(('?', '!')) else 0.42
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
    es = [x['t0'] for x in shots if x['kind'] == 'endscreen']
    if es:
        dur = max(end_t + 1.5, es[0] + 8.5)
    else:
        shots.append(dict(t0=round(end_t, 3), kind='endscreen', a={}))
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
        elif s['kind'] not in ('host', 'endscreen', 'chapter', 'hook_gold') and L_ > 4.6:
            n = int(L_ / 3.0 + 0.5)
            edges = [s['t0'] + L_ * k / n for k in range(n + 1)]
            focs = [(960, 560), (760, 520), (1160, 560), (960, 620)]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['lt0'] = edges[k] - s['t0']; ss['dur0'] = L_
                if k: ss['flash'] = False
                ss['z'] = (1.0, 1.04) if k % 2 == 0 else (1.07, 1.11)
                ss['focus'] = focs[k % 4]
                fin.append(ss)
        elif s['kind'] == 'hook_gold' and L_ > 3.0:
            n = int(L_ / 2.4 + 0.5)
            edges = [s['t0'] + L_ * k / n for k in range(n + 1)]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['lt0'] = edges[k] - s['t0']; ss['dur0'] = L_; ss['flash'] = False
                ss['z'] = [(1.0, 1.06), (1.18, 1.24), (1.06, 1.12)][k % 3]
                ss['focus'] = [(960, 540), (470, 420), (1300, 600)][k % 3]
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
