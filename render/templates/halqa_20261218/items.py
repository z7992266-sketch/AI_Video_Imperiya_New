# 10 sahoba (Ashara mubashshara) + 20 mashhur sahoba. Arabic spelling = sunnah.com text (Bukhari/Tirmidhi dataset fawazahmed0/hadith-api),
# pausal form (last vowel dropped); Bilol: Wikipedia; Qusam: Bukhari 5966 + Wikipedia.
# (ar, ring label, uz, duo, fact (ﷺ is voiced "sollallohu alayhi vasallam"), ref on card, 2nd source)
import json
A, O, M = "roziyallohu anhu", "roziyallohu anho", "roziyallohu anhumo"
I = [
 ("أَبُو بَكْرٍ الصِّدِّيق","أَبُو بَكْر","Abu Bakr Siddiq",A,"Hijratda Rasululloh ﷺ bilan g'orda birga bo'lgan.","Buxoriy, 3653","Termiziy 3096; Buxoriy 4663"),
 ("عُمَرُ بْنُ الْخَطَّاب","عُمَر","Umar ibn Xattob",A,"Hadisda: «Shayton seni bir yo'lda ko'rsa, boshqa yo'lga buriladi», deyilgan.","Buxoriy, 3683","Buxoriy 3294"),
 ("عُثْمَانُ بْنُ عَفَّان","عُثْمَان","Usmon ibn Affon",A,"Qur'ondan nusxalar ko'chirtirib, turli o'lkalarga yuborgan.","Buxoriy, 4987","Termiziy 3104"),
 ("عَلِيُّ بْنُ أَبِي طَالِب","عَلِيّ","Ali ibn Abu Tolib",A,"Xaybar kuni Rasululloh ﷺ bayroqni unga berganlar.","Buxoriy, 4210","Buxoriy 2975"),
 ("طَلْحَةُ بْنُ عُبَيْدِ اللَّه","طَلْحَة","Talha ibn Ubaydulloh",A,"Uhudda Rasululloh ﷺ uchun qo'lini qalqon qilgan. O'sha qo'li shol bo'lib qolgan.","Buxoriy, 4063","Buxoriy 3724"),
 ("الزُّبَيْرُ بْنُ الْعَوَّام","الزُّبَيْر","Zubayr ibn Avvom",A,"Hadisda: «Har bir payg'ambarning havoriysi bor, mening havoriyim — Zubayr», deyilgan.","Buxoriy, 3719","Buxoriy 4113"),
 ("عَبْدُ الرَّحْمَنِ بْنُ عَوْف","ابْنُ عَوْف","Abdurrahmon ibn Avf",A,"Madinada unga yarim boylik taklif qilinganda: «Bozoringiz qayerda?» deb so'ragan.","Buxoriy, 3780","Buxoriy 2048"),
 ("سَعْدُ بْنُ أَبِي وَقَّاص","سَعْد","Sa'd ibn Abu Vaqqos",A,"Alloh yo'lida kamondan o'q otgan birinchi arab.","Buxoriy, 3728","Buxoriy 4326"),
 ("سَعِيدُ بْنُ زَيْد","سَعِيد","Said ibn Zayd",A,"Shu o'n kishi haqidagi hadisni rivoyat qilgan. O'ninchisi — uning o'zi.","Termiziy, 3748","sunnah.com: sahih (Darussalam)"),
 ("أَبُو عُبَيْدَةَ بْنُ الْجَرَّاح","أَبُو عُبَيْدَة","Abu Ubayda ibn Jarroh",A,"Hadisda «bu ummatning ishonchli kishisi» deb atalgan.","Buxoriy, 4380","Buxoriy 3744"),
 ("خَدِيجَةُ بِنْتُ خُوَيْلِد","خَدِيجَة","Xadicha bint Xuvaylid",O,"Jabroil alayhissalom orqali unga Alloh taolodan salom va jannatdagi uy xushxabari kelgan.","Buxoriy, 3820","Buxoriy 1792"),
 ("عَائِشَة","عَائِشَة","Oisha bint Abu Bakr",O,"Rasululloh ﷺ unga: «Bu Jabroil, senga salom aytmoqda», deganlar.","Buxoriy, 3768","Buxoriy 6253"),
 ("فَاطِمَة","فَاطِمَة","Fotima",O,"Rasululloh ﷺ qizlari Fotimaga: «Jannat ayollarining sayyidasi bo'lishga rozi emasmisan?» deganlar.","Buxoriy, 3624","Buxoriy 6285"),
 ("الْحَسَنُ بْنُ عَلِيّ","الْحَسَن","Hasan ibn Ali",M,"Rasululloh ﷺ uni yelkalarida ko'tarib: «Allohim, men uni yaxshi ko'raman, Sen ham yaxshi ko'r», deganlar.","Buxoriy, 3749","Termiziy 3783"),
 ("الْحُسَيْنُ بْنُ عَلِيّ","الْحُسَيْن","Husayn ibn Ali",M,"Hadisda: «Hasan va Husayn — jannat ahli yoshlarining sayyidlari», deyilgan.","Termiziy, 3768","Termiziy 3781"),
 ("بِلَالُ بْنُ رَبَاح","بِلَال","Bilol ibn Raboh",A,"Rasululloh ﷺ unga: «Jannatda oldimda kovushing tovushini eshitdim», deganlar.","Buxoriy, 1149","Termiziy 3689"),
 ("سَلْمَانُ الْفَارِسِيّ","سَلْمَان","Salmon Forsiy",A,"Qullikda o'ndan ortiq xo'jayin qo'lidan o'tganini o'zi aytgan.","Buxoriy, 3946",""),
 ("أَبُو هُرَيْرَة","أَبُو هُرَيْرَة","Abu Hurayra",A,"Eshitganlarini unutib qo'yishini aytganda, Rasululloh ﷺ unga yopinchig'ini yozdirganlar. Shundan keyin unutmagan.","Buxoriy, 119","Termiziy 3835"),
 ("عَبْدُ اللَّهِ بْنُ عَبَّاس","ابْنُ عَبَّاس","Abdulloh ibn Abbos",M,"Rasululloh ﷺ uni bag'rilariga bosib: «Allohim, unga Kitobni o'rgat», deb duo qilganlar.","Buxoriy, 75","Termiziy 3824"),
 ("عَبْدُ اللَّهِ بْنُ عُمَر","ابْنُ عُمَر","Abdulloh ibn Umar",M,"Hadisda: «Abdulloh qanday yaxshi odam, kechasi namoz o'qisa edi», deyilgan. Shundan keyin u kechasi oz uxlagan.","Buxoriy, 3739","Buxoriy 1122"),
 ("عَبْدُ اللَّهِ بْنُ مَسْعُود","ابْنُ مَسْعُود","Abdulloh ibn Mas'ud",A,"Rasululloh ﷺ uning Qur'on o'qishini tinglab, ko'zlariga yosh olganlar.","Buxoriy, 4582","Termiziy 3025"),
 ("أُبَيُّ بْنُ كَعْب","أُبَيّ","Ubay ibn Ka'b",A,"Rasululloh ﷺ: «Alloh menga senga Qur'on o'qib berishni buyurdi», deganlarida, u yig'lab yuborgan.","Buxoriy, 3809","Buxoriy 4961"),
 ("زَيْدُ بْنُ ثَابِت","زَيْد","Zayd ibn Sobit",A,"Abu Bakr davrida Qur'on sahifalarini jamlash unga topshirilgan.","Buxoriy, 4986","Termiziy 3103"),
 ("مُعَاذُ بْنُ جَبَل","مُعَاذ","Muoz ibn Jabal",A,"Rasululloh ﷺ uni Yamanga yuborib, odamlarni Islomga chaqirishni buyurganlar.","Buxoriy, 1395","Buxoriy 4347"),
 ("أَنَسُ بْنُ مَالِك","أَنَس","Anas ibn Molik",A,"Rasululloh ﷺ xizmatlarida o'n yil bo'lgan. «Menga biror marta uf demaganlar», degan.","Buxoriy, 6038","Termiziy 2015"),
 ("مُصْعَبُ بْنُ عُمَيْر","مُصْعَب","Mus'ab ibn Umayr",A,"Madinaga birinchi bo'lib hijrat qilganlardan. Odamlarga Qur'on o'rgatgan.","Buxoriy, 3925","Buxoriy 4941"),
 ("سَعْدُ بْنُ مُعَاذ","ابْنُ مُعَاذ","Sa'd ibn Muoz",A,"Hadisda: «Sa'd ibn Muozning vafotiga Arsh larzaga keldi», deyilgan.","Buxoriy, 3803","Termiziy 3848"),
 ("أَبُو أَيُّوبَ الأَنْصَارِيّ","أَبُو أَيُّوب","Abu Ayyub Ansoriy",A,"Rasululloh ﷺ Madinaga kelganlarida, uning hovlisiga tushganlar.","Buxoriy, 3932","Buxoriy 428"),
 ("خَالِدُ بْنُ الْوَلِيد","خَالِد","Xolid ibn Valid",A,"Hadisda «Allohning qilichlaridan biri» deb atalgan.","Buxoriy, 3757","Buxoriy 4262"),
 ("قُثَمُ بْنُ الْعَبَّاس","قُثَم","Qusam ibn Abbos",M,"Rasululloh ﷺ bilan amakivachcha. Samarqanddagi Shohi Zinda majmuasi uning nomi bilan bog'liq.","Tarixiy manbalar","yuz.uz; Wikipedia"),
]
items = [dict(n=n, ar=a, lab=l, uz=u, duo=d, m=m, ref=r, src2=s) for n,(a,l,u,d,m,r,s) in enumerate(I,1)]
json.dump(items, open('items.json','w'), ensure_ascii=False, indent=0); print(len(items))
