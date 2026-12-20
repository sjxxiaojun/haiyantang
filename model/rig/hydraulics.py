"""Portable Blender playback of the fountain. Use a field on each connected
component, so the complete droplets move without a cache or a frame handler.
The publication renderer resamples the emitters at pixel scale in spray.h.
"""
import bpy as b,numpy as np
from math import pi
def make_flow():
    ng=b.data.node_groups.new("海晏堂 · 飞沫与落水轨迹","GeometryNodeTree")
    ng.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="时间倍率",in_out="INPUT",socket_type="NodeSocketFloat").default_value=1.
    ng.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    def node(name,label,x,y):
        n=ng.nodes.new(name);n.location=(x,y);n.label=label;return n
    def link(a,n,i):
        if isinstance(a,(float,int)):n.inputs[i].default_value=a
        else:ng.links.new(a,n.inputs[i])
    def attr(key,label,x,y,v=False):
        n=node("GeometryNodeInputNamedAttribute",label,x,y)
        n.data_type="FLOAT_VECTOR" if v else "FLOAT";n.inputs["Name"].default_value=key
        return n.outputs["Attribute"]
    def calc(op,a,c,label,x,y):
        n=node('ShaderNodeMath',label,x,y);n.operation=op
        link(a,n,0)
        if c!=None:link(c,n,1)
        return n.outputs[0]
    def vec(op,a,c,label,x,y):
        n=node('ShaderNodeVectorMath',label,x,y);n.operation=op
        link(a,n,0);link(c,n,3 if op=='SCALE' else 1);return n.outputs[0]
    ins=node("NodeGroupInput","源网格与镜头速度",-1230,620)
    tm=node("GeometryNodeInputSceneTime","时间（秒）",-1230,240)
    t=calc('MULTIPLY',tm.outputs["Seconds"],ins.outputs["时间倍率"],'真实时间或慢动作',-1010,410)
    rate=attr("hy_frequency","每秒循环数",-1010,160)
    phase=attr("hy_phase","错开出水时刻",-810,10)
    a=calc('MULTIPLY',t,rate,'射流时间',-800,370)
    a=calc('ADD',a,phase,'喷口延迟',-585,350)
    u=calc('FRACT',a,None,'飞行进度',-365,350)
    b0=calc('SUBTRACT',1.,u,'到达水面剩余进度',-145,210)
    w=calc('MULTIPLY',b0,u,'重力抛物线',50,200)
    rad=calc('MULTIPLY',u,2*pi,'流经水柱',-140,-250)
    ripple=calc('SINE',rad,None,'脉动',74,-245)
    origin=attr('hy_origin','起点偏移',272,853,True)
    delta=attr('hy_travel','喷口到落点',272,621,True)
    lift=attr('hy_gravity','重力与飞行时间',274,130,True)
    var=attr('hy_wave','扰动幅度',279,-273,True)
    step=vec('SCALE',delta,u,'水平方向和落差',491,618)
    up=vec('SCALE',lift,w,'重力项',492,163)
    off=vec('SCALE',var,ripple,'水柱细波',492,-226)
    c=vec('ADD',origin,step,'初速度',700,726)
    d=vec('ADD',up,off,'湍流扰动',700,112)
    e=vec('ADD',c,d,'当前位移',910,408)
    move=node("GeometryNodeSetPosition","每帧求解",1130,708)
    link(ins.outputs['Geometry'],move,'Geometry');link(e,move,'Offset')
    out=node("NodeGroupOutput","输出",1360,724)
    link(move.outputs['Geometry'],out,'Geometry')
    return ng
