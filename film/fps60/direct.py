"""Haiyantang. West, south, east. Apertures and details. Unbroken 360-degree crane shot."""
from math import pi,sin,cos,radians
import os
names=['西 · 水钟与弧梯','南 · 双楼并立','东 · 中轴','西 · 宫窗照树','南 · 琉璃脊','东 · 额饰与花窗','北 · 叠水','西 · 铜首','环园 · 三百六十度','西池 · 星夜']
bounds=[0,108,189,270,354,414,474,534,612,912,1008]
src={3:((.04,-51.8,5.81),(0,-3.5,6.413),32.5),10:((5.693,-15.614,2.861),(6.18,-10.91,2.19),54.5),11:((.22,-25.092,1.171),(.05,-6.97,4.831),22.11)}
def mix(a,b,f):return a+(b-a)*f
def motion(t,w=.56):return mix(t,t*t*(3-2*t),w)
def frame(f):
    k=next(i for i,e in enumerate(bounds[1:]) if f<e)
    a=(f-bounds[k])/(bounds[k+1]-bounds[k]-1)
    t=motion(a,.46);l=lambda x,y:mix(x,y,t)
    if k==0:
        return (3,(l(-.028,.13),l(-51.8,-50.94),l(5.81,5.746)),(l(-.07,.035),-3.5,l(6.413,6.134)),l(32.58,34.64))
    if k==1:
        return (4,(l(55.5,52.5),l(7.4,11.65),l(37.72,38.41)),(0,18.96,3.72),l(24.15,23.75))
    if k==2:
        return (7,(l(2.55,-1.35),l(73.8,71.4),l(4.21,4.06)),(l(.65,-.43),47.22,6.82),l(23.15,23.79))
    if k==3:
        return (12,(l(-11.88,-8.68),l(-6.26,-5.56),l(6.68,7.16)),(l(-9.39,-8.23),1.49,l(7.8,7.76)),l(35.58,37.47))
    if k==4:
        return (13,(l(29.75,28.69),l(-5.96,-1.94),l(15.38,14.62)),(l(20.03,19.3),l(2.04,3.57),l(12.87,13.42)),l(34.95,32.1))
    if k==5:
        return (14,(l(3.4,.79),l(60.15,59.4),l(7.13,7.61)),(l(.69,-.1),49.04,l(11.06,11.64)),l(32.4,34.6))
    if k==6:
        return (15,(l(-19.52,-19.73),l(39.71,36.615),l(3.79,3.331)),(-13.84,32.71,l(3.045,3.208)),l(22.7,20.41))
    if k==7:
        return (10,(l(5.665,5.71),l(-15.614,-15.478),l(2.861,2.843)),(l(6.109,6.208),-10.91,l(2.184,2.253)),l(55.95,60.27))
    if k==8:
        t=motion(a,.235);p=2*pi*t;z=sin(pi*t)**2
        r=66+3.55*z-1.9*sin(p)**2
        lift=sin(pi*min(1,t/.31)*.5)**2*sin(pi*min(1,(1-t)/.30)*.5)**2
        cy=15.75
        return (16,(r*sin(p),cy-r*cos(p),11.85+32.55*lift+4.23*z),(0,cy-12.38*cos(p)-7.78*(1-lift),5.75-.73*lift),23.88+.81*cos(p)**2-3.27*z**3+5.1*(1-lift))
    t=1-(1-a)**1.85
    return (11,(l(.265,.159),l(-25.092,-24.77),l(1.171,1.153)),(l(.081,0),-6.97,l(4.831,4.952)),l(22.31,22.84))
timings=[0,270,473,675,885,1035,1185,1335,1530,2280,2520]
def take(f):
    scene=next(i for i,z in enumerate(timings[1:]) if f<z)
    original=bounds[scene]+(f-timings[scene])*(bounds[scene+1]-1-bounds[scene])/(timings[scene+1]-timings[scene]-1)
    return (*frame(original),original)
def make():
    os.makedirs('cache',exist_ok=True)
    with open('cache/take','w') as f:
        for j in range(timings[-1]):
            k,p,a,m,t=take(j);print(k,*p,*a,m,t,file=f)
    with open('cache/axes','w') as f:
        for k,(p,a,m) in src.items(): print(k,*p,*a,m,file=f)
if __name__=='__main__':make()
