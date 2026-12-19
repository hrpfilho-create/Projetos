import math, json, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import desenhos as D1
    import desenhos2 as D2
from terreno import z, W, D
from geo2 import PATH, GAL, MIN, OFI, TANQ, R, area
COL=D1.COL; contours=D1.contours; north=D1.north
TH=20; CX,CY=14.5,23.5; FFL=864.70
t=math.radians(TH)
def G(x,y): # local (x ao longo da casa, y para a mata; origem no centro do volume fechado) -> lote
    return (CX+x*math.cos(t)+y*math.sin(t), CY-x*math.sin(t)+y*math.cos(t))
# cômodos em coordenadas locais (0..12,4 x 0..6,6) -> centrados
def r(x0,y0,x1,y1): return [(x0-6.2,y0-3.3),(x1-6.2,y0-3.3),(x1-6.2,y1-3.3),(x0-6.2,y1-3.3)]
ROOMS=[("Quarto crianças","int",r(0,0,3.2,3.3)),("Quarto casal","int",r(0,3.3,3.2,6.6)),
 ("Banho","mol",r(3.2,0,5.6,2.0)),("Hall","circ",r(3.2,2.0,5.6,4.2)),("Banho acessível","mol",r(3.2,4.2,5.6,6.6)),
 ("Cozinha","soc",r(5.6,0,9.0,3.3)),("Quarto da idosa","cui",r(5.6,3.3,9.0,6.6)),
 ("Jantar","soc",r(9.0,0,12.4,3.3)),("Estar + trabalho","soc",r(9.0,3.3,12.4,6.6))]
VAR=r(4.4,6.6,12.4,9.1); LAV=r(-1.5,0.6,0,3.6); EXP=r(-5.5,0,-1.5,6.6); PAT=r(0,-3.6,9.0,0)
tot=sum(area(p) for _,_,p in ROOMS)
def Pg(p,X,Y): return " ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in (G(*q) for q in p))
def implantacao():
    s=20; ox,oy=60,70; w=ox*2+W*s; h=oy+D*s+60
    X=lambda x: ox+x*s; Y=lambda y: oy+y*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Implantação da casa compacta girada na diagonal">']
    g.append(f'<rect x="0" y="{oy-46}" width="{w:.0f}" height="34" class="rua"/><text x="{w/2:.0f}" y="{oy-24}" class="ruat">Rua — frente de 28,3 m (voltada a nordeste)</text>')
    g.append(f'<rect x="{X(0)}" y="{Y(31.8)}" width="{W*s}" height="{(D-31.8)*s:.1f}" class="mata"/><text x="{X(7)}" y="{Y(34.4)}" class="lbm">Mata nativa</text>')
    for x,y,rr in ((4.5,0.7,.85),(8.2,0.7,.85),(1.0,0.9,.8),(16,2.6,.7),(19.6,3.2,.9),(23.0,3.4,.8),(1.1,10.7,.9),(1.1,15.6,.9),(11.5,0.55,.55),(2.2,20.5,1.0),(4.6,18.4,.9)):
        g.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{rr*s:.1f}" class="arv"/>')
    def yl(i,x):
        (x0,y0),(x1,y1)=PATH[i],PATH[i+1]; return y0+(x-x0)*(y1-y0)/(x1-x0)
    for i,j,xa,xb,offs in ((1,2,12.6,20.0,(-0.7,0.7)),(2,3,4.6,12.2,(-0.8,0.8))):
        for o in offs:
            pts=[(x,(yl(i,x)+yl(j,x))/2+o) for x in [xa+(xb-xa)*k/8 for k in range(9)]]
            g.append('<path d="M'+" L".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in pts)+'" class="cant"/>')
    g.append(f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in GAL)}" class="gal"/><text x="{X(5.4)}" y="{Y(6.1)}" class="lbs" transform="rotate(7.7 {X(5.4):.1f} {Y(6.1):.1f})">Galinheiro</text>')
    g.append(f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in MIN)}" class="min"/>')
    g.append(f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in OFI)}" class="ofi" style="stroke-dasharray:5 3"/><text x="{X(21.15)}" y="{Y(10.2)}" class="lbs">Oficina</text><text x="{X(21.15)}" y="{Y(11.1)}" class="lbx">etapa futura</text>')
    tx,ty,tr=TANQ; g.append(f'<circle cx="{X(tx)}" cy="{Y(ty)}" r="{tr*s}" class="agua"/><circle cx="{X(tx)}" cy="{Y(ty)}" r="{(tr+0.55)*s}" class="cerca"/>')
    g.append(f'<circle cx="{X(21.6)}" cy="{Y(1.6)}" r="{0.85*s}" class="cx"/>')
    g.append(f'<rect x="{X(24.3)}" y="{Y(0)}" width="{4*s}" height="{19.5*s}" class="pav"/><text transform="translate({X(26.3)+4:.1f},{Y(9.5)}) rotate(90)" class="lbr">Rampa ≈ 20%</text>')
    PATH3=PATH[:-2]+[(15.0,17.9),(12.5,19.2)]
    g.append(f'<path d="{D2.smooth(PATH3,X,Y)}" class="passeio"/><path d="{D2.smooth(PATH3,X,Y)}" class="passeio2"/>')
    g.append(f'<text x="{X(18)}" y="{Y(0.6)-6:.1f}" class="lbd">portão</text>')
    g.append(f'<text x="{X(8.4)}" y="{Y(12.05)}" class="lbs" transform="rotate(-11 {X(8.4):.1f} {Y(12.05):.1f})">horta</text><text x="{X(16.3)}" y="{Y(6.15)}" class="lbs" transform="rotate(-6 {X(16.3):.1f} {Y(6.15):.1f})">horta</text>')
    # patamar dos carros (cobertura leve futura)
    pad=[(21.6,19.5),(28.3,19.5),(28.3,26.0),(22.4,26.0)]
    g.append(f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in pad)}" class="gar"/>')
    g.append(f'<text transform="translate({X(26.6):.1f},{Y(21.0)}) rotate(90)" class="lbx">patamar de carros</text>')
    g.append(f'<polygon points="{Pg(PAT,X,Y)}" class="patio"/>')
    g.append(f'<polygon points="{Pg(EXP,X,Y)}" class="exp"/>')
    g.append(f'<polygon points="{Pg(VAR,X,Y)}" class="deck"/>')
    for n,st,p in ROOMS: g.append(f'<polygon points="{Pg(p,X,Y)}" class="cas" style="fill:{COL[st]}"/>')
    def lab(x,y,txt,cl="lbs"):
        a,b=G(x,y); return f'<text x="{X(a):.1f}" y="{Y(b):.1f}" class="{cl}" transform="rotate({-TH} {X(a):.1f} {Y(b):.1f})">{txt}</text>'
    g.append(lab(0,0.3,"Casa ≈ 82 m²","lbb")); g.append(lab(2.2,4.75,"varanda 20 m²")); g.append(lab(-1.6,-5.0,"pátio de brincar"))
    g.append(lab(-9.7,0.4,"ampliação futura","lbx"))
    g.append(f'<rect x="{X(0.3)}" y="{Y(29.5)}" width="{2.2*s}" height="{2.0*s}" class="fos"/><text x="{X(1.4)}" y="{Y(30.65)}" class="lbx">esgoto</text>')
    g.append(f'<circle cx="{X(25.6)}" cy="{Y(33.6)}" r="{0.7*s}" class="poco"/><text x="{X(25.6)}" y="{Y(35.0)}" class="lbx">poço existente</text>')
    g.append(contours(range(861,871),s,ox,oy))
    g.append(f'<rect x="{ox}" y="{oy}" width="{W*s:.1f}" height="{D*s:.1f}" class="lote"/>')
    g.append(f'<text x="{ox+W*s/2:.1f}" y="{oy+D*s+22:.1f}" class="cota">28,30 m</text>')
    g.append(f'<text transform="translate({ox-14:.1f},{oy+D*s/2:.1f}) rotate(-90)" class="cota">35,30 m · ≈ 999 m²</text>')
    g.append(north(w-30,oy+D*s+30,16)); g.append('</svg>'); return "".join(g)
