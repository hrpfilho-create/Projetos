import math, json, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import desenhos as D1
from terreno import z, W, D
from geo2 import ROOMS, area, L, lr, R, PATH, GAL, MIN, OFI, TANQ, GAR, edge_x, P1
from rot import pts  # só para o diagrama de giros
COL=D1.COL; contours=D1.contours; north=D1.north
def P(p,X,Y): return " ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in p)
def smooth(pts,X,Y,r=2.2):
    d=f"M{X(pts[0][0]):.1f},{Y(pts[0][1]):.1f}"
    for i in range(1,len(pts)-1):
        a,b,c=pts[i-1],pts[i],pts[i+1]
        la=math.dist(a,b); lc=math.dist(b,c); rr=min(r,la/2,lc/2)
        p1=(b[0]+(a[0]-b[0])*rr/la,b[1]+(a[1]-b[1])*rr/la); p2=(b[0]+(c[0]-b[0])*rr/lc,b[1]+(c[1]-b[1])*rr/lc)
        d+=f" L{X(p1[0]):.1f},{Y(p1[1]):.1f} Q{X(b[0]):.1f},{Y(b[1]):.1f} {X(p2[0]):.1f},{Y(p2[1]):.1f}"
    d+=f" L{X(pts[-1][0]):.1f},{Y(pts[-1][1]):.1f}"; return d
def deck_proa():
    # deck-mirante em proa curva entre as alas + faixa de rota ao longo da ala social até a garagem
    li=L(0,12); lo=L(6.4,12)
    return [(7.5,27.5),(edge_x(27.5),27.5),li,lo,(24.3,30.0),(28.3,30.0),(28.3,31.6),(22.0,31.6)], (7.5,30.0), (12.0,32.4), (16.0,31.7)
