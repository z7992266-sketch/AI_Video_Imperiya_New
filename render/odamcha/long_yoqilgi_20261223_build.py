"""Build audio (voice track) + timeline.json for long_yoqilgi_20261223.py from media.json + vo/NN.mp3."""
import json, re, subprocess, sys, os
import numpy as np
from script import L

SR = 48000
m = json.load(open('media.json'))
TAG = re.compile(r'^\[.*\]$')

ACT_LOC = {'hook': 'hovli', 'metan': 'hovli', 'propan': 'zapravka', 'benzin': 'taxi', 'sarf': 'kapot', 'final': 'hovli'}
CHAP = {4: ('1-QISM', 'METAN', 'Gazimiz bor — nega qishda yopiq?', 'METAN'),
        18: ('2-QISM', 'PROPAN', 'Nega qishda kam yuradi?', 'PROPAN'),
        30: ('3-QISM', 'BENZIN', 'Bitta zapravka — nega har xil?', 'BENZIN'),
        42: ('4-QISM', "SARF NEGA KO'PAYADI?", 'Datchik, filtr, "ekonom"', "SARF"),
        50: ('FINAL', '1 KM QANCHA TURADI?', 'Metan, propan, benzin', 'FINAL')}
C_SRC = "Manba: kun.uz, uzdaily.uz (11.2026); trend.az / Eni (11.2026)"
R = (230, 40, 45); B = (60, 130, 230); O = (230, 120, 40); G = (60, 190, 110); Y = (240, 190, 40)

def lambda_fmt(pat, comma=False):
    return {'pat': pat, 'comma': comma}

