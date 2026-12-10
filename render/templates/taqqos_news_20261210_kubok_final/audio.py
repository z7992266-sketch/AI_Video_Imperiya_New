import numpy as np, subprocess, sys
sys.path.insert(0, '/home/claude/w')
import make as M
sr = 48000; DUR = M.DUR; n = int(DUR * sr); t = np.arange(n) / sr
bpm = 124; beat = 60 / bpm
def note(f): return 440 * 2 ** ((f - 69) / 12)
chords = [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]]  # Am F C G
mus = np.zeros(n); bar = beat * 4
for k in range(int(DUR / bar) + 1):
    ch = chords[k % 4]; s = int(k * bar * sr); e = min(n, int((k + 1) * bar * sr))
    if s >= n: break
    tt = np.arange(e - s) / sr
    env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.3)
    for m in ch:
        f = note(m + 12); mus[s:e] += 0.07 * env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt + 0.5))
    f = note(ch[0] - 12); mus[s:e] += 0.15 * env * np.sin(2 * np.pi * f * tt)
    for j in range(4):  # soft kick each beat
        ps = s + int(j * beat * sr); pe = min(n, ps + int(0.18 * sr))
        if ps >= n: break
        pt = np.arange(pe - ps) / sr
        mus[ps:pe] += 0.35 * np.exp(-pt * 22) * np.sin(2 * np.pi * (50 + 90 * np.exp(-pt * 30)) * pt)
for j in range(int(DUR / (beat / 2))):
    ps = int((j * beat / 2 + beat / 4) * sr); pe = min(n, ps + int(0.03 * sr))
    if ps >= n: break
    mus[ps:pe] += 0.02 * np.random.default_rng(j).standard_normal(pe - ps) * np.exp(-np.arange(pe - ps) / sr * 150)
fx = np.zeros(n)
def pop(t0, f=880, v=0.25):
    ps = int(t0 * sr); pe = min(n, ps + int(0.15 * sr))
    if ps >= n or ps < 0: return
    pt = np.arange(pe - ps) / sr
    fx[ps:pe] += v * np.exp(-pt * 35) * np.sin(2 * np.pi * (f + 300 * np.exp(-pt * 40)) * pt)
# save "thuds": scene 4 saves
span = M.S[5] - M.S[4]; per = (span - 0.3) / 4
for k in range(4): pop(M.S[4] + k * per + per * 0.42 / 1.15, 300, 0.35); pop(M.S[4] + k * per + per * 0.42 / 1.15 + 0.03, 990, 0.12)
for s0 in M.S[1:-1]: pop(s0, 660, 0.08)
pop(M.ws(30), 988, 0.2); pop(M.ws(30) + 0.08, 1319, 0.15)
fade = np.minimum(1, (DUR - t) / 0.4)
mix = (mus * 0.5 + fx) * fade
mix = mix / max(1e-6, np.abs(mix).max()) * 0.5
st = np.stack([mix, mix], 1).astype(np.float32)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', 'bed.wav'], input=st.tobytes(), check=True)
print('bed ok', DUR)
