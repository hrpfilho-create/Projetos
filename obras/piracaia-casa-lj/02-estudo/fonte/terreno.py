# Modelo de terreno estimado a partir das curvas do print do Google Earth
# x: ao longo da rua (0 = divisa NNO/esquerda, 28.3 = divisa SSE/direita)
# y: profundidade a partir da rua (0 = alinhamento, 35.3 = fundo/mata)
import numpy as np
W,D=28.3,35.3
def c868(x): return 9.4+(3.5-9.4)*x/W
def c866(x): return 16.4+(14.8-16.4)*x/W
def c864(x): return 24.1+(24.0-24.1)*x/13 if x<=13 else 24.0+(29.4-24.0)*(x-13)/(W-13)
def z(x,y):
    ys=[c868(x),c866(x),c864(x)]; zs=[868,866,864]
    if y<=ys[0]: g=(zs[0]-zs[1])/(ys[1]-ys[0]); return 868+g*(ys[0]-y)
    if y<=ys[1]: return 868-2*(y-ys[0])/(ys[1]-ys[0])
    if y<=ys[2]: return 866-2*(y-ys[1])/(ys[2]-ys[1])
    g=2/(ys[2]-ys[1]); return 864-g*(y-ys[2])
if __name__=="__main__":
    for x in (0,2,8.3,14,17.9,24.3,26.3,28.3):
        print(f"x={x:5}: "+"  ".join(f"y{y}={z(x,y):.2f}" for y in (0,5,10,18,19.5,21.5,27.5,30,31.8,35.3)))
    FFL=864.80
    print("\nCorte/piloti em relação ao piso",FFL)
    for nome,(x,y) in {"A canto sup esq":(1.9,18),"A canto inf esq":(1.9,30),"C canto sup":(24.3,18),"C canto inf":(24.3,30),
        "garagem topo":(26.3,19.5),"garagem base":(26.3,30),"deck canto":(8.3,31.8),"deck garagem":(26.3,31.8),"patio sup":(13,18)}.items():
        print(f"{nome:16} terreno {z(x,y):.2f}  dif {z(x,y)-FFL:+.2f}")
    # rampa
    zt=z(26.3,0); print(f"\nrua (x=26.3) ~{zt:.2f}; rampa ate y=19.5: {(zt-FFL)/19.5*100:.1f}%")
