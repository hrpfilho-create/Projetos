import math, json
from terreno import z, W, D
FFL=864.80
# ---------- programa (retângulos pelos eixos, em metros) ----------
R=[ # nome, setor, x0,y0,x1,y1
 ("Quarto crianças","int",1.9,18.0,8.3,21.5),
 ("Circulação + estantes","circ",1.9,21.5,8.3,23.1),
 ("Banho crianças","mol",1.9,23.1,4.5,25.5),
 ("Closet","int",4.5,23.1,7.1,25.1),
 ("Vest.","circ",7.1,23.1,8.3,25.1),
 ("Banho casal","mol",1.9,25.5,4.5,27.5),
 ("Suíte casal","int",[(4.5,25.1),(8.3,25.1),(8.3,30.0),(1.9,30.0),(1.9,27.5),(4.5,27.5)]),
 ("Galeria-biblioteca","circ",8.3,21.5,17.9,23.1),
 ("Escritório","cui",8.3,23.1,11.5,27.5),
 ("Quarto da idosa","cui",11.5,23.1,15.5,27.5),
 ("Banho acessível","mol",15.5,23.1,17.9,25.6),
 ("Rouparia e insumos","cui",15.5,25.6,17.9,27.5),
 ("Cozinha","soc",17.9,18.0,22.3,22.0),
 ("Serviço e despensa","ser",22.3,18.0,24.3,20.6),
 ("Lavabo","mol",22.3,20.6,24.3,22.0),
 ("Jantar","soc",17.9,22.0,24.3,26.0),
 ("Estar","soc",17.9,26.0,24.3,30.0),
]
def area(r):
    if isinstance(r[2],list):
        p=r[2]; return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
    return (r[4]-r[2])*(r[5]-r[3])
def poly(r):
    if isinstance(r[2],list): return r[2]
    x0,y0,x1,y1=r[2:]; return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
tot=sum(area(r) for r in R)
EXT={"Garagem 2 carros em fila + embarque":(24.3,19.5,28.3,30.0),
     "Deck-varanda (fundo)":(8.3,30.0,28.3,31.8),
     "Pátio-deck inferior (entre alas)":(8.3,27.5,17.9,30.0),
     "Pátio de brincar (superior)":(8.3,18.0,17.9,21.5),
     "Oficina de marcenaria":(18.5,6.5,23.8,11.0),
     "Galinheiro":(1.5,6.0,10.5,10.0),
     "Sistema integrado (canteiros, minhocário, tanque)":(1.5,6.0,16.5,15.5),
     "Pomar (faixa da rua)":(0.5,0.5,23.8,5.0),
     "Acesso de veículos":(24.3,0.0,28.3,19.5)}
def ra(k): x0,y0,x1,y1=EXT[k]; return (x1-x0)*(y1-y0)
# sobreposição entre cômodos (checagem)
def inside_rect(r):
    import itertools
    return True
# checagem simples: soma das áreas = área do H
H=6.4*12*2+9.6*6.0
assert abs(tot-H)<0.05, (tot,H)
COL={"soc":"var(--soc)","int":"var(--int)","cui":"var(--cui)","mol":"var(--mol)","ser":"var(--ser)","circ":"var(--circ)"}

