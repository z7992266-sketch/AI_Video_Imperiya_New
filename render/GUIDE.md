> **SO'Z TAQIG'I (owner, 01.12.2026): Taqqos'da hech qachon "raund", "round", "jang" so'zlari ishlatilmaydi — ovozda, yozuvda, sarlavhada, tavsifda ham. Kategoriyalar o'z nomi bilan aytiladi.**
> **TAQQOS JADVALI (owner tasdiqladi, 02.12.2026 — vidIQ + Metricool ma'lumoti asosida):** Tomoshabin eng faol: 16:00 (cho'qqi), keyin 10:00 va 14–15; 11:00 da pasayish; shanba-yakshanba ~2 baravar kam. YouTube Taqqos slotlari: **16:00 — "Kim kuchli?" (davlat/shahar, asosiy, har kuni)**; **18:00 — long (Du/Ch/Ju)**; **20:00–21:00 — faqat o'sha kungi dolzarb futbol natijasi** (Superliga/terma; 29k–54k olgan). **12:00 teaser Shorts, "5 ta fakt" va Sog'liq Shorts YouTube'ga QO'YILMAYDI** (20–250 ko'rish). Sog'liq "30 kun" faqat Instagram @b2bsas_premium (brand 7697106) da davom etadi — Facebook'da yaxshi ishlayapti. Bir kunda YouTube'da ≤ 3 Shorts.
> **MAJBURIY AVTO-TEKSHIRUV (01.12.2026, ep30 "Toshkent vs Istanbul" shu sabab to'xtab qolgan):** postni rejalashtirishdan OLDIN (1) ovoz transkriptida (creative_transcribe_audio) va (2) render skriptidagi barcha ekrandagi matnlarda (`grep -i "raund\|round\|jang"`) bu so'zlar 0 ta bo'lishi shart. Ekrandagi belgi: "1 / 5" (tools/taqqos/*.py shablonlari 01.12 da tuzatildi — eski "N-RAUND" ni qaytarmang). Topilsa — yangi ElevenLabs ovoz + qayta render, keyin post.
> **NAZORAT = TUZATISH, TO'XTATISH EMAS (owner, 01.12.2026: "to'xtamasin endi"):** QA xato topsa, postni draft qilib tashlab ketmang. Vaqt yetsa — o'zingiz tuzating (ovoz/yozuv/render), qayta tekshiring va o'z vaqtida (yoki +60 daqiqagacha) chiqaring. Faqat tuzatib bo'lmaydigan xatoda (fakt noaniq, huquqiy xavf) draft qoldiring VA darhol egasiga Telegram'da: nima, nega, qachon tuzatiladi. Draft holatida jim qolgan post — bu xato.

> **HOOK 2.0 — DEKABR MONETIZATSIYA (owner, 01.12.2026: "longda va shortsda hookni kuchaytir, dekabr ichida monetizatsiyaga chiqishimiz kerak"). WINS over every older hook rule. Goal: 3 000 watch-hours on LONG videos (now ~900) → retention is everything.**
> SHORTS (0–2 s decides everything):
> - Frame 1 = the answer is hidden but the stakes are visible: both sides / the big number / the shocking image already on screen, moving. Max 5 words of on-screen text, ≥ 90 px, center-top safe area.
> - First spoken words start at 0.0–0.3 s (no silence, no music intro). ≤ 7 words. Use a proven pattern from our own top Shorts ("O'zbekiston vs Rossiya: kim kuchli?" 301k, "Xitoy" 104k, "Hindiston" 100k): VERSUS + QUESTION, or a NUMBER that contradicts belief ("Samsung ko'proq sotadi, pulni esa Ayfon oladi"), or a DIRECT challenge ("99% odam xato javob beradi").
> - Never start with: salom, bugun, keling, siz bilasizmi?, kanal nomi, logo, "1-qism".
> - Pattern interrupt every 1.5–2.5 s (cut, zoom, counter, colour flash). Close the open question only in the last 3 s; the last frame loops into frame 1.
> - Title ≤ 50 chars before hashtags, same promise as the hook, curiosity gap, no clickbait lies.
> LONG (first 30 s decide the watch-hours):
> - 0–5 s: cold open = the single most shocking number/image of the whole video + a question. No intro, no logo, no "assalomu alaykum, kanalimizga xush kelibsiz".
> - 5–30 s: three promises ("…qanday kengaygani, kim to'lagani va eng hayratlanarlisi — oxirida") + why it matters to an Uzbek viewer. Viewer must know in 30 s exactly what they get.
> - Every 60–90 s an open loop ("lekin bundan ham kattarog'i bor…"), every chapter ends on a mini-cliffhanger; the promised payoff only in the last 15 %.
> - Length 10–14 min (more watch-hours) but cut every sentence that adds nothing; no slow pans > 6 s without new info.
> - Last 20 s: end screen pointing to the NEXT long ("Endi Madina haqidagi videoni ko'ring") — never "videoni tugatdik".
> - Thumbnail: 1 big number or 2 contrasting objects, ≤ 3 words, high contrast, readable at 160 px; title + thumbnail + first sentence = the same promise.
> SELF-CHECK before posting (write it in the Telegram report): "Hook: <first line> | 0-s frame: <what is visible> | promise kept at: <mm:ss>". If any item is missing, rewrite before rendering.

> **VAQTINCHALIK BEPUL OVOZ (owner, 29.11.2026: "elevendan kredit sotib olgunimizcha bo'ladi shu ovoz; iPhone emas Ayfon") — overrides the DIKTOR OVOZI rule ONLY while ElevenLabs credits are not enough for the job:** check account_get_usage first. If credits ≥ what the script needs → ElevenLabs 269BA7xEbcFPbGfqUFwe as always. If NOT → use the free Edge voice via template render/uz_tts.py: voice "uz-UZ-SardorNeural", rate "+10%", pitch "+0Hz" (job example render/jobs/ovoz_sinov_2b_sardor_tez.json; push the job to branch render, the Z7 Render workflow writes render/out/<name>_voice.mp3 + _segs.json with word timings). Never Madina, never mix two voices in one video.
> FOREIGN WORDS IN EVERY UZBEK VOICE SCRIPT (both voices): write brands/names the way Uzbeks say them, in Uzbek Latin — "Ayfon" (not iPhone), "Samsung", "Koka-Kola", "Pepsi", "Makdonalds", "Nayk", "Adidas", "Telegram", "Vatsap", "Tesla", "Ilon Mask", "Jeff Bezos", "Pyatyorochka", "Perekryostok", "Korzinka". Word-by-word captions follow the voice script. Titles/description/hashtags may keep the original spelling (iPhone) for search.

> **TAQQOS SIFAT NAZORATI + HOOK (owner, 27.11.2026: "qattiq kontrol qil, har bir detaligacha, hook kuchaytirilsin, dekabr ichida monetizatsiyaga chiqishimiz kerak") — WINS for every Taqqos Short and long:**
> HOOK (0–3 s Shorts / 0–8 s long): frame 1 already moving + big text; NO greeting, NO channel intro, NO logo. First spoken line ≤ 8 words and contains the single most surprising number/contrast or an open question ("Makkaga bir yilda qancha odam boradi? Javob sizni hayron qoldiradi"). Write 3 hook variants, score each 1–10 (surprise, clarity, curiosity gap), use the best; if best < 8, rewrite. Title + thumbnail repeat the SAME promise as the hook. Promise a payoff ("eng hayratlanarlisi oxirida") and really deliver it.
> RETENTION: Shorts — a visual change every 2–3 s, no static frame > 3 s, last frame loops into first. Long — new visual every 20–30 s, an open loop before every chapter ("lekin bundan ham kattarog'i bor…"), no intro longer than 8 s.
> HARD QA (any fail → fix and re-check, max 2 cycles; still failing → do not post, report the exact problem):
> 1) every number on screen = number in voice = number in description = source (≥2 sources, year stated); 2) Uzbek Latin spelling checked word by word (o', g', sh, ch; consistent apostrophe), no Russian/English leftovers; 3) captions in sync (≤ 0.15 s) and never cover a key graphic; 4) Shorts safe area: nothing important in top 220 px, bottom 380 px, right 140 px; 5) no cut-off, overlapping or tiny text (min 48 px on 1080x1920, 40 px on 1920x1080); 6) no black/frozen frames, no silence > 0.6 s at start, audio ≈ -14 LUFS, peak ≤ -1 dB, voice clear over music; 7) only the ElevenLabs voice 269BA7xEbcFPbGfqUFwe; 8) image credits and "Manbalar:" in the description; 9) thumbnail readable at 160 px width; 10) LOOK at ≥ 8 frames (Shorts) / ≥ 20 frames (long) yourself before posting.
> In the Telegram report add one line: "QA: 10/10 ✅, hook: <first line>".

