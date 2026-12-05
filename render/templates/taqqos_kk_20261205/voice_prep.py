import numpy as np, subprocess, json, re
sr=48000; TEMPO=1.10; KEEP=0.14
raw=subprocess.check_output(['ffmpeg','-v','error','-i','raw.mp3','-f','f32le','-ac','1','-ar',str(sr),'-']); a=np.frombuffer(raw,np.float32)
log=subprocess.run(['ffmpeg','-i','raw.mp3','-af','silencedetect=n=-38dB:d=0.16','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
sil=list(zip(st,en))
# build keep pieces
pieces=[]; cur=0.0
for s,e in sil:
    if e>=len(a)/sr-0.01: e=len(a)/sr
    pieces.append((cur,s+KEEP/2)); cur=e-KEEP/2
pieces.append((cur,len(a)/sr))
pieces=[(max(0,x),y) for x,y in pieces if y>x]
out=np.concatenate([a[int(x*sr):int(y*sr)] for x,y in pieces])
def mp(t):
    acc=0
    for x,y in pieces:
        if t<x: return acc/TEMPO
        if t<=y: return (acc+t-x)/TEMPO
        acc+=y-x
    return acc/TEMPO
out.astype(np.float32).tofile('c.f32')
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','c.f32','-af','atempo=%.2f'%TEMPO,'voice.wav'],check=True)
ws=json.load(open('words_raw.json'))
ws=[dict(w=w,t0=round(mp(a0),3),t1=round(mp(a1),3)) for w,a0,a1 in ws if w!='—']
# segments by sentence index ranges
bounds=[0,7,20,35,50,66,len(ws)]
segs=[dict(text=' '.join(x['w'] for x in ws[bounds[i]:bounds[i+1]]),words=ws[bounds[i]:bounds[i+1]]) for i in range(6)]
json.dump(segs,open('segs.json','w'),ensure_ascii=False,indent=0)
for i,s in enumerate(segs): print(i,s['words'][0]['t0'],s['text'])
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.wav']).decode())
