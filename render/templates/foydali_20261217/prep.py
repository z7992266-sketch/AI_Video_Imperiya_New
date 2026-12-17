import subprocess,json,re,numpy as np,wave,sys
SR=48000
WA="Moyni:0-.4 o'n:.52-.72 mingda:.768-1.04 almashtirasizmi?:1.093-2.32 Xato!:2.36-3.2 Oxirida:3.253-3.76 eng:3.82-4 qiziq:4.04-4.32 narsa:4.36-4.72 bor.:4.76-5.36 Birinchi:5.4-6.16 probka:6.208-6.64 va:6.667-6.72 qisqa:6.8-7.12 yo'lda:7.173-7.52 moy:7.6-7.84 tez:7.98-8.4 eskiradi:8.46-8.96 besh-olti:9.32-9.92 ming:9.936-10 kilometrda:10.07-10.8 almashtiring!:10.853-11.84 Ikkinchi:11.893-12.48 motor:12.587-13.12 to'liq:13.2-13.6 qizimasa,:13.64-14.24 moyda:14.4-14.96 namlik:15.02-15.44 yig'iladi.:15.48-16.32 Uchinchi:16.36-17.2 kam:17.24-17.36 yursangiz:17.44-18.08 ham,:18.14-18.4 yiliga:18.56-18.96 kamida:19.02-19.44 bir:19.48-19.6 marta:19.64-19.92 almashtiring.:19.973-20.8 Aslida,:20.88-21.36 ortiqcha:21.42-21.84 moy:21.9-22.08 ham:22.14-22.32 zarar:22.373-22.96 ko'piradi:22.987-23.44 va:23.813-23.92 motor:24-24.4 moysiz:24.507-25.12 qolishi:25.16-25.44 mumkin!:25.5-26.24 Saqlab:26.293-26.64 qo'ying:26.68-27.04 va:27.173-27.44 do'stingizga:27.493-28.08 yuboring!:28.12-28.96 Siz:29.04-29.28 necha:29.413-29.76 mingda:29.808-30.08 almashtirasiz?:30.133-30.96"
WB="Rulda:0-.32 telefon:.39-.88 bir:1.24-1.36 million:1.41-1.76 uch:1.86-2.16 yuz:2.2-2.32 yigirma:2.44-2.8 ming:2.848-3.04 so'm!:3.093-3.68 Uchinchisi:3.72-4.24 hammani:4.3-4.72 hayron:4.76-5.12 qoldiradi.:5.16-5.92 Birinchi:5.96-6.8 jarima:6.86-7.28 uch:7.58-7.76 bazaviy:7.86-8.4 hisoblash:8.44-8.96 miqdori.:8.987-9.76 Ikkinchi:9.813-10.64 buni:10.68-10.88 kamera:10.96-11.36 ham:11.42-11.6 yozib:11.64-12 oladi.:12.027-12.56 Uchinchi:12.6-13.12 o'n:13.28-13.52 besh:13.6-13.76 kunda:13.84-14.16 to'lasangiz:14.187-14.88 yarmi:15.16-15.84 olti:15.92-16.24 yuz:16.28-16.48 oltmish:16.56-16.88 ming.:16.944-17.52 Lekin:17.56-17.92 bir:17.98-18.16 yilda:18.2-18.48 takrorlansa:18.54-19.36 chegirma:19.648-20.08 yo'q!:20.133-20.72 Aslida,:20.8-21.28 birinchi:21.3-21.52 marta:21.6-21.92 ogohlantirish:21.973-22.56 bilan:22.6-22.88 qutulish:22.92-23.28 ham:23.32-23.44 mumkin.:23.5-24.32 Saqlab:24.373-24.72 qo'ying:24.76-25.12 va:25.227-25.44 do'stingizga:25.493-26.16 yuboring!:26.2-27.04 Siz:27.14-27.44 rulda:27.56-28 telefon:28.05-28.4 ushlaysizmi?:28.427-29.44"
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
go('a',WA,1.03); go('b',WB,1.03)