> **TAQQOS LONG = ARALASH MAVZU (owner, 27.11.2026: "long faqat futbolga o'tib ketmasin, kuchliroq odam tortadigan narsa ham — Makka, Madina, Masjid al-Aqso…") — WINS over "TAQQOS = FUTBOL" for LONG videos only (Shorts stay as before).** Take topics from render/prompts/taqqos_long.md queue: at most 1 football long in every 3; the rest = sacred places & Islamic heritage, Uzbek history/scholars, big country/city comparisons. Sacred-places rules there are mandatory.

> **FETCH-MEDIA SAFETY (26.11.2026):** a B2B story commit on 26 Nov deleted 329 files on branch fetch-media incl. .github/workflows/fetch.yml (restored). On fetch-media NEVER use `git add -A`, `git rm -r`, `git commit -a` or orphan/sparse commits — add ONLY your own new files by explicit path. Never delete .github/, fetch/urls.txt, fetch/README.md or yt/.

> **PAUSED CHANNELS (owner, 26.11.2026 — tejash rejimi):** CineMatrix, GLITCHVERSE (Shorts + long), OUJ_Official EN, Exclusive Vibe are PAUSED (their scheduled tasks are disabled). Do NOT produce, re-fire or report them as "missing". Only Taqqos (YouTube) + Instagram @b2bsas_premium (B2B portfolio + Taqqos Reels) are active. B2B portfolio: reuse already-published CineMatrix/older videos — no new CineMatrix production. The owner will say when to resume.