# PLAN[line] = [(word_index, kind, args, {argname: word_index})]   kind 'dlg' -> dialogue at act location
PLAN = {
 0: [(0, 'hook_station', {'hook': "GAZ BOR — METAN YOPIQ?!"}, {'st': 6})],
 1: [(0, 'dlg', {'z': (1.25, 1.3), 'focusD': 1}, {}), (6, 'three', {}, {})],
 2: [(0, 'nega', {'txt': "PROPAN KAM? BENZIN HAR XIL?", 'who': 'O'}, {})],
 3: [(0, 'dlg', {}, {}), (6, 'teaser', {}, {})],
 4: [(0, 'dlg', {'raise': True, 'sign': "METAN?"}, {})],
 5: [(0, 'dlg', {'z': (1.25, 1.3), 'focusD': 1}, {}), (2, 'underground', {'stamp': "15 YILDA −30%"}, {'st': 13}),
     (16, 'counter', {'top': "O'TGAN YILI QAZIB OLINDI (2025)", 'v1': 40, 'fmt': lambda_fmt('≈{:.0f} MLRD m³'),
                      'sub': "Eni: 40,2 mlrd m³ · 2010-yildan beri ≈ −30% (kun.uz)", 'size': 190}, {})],
 6: [(0, 'nega', {'txt': "−30%?!", 'who': 'O'}, {})],
 7: [(0, 'dlg', {}, {}), (6, 'counter', {'top': "2026: YANVAR–SENTYABR", 'v1': 27, 'fmt': lambda_fmt('{:.0f} MLRD m³'),
     'stamp': "−16,4%", 'src': "Manba: Milliy statistika qo'mitasi — kun.uz, uzdaily.uz (11.2026)"}, {'st': 19}),
     (24, 'dlg', {'z': (1.2, 1.26), 'focusD': 1}, {})],
 8: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 9: [(0, 'dlg', {}, {}), (3, 'counter', {'top': "GAZ IMPORTI: 2026, 9 OY", 'v1': 1.6, 'fmt': lambda_fmt('${:.1f} MLRD', comma=True),
     'stamp': "+50%", 'src': "Manba: Milliy statistika qo'mitasi — kun.uz, anhor.uz (11.2026)", 'bg': ((40, 20, 10), (90, 50, 20))}, {'st': 20})],
 10: [(0, 'nega', {'txt': "NEGA AYNAN QISHDA?", 'who': 'O'}, {})],
 11: [(0, 'dlg', {}, {}), (4, 'priority', {}, {'st': 24})],
 12: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 13: [(0, 'dlg', {'z': (1.2, 1.25), 'focusD': 1}, {}), (2, 'regions', {}, {}), (31, 'queue', {'top': "VAQTINCHALIK", 'stamp': "YOPIQ!"}, {})],
 14: [(0, 'phone', {}, {})],
 15: [(0, 'phone', {'stamp': "RAD ETILDI", 'side': "2025-yilgi gap"}, {'st': 2}), (9, 'dlg', {'sign': "ISH VAQTI: HOKIMLIK"}, {})],
 16: [(0, 'dlg', {'raise': True, 'sign': "PROPAN?"}, {})],
 17: [(0, 'dlg', {'dmood': 'up'}, {}), (10, 'chapter', {'n': "LEKIN...", 'title': "PROPAN SIRI", 'q': "ko'p taksichi ham bilmaydi"}, {})],
 18: [(0, 'dlg', {'raise': True}, {})],
 19: [(0, 'dlg', {'z': (1.2, 1.25), 'focusD': 1}, {}), (5, 'thermo', {}, {})],
 20: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1, 'omood': 'shock'}, {})],
 21: [(0, 'dlg', {}, {}), (6, 'mix', {}, {})],
 22: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 23: [(0, 'dlg', {'z': (1.2, 1.25), 'focusD': 1}, {}), (7, 'bars', {'top': "1 LITRDAGI ENERGIYA", 'items': [
        ["BUTAN", 27.5, O, "27,5 MJ/l"], ["PROPAN", 25.3, B, "25,3 MJ/l"]], 'stamp': "−9%", 'vmax': 30,
        'src': "Manba: ELGAS LPG xossalari; Wikipedia «Energy density»", 'y0': 330, 'h': 110}, {'st': 16}),
     (25, 'bars', {'top': "BIR BALLON BILAN YO'L (TAXMIN)", 'items': [["YOZ", 100, O, "100%"], ["QISH", 90, B, "≈90%"]],
        'stamp': "KAM!", 'vmax': 110, 'y0': 330, 'h': 110, 'step': 0.6}, {})],
 24: [(0, 'nega', {'txt': "GAZNING O'ZI SHUNAQA!", 'who': 'O'}, {})],
 25: [(0, 'dlg', {}, {}), (1, 'check', {'top': "QISHDA SARF NEGA OSHADI?", 'items': [["Motor sovuq — isiguncha ko'p yoqadi", False],
        ["Sovuqda shina bosimi tushadi", False], ["Hammasi yig'ilib — sarf oshadi", False]], 'bg': ((40, 16, 16), (80, 30, 30))}, {})],
 26: [(0, 'queue', {'top': "PROPAN NAVBATI"}, {})],
 27: [(0, 'queue', {'top': "METAN YOPIQ → PROPANGA"}, {}), (9, 'counter', {'top': "PROPAN: 1 YILDA (NOYABR 2026)", 'v1': 33.1,
        'fmt': lambda_fmt('+{:.1f}%', comma=True), 'sub': "Dekabr boshi o'rtacha ≈ 8 000 so'm/l",
        'src': "Manba: Milliy statistika qo'mitasi (NarxStat) — anhor.uz, spot.uz (12.2026)", 'bg': ((40, 20, 10), (90, 50, 20))}, {})],
 28: [(0, 'dlg', {'raise': True}, {})],
 29: [(0, 'dlg', {}, {}), (3, 'check', {'top': "3 TA MASLAHAT", 'items': [["Shina bosimini har hafta tekshir", True],
        ["Gaz va havo filtrini vaqtida almashtir", True], ["Joyida 1–2 daqiqa qizdir, keyin sekin yur", True]]}, {}),
     (30, 'chapter', {'n': "ENG KATTA SIR", 'title': "BENZINDA", 'q': ''}, {})],
 30: [(0, 'dlg', {'raise': True}, {})],
 31: [(0, 'dlg', {'z': (1.2, 1.26), 'focusD': 1}, {}), (12, 'spark', {}, {}), (26, 'dlg', {'z': (1.25, 1.3), 'focusD': 1}, {})],
 32: [(0, 'nega', {'txt': "+2 LITR?!", 'who': 'O'}, {})],
 33: [(0, 'dlg', {}, {}), (9, 'octane', {}, {})],
 34: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1, 'omood': 'shock'}, {})],
 35: [(0, 'dlg', {}, {}), (9, 'knock', {}, {})],
 36: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 37: [(0, 'dlg', {}, {}), (17, 'inspect', {}, {})],
 38: [(0, 'dlg', {'raise': True}, {})],
 39: [(0, 'check', {'top': "O'ZINGIZNI HIMOYA QILING", 'items': [["Chekni oling", True], ["Bitta ishonchli shoxobcha", True],
        ["Sarfni yozib boring", True], ["Shubha bo'lsa — chek bilan rasmiy murojaat", True]], 'stamp': "DALIL!"}, {'st': 24})],
 40: [(0, 'dlg', {'raise': True}, {})],
 41: [(0, 'price', {'top': "TOSHKENT, 21.12.2026 — 1 LITR", 'rows': [["AI-92 (mahalliy)", "12 500 – 14 000", Y],
        ["AI-92 (import)", "16 000 dan yuqori", O], ["AI-95", "16 000 – 19 800", R], ["PROPAN (o'rtacha)", "≈ 8 000", B]],
        'src': "Manba: kursiv.uz (21.12.2026), NarxStat — anhor.uz (12.2026)"}, {})],
 42: [(0, 'dlg', {'raise': True}, {})],
 43: [(0, 'dlg', {}, {}), (8, 'sensor', {}, {'fix': 14})],
 44: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 45: [(0, 'check', {'top': "SARFNI OSHIRADIGANLAR", 'items': [["Lambda zond (kislorod datchigi)", False], ["Tiqilgan havo filtri", False],
        ["Eskirgan shamlar", False], ["Past shina bosimi", False], ["Qishda uzoq qizdirish", False], ["Yozda konditsioner", False]],
        'size': 50, 'bg': ((40, 16, 16), (80, 30, 30))}, {})],
 46: [(0, 'bars', {'top': "GENTRA — TAKSICHILAR TAJRIBASI", 'items': [["ODDIY", 17, R, "15–17 l/100 km"], ["\"EKONOM\"", 10, Y, "≈10 l/100 km"]],
        'vmax': 20, 'y0': 330, 'h': 110, 'step': 2.2}, {})],
 47: [(0, 'dlg', {}, {}), (6, 'bars', {'top': "ZAVOD MA'LUMOTI: SHAHARDA, 100 KM", 'items': [["GENTRA", 9.5, O, "≈9,5 l"], ["SPARK", 8.2, Y, "≈8,2 l"]],
        'vmax': 12, 'y0': 330, 'h': 110, 'step': 1.0, 'src': "Manba: kursiv.uz (02.10.2025); avtotachki.com"}, {}),
     (21, 'ekonom', {'w1': 99}, {})],
 48: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 49: [(0, 'ekonom', {}, {'w1': 6}), (27, 'dlg', {'z': (1.2, 1.26), 'focusD': 1}, {})],
 50: [(0, 'dlg', {'raise': True, 'sign': "1 KM = ?"}, {})],
 51: [(0, 'cost', {'rows': [["METAN", "5 700 so'm/m³ × 8 m³", 456, B], ["PROPAN", "8 000 so'm/l × 10 l", 800, O]],
        'foot': "Taxmin: Spark, 100 km sarfi — metan 8 m³, propan 10 l. Narxlar: dekabr 2026"}, {'tons': [3, 24]})],
 52: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 53: [(0, 'cost', {'rows': [["METAN", "5 700 × 8 m³", 456, B], ["PROPAN", "8 000 × 10 l", 800, O],
        ["BENZIN 8 L", "13 000 × 8 l", 1040, G], ["BENZIN 10 L", "13 000 × 10 l", 1300, R]], 'stamp': "+260 so'm/km",
        'foot': "Taxmin: AI-92 ≈ 13 000 so'm/l (NarxStat o'rtachasi ≈ 13 182, 12.2026)"}, {'tons': [-9, -9, 0, 9], 'st': 17})],
 54: [(0, 'dlg', {'z': (1.25, 1.3), 'focusO': 1}, {})],
 55: [(0, 'month', {}, {})],
 56: [(0, 'nega', {'txt': "1,35 MLN SO'M!", 'who': 'O'}, {})],
 57: [(0, 'dlg', {}, {})],
 58: [(0, 'dlg', {'raise': True, 'sign': "10 YILDAN KEYIN?"}, {})],
 59: [(0, 'dlg', {}, {}), (4, 'future', {}, {})],
 60: [(0, 'dlg', {'z': (1.15, 1.35), 'focusO': 1}, {})],
}

