# 25 prophets named in the Qur'an. Arabic = verbatim from en.wikipedia.org/wiki/Prophets_and_messengers_in_Islam (table).
# Display forms: dagger-alef / small-waw (Uthmani marks) dropped for Musa, Yahya, Iso, Dovud (standard dictionary spelling) — Amiri+raqm rendered them as stray glyphs.
# Each fact checked against Sahih International (legacy.quran.com / corpus.quran.com) + 2nd source (almuslimplus guide / Wikipedia).
import json
I = [
 ("آدَم","Odam","Birinchi inson. Alloh unga barcha narsalarning ismlarini o'rgatdi.","Baqara","2:31","Baqara surasi, o'ttiz birinchi oyat"),
 ("إِدْرِيس","Idris","Rostgo'y payg'ambar edi. Alloh uni yuksak martabaga ko'tardi.","Maryam","19:56–57","Maryam surasi, ellik oltinchi va ellik yettinchi oyatlar"),
 ("نُوح","Nuh","O'z qavmi orasida ming yildan ellik yil kam — to'qqiz yuz ellik yil turdi.","Ankabut","29:14","Ankabut surasi, o'n to'rtinchi oyat"),
 ("هُود","Hud","Od qavmiga yuborildi va ularni yolg'iz Allohga ibodat qilishga chaqirdi.","A'rof","7:65","A'rof surasi, oltmish beshinchi oyat"),
 ("صَالِح","Solih","Samud qavmiga yuborildi. Ularga Allohning tuyasi mo'jiza bo'ldi.","A'rof","7:73","A'rof surasi, yetmish uchinchi oyat"),
 ("إِبْرَاهِيم","Ibrohim","O'g'li Ismoil bilan birga Ka'baning poydevorini ko'tardi.","Baqara","2:127","Baqara surasi, bir yuz yigirma yettinchi oyat"),
 ("لُوط","Lut","Alloh uni va oilasini qutqardi, faqat xotini qutulmadi.","A'rof","7:83","A'rof surasi, sakson uchinchi oyat"),
 ("إِسْمَاعِيل","Ismoil","Va'dasiga sodiq edi. U rasul va payg'ambar edi.","Maryam","19:54","Maryam surasi, ellik to'rtinchi oyat"),
 ("إِسْحَاق","Ishoq","Ibrohimga solihlardan bo'lgan payg'ambar — Ishoq bilan xushxabar berildi.","Soffot","37:112","Soffot surasi, bir yuz o'n ikkinchi oyat"),
 ("يَعْقُوب","Ya'qub","O'lim oldidan o'g'illaridan so'radi: «Mendan keyin nimaga ibodat qilasizlar?»","Baqara","2:133","Baqara surasi, bir yuz o'ttiz uchinchi oyat"),
 ("يُوسُف","Yusuf","Uning qissasi Qur'onda «eng go'zal qissa» deb ataladi.","Yusuf","12:3","Yusuf surasi, uchinchi oyat"),
 ("أَيُّوب","Ayyub","Alloh u haqida: «Biz uni sabrli topdik» dedi.","Sod","38:44","Sod surasi, qirq to'rtinchi oyat"),
 ("شُعَيْب","Shuayb","Madyan ahliga yuborildi va o'lchov-tarozini to'liq qilishga chaqirdi.","A'rof","7:85","A'rof surasi, sakson beshinchi oyat"),
 ("مُوسَى","Muso","Alloh u bilan bevosita so'zlashdi.","Niso","4:164","Niso surasi, bir yuz oltmish to'rtinchi oyat"),
 ("هَارُون","Horun","Muso: «Birodarim Horun mendan fasohatliroq», deb uni yordamchi qilib so'radi.","Qasas","28:34","Qasas surasi, o'ttiz to'rtinchi oyat"),
 ("ذُو ٱلْكِفْل","Zulkifl","Ismoil va Idris bilan birga sabr qiluvchilardan deb zikr qilingan.","Anbiyo","21:85","Anbiyo surasi, sakson beshinchi oyat"),
 ("دَاوُد","Dovud","Alloh unga Zaburni berdi.","Niso","4:163","Niso surasi, bir yuz oltmish uchinchi oyat"),
 ("سُلَيْمَان","Sulaymon","Dovudga merosxo'r bo'ldi. Unga qushlar tili o'rgatildi.","Naml","27:16","Naml surasi, o'n oltinchi oyat"),
 ("إِلْيَاس","Ilyos","Qur'onda: «Albatta, Ilyos rasullardan edi», deyiladi.","Soffot","37:123","Soffot surasi, bir yuz yigirma uchinchi oyat"),
 ("الْيَسَع","Alyasa'","Ismoil va Zulkifl bilan birga eng yaxshilardan deb zikr qilingan.","Sod","38:48","Sod surasi, qirq sakkizinchi oyat"),
 ("يُونُس","Yunus","Baliq qornidagi zulmatlarda Allohga duo qildi.","Anbiyo","21:87","Anbiyo surasi, sakson yettinchi oyat"),
 ("زَكَرِيَّا","Zakariyo","Qarigan chog'ida farzand so'rab, Robbiga yashirincha duo qildi.","Maryam","19:3–4","Maryam surasi, uchinchi va to'rtinchi oyatlar"),
 ("يَحْيَى","Yahyo","Bu ism undan oldin hech kimga qo'yilmagan edi.","Maryam","19:7","Maryam surasi, yettinchi oyat"),
 ("عِيسَى","Iyso","Beshikdayoq gapirib: «Men Allohning bandasiman», dedi.","Maryam","19:29–30","Maryam surasi, yigirma to'qqizinchi va o'ttizinchi oyatlar"),
 ("مُحَمَّد","Muhammad","Allohning Rasuli va payg'ambarlarning oxirgisi.","Ahzob","33:40","Ahzob surasi, qirqinchi oyat"),
]
items = []
for n, (ar, uz, m, sura, ref, say) in enumerate(I, 1):
    items.append(dict(n=n, ar=ar, uz=uz, m=m, ref="%s surasi, %s" % (sura, ref), say=say))
json.dump(items, open('items.json', 'w'), ensure_ascii=False, indent=0)
print(len(items))
