from terreno import z
import math
def avalia(pts,z0,z1):
    L=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pts,pts[1:])]; T=sum(L)
    i=(z0-z1)/T; s=0; worst=0; out=[]
    for (a,b),l in zip(zip(pts,pts[1:]),L):
        for k in range(11):
            t=k/10; x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t
            zp=z0-(s+l*t)*i; d=zp-z(x,y); worst=max(worst,abs(d)); out.append(round(d,2))
        s+=l
    return T,i,worst,min(out),max(out)
if __name__=="__main__":
    for P in ([(16,0.3),(2.5,4.5),(22,9.5),(3,13.5),(8.5,16.8),(10.5,18.3)],
              [(16,0.3),(2.5,4.0),(22.5,8.5),(2.8,12.5),(13,16.2),(12,18.2)],
              [(18,0.3),(3,3.5),(22.5,7.5),(3,11.5),(21.5,15.6),(16.5,18.3)]):
        T,i,w,mn,mx=avalia(P,869.2,864.65); print(f"L={T:.1f} m  i={i*100:.1f}%  aterro/corte max {mx:+.2f}/{mn:+.2f}")
