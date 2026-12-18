import json
items=json.load(open('items.json'))
src=' · '.join('%s — %s'%(i['uz'],i['ref'].replace(',','')) for i in items[:-1])
desc="""O'n kishiga jannat tirikligidayoq bashorat qilingan. Yana bir sahobaning nomi esa Samarqand bilan bog'liq — kim ekanini bilasizmi? Bu videoda 30 sahoba: ismi arabcha yozuvi bilan, har biri haqida hadis raqami bilan bitta ma'lumot.

Bo'limlar:
0:00 Kirish
0:26 1–10: Jannat bashorati berilgan 10 sahoba
%s 11–20: Xadicha … Abdulloh ibn Umar
%s 21–30: Abdulloh ibn Mas'ud … Qusam ibn Abbos
%s Alloh ulardan rozi bo'lsin

Qaysi sahobaning hayoti sizga eng ibratli? Izohda yozing.

Manbalar:
O'n sahoba haqidagi hadis: Termiziy 3747, 3748.
%s.
Qusam ibn Abbos va Shohi Zinda: yuz.uz, Wikipedia (Qutham ibn Abbas).
Oyat: Tavba surasi, 9:100 (quran.com).
Hadis raqamlari va arabcha ismlar: sunnah.com bo'yicha. O'zbekcha jumlalar — hadislarning qisqa ma'nosi.

Matn ulamo ko'rigidan o'tishi tavsiya etiladi; xato bo'lsa izohda yozing.

Grafika va animatsiya — Taqqos. Hech qanday shaxs tasviri va musiqa ishlatilmagan.

Ovoz sun'iy intellekt (AI) yordamida yaratilgan.

#Sahobalar #islom #hadis #Samarqand #Taqqos"""
seg=json.load(open('timeline_long.json'))['seg']; mm=lambda k:'%d:%02d'%divmod(int(seg[k]['t0']),60)
desc=desc%(mm('ch2'),mm('ch3'),mm('outro1'),src)
assert not set('<>')&set(desc) and len(desc)<5000
print(desc,len(desc)); open('desc.txt','w').write(desc)
R='https://raw.githubusercontent.com/z7992266-sketch/AI_Video_Imperiya_New/fetch-media/fetch/out/'
title="Jannat bashorati berilgan 10 sahoba va yana 20 mashhur sahoba — ismlari va hadislar"
print(len(title))
base=dict(autoPublish=True,draft=False,descendants=[],hasNotReadNotes=False,mediaAltText=[],shortener=False)
L=dict(base,firstCommentText="Qaysi sahobaning hayoti sizga eng ibratli? Izohda yozing 🤍",media=[R+'taqqos_halqa_sahobalar_20261218.mp4'],videoThumbnailUrl=R+'taqqos_halqa_sahobalar_20261218_thumb.jpg',providers=[{'network':'youtube'}],publicationDate=dict(dateTime='2026-12-18T18:00:00',timezone='Asia/Tashkent'),text=desc,
 youtubeData=dict(title=title,type='video',privacy='public',tags=["sahobalar","10 sahoba","ashara mubashshara","islom","hadis","Taqqos","Qusam ibn Abbos","Shohi Zinda"],category='EDUCATION',madeForKids=False,isAiGeneratedContent=False))
cap="""O'n kishiga jannat tirikligidayoq bashorat qilingan 🤍 Ismlari — arabcha yozuvi va hadis raqami bilan.

To'liq video — YouTube: Taqqos_Uz

Manbalar: Termiziy 3747–3748; har bir sahoba uchun hadis raqami ekranda.
Matn ulamo ko'rigidan o'tishi tavsiya etiladi; xato bo'lsa izohda yozing.
Ovoz AI yordamida yaratilgan.

#sahobalar #islom #hadis #jannat #taqqos"""
I=dict(base,firstCommentText="",media=[R+'taqqos_halqa_sahobalar_reel_20261218.mp4'],providers=[{'network':'instagram'}],publicationDate=dict(dateTime='2026-12-18T20:30:00',timezone='Asia/Tashkent'),text=cap,instagramData=dict(type='REEL',showReelOnFeed=True,isAiGenerated=True))
json.dump(L,open('post_long.json','w'),ensure_ascii=False); json.dump(I,open('post_reel.json','w'),ensure_ascii=False)
