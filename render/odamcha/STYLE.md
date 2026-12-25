# Taqqos video style (owner approved 22 Dec 2026)

Long videos = mix of two looks, cut together:

1. **"Dada va o'g'il" dialogue scenes** — `hovli_dada_ogil.py` (owner: "zo'r chiqibdi").
   Uzbek courtyard (tandir, kazan with steam, so'ri with patterned cloth, wooden door, grapevine),
   ink outlines, warm beige palette. DADA: black do'ppi with white pattern, moustache, green shirt,
   points and talks (lip flap). O'G'IL: spiky black hair, grey hoodie + navy puffer vest, phone, asks "nega?".
   The son asks the viewer's question, the father explains with real facts. Two different voices.
   Reuse the same two characters in every video (consistency).

2. **"B variant" action scenes** — `variant_b_reference.py` + `odamcha.py` (owner: "B variant cho'tki").
   Fast cuts with white flash, camera pan underground gas -> surface, yellow TAXI with spinning wheels and
   speed lines, red stamp words slamming in with screen shake ("YOPIQ!", "KAM!", "QIMMAT!"),
   face punch-in on yellow sunburst with "NEGA?!", long queue tracking shot, number counters.

Rhythm: hook in B style (0-6 s) -> dialogue scene -> B-style illustration of the fact -> back to dialogue.
Visual change every 2-4 s; nothing static > 2.5 s. Bottom subtitle pill. Free: everything is drawn in code.

## 16:9 long kit (23 Dec 2026, first used for "Yoqilg'i" long)
`long_yoqilgi_20261223.py` = reusable 1920x1080 renderer: cached Dada/O'g'il sprites (talk/point/blink/mood),
4 ink locations (hovli, zapravka, taxi ichi with moving road, kapot), B-scenes (hook_station, nega sunburst, stamp,
counter, bars, check, priority, queue, regions, phone, thermo, mix, spark gauges, octane, knock, inspect, price,
sensor, ekonom, cost, month, future, chapter, endscreen), word-synced subtitle pill, chapter tag top-left.
Pipeline: `*_script.py` (lines) -> ElevenLabs per line (word timings come with generation) -> `*_build.py`
(PLAN per line: word index -> scene) -> renderer `--render 8` (2 procs, ~6 min for 10 min) -> `long_mix_audio.py`
(pad bed + pop/thump, -14 LUFS) -> newyear overlay. Voices: see Drive "Taqqos ovozlar".

## 3. "Akmal" uslubi (egasi 24-dek 2026 tasdiqladi: "zo'r bo'ladi")
Mo'ylovli dadaga qo'shimcha, videolar bir xil bo'lib qolmasligi uchun.
- Kod: `render/odamcha/akmal_tirbandlik.py` (draw_akmal, car_rear, traffic, ken, caption).
- Qahramon: AKMAL — yosh haydovchi/ishchi yigit, qora bomber kurtka, kulrang futbolka, qo'lida soat, mo'ylovsiz, yengil soqol izi. Har videoda bir xil ko'rinish.
- Ko'rinish: och pastel "komiks" ranglar, siyoh (INK) chiziqlar, shahar fonida sahnalar; haydovchi ko'zidan (POV) kadrlar; kamera sekin suzadi (Ken Burns); kadrlar oq chaqnash bilan almashadi; pastda sariq Anton yozuv-plashka.
- Mavzular: kundalik hayot va pul: tirbandlik, narxlar, ish, yo'l, Moskva/migrantlik, oilaviy byudjet.
- Navbat: long videolar navbatma-navbat — bir video "Dada va o'g'il" (+ B variant), keyingisi "Akmal". Shorts ham shunday almashib turadi.
- Qo'shimcha sahna (egasi 24-dek: 👍): `render/odamcha/shahar_tepadan.py` — shahar tepadan: tirband prospekt (stop-and-go, stop-chiroqlar), yon ko'cha, piyodalar va zebra, svetofor, tomlar soyasi bilan, kamera sekin uzoqlashadi. Akmal videolarida "establishing shot" sifatida va B variant ichida ham ishlatiladi.

## 4. Shorts formatlari (egasi 25-dek 2026: "chotkiy chiqibdi", "chotkiy qil")
- "3 SONIYADA TOP: QAYSI QIMMAT?" — `qaysi_qimmat_oyin.py` (seshanba, juma). Narxlar faqat 2 manbadan tekshirilgan, "taxminan" + sana.
- "QANDAY ISHLAYDI?" — `qanday_ishlaydi_radiator.py`, `qanday_ishlaydi_tandir.py` (chorshanba, shanba): kesma/tepadan reja, oqayotgan zarrachalar, karaoke subtitr (2–3 so'z, joriy so'z sariq ramkada), oxirida "TAQQOS — Qanday ishlaydi? Obuna bo'ling".

## 5. "Iqtisod: nega?" (Juma long, 25-dek 2026 dan; host AKMAL)
- `akmal_tik.py` — Akmal TIK turgan holda (to'liq bo'y): moods n/shock/happy/think/worry, arm down/point/shrug/watch/wave, gapirish (og'iz 4 bosqich), cache.
- `iqtisod_joylar.py` — 8 ta pastel joy + animatsiya: kitchen (stol/hisoblar, fg), bazaar, bank (pul sanash mashinasi), railway (poyezd + kran), cotton (dala + fabrika tutuni), factory (g'altaklar, konveyerda futbolkalar), oldcity (turistlar, samolyot), build (qurilish krani).
- `long_iqtisod_20261225.py` — renderer: host shotlar + B-sahnalar (hook_gold, five, gold_stacks, versus, flow, wallet, tourists, train, chain, pie, scale, rows, future, question, city, endscreen); belgi-plashka zoomdan keyin chiziladi.
- Pipeline: `_script.py` (har bob = bitta ElevenLabs take) -> `_build.py` (so'z indeksi bo'yicha PLAN, TTS so'zlari bo'lmasa STT + difflib) -> render (2 proc, ~6 daq/8 daq) -> `_mix.py` (pad + yengil whoosh/pop/thump, -14 LUFS) -> archa overlay bir passda (veryfast crf 26, < 95 MB).
- Ovoz: AKMAL = xYNr7ASOv9x4zO9QtMy8 (Drive "Taqqos ovozlar — AKMAL").
