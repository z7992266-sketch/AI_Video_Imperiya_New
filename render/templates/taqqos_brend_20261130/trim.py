import json,subprocess,numpy as np
V='/home/claude/rw/render/out/taqqos_brend_20261130_iphone_samsung_voice_voice.mp3'
SEG='/home/claude/rw/render/out/taqqos_brend_20261130_iphone_samsung_voice_segs.json'
sil=[(2.22002,3.41812),(4.79069,5.98635),(10.0793,10.9919),(11.5795,12.805),(18.6809,19.5951),(20.1911,21.4085),(27.5571,28.4433),(29.1282,30.3222),(30.831,31.7268),(33.9549,34.8687)]
KEEP=0.30; LEAD=0.10
raw=subprocess.check_output(['ffmpeg','-v','error','-i',V,'-f','f32le','-ac','1','-ar','48000','-']); a=np.frombuffer(raw,np.float32)
sr=48000
# cut map: each silence -> keep KEEP centered (keep 0.12 after start, rest before end)
pieces=[];cuts=[];pos=0.0
for s,e in sil:
    cs=s+0.12; ce=e-(KEEP-0.12)
    pieces.append((pos,cs)); cuts.append((cs,ce)); pos=ce
pieces.append((pos,len(a)/sr))
# trim lead silence beyond LEAD (voice starts ~0.12)
out=np.concatenate([a[int(x*sr):int(y*sr)] for x,y in pieces])
end=35.70  # after last word 'yozing' ~35.59
def m(t):
    d=0
    for cs,ce in cuts:
        if t>=ce: d+=ce-cs
        elif t>cs: return cs-d
    return t-d
L=m(35.75); out=out[:int(L*sr)]
# fade tail
f=int(0.08*sr); out[-f:]*=np.linspace(1,0,f)
out.astype(np.float32).tofile('voice.f32')
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','1','-i','voice.f32','voice.wav'],check=True)
segs=json.load(open(SEG))
for sg in segs:
    sg['s']=m(sg['s']); sg['e']=m(sg['e'])
    for w in sg['words']: w['t0']=round(m(w['t0']),3); w['t1']=round(m(w['t1']),3)
json.dump(segs,open('segs.json','w'),ensure_ascii=False,indent=0)
print('voice len',L)
for sg in segs: print(sg['i'],round(sg['s'],2),round(sg['e'],2),sg['words'][0]['w'],sg['words'][-1]['w'],sg['words'][-1]['t1'])
