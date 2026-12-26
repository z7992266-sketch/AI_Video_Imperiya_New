# Taqqos LONG (Sat 26.12.2026) — "O'zbekiston va Qozog'iston 8 ta raqamda". Host: AKMAL (first person), one voice.
# (act, text). Each act = one ElevenLabs take (SEG order); scenes are planned per line in _build.py.
L = [
("hook", "[surprised] Qozog'iston bizdan olti baravar katta. Lekin odami ikki baravar kam. Nega?"),
("hook", "Va yana bir sir: bir qozoq yigiti o'rtacha qariyb ming dollar maosh oladi, o'zbek yigiti esa olti yuz dollar atrofida. Nega bunday?"),
("hook", "Men Akmalman. Qo'shnimiz haqida sakkizta raqamni yig'dim va har birini ikki manbadan tekshirdim."),
("hook", "Bugun yer, odam, bolalar, neft, pul, maosh va qo'shnichilikni taqqoslaymiz. Eng qizig'i oxirida: o'n yildan keyin bu raqamlar qanday o'zgarishi mumkin. Ketdik."),
# 1 yer
("yer", "Birinchi raqam — yer."),
("yer", "Qozog'iston maydoni ikki million yetti yuz yigirma to'rt ming kvadrat kilometr. Bu dunyoda to'qqizinchi o'rin! Dengizga chiqmaydigan davlatlar orasida esa eng kattasi."),
("yer", "O'zbekiston maydoni qariyb to'rt yuz qirq to'qqiz ming kvadrat kilometr."),
("yer", "[curious] Endi tasavvur qiling: O'zbekiston xaritasini qirqib olib, Qozog'iston ustiga qo'yamiz. Bir, ikki, uch, to'rt, besh, olti! Olti marta sig'adi."),
("yer", "Demak, yer bo'yicha qo'shnimiz ancha oldinda. Lekin ikkinchi raqam hammasini teskari qiladi."),
# 2 odam
("odam", "Ikkinchi raqam — odam."),
("odam", "Ikki ming yigirma oltinchi yil birinchi oktabr holatiga O'zbekiston aholisi o'ttiz to'qqiz million besh yuz mingdan oshdi."),
("odam", "Qozog'istonda esa birinchi noyabr holatiga yigirma million olti yuz ming kishi yashaydi."),
("odam", "Ya'ni bizda odam qariyb ikki baravar ko'p! Yer olti baravar kam, odam ikki baravar ko'p."),
("odam", "Hisoblab ko'rdim: O'zbekistonda har bir kvadrat kilometrga sakson sakkiz kishi to'g'ri keladi. Qozog'istonda esa atigi yetti-sakkiz kishi."),
("odam", "[curious] Nega bunday? Qozog'iston yerining katta qismi keng dasht va chala cho'l. Shimolida qish juda qattiq keladi. Shaharlar bir-biridan yuzlab kilometr uzoqda."),
("odam", "O'zbekistonda esa odamlar asrlar davomida daryo bo'yidagi vohalarda, Farg'ona vodiysida, Toshkent, Samarqand atrofida zich yashagan. Suv bor joyda odam bor."),
("odam", "Lekin bizda odam ko'pligining yana bir sababi bor. Uni uchinchi raqam ko'rsatadi."),
# 3 bolalar
("bola", "Uchinchi raqam — bolalar."),
("bola", "Ikki ming yigirma beshinchi yilda O'zbekistonda sakkiz yuz yetmish to'qqiz ming olti yuz chaqaloq tug'ildi."),
("bola", "Qozog'istonda esa qariyb uch yuz o'ttiz besh ming."),
("bola", "[surprised] Kuniga hisoblasak: bizda har kuni qariyb ikki ming to'rt yuz bola tug'iladi. Qo'shnida to'qqiz yuzdan sal ko'proq."),
("bola", "Ya'ni har bir qozoq chaqalog'iga ikki yarimdan ko'proq o'zbek chaqalog'i to'g'ri keladi."),
("bola", "Lekin bir narsani halol aytish kerak: ikkala davlatda ham tug'ilish so'nggi yillarda kamaymoqda. O'zbekistonda ikki ming yigirma beshinchi yilda besh foizga yaqin kamaydi."),
("bola", "Bolalar ko'p — bu kelajakda ishchi qo'l ko'p degani. Lekin maktab, shifoxona va ish o'rni ham ko'p kerak bo'ladi."),
("bola", "Endi pulga o'tamiz. Qo'shnimizning eng katta boyligi yer ostida."),
# 4 neft
("neft", "To'rtinchi raqam — neft."),
("neft", "Ikki ming yigirma beshinchi yilda Qozog'iston sakson olti million yetti yuz ming tonna xom neft qazib oldi. Gaz kondensati bilan birga qariyb yuz million tonna."),
("neft", "O'zbekistonda esa xom neft olti yuz ellik olti ming tonna atrofida bo'ldi."),
("neft", "[surprised] Farq yuz o'ttiz baravardan ham ko'p! Qozog'iston bir yilda qazigan neftni O'zbekiston yuz o'ttiz yildan ko'proq vaqtda qazir edi."),
("neft", "O'zbekistonning boyligi boshqa joyda: tabiiy gaz, oltin, mis, paxta va mehnatkash odamlar. Lekin neft dunyoda eng ko'p pul keltiradigan mahsulotlardan biri."),
("neft", "Va aynan shu neft keyingi raqamga kuchli ta'sir qiladi."),
# 5 pul
("pul", "Beshinchi raqam — butun iqtisodiyot hajmi, ya'ni yalpi ichki mahsulot."),
("pul", "Ikki ming yigirma beshinchi yilda Qozog'iston iqtisodiyoti uch yuz olti milliard dollar bo'ldi."),
("pul", "O'zbekistonniki esa yaqinda qayta hisoblandi va bir yuz oltmish to'qqiz milliard dollarga yetdi."),
("pul", "Ya'ni qo'shni iqtisodiyoti biznikidan qariyb ikki baravar, aniqrog'i bir butun o'ndan sakkiz baravar katta."),
("pul", "Endi oltinchi raqam. Bu pulni har bir odamga bo'lib chiqamiz."),
("pul", "Qozog'istonda bir kishiga qariyb o'n besh ming dollar to'g'ri keladi. O'zbekistonda esa to'rt ming uch yuz yetmish uch dollar."),
("pul", "[curious] Uch yarim baravarga yaqin farq! Nega? Javob oddiy: pul ko'p, odam kam. Qozog'iston pirogi katta, uni bo'ladigan odam esa ikki baravar kam."),
("pul", "Lekin bu raqam cho'ntagimizdagi pul emas. Odamlar qo'liga aslida qancha tegadi? Buni yettinchi raqam ko'rsatadi."),
# 6 maosh
("maosh", "Yettinchi raqam — oylik maosh."),
("maosh", "Ikki ming yigirma oltinchi yilning uchinchi choragida Qozog'istonda o'rtacha oylik to'rt yuz oltmish uch ming sakkiz yuz o'ttiz to'rt tenge bo'ldi. Bu qariyb ming dollar."),
("maosh", "O'zbekistonda shu yilning to'qqiz oyida o'rtacha oylik yetti million ikki yuz yetmish ming so'm bo'ldi. Bu taxminan olti yuz dollar."),
("maosh", "Lekin o'rtacha raqamni katta maoshlar yuqoriga tortadi. Shuning uchun men medianani ham ko'rdim. Mediana — bu o'rtadagi odamning maoshi."),
("maosh", "Qozog'istonda mediana qariyb yetti yuz o'ttiz dollar. O'zbekistonda esa taxminan uch yuz qirq besh dollar."),
("maosh", "Yana bir muhim narsa: narxlar ham har xil. Uy-joy, kommunal xizmat, oziq-ovqat narxlari farq qiladi. Shuning uchun dollardagi maosh hamma narsani aytmaydi."),
("maosh", "Lekin bir narsa aniq: ikkala davlatda ham maosh har yili o'syapti. O'zbekistonda bir yilda o'n sakkiz foizga oshdi."),
("maosh", "Va endi oxirgi, sakkizinchi raqam. U ikki qo'shnini bir-biriga bog'laydi."),
# 7 savdo
("savdo", "Sakkizinchi raqam — qo'shnichilik, ya'ni o'zaro savdo."),
("savdo", "Ikki ming yigirma beshinchi yilda O'zbekiston va Qozog'iston o'rtasidagi savdo qariyb besh milliard dollarga yetdi."),
("savdo", "Har kuni chegaradan yuzlab yuk mashinalari, poyezdlar o'tadi: un, bug'doy, meva, sabzavot, qurilish mollari, mashinalar."),
("savdo", "Ikki davlat bu raqamni o'n milliard dollarga yetkazishni maqsad qilgan. Ya'ni ikki baravar!"),
("savdo", "Mana, sakkiz raqam tayyor. Endi hammasini bitta jadvalda ko'ramiz."),
# final
("final", "Yer — Qozog'iston olti baravar katta. Odam — O'zbekistonda ikki baravar ko'p. Bolalar — bizda ikki yarim baravar ko'p."),
("final", "Neft — qo'shnida yuz o'ttiz baravar ko'p. Iqtisodiyot — bir butun o'ndan sakkiz baravar katta. Bir kishiga to'g'ri keladigan pul — uch yarim baravarga yaqin ko'p."),
("final", "O'rtacha maosh — qozoq qo'shnimizda qariyb ming dollar, bizda olti yuz. Savdo esa ikkovimizni bog'lab turibdi: besh milliard dollar."),
("final", "[curious] Xo'sh, o'n yildan keyin nima bo'ladi?"),
("final", "Aniq raqamni hech kim bilmaydi. Lekin yo'nalish ko'rinib turibdi. O'zbekistonda yosh odam ko'p va iqtisodiyot har yili tez o'syapti. O'tgan yili yetti foizdan ko'proq o'sdi."),
("final", "Qozog'iston esa neft boyligiga ega, lekin neft narxi dunyo bozoriga bog'liq: bir yil qimmat, bir yil arzon."),
("final", "Ehtimol, o'n yildan keyin asosiy savol \"kim boy\" emas, balki \"kim o'z odamlariga ko'proq ish va bilim bera oladi\" bo'ladi."),
("final", "[warm] Endi siz ayting: qaysi raqam sizni eng ko'p hayron qoldirdi? Qozog'istonda bo'lganmisiz yoki u yerda ishlaganmisiz? Izohda yozing."),
("outro", "[warm] Agar video foydali bo'lsa, do'stingizga ham yuboring. Kanalda O'zbekiston va Turkiya videosi ham bor, uni ham ko'ring. Men Akmal edim, ko'rishguncha!"),
]
SEG = ["hook", "yer", "odam", "bola", "neft", "pul", "maosh", "savdo", "final", "outro"]


def seg_text(act):
    return " ".join(t for a, t in L if a == act)


if __name__ == "__main__":
    tot = 0
    for a in SEG:
        s = seg_text(a); tot += len(s)
        print(a, len(s), len(s.split()))
    print("total chars", tot, "lines", len(L))