# ---------------------------------------------------------------- audio assembly
def load(i):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f"vo/{i:02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)

def words_of(i):
    ws = []
    for k, w in enumerate(m[str(i)]['words']):
        if TAG.match(w['text']): continue
        ws.append(dict(k=k, w=w['text'], t0=w['start'], t1=w['end']))
    return ws

def build():
    track = []
    t = 0.0
    lines, shots, chapters, allwords = [], [], [], []
    pending_shots = []
    cur = 0.10   # first spoken word at 0.10 s
    out = np.zeros(int(SR * 700), np.float32)
    for i, (who, act, text) in enumerate(L):
        a = load(i)
        ws = words_of(i)
        first = ws[0]['t0']; last = ws[-1]['t1']
        if i in CHAP:
            n, title, q, tag = CHAP[i]
            cstart = cur + 0.05
            shots.append(dict(t0=cstart, kind='chapter', a={'n': n, 'title': title, 'q': q}))
            chapters.append(dict(t=cstart, tag=f"{n} · {tag}" if n != 'FINAL' else "FINAL"))
            cur = cstart + 1.6
        off = cur - first                     # audio file start time on the timeline
        s0 = max(0, int(-off * SR))
        pos = int(max(0, off) * SR)
        seg = a[s0:]
        out[pos:pos + len(seg)] += seg
        abs_ws = [dict(w=x['w'], t0=x['t0'] + off, t1=x['t1'] + off, k=x['k']) for x in ws]
        lines.append(dict(i=i, who=who, t0=abs_ws[0]['t0'], t1=abs_ws[-1]['t1'], words=abs_ws))
        allwords += abs_ws
        kmap = {x['k']: x['t0'] for x in abs_ws}
        def wt(k):
            while k not in kmap and k < 200: k += 1
            return kmap.get(k, abs_ws[-1]['t0'])
        plan = PLAN.get(i, [(0, 'dlg', {}, {})])
        line_start = abs_ws[0]['t0'] - (0.12 if i else 0.10)
        for j, (wk, kind, args, tw) in enumerate(plan):
            st = line_start if (j == 0) else wt(wk) - 0.15
            args = dict(args)
            for an, wkk in tw.items():
                if an != 'tons':
                    args[an] = round(max(0.05, wt(wkk) - st), 3)
            if 'tons' in tw:
                args['tons'] = [round(wt(x) - st, 3) if x >= 0 else 0.3 for x in tw['tons']]
            sh = dict(t0=round(st, 3), kind=kind, a=args)
            if kind == 'dlg':
                args.setdefault('loc', ACT_LOC[act]); args['spk'] = who
                z = args.pop('z', None)
                if z: sh['z'] = z
                if args.pop('focusD', None): sh['focus'] = (705, 420) if args['loc'] != 'taxi' else (520, 520)
                if args.pop('focusO', None): sh['focus'] = (1290, 430) if args['loc'] != 'taxi' else (1350, 530)
                if args['loc'] == 'kapot':
                    if 'focus' in sh: sh['focus'] = (330, 480) if who == 'D' else (1500, 490)
                if args['loc'] == 'zapravka':
                    if 'focus' in sh: sh['focus'] = (560, 480) if who == 'D' else (980, 490)
            shots.append(sh)
        gap = 0.22 if who == 'O' else 0.32
        cur = abs_ws[-1]['t1'] + gap
    end_t = cur + 0.3
    shots.append(dict(t0=round(end_t, 3), kind='endscreen', a={}))
    dur = end_t + 8.0
    shots.sort(key=lambda s: s['t0'])
    for a_, b_ in zip(shots, shots[1:]):
        a_['t1'] = b_['t0']
    shots[-1]['t1'] = dur
    shots[0]['t0'] = 0.0
    # drop too-short shots (< 1.0 s): previous shot absorbs them
    keep = []
    for s_ in shots:
        if keep and s_['t1'] - s_['t0'] < 1.0 and s_['kind'] in ('dlg',):
            keep[-1]['t1'] = s_['t1']; continue
        keep.append(s_)
    shots = keep
    # split long B shots into camera sub-shots (scene time continues)
    tmp = []
    for s_ in shots:
        L_ = s_['t1'] - s_['t0']
        if s_['kind'] not in ('dlg', 'endscreen') and L_ > 6.5:
            n = int(L_ / 3.3 + 0.5)
            edges = [s_['t0'] + L_ * k / n for k in range(n + 1)]
            focs = [(960, 540), (760, 480), (1160, 520), (960, 600)]
            for k in range(n):
                ss = json.loads(json.dumps(s_)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                ss['lt0'] = edges[k] - s_['t0']; ss['dur0'] = L_
                if k: ss['flash'] = False
                ss['z'] = (1.0, 1.03) if k % 2 == 0 else (1.05, 1.08)
                ss['focus'] = (focs[k % 4][0], 820)
                tmp.append(ss)
        else:
            tmp.append(s_)
    shots = tmp
    # split long dialogue shots into alternating wide / punch-in every ~3.2 s
    fin = []
    for s in shots:
        if s['kind'] == 'dlg' and s['t1'] - s['t0'] > 4.2:
            n = int((s['t1'] - s['t0']) / 3.2 + 0.5)
            edges = [s['t0'] + (s['t1'] - s['t0']) * k / n for k in range(n + 1)]
            for k in range(n):
                ss = json.loads(json.dumps(s)); ss['t0'], ss['t1'] = edges[k], edges[k + 1]
                if k % 2 == 1:
                    spk = s['a']['spk']; loc = s['a']['loc']
                    pos = {'hovli': ((705, 420), (1290, 430)), 'zapravka': ((560, 480), (980, 490)), 'kapot': ((330, 480), (1500, 490)),
                           'taxi': ((520, 520), (1350, 530))}[loc]
                    ss['z'] = (1.22, 1.28); ss['focus'] = pos[0] if spk == 'D' else pos[1]
                else:
                    ss.setdefault('z', (1.0, 1.05))
                ss['flash'] = False
                fin.append(ss)
        else:
            if s['kind'] == 'dlg': s.setdefault('flash', False)
            fin.append(s)
    out = out[:int(dur * SR)]
    out.astype(np.float32).tofile('voice.f32')
    json.dump(dict(shots=fin, words=allwords, lines=lines, chapters=chapters, dur=dur), open('timeline.json', 'w'), indent=0,
              default=lambda o: o)
    print('dur', dur, 'shots', len(fin), 'endscreen at', end_t)
    for c in chapters: print('chapter', c)

if __name__ == '__main__':
    build()