def contours(levels, s, ox, oy):
    out=[]
    for L in levels:
        pts=[]
        for i in range(0,57):
            x=W*i/56
            lo,hi=0.0,D
            if not (z(x,lo)>=L>=z(x,hi)): continue
            for _ in range(40):
                m=(lo+hi)/2
                if z(x,m)>L: lo=m
                else: hi=m
            pts.append((x,(lo+hi)/2))
        if len(pts)>1:
            d="M"+" L".join(f"{ox+x*s:.1f},{oy+y*s:.1f}" for x,y in pts)
            major=L%2==0
            out.append(f'<path d="{d}" class="{"cm" if major else "cn"}"/>')
            x,y=pts[len(pts)//3]
            if major: out.append(f'<text x="{ox+x*s:.1f}" y="{oy+y*s-4:.1f}" class="cl">{L}</text>')
    return "".join(out)

def north(cx,cy,r,az_up=57):
    # norte fica az_up graus no sentido anti-horário a partir do "para cima" do desenho
    a=math.radians(-az_up)
    dx,dy=math.sin(a),-math.cos(a)
    tip=(cx+dx*r,cy+dy*r); tail=(cx-dx*r,cy-dy*r)
    px,py=-dy,dx; bx,by=cx+dx*r*.2,cy+dy*r*.2
    p=f"{tip[0]:.1f},{tip[1]:.1f} {bx+px*r*.4:.1f},{by+py*r*.4:.1f} {bx-px*r*.4:.1f},{by-py*r*.4:.1f}"
    return (f'<circle cx="{cx}" cy="{cy}" r="{r*1.25}" class="nb"/><line x1="{tail[0]:.1f}" y1="{tail[1]:.1f}" x2="{bx:.1f}" y2="{by:.1f}" class="cl2" style="stroke-width:2.5"/><polygon points="{p}" class="na"/>'
            f'<text x="{tip[0]+dx*14:.1f}" y="{tip[1]+dy*14+5:.1f}" class="nt">N</text>')

def rect(x0,y0,x1,y1,s,ox,oy,cls="",style=""):
    return f'<rect x="{ox+x0*s:.1f}" y="{oy+y0*s:.1f}" width="{(x1-x0)*s:.1f}" height="{(y1-y0)*s:.1f}" class="{cls}" style="{style}"/>'
def txt(x,y,t,s,ox,oy,cls="lb"):
    return f'<text x="{ox+x*s:.1f}" y="{oy+y*s:.1f}" class="{cls}">{t}</text>'

# ---------------- IMPLANTAÇÃO ----------------
def implantacao():
    s=20; ox,oy=60,70; w=ox*2+W*s; h=oy+D*s+60
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Implantação geral do terreno com curvas de nível estimadas">']
    g.append(f'<rect x="0" y="{oy-46}" width="{w:.0f}" height="34" class="rua"/>')
    g.append(f'<text x="{w/2:.0f}" y="{oy-24}" class="ruat">Rua — frente de 28,3 m (voltada a nordeste)</text>')
    # mata
    g.append(rect(0,31.8,W,D,s,ox,oy,"mata"))
    g.append(txt(9.5,34.3,"Mata nativa (faixa a medir em campo)",s,ox,oy,"lbm"))
    # pomar
    g.append(rect(0.5,0.5,23.8,5.0,s,ox,oy,"verde"))
    for i in range(6):
        for j,yy in enumerate((1.6,3.9)):
            xx=1.8+i*3.9+(1.9 if j else 0)
            if xx<23: g.append(f'<circle cx="{ox+xx*s:.1f}" cy="{oy+yy*s:.1f}" r="{1.0*s:.1f}" class="arv"/>')
    g.append(txt(9.0,3.0,"Pomar",s,ox,oy,"lbb"))
    # sistema integrado
    g.append(rect(1.5,6.0,16.5,15.5,s,ox,oy,"prod"))
    g.append(rect(1.5,6.0,10.5,10.0,s,ox,oy,"gal"))
    g.append(txt(6.0,8.3,"Galinheiro 9×4",s,ox,oy,"lbs"))
    g.append(rect(10.5,6.0,12.6,8.0,s,ox,oy,"min"))
    g.append(txt(11.55,7.25,"minhoc.",s,ox,oy,"lbx"))
    for k,yy in enumerate((11.0,12.6,14.2)):
        g.append(f'<path d="M{ox+2.3*s:.1f},{oy+yy*s:.1f} Q{ox+7.5*s:.1f},{oy+(yy+0.9)*s:.1f} {ox+12.4*s:.1f},{oy+yy*s:.1f}" class="cant"/>')
    g.append(txt(7.2,11.9,"Horta em terraços",s,ox,oy,"lbs"))
    g.append(f'<circle cx="{ox+14.6*s:.1f}" cy="{oy+12.6*s:.1f}" r="{1.6*s:.1f}" class="agua"/>')
    g.append(f'<circle cx="{ox+14.6*s:.1f}" cy="{oy+12.6*s:.1f}" r="{2.1*s:.1f}" class="cerca"/>')
    g.append(txt(14.6,15.3,"tanque cercado",s,ox,oy,"lbx"))
    # oficina e caixa
    g.append(rect(18.5,6.5,23.8,11.0,s,ox,oy,"ofi"))
    g.append(txt(21.15,8.6,"Oficina",s,ox,oy,"lbs")); g.append(txt(21.15,9.7,"~24 m²",s,ox,oy,"lbx"))
    g.append(f'<circle cx="{ox+22.4*s:.1f}" cy="{oy+2.0*s:.1f}" r="{0.9*s:.1f}" class="cx"/>')
    g.append(txt(20.0,2.2,"caixa elevada",s,ox,oy,"lbx"))
    # acesso
    g.append(rect(24.3,0,28.3,19.5,s,ox,oy,"pav"))
    for yy in range(2,19,3):
        g.append(f'<path d="M{ox+26.3*s-6:.1f},{oy+yy*s:.1f} l6,8 l6,-8" class="seta"/>')
    g.append(f'<text transform="translate({ox+26.3*s+4:.1f},{oy+9*s:.1f}) rotate(90)" class="lbr">Rampa de veículos ≈ 20% (desce 3,9 m)</text>')
    # caminho pedestre
    g.append(f'<path d="M{ox+17.4*s:.1f},{oy} L{ox+17.4*s:.1f},{oy+6*s:.1f} L{ox+17.4*s:.1f},{oy+15.8*s:.1f} Q{ox+17.2*s:.1f},{oy+17.6*s:.1f} {ox+15*s:.1f},{oy+18*s:.1f}" class="cam"/>')
    g.append(txt(17.6,16.8,"caminho com degraus (família)",s,ox,oy,"lbxr"))
    # casa
    g.append(rect(8.3,18.0,17.9,21.5,s,ox,oy,"patio"))
    g.append(txt(13.1,19.9,"Pátio de brincar",s,ox,oy,"lbs"))
    g.append(rect(8.3,27.5,17.9,30.0,s,ox,oy,"deck"))
    g.append(rect(8.3,30.0,28.3,31.8,s,ox,oy,"deck"))
    for r in R:
        p=" ".join(f"{ox+x*s:.1f},{oy+y*s:.1f}" for x,y in poly(r))
        g.append(f'<polygon points="{p}" class="cas" style="fill:{COL[r[1]]}"/>')
    g.append(rect(24.3,19.5,28.3,30.0,s,ox,oy,"gar"))
    g.append(txt(5.1,24.6,"Ala íntima",s,ox,oy,"lbb")); g.append(txt(13.1,25.6,"Cuidado",s,ox,oy,"lbb"))
    g.append(txt(21.1,24.6,"Ala social",s,ox,oy,"lbb"))
    g.append(f'<text transform="translate({ox+26.3*s+5:.1f},{oy+21.0*s:.1f}) rotate(90)" class="lbs">Garagem 2 carros em fila</text>')
    g.append(txt(13.1,29.0,"Pátio-mirante",s,ox,oy,"lbs"))
    g.append(txt(18.3,31.2,"Deck-varanda coberto · rota plana garagem ↔ quarto da idosa",s,ox,oy,"lbx"))
    # infraestrutura
    g.append(rect(2.0,30.6,6.2,32.4,s,ox,oy,"fos"))
    g.append(txt(4.1,32.05,"esgoto",s,ox,oy,"lbx"))
    g.append(f'<circle cx="{ox+25.6*s:.1f}" cy="{oy+33.6*s:.1f}" r="{0.7*s:.1f}" class="poco"/>')
    g.append(txt(25.6,35.0,"poço existente",s,ox,oy,"lbx"))
    g.append(f'<line x1="{ox+4.1*s:.1f}" y1="{oy+31.5*s:.1f}" x2="{ox+25.6*s:.1f}" y2="{oy+33.6*s:.1f}" class="dist"/>')
    dd=math.hypot(25.6-4.1,33.6-31.5)
    g.append(txt(14.8,33.3,f"≈ {dd:.0f} m",s,ox,oy,"lbd"))
    g.append(contours(range(861,871),s,ox,oy))
    g.append(f'<rect x="{ox}" y="{oy}" width="{W*s:.1f}" height="{D*s:.1f}" class="lote"/>')
    # cotas
    g.append(f'<text x="{ox+W*s/2:.1f}" y="{oy+D*s+22:.1f}" class="cota">28,30 m</text>')
    g.append(f'<text transform="translate({ox-14:.1f},{oy+D*s/2:.1f}) rotate(-90)" class="cota">35,30 m · ≈ 999 m²</text>')
    g.append(north(w-30,oy+D*s+30,16))
    g.append('</svg>')
    return "".join(g)

# ---------------- PLANTA ----------------
def planta():
    s=34; ox,oy=30,30; x0,y0=0,16.6; w=ox*2+W*s; h=oy*2+(32.6-y0)*s
    X=lambda x: ox+x*s; Y=lambda y: oy+(y-y0)*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Planta esquemática da casa em H com cômodos e áreas">']
    def rc(a,b,c,d,cls,st=""): return f'<rect x="{X(a):.1f}" y="{Y(b):.1f}" width="{(c-a)*s:.1f}" height="{(d-b)*s:.1f}" class="{cls}" style="{st}"/>'
    def tx(x,y,t,cls="lb"): return f'<text x="{X(x):.1f}" y="{Y(y):.1f}" class="{cls}">{t}</text>'
    g.append(rc(0,31.8,W,32.6,"mata"))
    g.append(rc(8.3,18.0,17.9,21.5,"patio")); g.append(tx(13.1,19.6,"Pátio de brincar","lbs")); g.append(tx(13.1,20.5,"sol da manhã · visto da cozinha","lbx"))
    g.append(rc(8.3,27.5,17.9,30.0,"deck")); g.append(rc(8.3,30.0,28.3,31.8,"deck"))
    g.append(tx(13.1,29.0,"Pátio-mirante (deck)","lbs")); g.append(tx(19.5,31.1,"Deck-varanda 1,80 m — rota plana e coberta","lbx"))
    g.append(rc(24.3,19.5,28.3,30.0,"gar"))
    for cy in (20.2,25.2):
        g.append(f'<rect x="{X(25.75):.1f}" y="{Y(cy):.1f}" width="{1.85*s:.1f}" height="{4.5*s:.1f}" rx="10" class="car"/>')
    g.append(f'<text transform="translate({X(27.95):.1f},{Y(24.7):.1f}) rotate(90)" class="lbx">Garagem em fila · faixa de embarque 1,20 m</text>')
    for r in R:
        p=" ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in poly(r))
        g.append(f'<polygon points="{p}" class="room" style="fill:{COL[r[1]]}"/>')
    # móveis
    F=[(5.6,27.9,7.2,29.95,"mov"),(2.3,18.2,3.2,20.1,"mov"),(7.0,18.2,7.9,20.1,"mov"),
       (12.9,24.6,13.9,26.7,"movh"),(8.6,23.4,10.2,24.1,"mov"),(18.9,23.5,21.4,24.5,"mov"),
       (18.3,28.2,19.1,29.8,"mov"),(22.6,28.8,24.1,29.4,"mov"),(19.0,19.9,21.3,20.8,"mov"),(17.95,18.05,22.25,18.65,"mov")]
    for a,b,c,d,cl in F: g.append(rc(a,b,c,d,cl))
    for r in R:
        if isinstance(r[2],list): cx,cy=5.1,28.9
        else: cx,cy=(r[2]+r[4])/2,(r[3]+r[5])/2
        if r[0] in ("Vest.",): g.append(tx(cx,cy+0.1,"vest.","lbx")); continue
        nm={"Serviço e despensa":"Serviço","Banho acessível":"Banho acess.","Rouparia e insumos":"Rouparia","Banho crianças":"Banho crianças"}.get(r[0],r[0]); a=area(r)
        if r[0]=="Quarto da idosa": cy=23.75
        if r[0]=="Jantar": cy=25.3
        if r[0]=="Cozinha": cy=21.15
        if r[0]=="Estar": cy=27.4
        if r[0]=="Suíte casal": cy=26.4; cx=6.4
        if r[0]=="Escritório": cy=25.6
        sm = (r[4]-r[2] if not isinstance(r[2],list) else 9)<2.7
        g.append(tx(cx,cy,nm,"lbx" if sm else "lbs"))
        g.append(tx(cx,cy+(0.5 if sm else 0.6),f"{a:.1f} m²".replace(".",","),"lba"))
    g.append(tx(13.4,27.2,"leito hospitalar","lbx")); g.append(tx(20.15,23.2,"mesa 8 lugares","lbx"))
    g.append(tx(21.0,29.4,"piano · TV","lbx")); g.append(tx(20.15,19.7,"ilha / refeições rápidas","lbx"))
    # aberturas principais (traços grossos)
    O=[(2.6,18.0,7.6,18.0),(1.9,18.6,1.9,20.9),(8.3,18.5,8.3,21.0),(1.9,21.9,1.9,22.7),(1.9,23.7,1.9,24.9),(1.9,25.9,1.9,27.1),
       (2.6,30.0,7.6,30.0),(1.9,28.0,1.9,29.5),(8.3,28.0,8.3,29.6),(8.6,21.5,17.6,21.5),(8.6,27.5,11.2,27.5),(11.9,27.5,15.1,27.5),
       (18.4,18.0,22.0,18.0),(17.9,18.5,17.9,21.0),(17.9,28.0,17.9,29.6),(18.4,30.0,23.9,30.0),(22.6,18.0,24.0,18.0),(24.3,22.6,24.3,25.4)]
    for a,b,c,d in O: g.append(f'<line x1="{X(a):.1f}" y1="{Y(b):.1f}" x2="{X(c):.1f}" y2="{Y(d):.1f}" class="ab"/>')
    g.append(tx(24.05,24.2,"entrada","lbxv"))
    g.append(tx(13.5,27.95,"porta balcão 1,60 m","lbx"))
    # cotas gerais
    def cot(a,b,y,t):
        return (f'<line x1="{X(a):.1f}" y1="{Y(y):.1f}" x2="{X(b):.1f}" y2="{Y(y):.1f}" class="cl2"/>'
                f'<line x1="{X(a):.1f}" y1="{Y(y)-5:.1f}" x2="{X(a):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/><line x1="{X(b):.1f}" y1="{Y(y)-5:.1f}" x2="{X(b):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/>'
                f'<text x="{(X(a)+X(b))/2:.1f}" y="{Y(y)-5:.1f}" class="cota">{t}</text>')
    for a,b,t in ((0,1.9,"1,90"),(1.9,8.3,"6,40"),(8.3,17.9,"9,60"),(17.9,24.3,"6,40"),(24.3,28.3,"4,00")):
        g.append(cot(a,b,17.2,t))
    g.append(f'<text transform="translate({X(1.2):.1f},{Y(24):.1f}) rotate(-90)" class="cota">12,00</text>')
    g.append(f'<line x1="0" y1="{Y(16.6):.1f}" x2="0" y2="0"/>')
    g.append(f'<rect x="{X(0):.1f}" y="{Y(16.6):.1f}" width="{W*s:.1f}" height="{(32.6-16.6)*s:.1f}" class="lotec"/>')
    g.append(north(w-40,Y(19.2),15))
    g.append('</svg>')
    return "".join(g)

# ---------------- CORTE ----------------
def corte():
    s=17; vs=17; ox,oy=40,20; zmax,zmin=871.5,860.5
    w=ox*2+D*s; h=oy*2+(zmax-zmin)*vs+30
    X=lambda y: ox+y*s; Z=lambda e: oy+(zmax-e)*vs
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Corte esquemático pelo eixo do terreno">']
    xs=[i*0.25 for i in range(0,int(D/0.25)+1)]
    tr=" L".join(f"{X(y):.1f},{Z(z(13,y)):.1f}" for y in xs)
    g.append(f'<path d="M{X(0):.1f},{Z(zmin):.1f} L{tr} L{X(D):.1f},{Z(zmin):.1f} Z" class="solo"/>')
    tr2=" L".join(f"{X(y):.1f},{Z(z(26.3,y)):.1f}" for y in xs)
    g.append(f'<path d="M{tr2}" class="perfil2"/>')
    g.append(f'<path d="M{X(0):.1f},{Z(z(26.3,0)):.1f} L{X(19.5):.1f},{Z(FFL):.1f}" class="rampa"/>')
    g.append(f'<text x="{X(1.0):.1f}" y="{Z(861.9):.1f}" class="lbxr">rampa ≈ 20% (tracejado: terreno na divisa direita)</text>')
    # árvores
    for y,hh in ((2.2,3.5),(4.0,3.0)):
        e=z(13,y); g.append(f'<line x1="{X(y):.1f}" y1="{Z(e):.1f}" x2="{X(y):.1f}" y2="{Z(e+hh*0.55):.1f}" class="tronco"/><circle cx="{X(y):.1f}" cy="{Z(e+hh*0.7):.1f}" r="{1.3*s:.1f}" class="arv"/>')
    for y in (32.5,34.2):
        e=z(13,y); g.append(f'<line x1="{X(y):.1f}" y1="{Z(e):.1f}" x2="{X(y):.1f}" y2="{Z(e+5):.1f}" class="tronco"/><circle cx="{X(y):.1f}" cy="{Z(e+6.5):.1f}" r="{2.0*s:.1f}" class="mat2"/>')
    # terraços horta
    for y0_,y1_ in ((6,9.5),(9.5,12.5),(12.5,15.5)):
        e=z(13,(y0_+y1_)/2); g.append(f'<path d="M{X(y0_):.1f},{Z(e):.1f} L{X(y1_):.1f},{Z(e):.1f} L{X(y1_):.1f},{Z(z(13,y1_)):.1f}" class="terr"/>')
    g.append(f'<text x="{X(9.0):.1f}" y="{Z(868.9):.1f}" class="lbx">horta em terraços</text>')
    # pátio superior e muro
    g.append(f'<path d="M{X(15.5):.1f},{Z(z(13,15.5)):.1f} L{X(17.6):.1f},{Z(z(13,17.6)):.1f} L{X(17.6):.1f},{Z(FFL-0.15):.1f} L{X(21.5):.1f},{Z(FFL-0.15):.1f}" class="patio2"/>')
    g.append(f'<text x="{X(13.0):.1f}" y="{Z(863.7):.1f}" class="lbxr">arrimo baixo ≈ 0,8 m + dreno</text>')
    # piso casa + deck
    g.append(f'<rect x="{X(21.5):.1f}" y="{Z(FFL):.1f}" width="{(27.5-21.5)*s:.1f}" height="{0.3*vs:.1f}" class="laje"/>')
    g.append(f'<rect x="{X(27.5):.1f}" y="{Z(FFL):.1f}" width="{(31.8-27.5)*s:.1f}" height="{0.2*vs:.1f}" class="deckc"/>')
    for y in (21.5,24.5,27.5,29.6,31.8):
        e=z(13,y)
        if e<FFL-0.2: g.append(f'<line x1="{X(y):.1f}" y1="{Z(FFL-0.3):.1f}" x2="{X(y):.1f}" y2="{Z(e-0.6):.1f}" class="pil"/>')
    g.append(f'<line x1="{X(31.8):.1f}" y1="{Z(FFL):.1f}" x2="{X(31.8):.1f}" y2="{Z(FFL+1.1):.1f}" class="gc"/>')
    # paredes e cobertura: galeria baixa + corpo alto com janela alta (lanternim)
    g.append(f'<line x1="{X(21.5):.1f}" y1="{Z(FFL):.1f}" x2="{X(21.5):.1f}" y2="{Z(FFL+2.6):.1f}" class="par"/>')
    g.append(f'<line x1="{X(23.1):.1f}" y1="{Z(FFL):.1f}" x2="{X(23.1):.1f}" y2="{Z(FFL+3.6):.1f}" class="par"/>')
    g.append(f'<line x1="{X(27.5):.1f}" y1="{Z(FFL):.1f}" x2="{X(27.5):.1f}" y2="{Z(FFL+2.8):.1f}" class="par"/>')
    g.append(f'<path d="M{X(20.3):.1f},{Z(FFL+2.45):.1f} L{X(23.4):.1f},{Z(FFL+2.85):.1f}" class="tel"/>')
    g.append(f'<path d="M{X(22.8):.1f},{Z(FFL+3.75):.1f} L{X(30.5):.1f},{Z(FFL+2.6):.1f}" class="tel"/>')
    g.append(f'<rect x="{X(23.1)-3:.1f}" y="{Z(FFL+3.55):.1f}" width="6" height="{0.65*vs:.1f}" class="jan"/>')
    g.append(f'<path d="M{X(25.2):.1f},{Z(FFL+1.6):.1f} C{X(24.4):.1f},{Z(FFL+2.8):.1f} {X(23.6):.1f},{Z(FFL+3.4):.1f} {X(22.4):.1f},{Z(FFL+4.4):.1f}" class="ar"/>')
    g.append(f'<text x="{X(24.5):.1f}" y="{Z(FFL+5.6):.1f}" class="lbx">janela alta: luz da manhã e saída do ar quente</text>')
    g.append(f'<text x="{X(25.4):.1f}" y="{Z(FFL+1.4):.1f}" class="lbx">quarto da idosa</text>')
    g.append(f'<text x="{X(30.7):.1f}" y="{Z(FFL+0.5):.1f}" class="lbx">deck</text>')
    # pessoa
    px=X(29.4); pe=Z(FFL)
    g.append(f'<circle cx="{px:.1f}" cy="{pe-1.62*vs:.1f}" r="{0.13*vs:.1f}" class="pes"/><line x1="{px:.1f}" y1="{pe-1.45*vs:.1f}" x2="{px:.1f}" y2="{pe-0.8*vs:.1f}" class="pesl"/><path d="M{px-5:.1f},{pe:.1f} L{px:.1f},{pe-0.8*vs:.1f} L{px+5:.1f},{pe:.1f}" class="pesl"/>')
    # nível
    g.append(f'<line x1="{X(18):.1f}" y1="{Z(FFL):.1f}" x2="{X(33.5):.1f}" y2="{Z(FFL):.1f}" class="niv"/>')
    g.append(f'<text x="{X(33.6):.1f}" y="{Z(FFL)+4:.1f}" class="lbn">piso 864,80</text>')
    g.append(f'<text x="{X(25.0):.1f}" y="{Z(861.3):.1f}" class="lbxr">pilotis até ≈ 2,7 m</text>')
    # escala de cotas
    for e in range(861,872):
        g.append(f'<line x1="{ox-8}" y1="{Z(e):.1f}" x2="{ox-2}" y2="{Z(e):.1f}" class="cl2"/><text x="{ox-11}" y="{Z(e)+4:.1f}" class="lbe">{e}</text>')
    g.append(f'<text x="{X(0.3):.1f}" y="{Z(zmin)+18:.1f}" class="lbx">rua</text><text x="{X(D)-30:.1f}" y="{Z(zmin)+18:.1f}" class="lbx">fundo</text>')
    g.append('</svg>')
    return "".join(g)

# ---------------- ALTERNATIVAS (diagramas) ----------------
def alt(kind):
    s=7.2; ox,oy=6,6; w=ox*2+W*s; h=oy*2+D*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw al" role="img" aria-label="Diagrama de implantação">']
    g.append(rect(0,31.8,W,D,s,ox,oy,"mata")); g.append(rect(0.5,0.5,23.8,5,s,ox,oy,"verde"))
    g.append(rect(24.3,0,28.3,19.5,s,ox,oy,"pav"))
    def b(a,bb,c,d,cl): g.append(rect(a,bb,c,d,s,ox,oy,"cas",f"fill:var(--{cl})"))
    if kind=="A":
        b(1.9,21.0,8.3,29.6,"int"); b(8.3,21.0,14.7,29.6,"cui"); b(14.7,21.0,24.3,29.6,"soc")
        g.append(rect(1.9,19.6,24.3,21.0,s,ox,oy,"deck")); g.append(rect(24.3,19.5,28.3,30,s,ox,oy,"gar"))
        g.append(rect(1.5,7,22,15.5,s,ox,oy,"prod"))
    if kind=="B":
        for r in R:
            p=" ".join(f"{ox+x*s:.1f},{oy+y*s:.1f}" for x,y in poly(r)); g.append(f'<polygon points="{p}" class="cas" style="fill:{COL[r[1]]};stroke-width:.5"/>')
        g.append(rect(8.3,27.5,17.9,31.8,s,ox,oy,"deck")); g.append(rect(17.9,30,28.3,31.8,s,ox,oy,"deck"))
        g.append(rect(24.3,19.5,28.3,30,s,ox,oy,"gar")); g.append(rect(1.5,6,16.5,15.5,s,ox,oy,"prod")); g.append(rect(18.5,6.5,23.8,11,s,ox,oy,"ofi"))
    if kind=="C":
        b(2.0,24.0,9.0,31.0,"int"); b(11.0,21.5,17.5,28.0,"cui"); b(18.5,17.5,24.3,25.5,"soc")
        g.append(rect(9.0,26.0,11.0,27.5,s,ox,oy,"deck")); g.append(rect(17.5,23.0,18.5,24.5,s,ox,oy,"deck"))
        g.append(rect(24.3,15.5,28.3,24,s,ox,oy,"gar")); g.append(rect(1.5,7,16,17,s,ox,oy,"prod"))
    g.append(contours(range(862,871,2),s,ox,oy).replace('class="cl"','class="cl" style="display:none"'))
    g.append(f'<rect x="{ox}" y="{oy}" width="{W*s:.1f}" height="{D*s:.1f}" class="lote"/>')
    g.append('</svg>'); return "".join(g)

out={"impl":implantacao(),"planta":planta(),"corte":corte(),"altA":alt("A"),"altB":alt("B"),"altC":alt("C")}
tab=[(r[0],r[1],round(area(r),1)) for r in R]
out["tab"]=tab; out["tot"]=round(tot,1)
out["ext"]={k:round(ra(k),1) for k in EXT}
json.dump(out,open("desenhos.json","w"),ensure_ascii=False)
print("total casa",round(tot,1))
for t in tab: print(t)
print(out["ext"])
