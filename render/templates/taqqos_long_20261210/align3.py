import re, subprocess, json, sys
sys.path.insert(0,'.')
from script import SEGS
out = subprocess.run(['ffmpeg','-hide_banner','-i','a/c3.mp3','-af','silencedetect=noise=-35dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
D=87.327
# speech intervals
sp=[]; t=0
for a,b in zip(ss,se): sp.append((t,a)); t=b
sp.append((t,D))
speech=sum(b-a for a,b in sp)
segs=[(k,t) for c,k,t in SEGS if c==3]
def w(t): return len(t.split())+0.0
# weight by characters (syllable-ish)
tot=sum(len(t) for k,t in segs)
def time_at(frac):
    target=frac*speech; acc=0
    for a,b in sp:
        if acc+(b-a)>=target: return a+(target-acc)
        acc+=b-a
    return D
res={}; c=0
for k,t in segs:
    est=time_at(c/tot)
    # snap to nearest silence end
    cand=[e for e in se if abs(e-est)<2.0]
    snap=min(cand,key=lambda e:abs(e-est)) if cand and c>0 else (0.0 if c==0 else est)
    res[k]=round(snap,3); print(k, round(est,2), '->', res[k])
    c+=len(t)
json.dump(res,open('c3_align.json','w'))
print(list(zip(ss,se)))
