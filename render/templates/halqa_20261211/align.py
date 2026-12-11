# segment start times per voice chunk from Scribe words (transcript == script word for word, checked)
import json, re, sys
chunks = json.load(open('chunks.json')); SEGS = dict((k, t) for k, t in json.load(open('segs.json')))
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
out = []; sub = {}
SUBS = {'hook_2': ('hook', 'Ulardan'), 'hook_3': ('hook', 'Kim'), 'prom_2': ('promise', 'Qaysi'),
        'o_quote': ('outro1', '«Uning'), 'o_ref': ('outro1', 'Baqara'), 'izoh': ('outro2', 'Izohda'), 'keyingi': ('outro2', 'Keyingi')}
for ci, ch in enumerate(chunks):
    W = [w for w in json.load(open(sys.argv[1 + ci]))['words'] if w.get('type', 'word') == 'word']
    toks = []
    for k in ch['segs']:
        for j, w in enumerate(SEGS[k].split()): toks.append((k, j, w))
    toks = [t for t in toks if norm(t[2])]
    W = [w for w in W if norm(w['text'])]
    assert len(toks) == len(W), (ci, len(toks), len(W))
    bad = [(a[2], b['text']) for a, b in zip(toks, W) if norm(a[2]) != norm(b['text'])]
    print('chunk', ci + 1, 'mismatches', bad)
    C = {}
    for (k, j, w), ww in zip(toks, W):
        if j == 0 and k not in C: C[k] = ww['start']
        for nm, (sk, sw) in SUBS.items():
            if k == sk and w == sw and nm not in sub: sub[nm] = [ci + 1, ww['start']]
    C['_end'] = W[-1]['end']
    out.append(C)
json.dump(dict(CHUNKS=out, SUB=sub), open('segtimes.json', 'w'), indent=0)
print(sub)