> **DIKTOR OVOZI QOIDASI (25.11.2026):** Barcha o'zbekcha ovozli videolar faqat ElevenLabs 269BA7xEbcFPbGfqUFwe ovozida. Edge TTS yoki boshqa ovoz ishlatilmaydi. Kredit yetmasa — video kutadi, egasiga xabar beriladi.

# Z7 Render — guide for the daily channel tasks

> **YOUTUBE TEXT RULE (23 Nov 2026 — an OUJ Short failed with "invalid video description"):** never put the characters
> `<` or `>` in a YouTube title, description or tags (YouTube rejects them). Write "is bigger than", "vs", "→" instead.

> **YANGI YIL KAYFIYATI (owner, 22 Nov 2026: "yangi yil ruhi bo'lsin, ertadan videolarda chekkasiga animatsiyali archa qo'y")
> — from 23 Nov 2026 to 7 Jan 2027, WINS for every Short and long video of Taqqos, CineMatrix (Uzbek/Russian/English days),
> OUJ, GLITCHVERSE and Sog'liq:** as the LAST step after QA, run
> `bash render/templates/newyear_overlay.sh final.mp4 final_ny.mp4 [top-right|top-left|bottom-left]` and post final_ny.mp4.
> It adds our own animated tree (twinkling lights, pulsing star, light snow; render/assets/newyear/archa_overlay.mov,
> preview sample.png) in a corner, 170 px wide on vertical / 150 px on 16:9, below the platform top UI. Pick the corner that
> covers NO text, score, timer, face or key graphic (default top-right; Sog'liq timer and Taqqos scoreboards are top-right →
> use top-left there). Check 2 frames after the overlay. NOT on: CineMatrix Arabic-language days, Exclusive Vibe hour videos,
> B2B portfolio reels (they already contain it from CineMatrix), anything about tragedy/war/disasters/memorial days.
> No whoosh. Optional: one line "Yangi yil muborak bo'lsin! 🎄" / "С наступающим! 🎄" in the description from 20 Dec.

