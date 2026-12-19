import math,numpy as np
from terreno import z,W,D
# envelope do H (ala A, barra B, ala C) no sistema local, origem no centro do H
H=[(1.9,18,8.3,30),(8.3,21.5,17.9,27.5),(17.9,18,24.3,30)]
cx,cy=13.1,24.0
def pts(theta,dx=0,dy=0,step=0.5):
    t=math.radians(theta);P=[]
    for x0,y0,x1,y1 in H:
        for x in np.arange(x0,x1+1e-6,step):
            for y in np.arange(y0,y1+1e-6,step):
                u,v=x-cx,y-cy
                # theta>0 = giro anti-horário no desenho (y para baixo)
                X=cx+dx+u*math.cos(t)+v*math.sin(t); Y=cy+dy-u*math.sin(t)+v*math.cos(t)
                P.append((X,Y))
    return P
def avalia(theta,dx=0,dy=0):
    P=pts(theta,dx,dy); zs=np.array([z(x,y) for x,y in P])
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    best=None
    for f in np.arange(863.5,866,0.05):
        cut=np.clip(zs-(f-0.2),0,None).sum()*0.25; pil=np.clip(f-zs,0,None)
        score=cut*3+pil.sum()*0.25  # corte pesa mais (arrimo, umidade)
        if best is None or score<best[0]: best=(score,f,cut,pil.max())
    return dict(theta=theta,range=zs.max()-zs.min(),ffl=round(best[1],2),corte_m3=round(best[2]),pil_max=round(best[3],2),
                xmin=round(min(xs),1),xmax=round(max(xs),1),ymin=round(min(ys),1),ymax=round(max(ys),1))
for th in (0,-10,-15,-20,10,15,20,25):
    print(avalia(th))