def planta():
    s=52; ox,oy=40,60; x0,x1,y0,y1=-6.2-5.7,6.2+0.6,-3.3-3.9,3.3+2.5+0.6
    w=(x1-x0)*s+ox*2; h=(y1-y0)*s+oy+30
    X=lambda x: ox+(x-x0)*s; Y=lambda y: oy+(y-y0)*s
    def poly(p,cl,st=""): return f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in p)}" class="{cl}" style="{st}"/>'
    def tx(x,y,t,cl="lbs"): return f'<text x="{X(x):.1f}" y="{Y(y):.1f}" class="{cl}">{t}</text>'
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Planta esquemática da casa compacta de 82 metros quadrados">']
    g.append(poly(PAT,"patio")); g.append(tx(-1.7,-5.3,"Pátio de brincar — sol da manhã")); g.append(tx(-1.7,-4.7,"arrimo curvo (≈ 1,2 m) na borda de cima","lbx"))
    g.append(poly(EXP,"exp")); g.append(tx(-9.7,-0.2,"Ampliação futura","lbs")); g.append(tx(-9.7,0.5,"escritório + suíte","lbx")); g.append(tx(-9.7,1.1,"(prever porta e prumada)","lbx"))
    g.append(poly(LAV,"room","fill:var(--ser);stroke-width:1;stroke-dasharray:4 3")); g.append(f'<text transform="translate({X(-0.65):.1f},{Y(-0.6):.1f}) rotate(-90)" class="lbx">serviço sob beiral</text>')
    g.append(poly(VAR,"deck")); g.append(tx(2.0,4.95,"Varanda 20 m² — mesa de visitas, rota coberta até o carro","lbs"))
    for n,st,p in ROOMS: g.append(poly(p,"room",f"fill:{COL[st]}"))
    M=[r(0.3,0.2,1.2,2.1),r(2.0,0.2,2.9,2.1),r(0.8,4.5,2.4,6.45),r(6.8,4.5,7.8,6.5),r(5.65,0.05,8.95,0.65),r(6.6,1.9,8.8,2.5),r(9.7,1.2,11.9,2.1),r(9.05,3.6,9.6,5.2),r(10.3,5.95,12.2,6.5),r(11.75,3.5,12.35,4.9)]
    for p in M: g.append(poly(p,"mov"))
    g.append(poly(r(6.8,4.5,7.8,6.5),"movh"))
    lbl={"Quarto crianças":(1.6,2.6),"Quarto casal":(1.6,3.9),"Banho":(4.4,1.2),"Hall":(4.4,2.9),"Banho acessível":(4.4,5.3),"Cozinha":(7.3,1.25),"Quarto da idosa":(7.3,3.75),"Jantar":(10.7,0.6),"Estar + trabalho":(11.0,4.35)}
    for n,st,p in ROOMS:
        a,b=lbl[n]; a-=6.2; b-=3.3; sm=n in("Banho","Hall","Banho acessível")
        nm="Banho acess." if n=="Banho acessível" else n
        g.append(tx(a,b,nm,"lbx" if sm else "lbs")); g.append(tx(a,b+0.42,f"{area(p):.1f} m²".replace(".",","),"lba"))
    g.append(tx(4.6,-0.85,"mesa 8 lugares","lbx")); g.append(tx(1.5,-0.95,"península","lbx")); g.append(tx(5.05,2.5,"sofá","lbx"))
    g.append(tx(1.1,2.25,"leito","lbx"))
    O=[(r(0.3,0,2.9,0)),(r(0,0.5,0,2.8)),(r(0,3.8,0,6.1)),(r(0.4,6.6,2.8,6.6)),(r(3.7,0,5.1,0)),(r(3.7,6.6,5.1,6.6)),(r(6.0,0,8.6,0)),(r(9.4,0,12.0,0)),(r(12.4,0.6,12.4,2.7)),(r(9.4,6.6,12.0,6.6))]
    for p in O: g.append(f'<line x1="{X(p[0][0]):.1f}" y1="{Y(p[0][1]):.1f}" x2="{X(p[2][0]):.1f}" y2="{Y(p[2][1]):.1f}" class="ab"/>')
    pb=r(5.9,6.6,8.7,6.6); g.append(f'<line x1="{X(pb[0][0]):.1f}" y1="{Y(pb[0][1]):.1f}" x2="{X(pb[2][0]):.1f}" y2="{Y(pb[2][1]):.1f}" class="ab" style="stroke:#b85c38"/>')
    g.append(tx(1.1,3.62,"porta balcão 1,60 m","lbx"))
    g.append(tx(6.75,0.4,"entrada","lbxv")); 
    def cot(a,b,y,t): return (f'<line x1="{X(a):.1f}" y1="{Y(y):.1f}" x2="{X(b):.1f}" y2="{Y(y):.1f}" class="cl2"/><line x1="{X(a):.1f}" y1="{Y(y)-5:.1f}" x2="{X(a):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/><line x1="{X(b):.1f}" y1="{Y(y)-5:.1f}" x2="{X(b):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/><text x="{(X(a)+X(b))/2:.1f}" y="{Y(y)-6:.1f}" class="cota">{t}</text>')
    for a,b,tt in ((-6.2,-3.0,"3,20"),(-3.0,-0.6,"2,40"),(-0.6,2.8,"3,40"),(2.8,6.2,"3,40")): g.append(cot(a,b,-6.6,tt))
    g.append(cot(-6.2,6.2,-7.0+0.0,"12,40 m"))
    g.append(f'<text transform="translate({X(6.55):.1f},{Y(-2.4):.1f}) rotate(90)" class="cota">6,60 m</text>')
    g.append(north(w-40,Y(-5.6),15,az_up=57-TH)); g.append('</svg>'); return "".join(g)
out={"impl3":implantacao(),"planta3":planta(),"tab3":[(n,st,round(area(p),2)) for n,st,p in ROOMS],"tot3":round(tot,1)}
json.dump(out,open("desenhos3.json","w"),ensure_ascii=False)
# checagens
cs=[G(*q) for _,_,p in ROOMS for q in p]+[G(*q) for q in VAR]
print("total",round(tot,2),"varanda",area(VAR),"bbox",round(min(c[0] for c in cs),2),round(max(c[0] for c in cs),2),round(min(c[1] for c in cs),2),round(max(c[1] for c in cs),2))
print("cantos dir:",[tuple(round(v,2) for v in G(*q)) for q in ((6.2,-3.3),(6.2,3.3),(6.2,5.8))])
print("exp canto inf esq",[tuple(round(v,2) for v in G(*q)) for q in EXP])
zs=[z(*G(x/4-6.2,y/4-3.3)) for x in range(0,50) for y in range(0,37)]
print("terreno casa+varanda",round(min(zs),2),round(max(zs),2),"piloti",round(FFL-min(zs),2),"corte",round(max(zs)-FFL+0.2,2))
print("rampa",round((z(26.3,0)-FFL)/19.5*100,1))