def implantacao():
    s=20; ox,oy=60,70; w=ox*2+W*s; h=oy+D*s+60
    X=lambda x: ox+x*s; Y=lambda y: oy+y*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Implantação com casa articulada e passeio em serpentina">']
    g.append(f'<rect x="0" y="{oy-46}" width="{w:.0f}" height="34" class="rua"/><text x="{w/2:.0f}" y="{oy-24}" class="ruat">Rua — frente de 28,3 m (voltada a nordeste)</text>')
    g.append(f'<rect x="{X(0)}" y="{Y(31.8)}" width="{W*s}" height="{(D-31.8)*s:.1f}" class="mata"/>')
    g.append(f'<text x="{X(7)}" y="{Y(34.4)}" class="lbm">Mata nativa</text>')
    # pomar: árvores na faixa entre 1º e 2º trechos e junto à rua
    for x,y,r in ((4.5,0.7,.85),(8.2,0.7,.85),(1.0,0.9,.8),(16,2.6,.7),(19.6,3.2,.9),(23.0,3.4,.8),(1.1,10.7,.9),(1.1,15.6,.9),(11.5,0.55,.55)):
        g.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r*s:.1f}" class="arv"/>')
    g.append(f'<text x="{X(19.8)}" y="{Y(4.9)}" class="lbs">pomar</text>')
    # canteiros ao longo dos trechos (horta em curva de nível)
    def yl(i,x):
        (x0,y0),(x1,y1)=PATH[i],PATH[i+1]; return y0+(x-x0)*(y1-y0)/(x1-x0)
    for i,j,xa,xb,offs in ((1,2,12.6,20.0,(-0.7,0.7)),(2,3,4.6,12.2,(-0.8,0.8)),(2,3,16.8,17.2,()) ):
        for o in offs:
            pts=[(x,(yl(i,x)+yl(j,x))/2+o) for x in [xa+(xb-xa)*k/8 for k in range(9)]]
            g.append('<path d="M'+" L".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in pts)+'" class="cant"/>')
    g.append(f'<polygon points="{P(GAL,X,Y)}" class="gal"/><text x="{X(7)}" y="{Y(7.7)}" class="lbs">Galinheiro 9×4</text>')
    g.append(f'<polygon points="{P(MIN,X,Y)}" class="min"/><text x="{X(11.5)}" y="{Y(6.35)}" class="lbx">minh.</text>')
    g.append(f'<polygon points="{P(OFI,X,Y)}" class="ofi"/><text x="{X(21.15)}" y="{Y(10.2)}" class="lbs">Oficina ~21 m²</text>')
    tx,ty,tr=TANQ
    g.append(f'<circle cx="{X(tx)}" cy="{Y(ty)}" r="{tr*s}" class="agua"/><circle cx="{X(tx)}" cy="{Y(ty)}" r="{(tr+0.55)*s}" class="cerca"/><text x="{X(tx)}" y="{Y(ty+0.2)}" class="lbx">tanque</text>')
    g.append(f'<circle cx="{X(21.6)}" cy="{Y(1.6)}" r="{0.85*s}" class="cx"/><text x="{X(21.6)}" y="{Y(3.1)}" class="lbx">caixa</text>')
    # rampa veículos
    g.append(f'<rect x="{X(24.3)}" y="{Y(0)}" width="{4*s}" height="{19.5*s}" class="pav"/>')
    g.append(f'<text transform="translate({X(26.3)+4:.1f},{Y(9.5)}) rotate(90)" class="lbr">Rampa de veículos ≈ 20%</text>')
    # passeio
    g.append(f'<path d="{smooth(PATH,X,Y)}" class="passeio"/>')
    g.append(f'<path d="{smooth(PATH,X,Y)}" class="passeio2"/>')
    g.append(f'<text x="{X(18)}" y="{Y(0.6)-6:.1f}" class="lbd">portão</text>')
    g.append(f'<text x="{X(8.4)}" y="{Y(12.05)}" class="lbs" transform="rotate(-11 {X(8.4):.1f} {Y(12.05):.1f})">horta</text>')
    g.append(f'<text x="{X(16.3)}" y="{Y(6.15)}" class="lbs" transform="rotate(-6 {X(16.3):.1f} {Y(6.15):.1f})">horta</text>')
    # casa
    g.append(f'<path d="M{X(7.5)},{Y(18)} L{X(edge_x(18.0)):.1f},{Y(18)} L{X(edge_x(21.5)):.1f},{Y(21.5)} L{X(7.5)},{Y(21.5)} Z" class="patio"/>')
    g.append(f'<path d="M{X(8.2)},{Y(18)} Q{X(12.5)},{Y(16.6)} {X(16.6)},{Y(17.85)}" class="arr"/>')
    dk,a,b,c=deck_proa()
    g.append(f'<path d="M{P(dk[:1],X,Y)} L{P(dk[1:],X,Y).replace(" "," L")} Q{X(19)},{Y(31.8)} {X(c[0])},{Y(c[1])} Q{X(b[0])},{Y(b[1])} {X(a[0])},{Y(a[1])} Z" class="deck"/>')
    for n,st,p in ROOMS: g.append(f'<polygon points="{P(p,X,Y)}" class="cas" style="fill:{COL[st]}"/>')
    g.append(f'<polygon points="{P(GAR,X,Y)}" class="gar"/>')
    g.append(f'<text x="{X(4.5)}" y="{Y(24.6)}" class="lbb">Íntima</text><text x="{X(12)}" y="{Y(25.6)}" class="lbb">Cuidado</text>')
    cx_,cy_=L(3.2,6)
    g.append(f'<text x="{X(cx_):.1f}" y="{Y(cy_):.1f}" class="lbb" transform="rotate(8 {X(cx_):.1f} {Y(cy_):.1f})">Social</text>')
    g.append(f'<text x="{X(12.6)}" y="{Y(20)}" class="lbs">Pátio de brincar</text><text x="{X(12)}" y="{Y(29.4)}" class="lbs">Mirante</text>')
    g.append(f'<text transform="translate({X(26.3)+5:.1f},{Y(21.0)}) rotate(90)" class="lbs">Garagem em fila</text>')
    g.append(f'<rect x="{X(2.0)}" y="{Y(30.6)}" width="{4.2*s}" height="{1.8*s}" class="fos"/><text x="{X(4.1)}" y="{Y(32.05)}" class="lbx">esgoto</text>')
    g.append(f'<circle cx="{X(25.6)}" cy="{Y(33.6)}" r="{0.7*s}" class="poco"/><text x="{X(25.6)}" y="{Y(35.0)}" class="lbx">poço existente</text>')
    g.append(contours(range(861,871),s,ox,oy))
    g.append(f'<rect x="{ox}" y="{oy}" width="{W*s:.1f}" height="{D*s:.1f}" class="lote"/>')
    g.append(f'<text x="{ox+W*s/2:.1f}" y="{oy+D*s+22:.1f}" class="cota">28,30 m</text>')
    g.append(f'<text transform="translate({ox-14:.1f},{oy+D*s/2:.1f}) rotate(-90)" class="cota">35,30 m · ≈ 999 m²</text>')
    g.append(north(w-30,oy+D*s+30,16)); g.append('</svg>'); return "".join(g)
