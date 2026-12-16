import subprocess,json,re,numpy as np,wave,sys
SR=48000
WA="Muzlagan:0-.48 oynaga:.54-.96 issiq:1.02-1.28 suv:1.333-1.52 quyasizmi?:1.547-2.56 Xato!:2.6-3.52 Oxirida:3.573-4 eng:4.06-4.24 qiziq:4.28-4.56 narsa:4.6-4.88 bor.:4.94-5.44 Birinchi:5.46-6.32 issiq:6.36-6.64 suv:6.693-6.92 haroratni:6.95-7.36 keskin:7.42-7.84 o'zgartiradi:7.88-8.56 oyna:8.92-9.2 yorilib:9.24-9.68 ketishi:9.72-9.92 mumkin!:9.98-10.8 Ikkinchi:10.853-11.76 muzni:11.84-12.16 dvornik:12.24-12.64 bilan:12.68-12.88 qirmang:12.92-13.36 rezinasi:13.74-14.24 yirtiladi,:14.28-15.12 motori:15.173-15.52 zo'riqadi.:15.573-16.4 Uchinchi:16.44-17.2 pechkani:17.253-17.68 oynaga:17.76-18.16 yo'naltiring,:18.187-19.12 keyin:19.16-19.36 plastik:19.427-19.92 qirg'ich:19.96-20.32 ishlating.:20.347-21.2 Aslida,:21.253-21.68 arzon:21.733-22 yechim:22.04-22.4 bor.:22.44-22.88 ikki:22.933-23.12 qism:23.2-23.52 izopropil:23.627-24.32 spirt,:24.373-24.96 bir:25.02-25.2 qism:25.24-25.52 suv.:25.6-26.16 Seping:26.22-26.64 muz:27.02-27.2 soniyalarda:27.26-27.92 eriy:27.973-28.16 boshlaydi!:28.2-29.04 Saqlab:29.067-29.36 qo'ying:29.4-29.68 va:29.84-30.16 do'stingizga:30.213-30.8 yuboring!:30.84-31.6 Siz:31.66-31.84 oynani:31.92-32.32 nima:32.36-32.56 bilan:32.6-32.8 tozalaysiz?:32.853-33.68"
WB="Ellik:0-.24 million:.29-.64 olasiz:.72-1.28 yetmish:1.98-2.32 besh:2.4-2.56 million:2.61-2.96 qaytarasiz!:3.04-3.92 Uchinchisi:4.24-5.04 hammani:5.1-5.52 hayron:5.56-5.92 qoldiradi.:5.96-7.12 Birinchi:7.16-7.76 mikroqarz:7.92-8.88 stavkasi:8.944-9.52 o'rtacha:9.8-10.48 yigirma:10.52-10.8 sakkiz:10.84-11.2 foiz.:11.28-11.84 Ikkinchi:12.107-13.6 bir:13.64-13.76 yilga:13.84-14.16 olsangiz,:14.2-15.12 ortiqcha:15.2-15.6 to'lov:15.653-16 sakkiz:16.08-16.48 million.:16.54-17.52 Uch:17.6-17.72 yilga:17.74-18 olsangiz:18.04-18.88 yigirma:19.28-19.6 besh:19.64-19.76 million!:19.82-20.88 Uchinchi:20.92-21.52 birinchi:21.64-22.24 oylik:22.347-22.72 to'lovning:22.773-23.36 yarmidan:23.44-24 ko'pi:24.053-24.56 faqat:24.987-25.28 foiz!:25.387-26.4 Aslida,:26.533-27.12 yo'li:27.173-27.36 bor.:27.44-28.16 qarzni:28.2-28.56 muddatidan:28.6-29.12 oldin:29.22-29.6 yopsangiz,:29.64-30.72 foiz:30.8-31.12 ham:31.18-31.36 kamayadi.:31.4-32.4 Saqlab:32.453-32.8 qo'ying:32.84-33.12 va:33.28-33.6 do'stingizga:33.653-34.32 yuboring!:34.36-35.36 Siz:35.48-35.84 necha:35.973-36.4 foizga:36.48-36.88 olgansiz?:36.933-37.68"
KEEP=.075
def go(x,W,tempo):
    raw=subprocess.run(['ffmpeg','-v','error','-i',x+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.float32)
    e=subprocess.run(['ffmpeg','-i',x+'.mp3','-af','silencedetect=-35dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(v) for v in re.findall(r'silence_start: (-?[\d.]+)',e)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',e)]
    cuts=[]
    for i,s in enumerate(st):
        f=en[i] if i<len(en) else len(a)/SR
        s=max(0,s)
        if s<.02: cuts.append((0,f-.01))
        elif f-s>KEEP+.02: cuts.append((s+KEEP*.6,f-KEEP*.4))
    out=[];p=0;F=int(.006*SR)
    for s,f in cuts+[(len(a)/SR,None)]:
        seg=a[int(p*SR):int(s*SR)].copy()
        if len(seg)>2*F:
            if p>0: seg[:F]*=np.linspace(0,1,F)
            seg[-F:]*=np.linspace(1,0,F); out.append(seg)
        p=f
    b=np.concatenate(out)
    m=lambda t:(t-sum(min(max(t-s,0),f-s) for s,f in cuts))/tempo
    b.astype(np.float32).tofile('t.f32')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','t.f32','-af',f'atempo={tempo}','-c:a','pcm_s16le',f'voice_{x}.wav'],check=True)
    ws=[]
    for w in W.split():
        n,r=w.rsplit(':',1); s,f=map(float,r.split('-')); ws.append([n,round(m(s),3),round(m(f),3)])
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice_{x}.wav'],capture_output=True,text=True).stdout)
    json.dump({'words':ws,'dur':d},open(f'words_{x}.json','w'),ensure_ascii=False)
    print(x,d,ws)
go('a',WA,1.1); go('b',WB,1.16)
