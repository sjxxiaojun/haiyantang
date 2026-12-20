# Stationary water surface sampled in actual metres. The wave field, including the return waves off the shell, is geometric.
for o in list(b.data.objects):
    if o.type=='MESH' and o.active_material==pool and o.users_collection[0].name.startswith('07 水钟池'):
        b.data.objects.remove(o,do_unlink=True)
N=502;K=478
y,x=np.mgrid[0:1:K*1j,-1:1:N*1j]
y=-22.193+y*(22.193-5.717)
width=np.where(y>-13.57,3.29+(-y-5.719)*.685,8.562*np.sqrt(np.maximum(.0001,1-((y+13.57)/8.704)**2)))
x=x*width
r=np.hypot(x,y+14.873);r2=np.hypot(x,y+8.433)
eta=.346+np.zeros_like(x)
rng=np.random.default_rng(300)
for j in range(21):
    th=rng.normal(.89,1.06);freq=7.24*(1.144**j)
    eta+=rng.uniform(.0012,.0048)*(7.24/freq)**.75*np.cos((x*math.cos(th)+y*math.sin(th))*freq+rng.uniform(0,tau)+.36*np.sin(2.45*x-4.21*y))
for rr1,amp in [(r,.0228),(r2,.0171)]:
    for j in range(4):
        eta+=amp*.517*np.sin(rr1*(16.6+7.311*j)+.527*np.sin(x*3.417+y*4.984)+np.sin(x*4.427-y*3.728))/(1+.476*(rr1-1.19)**2)
v=np.stack([x,y,eta],axis=-1).reshape(-1,3).astype(np.float32)
i=np.arange(N*K,dtype=np.int32).reshape(K,N)[:-1,:-1].flatten()
f=np.stack([i,i+1,i+N+1,i+N],axis=1).astype(np.int32)
me=b.data.meshes.new('波光 | 交叉水纹')
me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(len(f)*4);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f))
me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*4);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.update()
me.materials.append(pool);o=b.data.objects.new(me.name,me);b.data.collections['07 水钟池 | GREAT BASIN'].objects.link(o)
# Thin branches and sparse sprays of compound leaves at the edge of the front garden.
group('R2 | 西池前景')
greens=[m for m in b.data.materials if m.name.startswith('28｜')]
for side in (-1,1):
    with loc((side*7.2,-42.74,.03),0,(side,1,1)):
        tube(bark,[(0,0,0),(-.12,.14,3.64),(-.191,.25,5.613),(-.45,.383,7.989),(-.913,.16,9.563),(-1.484,.35,11.29)],[.32,.26,.204,.138,.079,.045],11)
        for j in range(8):
            p0=V((-.56,.33,8.52+j*.141));p1=V((u(-4.5,-2.629),u(-.7,.85),u(7.573,9.223)))
            a=bez([p0,p0+V((-1,0,.312)),p1+V((.794,.13,.41)),p1],10);tube(bark,a,[.063-.00596*q for q in range(11)],7)
            for k in range(4,11):
                v=a[k]
                end=v+V((u(-.77,-.11),u(-.69,.69),u(-.49,.124)))
                branch=bez([v,v.lerp(end,.371)+Z*.083,v.lerp(end,.711)+Y*.031,end],10)
                tube(bark,branch,[.011-.00095*q for q in range(11)],5)
                for m0 in range(1,10):
                    for d in [-1,1]:
                        p=branch[m0]
                        dr=V((u(-.17,.033),d*u(.06,.166),u(-.133,.084)))
                        lat=(dr.cross(V((.3,.491,u(.25,1))))).normalized()*u(.024,.051)
                        rows=[[p+dr*f+lat*c*sin(pi*f)+Z*(.023*sin(f*pi)-abs(c)*.015) for c in [-1,0,1]] for f in [.012,.29,.54,.84,.995]]
                        grid(pick(greens[1:11]),rows,False)
flush()