def planta():
    s=34; ox,oy=30,30; y0=16.6; w=ox*2+W*s; h=oy*2+(32.6-y0)*s
    X=lambda x: ox+x*s; Y=lambda y: oy+(y-y0)*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw" role="img" aria-label="Planta esquemática da casa em H articulado">']
    g.append(f'<rect x="{X(0)}" y="{Y(31.8)}" width="{W*s}" height="{0.8*s}" class="mata"/>')
    g.append(f'<path d="M{X(7.5)},{Y(18)} L{X(edge_x(18.0)):.1f},{Y(18)} L{X(edge_x(21.5)):.1f},{Y(21.5)} L{X(7.5)},{Y(21.5)} Z" class="patio"/>')
    g.append(f'<path d="M{X(7.6)},{Y(17.95)} Q{X(12.5)},{Y(16.75)} {X(16.8)},{Y(17.85)}" class="arr"/>')
    g.append(f'<text x="{X(12.6)}" y="{Y(19.5)}" class="lbs">Pátio de brincar</text><text x="{X(12.6)}" y="{Y(20.3)}" class="lbx">arrimo curvo de pedra + bancos</text>')
    dk,a,b,c=deck_proa()
    g.append(f'<path d="M{P(dk[:1],X,Y)} L{P(dk[1:],X,Y).replace(" "," L")} Q{X(19)},{Y(31.8)} {X(c[0])},{Y(c[1])} Q{X(b[0])},{Y(b[1])} {X(a[0])},{Y(a[1])} Z" class="deck"/>')
    g.append(f'<text x="{X(12)}" y="{Y(29.3)}" class="lbs">Deck-mirante em proa</text><text x="{X(12)}" y="{Y(30.1)}" class="lbx">aponta para a mata</text>')
    g.append(f'<text x="{X(24.8)}" y="{Y(31.0)}" class="lbx">rota plana coberta → garagem</text>')
    g.append(f'<polygon points="{P(GAR,X,Y)}" class="gar"/>')
    for cy in (20.2,25.2): g.append(f'<rect x="{X(25.75):.1f}" y="{Y(cy):.1f}" width="{1.85*s:.1f}" height="{4.5*s:.1f}" rx="10" class="car"/>')
    eb=[L(6.4,1.0),(24.3,19.6),(24.3,30.0),L(6.4,11.6)]
    g.append(f'<polygon points="{P(eb,X,Y)}" class="emb"/>')
    for n,st,p in ROOMS: g.append(f'<polygon points="{P(p,X,Y)}" class="room" style="fill:{COL[st]}"/>')
    # móveis
    def mv(p,cl="mov"): g.append(f'<polygon points="{P(p,X,Y)}" class="{cl}"/>')
    for r in (R(5.0,27.9,6.6,29.95),R(1.9,18.2,2.8,20.1),R(6.2,18.2,7.1,20.1),R(8.0,23.4,9.6,23.9)): mv(r)
    mv(R(11.4,24.6,12.4,26.7),"movh"); mv(R(14.3,23.4,15.9,24.1))
    mv(lr(0.05,0.05,4.35,0.65)); mv(lr(1.0,1.9,3.4,2.8)); mv(lr(1.0,5.5,3.4,6.5)); mv(lr(0.4,8.8,1.2,10.6)); mv(lr(4.9,9.5,6.3,10.1))
    lab={"Serviço e despensa":"Serviço","Banho acessível":"Banho acess.","Rouparia e insumos":"Rouparia","Vest.":"vest."}
    rot={"soc","ser"}; 
    for n,st,p in ROOMS:
        cx=sum(q[0] for q in p)/len(p); cy=sum(q[1] for q in p)/len(p)
        if n=="Suíte casal": cx,cy=5.4,26.4
        if n=="Quarto da idosa": cy=23.75
        if n=="Escritório": cy=25.6
        if n=="Cozinha": cx,cy=L(2.2,3.25)
        if n=="Jantar": cx,cy=L(3.2,7.3)
        if n=="Estar": cx,cy=L(3.2,11.0)
        nm=lab.get(n,n); a=area(p); small=n in lab or n in ("Lavabo","Banho crianças","Banho casal","Closet")
        t=f' transform="rotate(8 {X(cx):.1f} {Y(cy):.1f})"' if st in rot or n=="Lavabo" else ""
        g.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" class="{"lbx" if small else "lbs"}"{t}>{nm}</text>')
        if n!="Vest.": g.append(f'<text x="{X(cx):.1f}" y="{Y(cy)+(17 if small else 20):.1f}" class="lba"{t}>{a:.1f} m²</text>'.replace(".",",",1) if False else f'<text x="{X(cx):.1f}" y="{Y(cy)+(17 if small else 20):.1f}" class="lba"{t}>{f"{a:.1f}".replace(".",",")} m²</text>')
    g.append(f'<text x="{X(11.9)}" y="{Y(27.2)}" class="lbx">leito hospitalar</text>')
    g.append(f'<text x="{X(11.9)}" y="{Y(28.0)}" class="lbx">porta balcão 1,60 m</text>')
    ex_,ey_=L(6.6,6.0); g.append(f'<text x="{X(ex_):.1f}" y="{Y(ey_):.1f}" class="lbxv" transform="rotate(98 {X(ex_):.1f} {Y(ey_):.1f})">entrada e embarque coberto</text>')
    # aberturas
    O=[R(2.2,18,6.8,18),R(1.5,18.6,1.5,20.9),R(7.5,18.5,7.5,21.0),R(1.5,21.9,1.5,22.7),R(1.5,23.7,1.5,24.9),R(1.5,25.9,1.5,27.1),
       R(2.2,30,6.8,30),R(1.5,28,1.5,29.5),R(7.5,28,7.5,29.6),R(7.8,21.5,16.9,21.5),R(7.7,27.5,9.7,27.5),R(10.3,27.5,13.5,27.5),R(14.2,27.5,16.3,27.5)]
    for r in O: g.append(f'<line x1="{X(r[0][0]):.1f}" y1="{Y(r[0][1]):.1f}" x2="{X(r[2][0]):.1f}" y2="{Y(r[2][1]):.1f}" class="ab"/>')
    for (u0,v0),(u1,v1) in (((0.4,0),(4.0,0)),((4.6,0),(6.0,0)),((0,0.5),(0,3.0)),((0,9.0),(0,11.5)),((0.5,12),(5.9,12)),((6.4,4.6),(6.4,7.4))):
        a=L(u0,v0); b=L(u1,v1); g.append(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" class="ab"/>')
    def cot(a,b,y,t): return (f'<line x1="{X(a):.1f}" y1="{Y(y):.1f}" x2="{X(b):.1f}" y2="{Y(y):.1f}" class="cl2"/><line x1="{X(a):.1f}" y1="{Y(y)-5:.1f}" x2="{X(a):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/><line x1="{X(b):.1f}" y1="{Y(y)-5:.1f}" x2="{X(b):.1f}" y2="{Y(y)+5:.1f}" class="cl2"/><text x="{(X(a)+X(b))/2:.1f}" y="{Y(y)-5:.1f}" class="cota">{t}</text>')
    for a,b,t in ((0,1.5,"1,50"),(1.5,7.5,"6,00"),(24.3,28.3,"4,00")): g.append(cot(a,b,17.2,t))
    g.append(f'<text x="{X(12.7)}" y="{Y(17.05)}" class="cota">ala social girada 8° acompanhando a curva de nível</text>')
    g.append(f'<rect x="{X(0)}" y="{Y(16.6)}" width="{W*s:.1f}" height="{16*s}" class="lotec"/>')
    g.append(north(w-40,Y(19.2),15)); g.append('</svg>'); return "".join(g)
def giros():
    s=9; ox,oy=10,10; w=ox*2+W*s; h=oy*2+D*s
    X=lambda x: ox+x*s; Y=lambda y: oy+y*s
    g=[f'<svg viewBox="0 0 {w:.0f} {h:.0f}" class="dw al" role="img" aria-label="Comparação de giros da casa sobre as curvas de nível">']
    g.append(f'<rect x="{X(0)}" y="{Y(31.8)}" width="{W*s}" height="{(D-31.8)*s:.1f}" class="mata"/>')
    g.append(contours(range(861,871),s,ox,oy).replace('class="cl"','class="cl" style="font-size:9px"'))
    H=[(1.9,18,8.3,30),(8.3,21.5,17.9,27.5),(17.9,18,24.3,30)]; cx,cy=13.1,24.0
    def rot(th):
        t=math.radians(th); out=[]
        for x0,y0,x1,y1 in H:
            q=[]
            for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):
                u,v=x-cx,y-cy; q.append((cx+u*math.cos(t)+v*math.sin(t),cy-u*math.sin(t)+v*math.cos(t)))
            out.append(q)
        return out
    for q in rot(20): g.append(f'<polygon points="{P(q,X,Y)}" class="gA"/>')
    for q in rot(-15): g.append(f'<polygon points="{P(q,X,Y)}" class="gB"/>')
    for n,st,p in ROOMS: g.append(f'<polygon points="{P(p,X,Y)}" class="gC"/>')
    g.append(f'<rect x="{ox}" y="{oy}" width="{W*s:.1f}" height="{D*s:.1f}" class="lote"/>')
    g.append('</svg>'); return "".join(g)
out={"impl2":implantacao(),"planta2":planta(),"giros":giros(),
     "tab2":[(n,st,round(area(p),1)) for n,st,p in ROOMS],"tot2":round(sum(area(p) for _,_,p in ROOMS),1)}
json.dump(out,open("desenhos2.json","w"),ensure_ascii=False); print("ok",out["tot2"])
