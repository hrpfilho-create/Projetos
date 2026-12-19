# Geometria do partido B2 — H articulado (ala social girada 8° seguindo a curva de nível)
import math
from terreno import z
TH=math.radians(8)            # giro horário da ala social (no desenho)
O=(24.3,18.6)                 # canto superior externo da ala social (pivô, junto à rampa)
ex=(math.cos(TH),math.sin(TH)); ey=(-math.sin(TH),math.cos(TH))
P1=(O[0]-6.4*ex[0],O[1]-6.4*ex[1])   # canto superior interno
def L(u,v): return (P1[0]+u*ex[0]+v*ey[0],P1[1]+u*ex[1]+v*ey[1])
def edge_x(y):  # face interna da ala social na cota y
    v=(y-P1[1])/ey[1]; return P1[0]+v*ey[0]
def lr(u0,v0,u1,v1): return [L(u0,v0),L(u1,v0),L(u1,v1),L(u0,v1)]
def R(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
ROOMS=[
 ("Quarto crianças","int",R(1.5,18.0,7.5,21.5)),
 ("Circulação + estantes","circ",R(1.5,21.5,7.5,23.1)),
 ("Banho crianças","mol",R(1.5,23.1,4.1,25.5)),
 ("Closet","int",R(4.1,23.1,6.3,25.1)),
 ("Vest.","circ",R(6.3,23.1,7.5,25.1)),
 ("Banho casal","mol",R(1.5,25.5,4.1,27.5)),
 ("Suíte casal","int",[(4.1,25.1),(7.5,25.1),(7.5,30.0),(1.5,30.0),(1.5,27.5),(4.1,27.5)]),
 ("Galeria-biblioteca","circ",[(7.5,21.5),(edge_x(21.5),21.5),(edge_x(23.1),23.1),(7.5,23.1)]),
 ("Banho acessível","mol",R(7.5,23.1,9.9,25.6)),
 ("Rouparia e insumos","cui",R(7.5,25.6,9.9,27.5)),
 ("Quarto da idosa","cui",R(9.9,23.1,13.9,27.5)),
 ("Escritório","cui",[(13.9,23.1),(edge_x(23.1),23.1),(edge_x(27.5),27.5),(13.9,27.5)]),
 ("Cozinha","soc",lr(0,0,4.4,4.0)),
 ("Serviço e despensa","ser",lr(4.4,0,6.4,2.6)),
 ("Lavabo","mol",lr(4.4,2.6,6.4,4.0)),
 ("Jantar","soc",lr(0,4.0,6.4,8.0)),
 ("Estar","soc",lr(0,8.0,6.4,12.0)),
]
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
def inside(p,x,y):
    c=False
    for i in range(len(p)):
        (x1,y1),(x2,y2)=p[i],p[(i+1)%len(p)]
        if (y1>y)!=(y2>y) and x<x1+(y-y1)*(x2-x1)/(y2-y1): c=not c
    return c
# caminho em serpentina (eixo), do portão ao pátio de brincar
PATH=[(18.0,0.6),(3.2,2.6),(22.5,5.2),(3.2,13.2),(21.0,15.6),(15.5,17.7),(13.0,18.5)]
GAL=[(1.17,3.29),(10.09,4.49),(9.56,8.45),(0.64,7.25)]; MIN=R(10.6,5.3,12.4,7.1); OFI=R(18.5,8.0,23.8,12.0)
TANQ=(15.0,11.55,1.6)
GAR=R(24.3,19.5,28.3,30.0)
if __name__=="__main__":
    tot=sum(area(r[2]) for r in ROOMS); print("total",round(tot,1))
    for n,s,p in ROOMS: print(f"{n:22} {area(p):5.1f}")
    # sobreposições (amostragem)
    import itertools
    bad=0
    for x in [i*0.1 for i in range(0,284)]:
        for y in [16+i*0.1 for i in range(0,160)]:
            k=sum(inside(p,x+0.03,y+0.03) for _,_,p in ROOMS)
            if k>1: bad+=1
            if k and inside(GAR,x+0.03,y+0.03): bad+=1
    print("pontos sobrepostos",bad)
    print("C cantos",[tuple(round(c,2) for c in L(u,v)) for u,v in ((0,0),(6.4,0),(6.4,12),(0,12))])
    zs=[z(x,y) for x in [i*0.25 for i in range(0,114)] for y in [16+i*0.25 for i in range(0,64)] if any(inside(p,x,y) for _,_,p in ROOMS)]
    print("terreno sob a casa",round(min(zs),2),round(max(zs),2),"amplitude",round(max(zs)-min(zs),2),"piloti max",round(864.8-min(zs),2),"corte max",round(max(zs)-864.6,2))
    from caminho import avalia
    T,i,w,mn,mx=avalia(PATH,869.2,864.65); print(f"caminho L={T:.1f} i={i*100:.1f}% corte {mn:+.2f} aterro {mx:+.2f}")
    print("oficina→cozinha", round(min(c[1] for c in lr(0,0,4.4,0.01))-12.0,2))