> **TAQQOS = FUTBOL (owner, 21 Nov 2026: "eski usulimizni futbolga o'zgartir") — WINS over the topic lists in every
> render/prompts/taqqos_*.md and every Taqqos task prompt. Keep each format's look, motion, voice, timing and posting slot;
> only the SUBJECT becomes football:** "Kim kuchli?" → player vs player / club vs club / national team vs national team in
> numbers (goals, assists, trophies, Ballon d'Or, transfer fees, attendance); "Xarita" → football maps (where World Cup /
> Ballon d'Or winners come from, biggest stadiums per country, where Uzbekistan's players play); "Grafik" → self-drawing
> stat charts (goals per season, transfer record over time, World Cup goals per tournament); "5 ta fakt" → 5 surprising
> football facts; "Tarix" → football history stories; Taqqos long → 8–12 min football rankings / history ("Futbol tarixidagi
> 10 ta eng …").
> FOCUS (owner 21 Nov): mostly O'ZBEKISTON — terma jamoa (Jahon chempionati 2026, Osiyo kubogi, o'yinchilar), Superliga
> klublari, ESPECIALLY Farg'ona vodiysi jamoalari: Navbahor (Namangan), Andijon, Neftchi (Farg'ona) — plus Pakhtakor,
> Nasaf, Paxtakor derbilari, o'zbek futbolchilari xorijda. World stars (Messi/Ronaldo…) at most 1 in 4 videos.
> NEWS FORMAT "SUPERLIGA: N-TUR YAKUNLARI" (owner 21 Nov: "kechagi Navbahor–Neftchi o'yini, Paxtakor o'yini, Nasaf jadvalda
> tushib ketdi — shunaqa qiziq faktlar"): after each Superliga round (or a big terma jamoa match) a 40–55 s Short — scores as
> a scoreboard, 1–2 key moments in words (goals, red cards, comebacks), animated table showing who moved up/down (arrows),
> one surprising number. Results/table from ≥2 Uzbek sports sites (aniq.uz, zamin.uz, tribuna.uz, kun.uz, daryo.uz, pfl.uz)
> checked on the day; never guess a score. No match video — our own scoreboard/table graphics only.
> SIMULATION ELEMENT "KIM OXIRGI QOLADI?" (owner 21 Nov liked a flag-ball arena Short): our own physics template
> render/templates/ball_arena.py (config example ball_arena_example.json) — team/country balls with strings in a circle, last one
> standing wins. Use as a standalone 30–40 s Short at most 1–2× a week, or a 5–8 s hook/transition inside other videos.
> Always show "Tasodifiy fizik simulyatsiya — haqiqiy natija emas". Team balls = short name + colour only (no logos).
> Club facts (founded year, titles, stadium capacity, top scorers) need ≥2 sources (PFL.uz / club site / Wikipedia / Transfermarkt). Sog'liq "30 kun" series stays health (unchanged).
> RULES: stats from ≥2 sources with the date ("2026-yil noyabr holatiga"); never match footage, TV broadcast clips, club /
> league / FIFA logos or kits with crests, never AI-generated real players. Visuals = our own graphics (generic numbered
> shirts in team colours, bars, counters, pitch, trophies, maps) + optional Wikimedia Commons CC photos of players with
> credit. No betting or bookmaker mentions. No "raund"/"jang" in long videos. Neutral and respectful to every player/club.
> Example done 21 Nov: Messi vs Ronaldo (render template scratch: fut/make.py style — two shirts, scoreboard, category bars).

> **ELEVENLABS CONNECTOR (20 Nov 2026) — WINS over any "use ElevenLabs-ee62b10f only" line in your task prompt:**
> the "ElevenLabs-ee62b10f" connector is often disconnected. If its tools are missing or error, use the other connector
> named **"ElevenLabs"** — it is now signed in to the SAME paid B2BSAS account, so the same voice_ids work
> (269BA7xEbcFPbGfqUFwe, cZs7lwgnHDDa1vRHHGT1, TUQNWEvVPBLzMBSVDPUA, EaGhLW8G52a4yYz9ESds …). Never skip a video because of this.

> **SIMPLE-LANGUAGE RULE (owner, 19 Nov 2026) — ONLY CineMatrix and GLITCHVERSE (NOT Taqqos, Sog'liq, OUJ, B2B):**
> plain everyday language that anyone understands at first listen — like an adult telling a friend, NOT childish
> (no baby talk, no cartoon tone, no "bolajonlar"). Short sentences (≤ 10–12 words), one idea per sentence, common words
> instead of bookish ones, round numbers, an occasional question to the viewer. No slang insults. Facts stay exact and sourced.

> **TELEGRAM DELIVERY (19 Nov 2026) — WINS over EVERY Telegram instruction in your task prompt or in render/prompts/*:**
> the n8n relay (`mia-z7.app.n8n.cloud/.../z7-telegram-send`, n8n execute_workflow) is DEAD — never use it, never use AnythingMCP.
> Send with Supabase MCP `execute_sql` on project `vtsurdinopzycwsfzsuk`, one message per call:
> `select public.z7_tg('<chat_id>','message','<html text>');` — video: `select public.z7_tg('<chat_id>','video',null,'<https mp4 ≤20 MB>','<html caption>');`
> (photo: kind 'photo'). It returns a request id; after ~3 s check `select status_code, content from net._http_response where id = <id>;` → 200 = sent.
> Same allowed chats as before. Fallback only if that fails: GitHub branch tg-outbox (tg/<date>_<task>_<n>.json); else put the text in your final reply.

> **TAQQOS OWNER RULES (16 Nov 2026) — read first if you produce ANY Taqqos video (daily "Kim kuchli?", Bilasizmi, Tarix, long, Xarita):**
> 1. Follow `render/prompts/taqqos_growth.md` — it WINS over older Taqqos instructions in your task prompt
>    (no country repeat within 60 days, new theme/angle every day, surprise hook in frame 1, change ≥2 visual elements,
>    22–30 s Shorts, loop ending, one debate question).
> 2. NO WHOOSH anywhere — not in render jobs, not in locally generated audio (taqqosNN.py / own SFX mixes), not on cuts,
>    rounds or hooks. Only very soft tick/pop allowed. (Owner, 14 Nov.) Booms on hooks also off for Taqqos.
> 3. Taqqos Tarix now runs only on Sunday. New rubric "Xarita" (map redrawn by data) runs Tue + Fri 18:00 Tashkent:
>    brief in `render/prompts/taqqos_xarita.md`. New rubric "Grafik" (self-drawing chart + "nega aynan?") runs Thu 18:00 Tashkent: `render/prompts/taqqos_grafik.md`. Don't schedule another Taqqos Short within 1 h of them.

Free, watermark-free, 1080x1920 30 fps renderer running on GitHub Actions (branch `render`).
The user wants top ("1000") quality on every channel. Use this INSTEAD of vidiq_compose / trim_media / VideoDB.

## How to render
1. `add_repo` z7992266-sketch/AI_Video_Imperiya_New (access push); `git clone --branch render --single-branch <url> rw`.
2. Write `rw/render/jobs/<channel>_<YYYYMMDD>_<slug>.json` (unique name; never reuse a name). Spec = docstring of `render/render.py`.
   Every `src` must be a direct https download: Pexels `https://www.pexels.com/download/video/<ID>/`, Wikimedia
   `upload.wikimedia.org` image, Kling / ElevenLabs result URLs, vidIQ signed URLs, `raw.githubusercontent.com` files
   (commit your own local renders/images to branch `media` first), or an earlier render release URL.
   ElevenLabs content URLs expire after ~2 h: push the job right after generating the voice.
3. `git add` + commit + `git push origin render`. The workflow "Z7 Render" renders it (2-6 min).
4. Wait with a background loop: `git fetch -q origin render` every 30 s (max 25 min) until
   `git show FETCH_HEAD:render/out/<name>.json` exists. `"ok": true` -> `"url"` (mp4) and `"thumb"` (jpg) are public
   release URLs. `"ok": false` -> read `"error"`, fix the job, push it again under a new name.
5. QA before posting: `ffmpeg -ss <t> -i <url> -frames:v 1 f.jpg` for 5-6 moments (hook, mid, captions, end card)
   and look at them with Read: text inside the frame, captions match the voice, no black/broken frames.
   (Direct downloads of github.com release URLs may be blocked in the sandbox; then use
   `gh api repos/z7992266-sketch/AI_Video_Imperiya_New/releases/tags/renders` to get the asset id and
   `gh api -H "Accept: application/octet-stream" repos/.../releases/assets/<id> > v.mp4`.)
6. `vidiq_video_upload(url=<render url>)` is FREE -> uploadId. Put that uploadId in the Drive log exactly where the old
   steps put the "final vidIQ uploadId" (the posting tasks use it), and also log `RENDER URL: <url>`.

## Quality bar
- Frame 1 = the most striking shot + `hook` text (2-5 words); movement from the first frame.
- Scenes 2-3.5 s, vary `move` (in / right / out / left / up) — or leave `"auto"`; `transition: "auto"`.
- `captions.script` = the exact narration text -> word-by-word karaoke captions (yellow active word).
  Use `"style": "none"` when the video already has its own text (e.g. Taqqos motion graphics).
- `grade`: `cinematic` (default), `dark` (mystery/horror/storm), `clean` (bright/product).
- `music`: own track URL, or generated `{"gen": "dark" | "tension" | "calm"}`; ducks under the voice automatically.
- Whoosh is OFF by default (owner 14 Nov 2026: no whoosh at all); boom on the hook only for non-Taqqos channels (`"sfx": false` to disable).
- `endcard`: title/subtitle/small text card (or `image`). `badge` for "Made by B2B SAS" etc.
- Audio is normalised to -14 LUFS (YouTube/Instagram standard).
- Pre-rendered video (e.g. Taqqos local motion render) + separate narration: one scene with
  `"native_audio": true, "move": "none", "grade": "none"`, top-level `"native_audio": true`, `"voice": {...}`,
  `"captions": {"style": "none"}`, `"transition": "none"`, `"sfx": false`.

## New features (30 Oct 2026)
- Scene `fx`: list of `punch`, `shake`, `glitch`, `glitch_end`, `flash`, `grain`. Video scenes: `reverse: true`.
- `voices`: extra voice tracks `[{"src","start","volume","fx": "phone"|"echo"|"whisper"}]`.
- `sfx_events`: `[{"t","type": ring|zap|heartbeat|tick|boom|rewind|whoosh|riser,"volume"}]` (+ `sfx_events_volume`).
- `texts`: timed overlays `[{"t0","t1","text","pos","size","color","pop"}]`.
- `fade_in` (default 0 when a hook exists), `fade_out: 0` for seamless loops; `transition: "none"` = hard cuts.
- Captions: `captions.words` (exact timing) or `captions.segments` `[{"src","start","script"}]` for multi-voice timing.
  Best sync: run silencedetect on each voice and give phrase-level `words` timing.
- Signed URLs (ElevenLabs etc.) expire in ~2 h: copy media into `render/assets/<job>/` and use repo-relative paths.
- RE-RENDER: a job is skipped while `render/out/<name>.json` exists. Delete that json AND change the job file
  (e.g. bump `"rev"`) in the same push, otherwise the workflow does not run.
- Grain makes files big (~110 MB/45 s at crf 18). That is fine for YouTube/Metricool (public release URL works as media).

## Template "bilasizmi" — BILASIZMI? cloud-fact Shorts (Taqqos, 10 Nov 2026)
Owner brief: each fact photo sits INSIDE a cartoon cloud, strong animation everywhere. Renderer: `render/bilasizmi.py`
(numpy/PIL/cv2 frames -> ffmpeg; reuses `render.py` fetch / compress_pauses / gen_events (SFX 40 %); two-pass loudnorm -14 LUFS).
- Job = `render/jobs/<name>.json` with `"template": "bilasizmi"` -> render.yml routes it to `render/bilasizmi.py`
  (any job with `"template": "<x>"` runs `render/<x>.py` if it exists). Output, release upload and `render/out/<name>.json`
  are the same as for normal jobs. Full spec in the docstring of `render/bilasizmi.py`; example:
  `render/jobs/taqqos_bil_20261110_landlocked.json`.
- Fields: `title` ("BILASIZMI?"), `brand` ("TAQQOS"), `voice` {src, start, max_pause, fit}, `words` (ElevenLabs
  `creative_transcribe_audio` word list as `{"w","t0","t1"}`, voice-file seconds), `facts[]` {image, credit, at / at_word,
  focus, zoom, number (dict or list: value, from, prefix, suffix, label, at_word, dur)}, `endcard` {at_word, dur, title, line,
  button}, `music` {"gen": "bright"} (generated, copyright-free), `sfx`.
- Script: 70–85 words, hook "Bilasizmi? …" -> 2–3 facts -> question; numbers written as words; one ElevenLabs take
  (voice 269BA7xEbcFPbGfqUFwe, eleven_v3, generations_count 1). eleven_v3 reads ~2.1 words/s, so use
  `"max_pause": 0.16, "fit": 33` to land at 30–35 s (tempo is capped at 1.12).
- Images: Wikimedia Commons PD/CC0/CC BY/CC BY-SA or NASA only; put author + licence in `credit` and in the description.
  Copy voice + images into `render/assets/<job>/` (signed URLs expire) and use repo-relative paths.
- Layout is fixed to the Shorts safe area (text between 12 % and 82 % of the height): header y≈284, cloud centre y 862,
  counter y 1290, captions y 1452, credit y 1540. Earth-from-space style square photos: `"zoom": [1.08, 1.18]`.
- Local preview of single frames: `BIL_PREVIEW=0.5,5,12 RENDER_WORK=/tmp/w python3 render/bilasizmi.py job.json /dev/null`
  writes `/tmp/w/prev_*.jpg` (no encode) — check them before pushing.
