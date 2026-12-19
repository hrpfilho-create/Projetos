import math, numpy as np
from terreno import z
# casa 12,4 x 6,6 (eixo x ao longo da rua) + varanda 8,0 x 2,5 no lado da mata
def foot(cx,cy,th):
    t=math.radians(th); P=[]
    for (x0,y0,x1,y1) in ((-6.2,-3.3,6.2,3.3),(-2.2,3.3,6.2,5.8)):
        for x in np.arange(x0,x1+1e-6,0.25):
            for y in np.arange(y0,y1+1e-6,0.25):
                P.append((cx+x*math.cos(t)+y*math.sin(t), cy-x*math.sin(t)+y*math.cos(t)))
    return P
def ev(cx,cy,th):
    P=foot(cx,cy,th); zs=np.array([z(x,y) for x,y in P])
    best=None
    for f in np.arange(863.5,866,0.05):
        cut=np.clip(zs-(f-0.2),0,None); pil=np.clip(f-zs,0,None)
        sc=cut.sum()*3+pil.sum()
        if best is None or sc<best[0]: best=(sc,f,cut.max(),pil.max())
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    # canto da casa mais próximo da rampa (lado direito) -> y onde o carro chega
    return dict(th=th,amp=round(zs.max()-zs.min(),2),ffl=round(best[1],2),corte=round(best[2],2),pil=round(best[3],2),
                bbox=(round(min(xs),1),round(max(xs),1),round(min(ys),1),round(max(ys),1)))
for th,cx,cy in ((0,15.2,23.3),(20,14.5,23.5),(-20,15.0,22.8),(-12,15.0,23.0)):
    print(ev(cx,cy,th))
