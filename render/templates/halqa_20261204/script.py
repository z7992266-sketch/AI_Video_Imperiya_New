import json
items=json.load(open('items.json'))
items[61]['ar']='الْحَيُّ'
json.dump(items,open('items.json','w'),ensure_ascii=False,indent=0)
ORD=['Birinchi','Ikkinchi','Uchinchi','To\'rtinchi','Beshinchi','Oltinchi','Yettinchi','Sakkizinchi','To\'qqizinchi']
SEG=[]
SEG.append(('hook',"To'qson to'qqiz ism — va jannat va'dasi. Payg'ambarimiz, sollallohu alayhi vasallam, dedilar: «Allohning to'qson to'qqizta, yuzdan bitta kam ismi bor. Kim ularni yod olsa, jannatga kiradi». Imom Buxoriy va Imom Muslim rivoyati."))
SEG.append(('promise',"Bu videoda har bir ismni arabcha yozuvi, talaffuzi va ma'nosi bilan ko'rasiz. Ismlar o'ntadan bo'limlarga ajratilgan — men bilan birga takrorlab boring. «Yod olish» aslida nimani anglatishini esa — oxirida aytaman."))
for c in range(10):
    if c<9: SEG.append(('ch%d'%(c+1), "%s o'ntalik." % ORD[c]))
    else: SEG.append(('ch10', "Va oxirgi to'qqizta ism."))
    if c==5: SEG[-1]=('ch6', "Yarmidan o'tdik. Oltinchi o'ntalik.")
    for it in items[c*10:(c+1)*10]:
        SEG.append(('n%d'%it['n'], "%s. %s." % (it['uz'], it['m'])))
SEG.append(('outro1',"Xo'sh, hadisdagi «yod olish» nima? Arabcha so'z — «ahsoho». Ulamolar uni uch darajada tushuntiradi: ismlarni yod olish, ma'nosini tushunish, va shu ismlar bilan Allohga duo qilish. Masalan, rizq so'raganda — «Yo Razzoq», kechirim so'raganda — «Yo G'affor»."))
SEG.append(('outro2',"Ismlarning bu tartibi Imom Termiziy rivoyatidagi mashhur ro'yxatdan olindi. Qaysi ism sizga eng yaqin? Izohda yozing. Keyingi juma — Qur'onda nomi zikr qilingan yigirma besh payg'ambar."))
# chunks <= 2400 chars, break only before chapter markers / outro
chunks=[];cur=[];ln=0
for k,t in SEG:
    if cur and (k.startswith('ch') or k=='outro1') and ln+len(t)>950:
        chunks.append(cur);cur=[];ln=0
    cur.append((k,t));ln+=len(t)+1
chunks.append(cur)
out=[dict(segs=[k for k,_ in ch],text=' '.join(t for _,t in ch)) for ch in chunks]
for o in out: print(len(o['text']), o['segs'][0], o['segs'][-1])
json.dump(out,open('chunks.json','w'),ensure_ascii=False,indent=1)
json.dump(SEG,open('segs.json','w'),ensure_ascii=False)
print(sum(len(o['text']) for o in out))