def attributes(obj,grid,seed):
    m=obj.data;n=len(m.vertices)
    p=np.empty((n,3),np.float32);m.vertices.foreach_get('co',p.ravel())
    ed=np.empty((len(m.edges),2),np.int32);m.edges.foreach_get('vertices',ed.ravel())
    ids=np.arange(n);high=ids.copy()
    np.maximum.at(high,np.minimum(ed[:,0],ed[:,1]),np.maximum(ed[:,0],ed[:,1]))
    starts=np.r_[0,1+np.where(np.maximum.accumulate(high)==ids)[0][:-1]]
    sizes=np.diff(np.r_[starts,n])
    ctr=np.add.reduceat(p,starts,axis=0)/sizes[:,None]
    count=len(sizes)
    rng=np.random.default_rng(seed)
    def rand(a,z):return rng.uniform(a,z,count)
    phase=rand(.001,.999)
    travel=np.zeros_like(ctr)
    start=ctr.copy()
    speed=rand(.61,2.27)
    turn=rand(0,2*pi)
    valid=np.isin(sizes,[20,24,25,28,30,35,36,40,42,48,54])
    tt=speed*2/9.81
    spread=rand(.065,.953)
    travel[:,0]=np.cos(turn)*spread*tt
    travel[:,1]=np.sin(turn)*spread*tt
    start[:,2]-=np.minimum(.114,(ctr[:,2]-.363)*.66)
    source=obj.users_collection[0].name
    if '水线与飞沫' in source or '碎水脊' in source or '压水盘' in source:
        if '水线与飞沫' in source:
            j=int(source.split('| ')[1][:2])-1
            q=np.full(count,j,dtype=int)
        else:
            q=np.argmin(np.linalg.norm(ctr[:,None,:]-grid[None,:,:3],axis=-1),axis=-1)
        a=grid[q,:3];end=grid[q,3:6];alt=grid[q,6]
        prog=np.clip(((ctr-a)[:,:2]*(end-a)[:,:2]).sum(axis=-1)/np.square((end-a)[:,:2]).sum(axis=-1),0,1)
        crown=(np.hypot(ctr[:,0],ctr[:,1]+14.873)<1.684)&(ctr[:,2]<2.31)
        leak=(np.linalg.norm(ctr-a,axis=1)<.262)&(ctr[:,2]<a[:,2]-.022)
        air=~crown & ~leak
        if '压水盘' in source:crown=np.ones(count,dtype=bool);air=~crown
        u=rand(.3,1.08);noz=a.copy()
        noz[:,0]+=np.cos(turn)*.026;noz[:,1]+=np.sin(turn)*.026
        start[air]=noz[air]
        travel[air]=(end-noz+rng.normal(0,.115,ctr.shape))[air]
        tt[air]=(np.sqrt(8*alt/9.81)*(.97+.064*u))[air]
        start[crown,2]=1.255
        tt[crown]=rand(.201,.834)[crown]
        start[leak]=noz[leak];start[leak,2]-=.051
        tt[leak]=rand(.183,.337)[leak]
        travel[leak,2]=-4.905*tt[leak]**2
        travel[leak,:2]*=.37
    elif 'COURSEWORK' in source or obj.get('water_preview'):
        spire=ctr[:,2]>4
        top=(ctr[:,2]>1.4)&~spire
        start[:,2]=np.where(spire,5.813,np.where(top,1.946,.383))
        tt[spire]=rand(.16,.47)[spire]
        tt[~spire]=rand(.097,.41)[~spire]
    elif 'GREAT BASIN' in source:
        start[:,2]=.353;tt=rand(.061,.375)
    elif 'SHELL' in source:
        start[:,2]=np.where(ctr[:,2]<1.6,.36,2.455)
    elif 'CASCADES' in source:
        tt=rand(.102,.311)
    def add(name,array):
        ar=np.ascontiguousarray(array,dtype=np.float32)
        v=ar.ndim>1;key='vector' if v else 'value'
        field=m.attributes.new(name,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
        field.data.foreach_set(key,ar.ravel())
    vtx=np.repeat(valid,sizes);z=np.zeros_like(ctr)
    z[:,2]=4.905*tt*tt
    def expand(q):
        q[~valid]=0;return np.repeat(q,sizes,axis=0)
    add('hy_gravity',expand(z))
    add('hy_origin',expand(start-ctr))
    add('hy_travel',expand(travel))
    freq=np.repeat(1/tt,sizes)
    ph=np.repeat(phase,sizes);a=p[~vtx]
    wave=np.zeros_like(p)
    if len(a):
        v=np.tile([.005,.003,.005],(len(a),1))
        if '水线与飞沫' in source or '碎水脊' in source:v*=.61
        # Slide a crest down a rill, with different phases in neighbouring jets.
        ph[~vtx]=.57*a[:,0]+.918*a[:,1]+2.64*a[:,2]+.032*np.sin(3.1*a[:,0]-1.8*a[:,1])
        freq[~vtx]=6.4+.12*np.sin(a[:,1])
        wave[~vtx]=v
    add('hy_frequency',freq);add('hy_phase',ph);add('hy_wave',wave)
    m.update()
    return int(valid.sum())
def upper(sc):
    # Upper bowl of the two side fountains. Small secondary drops whose
    # centres are advanced together by the same field as the primary spray.
    vs=[];fs=[];rng=np.random.default_rng(3314)
    for sg in [-1,1]:
      for j in range(12):
        a=j*pi/6
        for u in range(67):
            center=np.array([sg*14.034+1.331*np.cos(a),32.76+1.331*np.sin(a),1.946])+rng.normal(0,.033,3)
            r=rng.uniform(.0014,.0087);i0=len(vs)
            for jj in range(4):
                z=(jj/3-.5)*3.08
                for ii in range(5):
                    t=ii*2*pi/5;vs.append(tuple(center+r*np.array([np.cos(t)*np.cos(z),np.sin(t)*np.cos(z),1.68*np.sin(z)])))
                    if jj>0:
                        a1=i0+5*jj+ii;a2=i0+5*jj+(ii+1)%5
                        fs.append((a1-5,a2-5,a2,a1))
    m=b.data.meshes.new('侧池上盘 · 飞溅');m.from_pydata(vs,[],fs);m.update()
    m.materials.append(next(mm for mm in b.data.materials if mm.name.startswith('R2｜微滴 · 细浪')))
    o=b.data.objects.new('侧池上盘 · 二次飞沫',m);o['water_preview']=True;sc.collection.objects.link(o)
def install(scenes):
    ng=make_flow()
    upper(scenes[3])
    grid=np.loadtxt('cache/water')
    done={};hits=0
    for k in (3,10,11):
        for o in scenes[k].objects:
            if o.type!='MESH' or not o.active_material or not o.active_material.name.startswith(('20｜','21｜','R2｜微滴')):continue
            if '袍袖上的水珠' in o.users_collection[0].name:continue
            if o.data.name not in done:done[o.data.name]=attributes(o,grid,35+len(done))
            mod=o.modifiers.new('飞沫 · 自由飞行','NODES');mod.node_group=ng
            speed=next(q.identifier for q in ng.interface.items_tree if q.name=='时间倍率')
            mod[speed]=.192 if k==10 else .888 if k==11 else 1.
            hits+=1
    print('Flow setup:',hits,'emitters,',len(done),'unique meshes and',sum(done.values()),'ballistic components',flush=True)
