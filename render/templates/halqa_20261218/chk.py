import build as B
B.setup()
for n in range(1,31):
    ls=B.panel_for('f%d'%n, B.SEG['f%d'%n]['t1']-0.2)
    if B.REEL: lim=(900,1540)
    else: lim=(180,950)
    t,b=ls[0][2],ls[-1][2]+ls[-1][0].size[1]
    if t<lim[0] or b>lim[1]: print(n,t,b,lim)
    if B.REEL and n==10: break
