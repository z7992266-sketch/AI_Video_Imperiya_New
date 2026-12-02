import sys, subprocess, json
sys.argv_saved = sys.argv; sys.argv = ['x', 'none']
exec(open('build.py').read().split("if __name__ == '__main__':")[0])
from PIL import Image, ImageDraw
TL = json.load(open('timeline.json')); sc = {s['type']: s for s in TL['scenes']}
TE = [('t1', sc['n9']['t0'], sc['n9b']['t0'] + sc['n9b']['dur'], ["Ka'ba 13 m,", 'minora 601 m!']),
      ('t2', sc['n1']['t0'], sc['n1b']['t0'] + sc['n1b']['dur'], ['1 yilda', '35 mln kishi!'])]
for name, a, b, lines in TE:
    a = a + 0.27
    L = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, ln in enumerate(lines):
        txt(d, (540, 360 + i * 120), ln, font(BLK, 104), fill=SAND if i else WH, sh=6)
    pill(d, (540, 1390), "To'liq video kanalda ↑", font(BLK, 62), pad=26)
    txt(d, (540, 1480), 'Makka 10 ta raqamda', font(XB, 48), fill=WH, sh=4)
    L.save('out/%s_ov.png' % name)
    dur = b - a
    vf = ("[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];"
          "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(1920-h)/2-40[v1];[v1][1:v]overlay=0:0,format=yuv420p[v]")
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % a, '-t', '%.3f' % dur, '-i', 'out/final4.mp4', '-loop', '1', '-i', 'out/%s_ov.png' % name,
                           '-filter_complex', vf, '-map', '[v]', '-map', '0:a', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                           '-c:a', 'aac', '-b:a', '160k', '-af', 'afade=t=out:st=%.2f:d=0.4' % (dur - 0.4), '-shortest', '-movflags', '+faststart', 'out/%s.mp4' % name])
    print(name, round(dur, 1))
