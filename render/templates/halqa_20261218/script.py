import json
items = json.load(open('items.json')); V = lambda s: s.replace('ﷺ', 'sollallohu alayhi vasallam')
SEG = [('hook', "O'n kishiga jannat tirikligidayoq bashorat qilingan."), ('hookb', "Yana bir sahobaning nomi esa Samarqand bilan bog'liq. Kim ekanini bilasizmi?"),
 ('promise', "Bu videoda o'ttiz sahoba: avval o'sha o'n kishi, keyin yana yigirma mashhur sahoba. Har birining ismi arabcha yozuvi bilan, hadis raqami esa ekranda. Samarqand bilan bog'langan sahoba — eng oxirida.")]
CH = {1: "Jannat bashorati berilgan o'n sahoba.", 11: "Mashhur sahobalar: ikkinchi o'nta.", 21: "Va oxirgi o'nta sahoba."}
for it in items:
    n = it['n']
    if n in CH: SEG.append(('ch%d' % (n // 10 + 1), CH[n]))
    SEG.append(('n%d' % n, "%s, %s." % (it['uz'], it['duo']))); SEG.append(('f%d' % n, V(it['m'])))
SEG.append(('outro1', "Qur'onda birinchi muhojir va ansorlar haqida: «Alloh ulardan rozi bo'ldi, ular ham Undan rozi bo'ldilar», deyilgan. Tavba surasi, yuzinchi oyat."))
SEG.append(('outro2', "Qaysi sahobaning hayoti sizga eng ibratli? Izohda yozing. Keyingi juma — mashhur tobe'inlar."))
chunks = []; cur = []
for k, t in SEG:
    if cur and k in ('ch2', 'ch3'): chunks.append(cur); cur = []
    cur.append((k, t))
chunks.append(cur)
out = [dict(segs=[k for k, _ in c], text=' '.join(t for _, t in c)) for c in chunks]
for o in out: print(len(o['text'])); print(o['text'], '\n')
json.dump(out, open('chunks.json', 'w'), ensure_ascii=False, indent=1); json.dump(SEG, open('segs.json', 'w'), ensure_ascii=False)
