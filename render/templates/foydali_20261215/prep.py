import subprocess,json,re,numpy as np,wave,sys
SR=48000
WA="Chek:0-.24 miltillasa,:.28-1.04 yuraverasizmi?:1.2-2.56 Xato!:2.64-3.28 Oxirida:3.36-3.92 eng:3.96-4.08 qiziq:4.16-4.48 narsa:4.52-4.88 bor.:4.92-5.36 Birinchi:5.4-6.16 chiroq:6.187-6.56 miltillasa:6.6-7.36 xavfsiz:7.64-8 joyda:8.06-8.4 to'xtang:8.427-8.88 va:8.96-9.12 motorni:9.2-9.72 o'chiring!:9.74-10.24 Ikkinchi:10.373-11.36 yonmagan:11.44-12 benzin:12.06-12.48 katalizatorni:12.56-13.52 bir:13.54-13.6 necha:13.653-13.92 daqiqada:13.973-14.4 ishdan:14.453-14.8 chiqarishi:14.827-15.2 mumkin.:15.26-16 Narxi:16.06-16.4 Amerikada:16.446-17.04 ikki:17.093-17.32 ming:17.344-17.44 dollardan:17.488-18 boshlanadi!:18.04-18.8 Uchinchi:18.88-19.68 chiroq:19.707-20.16 doimiy:20.267-20.8 yonsa:20.84-21.36 yurish:21.64-21.92 mumkin,:21.98-22.4 lekin:22.453-22.8 tezroq:22.96-23.68 diagnostika:23.733-24.4 qildiring.:24.48-25.2 Aslida,:25.28-25.68 ko'pincha:25.707-26.08 aybdor:26.16-26.8 bo'shab:27.013-27.36 qolgan:27.4-27.76 bak:27.84-28.08 qopqog'i!:28.16-28.72 Saqlab:28.907-29.52 qo'ying:29.54-29.84 va:29.92-30.08 do'stingizga:30.133-30.8 yuboring!:30.84-31.6 Sizda:31.68-32 chek:32.04-32.24 yonganmi?:32.32-33.04"
WB="Bir:0-.16 qadah:.24-.64 o'n:1-1.12 yetti:1.22-1.6 million:1.66-2.08 olti:2.24-2.64 yuz:2.68-2.8 ming:2.832-2.96 so'm!:3.04-3.36 Oxirida:3.547-4.24 eng:4.3-4.48 qiziq:4.52-4.8 narsa:4.84-5.12 bor.:5.18-5.68 Birinchi:5.72-6.56 mast:6.64-6.96 holda:7.008-7.28 haydash:7.34-7.76 qirq:8.12-8.4 bazaviy:8.5-8.96 hisoblash:9-9.44 miqdorida:9.493-10 jarima.:10.04-10.8 Ikkinchi:10.853-11.52 uch:11.58-11.76 yil:11.84-12 rulga:12.12-12.48 o'tirmaysiz!:12.52-13.52 Uchinchi:13.64-14.32 takrorlansa:14.42-15.36 jinoiy:15.8-16.16 javobgarlik.:16.22-17.28 Aslida,:17.36-17.76 tekshiruvdan:17.8-18.32 bosh:18.4-18.64 tortish:18.688-19.04 ham:19.08-19.2 qutqarmaydi:19.24-20.24 o'n:20.32-20.48 uch:20.52-20.64 million:20.69-21.04 ikki:21.173-21.52 yuz:21.56-21.68 ming:21.728-21.92 so'm:22-22.4 va:22.507-22.72 baribir:22.78-23.2 uch:23.34-23.76 yil:23.84-24 huquqsiz!:24.08-24.96 Saqlab:25.12-25.68 qo'ying:25.72-26 va:26.16-26.48 do'stingizga:26.533-27.12 yuboring!:27.16-28 Sizningcha,:28.06-28.56 jarima:28.6-28.88 yetarlimi?:28.94-29.68"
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
go('a',WA,1.06); go('b',WB,1.08)
