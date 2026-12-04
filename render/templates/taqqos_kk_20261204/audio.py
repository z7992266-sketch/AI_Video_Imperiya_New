import numpy as np, subprocess, json
sr=48000; DUR=31.6; n=int(DUR*sr); t=np.arange(n)/sr
bpm=124; beat=60/bpm
def note(f): return 440*2**((f-69)/12)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
mus=np.zeros(n)
bar=beat*4
for k in range(int(DUR/bar)+1):
    ch=chords[k%4]; s=int(k*bar*sr); e=min(n,int((k+1)*bar*sr))
    tt=np.arange(e-s)/sr
    env=np.minimum(1,tt/0.4)*np.minimum(1,(bar-tt)/0.4)
    for m in ch:
        f=note(m); mus[s:e]+=0.10*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5))
    # bass
    f=note(ch[0]-24); mus[s:e]+=0.16*env*np.sin(2*np.pi*f*tt)
    # pluck arpeggio 8ths
    for j in range(8):
        ps=s+int(j*beat/2*sr); pe=min(n,ps+int(0.3*sr))
        if ps>=n: break
        pt=np.arange(pe-ps)/sr; f=note(ch[j%3]+12)
        mus[ps:pe]+=0.07*np.exp(-pt*12)*np.sin(2*np.pi*f*pt)
# soft hat
for j in range(int(DUR/(beat/2))):
    ps=int((j*beat/2+beat/4)*sr); pe=min(n,ps+int(0.04*sr))
    if ps>=n: break
    mus[ps:pe]+=0.015*np.random.default_rng(j).standard_normal(pe-ps)*np.exp(-np.arange(pe-ps)/sr*120)
fx=np.zeros(n)
def pop(t0,f=880,v=0.25):
    ps=int(t0*sr); pe=min(n,ps+int(0.18*sr)); pt=np.arange(pe-ps)/sr
    fx[ps:pe]+=v*np.exp(-pt*30)*np.sin(2*np.pi*(f+400*np.exp(-pt*40))*pt)
segs=json.load(open('segs.json'))
wins=[segs[1]['words'][9]['t0'],segs[2]['words'][8]['t0'],segs[3]['words'][12]['t0'],segs[4]['words'][9]['t0'],segs[5]['words'][8]['t0']]
for w in wins: pop(w,988,0.22); pop(w+0.08,1319,0.15)
for c in [segs[2]['words'][0]['t0'],segs[3]['words'][0]['t0'],segs[4]['words'][0]['t0'],segs[5]['words'][0]['t0'],segs[6]['words'][0]['t0']]: pop(c-0.15,660,0.10)
raw=subprocess.check_output(['ffmpeg','-v','error','-i','voice.wav','-f','f32le','-ac','1','-ar','48000','-']); v=np.frombuffer(raw,np.float32).astype(np.float64)
voice=np.zeros(n); voice[:min(n,len(v))]=v[:n]
# ducking envelope
env=np.abs(voice); k=int(0.05*sr); env=np.convolve(env,np.ones(k)/k,'same')
duck=np.where(env>0.01,0.35,1.0); duck=np.convolve(duck,np.ones(int(0.2*sr))/int(0.2*sr),'same')
mus*=0.55*duck
mus[-int(0.6*sr):]*=np.linspace(1,0.5,int(0.6*sr))
mix=voice*1.0+mus+fx
mix=mix/np.max(np.abs(mix))*0.8
mix.astype(np.float32).tofile('mix.f32')
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','1','-i','mix.f32','mix.wav'],check=True)
