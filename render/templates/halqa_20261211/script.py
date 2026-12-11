import json
items = json.load(open('items.json'))
SEG = []
SEG.append(('hook', "Qur'onda yigirma besh payg'ambarning nomi aytilgan. Ulardan biri o'z qavmi orasida to'qqiz yuz ellik yil turgan. Kim ekanini bilasizmi?"))
SEG.append(('promise', "Bu videoda har bir payg'ambarning ismi — arabcha yozuvi bilan, va Qur'ondan bitta oyat — sura va oyat raqami bilan. Qaysi payg'ambarning ismi undan oldin hech kimga qo'yilmagan — buni ham bilib olasiz."))
CH = {1: "Birinchi o'nta payg'ambar.", 11: "Ikkinchi o'nta payg'ambar.", 21: "Va oxirgi beshta payg'ambar."}
for it in items:
    n = it['n']
    if n in CH: SEG.append(('ch%d' % ({1: 1, 11: 2, 21: 3}[n]), CH[n]))
    nm = "Muhammad, sollallohu alayhi vasallam." if n == 25 else "%s alayhissalom." % it['uz']
    SEG.append(('n%d' % n, nm))
    SEG.append(('f%d' % n, it['m']))
    SEG.append(('r%d' % n, it['say'] + '.'))
SEG.append(('outro1', "Qur'on barcha payg'ambarlarga birdek iymon keltirishni o'rgatadi: «Uning payg'ambarlaridan hech birini ajratmaymiz». Baqara surasi, ikki yuz sakson beshinchi oyat."))
SEG.append(('outro2', "Qaysi payg'ambar qissasi sizga eng ta'sirli? Izohda yozing. Keyingi juma — jannat bashorati berilgan o'n sahoba."))
chunks = []; cur = []; ln = 0
for k, t in SEG:
    if cur and k == 'ch2':
        chunks.append(cur); cur = []; ln = 0
    cur.append((k, t)); ln += len(t) + 1
chunks.append(cur)
out = [dict(segs=[k for k, _ in ch], text=' '.join(t for _, t in ch)) for ch in chunks]
for o in out: print(len(o['text']), o['segs'][0], o['segs'][-1])
json.dump(out, open('chunks.json', 'w'), ensure_ascii=False, indent=1)
json.dump(SEG, open('segs.json', 'w'), ensure_ascii=False)
print(sum(len(o['text']) for o in out))
