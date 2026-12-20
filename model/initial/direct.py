"""Camera negative, coordinates in metres. Sensor 36 x 18. Shots have hard cuts at the boundary."""
from math import pi,sin,cos,radians
import os
names=['西池 · 胶片见晨光','南引 · 弧梯','凌空 · 锡海','东楼 · 窗影','北庭 · 归西','日斜 · 西池','铜马 · 飞泉','星夜 · 水钟']
bounds=[0,168,264,426,522,660,732,852,960]
src={3:((.04,-51.8,5.81),(0,-3.5,6.413),32.5),10:((5.693,-15.614,2.861),(6.18,-10.91,2.19),54.5),11:((.22,-25.092,1.171),(.05,-6.97,4.831),22.11)}
def mix(a,b,f):return a+(b-a)*f
def motion(t,w=.56):return mix(t,t*t*(3-2*t),w)
def frame(f):
    k=next(i for i,e in enumerate(bounds[1:]) if f<e)
    a=(f-bounds[k])/(bounds[k+1]-bounds[k]-1)
    t=motion(a,.41);l=lambda x,y:mix(x,y,t)
    if k==0:
        t=motion(a,.32)
        return (3,(l(-.028,.13),l(-51.8,-50.94),l(5.81,5.746)),(l(-.07,.035),-3.5,l(6.413,6.134)),l(32.58,34.64))
    if k==1:
        t=motion(a,.15);p=radians(l(12,53));r=l(35.,36.4)
        return (4,(r*sin(p),-3.6-r*cos(p),l(6.8,14.3)),(l(.73,3),l(-4.7,-3.7),l(5.77,5.41)),l(26.8,25.6))
    if k==2:
        t=motion(a,.16);p=radians(l(57,160));r=l(58,62)+3.5*sin(t*pi)
        return (5,(r*sin(p),15.7-r*cos(p),l(34.5,40)+7.4*sin(pi*t)),(0,l(11.1,26.8),l(3.4,4.3)),l(24.3,26.94))
    if k==3:
        return (7,(l(6.5,-7.35),67.6+1.7*sin(pi*t),l(4.85,6.43)),(l(1.8,-2),47,l(6.75,6.59)),l(20.8,22.1))
    if k==4:
        t=motion(a,.18);p=radians(l(202,303.3));r=l(62,52.5)
        return (8,(r*sin(p),17.6-r*cos(p),l(40.3,32.8)+7.21*sin(pi*t)),(0,l(28.2,7.5),l(4.85,4.82)),l(25.4,23.52))
    if k==5:
        t=motion(a,.26);p=radians(l(-49.,-20.3));r=l(32.5,29.1)
        return (9,(r*sin(p),-4.7-r*cos(p),l(9.5,4.41)),(l(-2.07,-1.2),l(-5.61,-7.77),l(5.66,4.84)),l(24.1,26.3))
    if k==6:
        return (10,(l(5.665,5.71),l(-15.614,-15.478),l(2.861,2.843)),(l(6.109,6.208),-10.91,l(2.184,2.253)),l(55.95,60.27))
    t=1-(1-a)**1.85
    return (11,(l(.265,.159),l(-25.092,-24.77),l(1.171,1.153)),(l(.081,0),-6.97,l(4.831,4.952)),l(22.31,22.84))
def make():
    os.makedirs('cache',exist_ok=True)
    with open('cache/take','w') as f:
        for j in range(960):
            k,p,a,m=frame(j);print(k,*p,*a,m,file=f)
    with open('cache/axes','w') as f:
        for k,(p,a,m) in src.items(): print(k,*p,*a,m,file=f)
if __name__=='__main__':make()
