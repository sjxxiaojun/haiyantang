# -*- coding: utf-8 -*-
# 海晏堂 · 午正 | geometry, surface and camera study. Blender 4.3 | no external assets
import os,sys,math,random,contextlib,time,collections,functools
from math import sin,cos,pi,tau,radians,hypot,sqrt,exp,atan2
import bpy as b,numpy as np
from mathutils import Vector as V, Matrix as M, Euler
base=os.path.dirname(os.path.abspath(__file__))
path=lambda x:os.path.join(base,x)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene; s.render.engine='CYCLES';s.render.fps=24;s.frame_end=960
s.cycles.samples=32;s.cycles.use_denoising=False
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=5
s.cycles.transparent_max_bounces=8;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
s.cycles.sample_clamp_indirect=4;s.cycles.blur_glossy=0.6
s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=960
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-0.39
s.render.image_settings.file_format='PNG'
s.unit_settings.system='METRIC'
random.seed(1759);u=random.uniform;pick=random.choice;rr=random.random
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def col(c):
    if not isinstance(c,str):return c
    return tuple((((int(c[i:i+2],16)/255+0.055)/1.055)**2.4) for i in (0,2,4))+(1.,)
def nd(tree,typ,xy,**kw):
    n=tree.nodes.new(typ);n.location=xy
    for k,v in kw.items():setattr(n,k,v)
    return n
def put(tree,a,n,i):
    if isinstance(a,b.types.NodeSocket):tree.links.new(a,n.inputs[i])
    else:n.inputs[i].default_value=a
def noise(tree,vec,sc,de,rough=.59,dist=.0,xy=(-750,0)):
    n=nd(tree,'ShaderNodeTexNoise',xy)
    for k,v in [(0,vec),('Scale',sc),('Detail',de),('Roughness',rough),('Distortion',dist)]:put(tree,v,n,k)
    return n.outputs[0]
def ramp(t,fac,colors,xy=(-450,150)):
    n=nd(t,'ShaderNodeValToRGB',xy);put(t,fac,n,0)
    for j,(f,c) in enumerate(colors):
        p=n.color_ramp.elements[j] if j<2 else n.color_ramp.elements.new(f)
        p.position=f;p.color=col(c)
    return n.outputs[0]
def vm(t,v,op,q,xy):
    n=nd(t,'ShaderNodeVectorMath',xy,operation=op)
    put(t,v,n,0);put(t,q,n,1);return n.outputs[0]
def mix(t,fac,a,b,op='MIX',xy=(-160,0)):
    n=nd(t,'ShaderNodeMixRGB',xy,blend_type=op)
    for i,k in enumerate([fac,a,b]):put(t,k,n,i)
    return n.outputs[0]
def mat(name,c,rough=.56,metal=0,alt=None,sc=2,bump=0,freq=72,coat=0,trans=0,emis=0,leaf=False):
    m=b.data.materials.new(name);m.diffuse_color=col(c);m.use_nodes=True;t=m.node_tree
    sh=t.nodes.get('Principled BSDF');sh.location=(250,120);t.nodes.get('Material Output').location=(610,150)
    C=col(c);tc=nd(t,'ShaderNodeTexCoord',(-1120,150)).outputs['Object']
    if alt:
        nf=noise(t,tc,sc,5,.63,.23,(-870,320))
        C=ramp(t,nf,[(.24,col(alt)),(.72,col(c))],(-560,305))
    for slot,val in [('Base Color',C),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.21),('Transmission Weight',trans)]:
        put(t,val,sh,slot)
    if bump:
        bf=noise(t,tc,freq,3,.64,.27,(-820,-60));bp=nd(t,'ShaderNodeBump',(-70,-140))
        put(t,bf,bp,'Height');put(t,.52,bp,'Strength');put(t,bump,bp,'Distance');put(t,bp.outputs[0],sh,'Normal')
        put(t,ramp(t,bf,[(.2,(rough*.7,)*3+(1,)),(.8,(min(1,rough*1.37),)*3+(1,))],(-510,-20)),sh,'Roughness')
    if emis:
        put(t,C,sh,'Emission Color');put(t,emis,sh,'Emission Strength')
    if leaf:
        tr=nd(t,'ShaderNodeBsdfTranslucent',(40,-320));put(t,C,tr,'Color')
        mm=nd(t,'ShaderNodeMixShader',(560,-40));put(t,.30,mm,0);put(t,sh.outputs[0],mm,1);put(t,tr.outputs[0],mm,2);put(t,mm.outputs[0],t.nodes['Material Output'],0)
    return m
iv=mat('01｜汉白玉 · 象牙白','eee5cf',.47,0,'a49a88',3.7,.0036)
lim=mat('02｜细凿花岗岩','dccab1',.61,0,'97897d',2.35,.004)
shad=mat('03｜旧缝 · 冷灰','a59b8a',.72,0,'686056',1.4,.005)
tuff=mat('04｜浅赭抹灰','da9767',.72,0,'915032',2.06,.0053)
fr=mat('05｜粉墙','ead5b1',.69,0,'b7a077',1.13,.004)
coral=mat('06｜铁朱灰塑','af5333',.6,0,'78311f',3,.0025)
gold=mat('07｜旧赤金','f6bf55',.32,.81,'a06222',4,.0016,94,.16)
bronze=mat('08｜铸铜 · 棕黑','b87640',.34,.84,'261911',4.2,.002,125,.19)
dark=mat('09｜雕花阴刻','382319',.49,.18,'150e0b',5,.002)
lac=mat('10｜朱褐木髹漆','8b301b',.29,.08,'3c140e',3,.0016,52,.23)
verd=mat('11｜孔雀绿釉','219080',.24,.12,'0d483f',3,.0013,57,.34)
blue=mat('12｜宝蓝釉','185377',.23,.21,'112b40',5,.0015,72,.26)
och=mat('13｜黄琉璃脊','f7b842',.27,.14,'a35a14',2,.0013,95,.30)
glass=mat('14｜宫窗 · 青黑玻璃','243437',.096,.51,'030907',.68,.009,3,.45)
def glass_adjust(m):
    nds=m.node_tree.nodes
    for n in nds:
        if n.type=='BSDF_PRINCIPLED':n.inputs['IOR'].default_value=1.68
glass_adjust(glass)
slates=[mat('15｜御道石 · %02d'%i,c,.54,0,a,2.8,.0064,57) for i,(c,a) in enumerate([('caba9e','8b8375'),('bbb19f','958570'),('c9c1ab','8b867e'),('b7afa2','867d72'),('d3c5b0','938e86')])]
tile=[mat('16｜筒瓦 · %02d'%i,c,.25,.12,a,2,.001,38,.29) for i,(c,a) in enumerate([('22766c','103938'),('176451','0e3d32'),('248578','053939'),('247a6c','114b48')])]
wet=mat('17｜沁水青石','aa9f7e',.30,.13,'4e5542',4,.006,110,.27)
bed=mat('18｜池底 · 石青','4b7464',.46,.15,'163135',1.3,.007,36)
pool=mat('19｜泉池 · 风纹','94b8ab',.074,.09,'3f645d',.76,0,42,.06,.731)
jet=mat('20｜涌泉 · 飞沫','feffff',.061,.01,'daf5ee',3,.0097,98,.13,.982,.027)
white=mat('21｜白浪','ffffff',.129,.06,'cfddd7',8,.014,46,.14,.48,.312)
for m in (pool,jet):
    t=m.node_tree;ps=t.nodes['Principled BSDF'];ps.inputs['IOR'].default_value=1.333
    lp=nd(t,'ShaderNodeLightPath',(120,690));tr=nd(t,'ShaderNodeBsdfTransparent',(440,-70))
    ms=nd(t,'ShaderNodeMixShader',(720,380));put(t,lp.outputs['Is Shadow Ray'],ms,0)
    put(t,ps.outputs[0],ms,1);put(t,tr.outputs[0],ms,2);put(t,ms.outputs[0],t.nodes['Material Output'],0)
    t.nodes['Material Output'].location=(970,350)
t=pool.node_tree;tc=nd(t,'ShaderNodeTexCoord',(-1370,-280)).outputs['Object']
wp=vm(t,tc,'MULTIPLY',(.92,1.77,1),(-1140,-300));bp=nd(t,'ShaderNodeBump',(-35,-330))
h=noise(t,wp,3.5,3,.58,.42,(-790,-355))
put(t,h,bp,'Height');put(t,.66,bp,'Strength');put(t,.078,bp,'Distance')
put(t,bp.outputs[0],t.nodes['Principled BSDF'],'Normal')
# Assemblage. Groups are editable Blender meshes. x south, y east, z up.
groups={}; current='西楼 | WEST'
T=M.Identity(4)
@contextlib.contextmanager
def loc(p=(0,0,0),a=0,scale=(1,1,1)):
    global T
    prev=T; T=T@M.Translation(p)@M.Rotation(a,4,'Z')@M.Diagonal((*scale,1))
    try: yield
    finally:T=prev
def pack(m):
    key=current,m
    if key not in groups:groups[key]=([],[],[])
    return groups[key]
def geo(m,vs,fs,sm=False):
    verts,faces,smt=pack(m);i=len(verts)
    verts.extend(tuple(T@V(p)) for p in vs)
    faces.extend(tuple(j+i for j in f) for f in fs)
    smt.extend([sm]*len(fs))
def flush():
    for (grp,m),(v,f,sm) in groups.items():
        if not f:continue
        me=b.data.meshes.new(m.name);me.from_pydata(v,[],f,shade_flat=False)
        me.materials.append(m)
        me.polygons.foreach_set('use_smooth',np.asarray(sm,dtype=bool))
        me.update()
        o=b.data.objects.new(m.name,me)
        co=b.data.collections.get(grp)
        if co is None:
            co=b.data.collections.new(grp);s.collection.children.link(co)
        co.objects.link(o)
    print('Built',current,'faces',sum(len(t[1]) for t in groups.values()),flush=True)
    groups.clear()
def group(x):
    global current
    flush();current=x
def bridge(n,k,close=True,flip=False):
    return [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)[::(-1 if flip else 1)] for j in range(k-1) for i in range(n if close else n-1)]
bridge=functools.lru_cache(700)(bridge)
def grid(m,rows,close=True,sm=True,flip=False,caps=False):
    k=len(rows);n=len(rows[0])
    fs=bridge(n,k,close,flip)
    if caps:fs=fs+[tuple(range(n-1,-1,-1)),tuple(range((k-1)*n,k*n))]
    geo(m,[p for row in rows for p in row],fs,sm)
def box(m,x,y,z,w,d,h,be=0,a=0):
    if a:
        with loc((x,y,z),a):box(m,0,0,0,w,d,h,be)
        return
    w/=2;d/=2;h/=2
    if not be:
        geo(m,[(x+sx*w,y+sy*d,z+sz*h) for sz in (-1,1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],
            ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    else:
        e=min(be,.89*min(w,d,h))
        rows=[]
        for dz,bv in [(-h,e),(-h+e,0),(h-e,0),(h,e)]:
            r=w-bv;q=d-bv;c=max(.0003,e-.56*bv)
            rows.append([(x+i,y+j,z+dz) for i,j in ((-r+c,-q),(r-c,-q),(r,-q+c),(r,q-c),(r-c,q),(-r+c,q),(-r,q-c),(-r,-q+c))])
        grid(m,rows,True,False,caps=True)
@functools.lru_cache(90)
def circ(n):return [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
def lathe(m,x,y,z,profile,n=16,sc=(1,1),flute=0,sm=True):
    rows=[[(x+a*r*sc[0]*(1+flute*(i%2)),y+c*r*sc[1]*(1+flute*(i%2)),z+l) for i,(a,c) in enumerate(circ(n))] for l,r in profile]
    grid(m,rows,sm=sm,caps=True)
def ball(m,p,r,n=12,k=7,rot=None):
    if type(r) in (int,float):r=(r,r,r)
    x,y,z=p;rx,ry,rz=r
    R=Euler(rot).to_matrix() if rot is not None else None
    rows=[]
    for j in range(k+1):
        th=(j/k-.5)*(pi-.015);h=sin(th)*rz
        if R:row=[V(p)+R@V((a*rx*cos(th),c*ry*cos(th),h)) for a,c in circ(n)]
        else:row=[(x+a*rx*cos(th),y+c*ry*cos(th),z+h) for a,c in circ(n)]
        rows.append(row)
    grid(m,rows)
def tube(m,pts,r,n=8,closed=False,caps=True,sm=True):
    pts=[V(p) for p in pts];rows=[];count=len(pts);axis=None
    for i,p in enumerate(pts):
        d=(pts[(i+1)%count if closed else min(count-1,i+1)]-pts[(i-1)%count if closed else max(0,i-1)]).normalized()
        if axis==None:axis=d.cross(Z if abs(d.z)<.88 else X).normalized()
        else:axis=(axis-d*d.dot(axis)).normalized()
        ax2=d.cross(axis);rad=r if isinstance(r,(float,int)) else r[i]
        rows.append([p+(a*axis+c*ax2)*rad for a,c in circ(n)])
    if closed:rows.append(rows[0])
    grid(m,rows,sm=sm,caps=caps and not closed)
def beam(m,a,c,r,n=8):tube(m,[a,c],r,n)
def bez(p,k=14):
    a,b,c,d=map(V,p);return [a*(1-t)**3+b*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3 for t in [j/k for j in range(k+1)]]
def ring(m,x,y,z,rx,rz,r,n=20):tube(m,[(x+rx*a,y,z+rz*d) for a,d in circ(n)],r,7,True)
def hoop(m,x,y,z,rx,ry,r,n=20):tube(m,[(x+rx*a,y+ry*d,z) for a,d in circ(n)],r,7,True)
# Perforated crest, scroll foliage, peaked pediments and acroteria
def rosette(x,y,z,r,ma=iv,detail=7):
    for a,c in circ(detail):
        ball(ma,(x+a*r*.56,y,z+c*r*.56),(.235*r,.31*r,.49*r),7,4,(0,atan2(a,c),0))
    ball(gold if ma==och else ma,(x,y-r*.16,z),(.32*r,.32*r,.32*r),9,5)
def scroll(x,y,z,k,ma=iv,sg=1,rev=1):
    pts=[];rs=[]
    for j in range(21):
        q=j/20;th=-1.43+q*7.52;r=k*(1-q*.96)
        pts.append((x+sg*cos(th)*r,y-.12*k*q,z+rev*sin(th)*r));rs.append(k*(.154-.069*q))
    tube(ma,pts,rs,7);ball(ma,pts[-1],k*.19,8,5)
def palmette(x,y,z,w,h,ma=iv,n=9):
    for i in range(n):
        a=2*i/(n-1)-1
        ball(ma,(x+w*.43*a,y-.025,z+h*.37*(1-.49*a*a)),(w*.91/n,w*.9/n,h*.46*(1-.23*a*a)),7,5,(0,atan2(a*w,h),0))
    ball(ma,(x,y-.065,z),(w*.21,w*.11,h*.15),8,5)
def herb(x,y,z,w,h,ma=iv):
    for sg in (-1,1):
        a=bez([(x,y,z),(x+sg*w*.18,y,z+h),(x+sg*w*.69,y,z+h*.21),(x+sg*w*.96,y,z+h*.62)],9)
        tube(ma,a,[w*(.057-.0038*j) for j in range(10)],6)
        for j in (2,5,7):
            p=a[j];ball(ma,p,(w*.064,w*.073,w*.184),7,4,(0,sg*(.46 if j!=5 else 1.29),0))
    rosette(x,y-.045,z+h*.22,w*.148,ma)
def vase(x,y,z,r=1,m=iv,rich=True):
    p=[(0,.25),(.09,.26),(.15,.19),(.275,.13),(.31,.18),(.345,.18),(.38,.24),(.53,.315),(.665,.29),(.79,.174),(.88,.155),(.91,.25),(.98,.264),(1.04,.115)]
    lathe(m,x,y,z,[(a*r,c*r) for a,c in p],16,flute=.092)
    if rich:
        for h,rd in ((.35,.196),(.64,.318),(.9,.255)):hoop(och,x,y,z+h*r,r*rd,r*rd,.026*r,14)
        for sg in (-1,1):ring(m,x+sg*.285*r,y,.754*r+z,.117*r,.15*r,r*.036,12)
    ball(och if rich else m,(x,y,z+1.113*r),(.098*r,.098*r,.156*r),8,5)
def bal(x0,y0,x1,y1,z,h=1.0,step=.46):
    w=hypot(x1-x0,y1-y0);cnt=max(1,round(w/step))
    with loc((x0,y0,z),atan2(y1-y0,x1-x0)):
        box(lim,w/2,0,.067*h,w,.355,.14*h,.018)
        box(iv,w/2,0,.923*h,w,.374,.154*h,.028)
        box(lim,w/2,0,.827*h,w,.31,.052*h,.009)
        for i in range(cnt):
            x=(i+.5)*w/cnt
            lathe(iv,x,0,0,[(k*h,a*h) for k,a in ((.132,.141),(.2,.148),(.24,.092),(.31,.117),(.4,.135),(.48,.121),(.66,.063),(.716,.075),(.755,.12),(.82,.134))],9)
def post(x,y,z,h=1.08,r=.56,urn=0):
    for a,v,q,m in ((.074,.148,1.13,lim),(.48,.74,.91,iv),(.845,.064,1.04,lim),(.944,.141,1.17,iv)):
        box(m,x,y,z+a*h,r*q,r*q,h*v,.019)
    if urn:vase(x,y,z+h,urn)
def crown(x,y,z,width=1):
    with loc((x,y,z),0,(width,width,width)):
        # Two curling lobes and a glazed cartouche
        for sg in (-1,1):
            tube(iv,bez([(sg*2.42,0,.02),(sg*1.28,0,.1),(sg*2.22,0,1.23),(sg*.38,0,1.8)]),.153,10)
            tube(och,bez([(sg*2.43,-.14,.06),(sg*1.31,-.14,.15),(sg*2.21,-.14,1.29),(sg*.42,-.14,1.85)]),.049)
            scroll(sg*1.20,-.155,.66,.57,iv,sg)
            scroll(sg*.87,-.16,1.97,.323,iv,sg,-1)
            herb(sg*1.92,-.10,.20,.60,.78,och)
            ball(verd,(sg*.95,.05,.54),(.77,.19,.42),12,7,(0,sg*-.5,0))
        ball(blue,(0,-.13,1.19),(.785,.285,.868),20,11)
        ring(iv,0,-.32,1.2,.828,.985,.12,32)
        ring(gold,0,-.403,1.2,.712,.84,.055,32)
        rosette(0,-.43,1.2,.586,och,11)
        palmette(0,-.23,2.05,.87,.96,iv)
        palmette(0,-.38,.12,.57,.66,och)
        for sg in (-1,1):
            for j in range(7):
                th=2.0*j/7+.53
                ball(iv,(sg*1.04*sin(th),-.21,1.24+1.11*cos(th)),.097,8,4)
def pillar(x,y,z,h,w=.6,tall=False):
    # alternated recessed fascia and limestone carving
    box(lim,x,y,z+h*.5,w*1.08,.35,h,.016)
    box(iv,x,y-.202,z+h*.5,w,.165,h-.32,.01)
    for a,v,q,d in ((.05,.10,1.52,.60),(.15,.1,1.32,.56),(.31,.22,1.16,.52),(.49,.11,1.31,.62),(h-.72,.085,1.18,.56),(h-.34,.15,1.32,.59),(h-.21,.108,1.48,.64),(h-.073,.16,1.55,.73)):
        box(iv,x,y-.045,z+a,w*q,d,v,.012)
    n=4 if tall else 2
    for j in range(1,n):
        zz=z+.55+(h-1.26)*j/n
        box(lim,x,y-.122,zz,w*1.1,.44,.172,.016)
        box(iv,x,y-.172,zz,w*1.03,.37,.10,.009)
        rosette(x,y-.364,zz,.124,iv,6)
    for sg in (-1,1):
        box(lim,x+w*.389*sg,y-.293,z+h*.5,w*.075,.059,h-1.52,.01)
        scroll(x+sg*w*.347,y-.351,z+h-.482,w*.266,iv,sg)
    palmette(x,y-.341,z+h-.744,w*.462,.419,iv,5)
def colonnade(x,y,z,h=5.22,r=.395):
    box(lim,x,y,z+.231,r*2.94,r*2.94,.464,.031)
    box(iv,x,y,z+.503,r*3.16,r*3.16,.127,.022)
    for v,a,w in ((.58,1.4,.09),(.702,1.28,.10),(.786,1.17,.046),(h-.8,1.04,.07),(h-.716,1.165,.07),(h-.29,1.26,.066)):
        lathe(iv,x,y,z,[(v-.025,r*a*.88),(v,r*a),(v+w*.6,r*a),(v+w,r*a*.91)],24)
    lathe(iv,x,y,z,[(.75,r*.96),(1.6,r),(h-.70,r*.839)],56,flute=.057)
    for j in range(4):
        with loc((x,y,z+h),j*pi/2):
            for sg in [-1,1]:scroll(sg*r*.845,-r,-.47,r*.596,iv,sg)
            palmette(0,-r,-.759,r*.776,.51,iv)
    box(lim,x,y,z+h-.195,3.02*r,3.02*r,.155,.022)
    box(iv,x,y,z+h-.078,3.43*r,3.43*r,.131,.026)
def pediment(x,y,z,w,typ):
    with loc((x,y,z),0,(w/2.6,1,1)):
        if typ==1:
            path1=[(-1.46,0,0),(0,0,.79),(1.46,0,0)]
            for j in [-1,1]:
                scroll(j*.78,0,.111,.171,iv,j)
        elif typ==2:
            path1=[(1.44*cos(i*pi/16),0,.61*sin(i*pi/16)) for i in range(17)]
        else:
            path1=[]
            for sg in [-1,1]:
                a=bez([(sg*1.38,0,.09),(sg*.42,0,.121),(sg*1.4,0,.89),(sg*.13,0,.74)])
                tube(iv,a,.102);tube(och,[p+V((0,-.06,.094)) for p in a],.038,6)
                scroll(sg*.593,-.101,.365,.273,iv,sg)
        if path1:
            for off,dy,rad,ma in [(0,0,.115,iv),(.11,.036,.056,lim),(-.095,-.044,.035,och)]:
                tube(ma,[(i,j+dy,k+off) for i,j,k in path1],rad,8)
        box(iv,0,.025,0,2.73,.456,.128,.021)
        palmette(0,-.159,.067,.514,.65 if typ!=0 else .85,iv,7)
        rosette(0,-.218,.037,.213,och)
def window(x,y,z,w=1.86,h=3.42,typ=1,door=False,lower=False,blind=False):
    r=w/2;rise=.58 if lower else .34
    if door:rise=.48
    base=z;top=z+h-rise
    with loc((x,y,z),0):
        top-=z
        def arch(rr,dd,yy):
            return [(rr*cos(i*pi/16),yy,top+dd*sin(i*pi/16)) for i in range(17)]
        ma=glass if not blind else shad
        box(dark,0,-.039,top/2,w+.20,.096,top+.055)
        box(ma,0,-.11,top/2,w,.079,top)
        geo(ma,arch(r,rise,-.143)+[(-r,-.143,top-.022),(r,-.143,top-.022)],[tuple(range(19))])
        for rr,dd,yy,rad,mc in [(r+.115,rise+.135,-.098,.168,lim if lower else iv),(r+.251,rise+.228,-.149,.053,iv),(r+.015,rise,-.214,.041,lac)]:
            tube(mc,[(rr,yy,0)]+arch(rr,dd,yy)+[(-rr,yy,0)],rad,8)
        for sg in [-1,1]:
            a=sg*(r+.141)
            box(lim if lower else iv,a,-.178,top/2,.218,.24,top,.015)
            box(iv,a+sg*.11,-.22,top*.5,.055,.22,top,.009)
            box(iv,a,-.117,top,.446,.51,.142,.012)
            box(iv,a,-.12,.118,.462,.47,.251,.019)
            if not lower:
                scroll(a,-.302,top-.183,.123,iv,sg,-1)
                ball(iv,(a,-.354,top-.342),(.068,.077,.163),8,5)
                for j in range(6):
                    box(iv,a,-.281,top*(j+.44)/6,.207,.082,.04,.009)
            if not lower:box(och,a,-.328,top*.50,.041,.021,top-.45)
        if blind:
            box(lim,0,-.193,top*.5,w-.074,.104,top-.085,.032)
            box(fr,0,-.251,top*.5,w-.235,.027,top-.258,.014)
            ring(iv,0,-.296,top*.544,w*.277,top*.32,.046,26)
            ring(lim,0,-.282,top*.544,w*.221,top*.267,.033,26)
            palmette(0,-.313,top*.527,.284,.581,iv)
            for i in [-1,1]:
                scroll(i*.234,-.312,top*.48,.184,iv,i)
                herb(0,-.301,top*(.534+.368*i),w*.329,.234,iv)
        if not blind:
            for i in range(5):
                j=(i-2)*r/2
                box(lac,j,-.176,top*.5,.093 if i%2==0 else .043,.082,top,.007 if i%2==0 else 0)
            for i in range(6):
                box(lac,0,-.173,top*i/5,w,.081,.12 if i in (0,5) else .042)
            for i in range(1,6):
                th=i*pi/6
                beam(lac,(0,-.181,top),(r*cos(th),-.181,top+rise*sin(th)),.026,6)
            for sg in [-1,1]:
                a=sg*r/2
                hh=top*(.41 if door else .20)
                box(lac,a,-.201,hh/2,r-.08,.116,hh,.016)
                box(bronze if door else dark,a,-.266,hh*.50,r-.201,.042,hh-.18,.011)
                box(lac,a,-.289,hh*.5,r-.261,.025,hh-.267,.012)
                if door:
                    rosette(a,-.312,hh*.53,r*.24,gold)
                    for j in range(4):
                        ball(gold,(sg*.09,-.271,hh*.32+j*.259),.036,7,4)
                    ring(gold,sg*.155,-.313,1.368,.083,.105,.02,12)
                else:
                    ball(och,(a,-.312,hh*.52),(.109,.026,.069),8,4)
                for i in range(1 if lower else 3):
                    th=i*pi/8
                    if lower:continue
                    box(gold,sg*r,-.235,top*(.33+i*.23),.069,.036,.073)
        box(lim,0,-.108,-.055,w+.69,.528,.15,.021)
        box(iv,0,-.156,.014,w+.809,.548,.075,.014)
        if not lower:
            pediment(0,-.214,h+.279,w+.809,typ)
            for sg in (-1,1):
                for i in range(5):
                    th=(i+.36)*.284
                    ball(iv,(sg*(r+.072)*sin(th),-.286,top+(rise+.072)*cos(th)),(.074,.063,.06),7,4)
                herb(sg*w*.314,-.331,h+.146,w*.209,.203,iv)
        else:
            box(iv,0,-.205,h+.092,.28,.26,.403,.024)
            rosette(0,-.37,h+.05,.126)
def corn(w,d,x,y,z,rich=True):
    for off,h,o,ma in [(-.718,.14,.17,lim),(-.566,.19,.134,iv),(-.36,.315,.169,verd if rich else lim),(-.23,.068,.232,och),(-.139,.098,.27,lim),(-.039,.125,.423,iv),(.076,.095,.47,lim),(.146,.079,.51,iv)]:
        box(ma,x,y,z+off,w+o*2,d+o*2,h,.013)
    for ang,width,l in [(0,w,d), (pi,w,d), (pi*.5,d,w),(-pi*.5,d,w)]:
        with loc((x,y,z),ang):
            nn=round(width/.377)
            for j in range(nn):
                xx=(j+.5)*width/nn-width/2
                box(iv,xx,-l*.5-.213,-.391,.177,.285,.253,.013)
                if rich:ball(och,(xx,-l*.5-.355,-.387),.057,6,3)
def block(x,y,w,d,h=11.14,rich=True):
    # Plinth, rustication, upper wall field, running ledges
    box(tuff if rich else fr,x,y,h/2,w-.071,d-.071,h-.08,.026)
    for j in range(9):
        box(fr if j%3 else lim,x,y,.33+j*.492,w,d,.474,.007)
    for off,e,dz,m in [(.174,.316,.32,lim),(.413,.205,.142,iv),(.56,.106,.113,lim),(4.537,.101,.16,lim),(4.667,.188,.132,iv),(4.838,.278,.181,lim),(4.97,.321,.09,iv),(5.141,.162,.23,fr),(5.319,.184,.099,iv)]:
        box(m,x,y,off,w+e*2,d+e*2,dz,.012)
    corn(w,d,x,y,h,rich)
def face(x,y,angle,w,n,h=11.14,kind='wing',alt=False):
    with loc((x,y,0),angle):
        center=kind=='core';tank=kind=='tank';end=kind=='end';rear=kind=='rear'
        pitch=(w-.66)/n
        for i in range(n):
            a=(i-(n-1)/2)*pitch;door=((center or rear) and i==n//2) or (end and not alt)
            window(a,0,.46 if rear else .834,min(1.8,pitch*.51),3.32 if rear else 2.954,i%3,rear and i==n//2,True,tank)
            window(a,0,5.09 if door else 5.702, min(2.126 if center else 1.934,pitch*.558),4.33 if door else 3.62, (2 if center else 1 if end or rear else 0),door,False,tank)
            if not door:
                box(lim,a,-.109,5.486,1.89,.17,.233,.013)
                herb(a,-.29,5.43,.729,.189,iv)
            if not center:herb(a,-.194,4.265,.724,.233,iv)
            if (rear and i==n//2) or (end and alt):
                box(iv,a,-.437,5.031,2.77,1.151,.217,.031)
                bal(a-1.198,-.938,a+1.198,-.938,5.104,.79,.371)
                for sg in [-1,1]:
                    post(a+1.241*sg,-.923,5.113,.827,.348)
                    bal(a+1.241*sg,0,a+1.241*sg,-.921,5.104,.79,.337)
        for i in range(n+1):
            a=(i-n/2)*pitch
            if center and i in (1,2):
                colonnade(a,-.61,5.005,5.471,.422)
                pillar(a,0,.41,4.243,.575)
            else:
                pillar(a,-.012,.392,h-1.054,.574 if n<5 else .473,True)
                if (i==0 or i==n) and not tank and pitch>3.37:
                    pillar(a+(.62 if i==0 else -.62),-.025,.392,h-1.054,.43,True)
        if center:
            for sg in [-1,1]:
                scroll(1.568*sg,-.76,h-.469,.429,iv,sg,-1)
                tube(iv,bez([(sg*2.573,-.438,h-.143),(sg*1.418,-.626,h-.273),(sg*.978,-.601,h-1.192),(sg*.32,-.634,h-1.143)]),.096,8)
                leafx=sg*1.181
                palmette(leafx,-.721,h-1.171,.31,.424,och)
            ring(iv,0,-.75,h-.402,.684,.741,.12,35)
            ball(verd,(0,-.681,h-.397),(.656,.167,.719),24,14)
            palmette(0,-.871,h-.882,.44,.791,och)
        if center or rear:
            box(lim,0,-.153,h+.716,w+.39,.58,1.163,.035)
            box(iv,0,-.181,h+1.298,w+.68,.65,.145,.018)
            for i in range(n+1):
                a=(i-n/2)*pitch
                post(a,-.285,h+.185,1.25,.77,1.162 if center else .85)
                if i<n:
                    aa=a+pitch/2
                    box(verd,aa,-.456,h+.67,pitch-.818,.054,.675,.013)
                    herb(aa,-.507,h+.444,(pitch-.8)*.49,.634,iv)
                    for sg in [-1,1]:
                        scroll(aa+sg*pitch*.262,-.538,h+.697,.292,iv,sg)
                        rosette(aa+sg*pitch*.147,-.59,h+.822,.151,och,7)
            crown(0,-.74,h+.339,1.18 if center else .94)
def roof(x,y,w,d,z,h,hip=True,rot=0):
    with loc((x,y,z+.18),rot):
        w=w/2+.498;d=d/2+.498
        run=min(w-.63,d)*.78 if hip else 0.
        def elev(f):return h*(.028+.65*f+.322*f*f)
        def edge(f):return .146*(1-f)**2 if hip else 0.
        def plane(span,sz,ridge):
            def at(a,f):return (a,-sz*(1-f),elev(f)+edge(f)*(a/(span+.001))**8)
            grid(tile[0],[[at((2*j/18-1)*(span-f*(span-ridge)),f) for j in range(19)] for f in [i/10 for i in range(11)]],False)
            n=round(2*span/.227)
            for j in range(n+1):
                a=(2*j/n-1)*span
                le=1 if span==ridge else min(1,(span-abs(a))/(span-ridge))
                if le<.01:continue
                pp=[at(a,le*i/8) for i in range(9)]
                tube(pick(tile),pp,.074,9)
                ball(och if j%6==0 else verd,pp[0],(.081,.079,.091),8,4)
            for j in range(1,round(sz/.45)+1):
                f=j/(round(sz/.45)+1)
                tube(tile[1],[at((2*i/10-1)*(span-f*(span-ridge)),f) for i in range(11)],.027,5)
            beam(och,(-span,-sz,-.029),(span,-sz,-.029),.074)
            beam(verd,(-span,-sz,.063),(span,-sz,.063),.093)
        for sg in (-1,1):
            with loc((0,0,0),pi if sg<0 else 0):plane(w,d,w-run)
            if hip:
                with loc((sg*(w-run),0,0),sg*pi/2):plane(d,run,.015)
            else:
                geo(fr,[(sg*(w-.416),-d,0),(sg*(w-.416),d,0),(sg*(w-.416),0,h)],[(0,1,2)])
            for sy in (-1,1):
                pts=[(sg*(w-run*f),sy*d*(1-f),elev(f)+.117+edge(f)) for f in [i/12 for i in range(13)]]
                tube(och,pts,.135,10);tube(och,[V(p)+Z*.148 for p in pts],.075,8)
                if hip:
                    for j in [1,2,3,4]:
                        p=V(pts[j]);ball(och,p+Z*.215,(.125,.132,.182),8,4)
                        beam(och,p+Z*.209,p+V((sg*.13,sy*.129,.51)),[.109,.023])
            with loc((sg*(w-run),0,h+.106),pi if sg<0 else 0):
                tube(och,bez([(-.34,0,.17),(.387,0,.108),(.466,0,.804),(.225,0,1.18)]),[.278-.013*j for j in range(15)],10)
                for j in range(6):
                    ball(och,(.19-j*.051,0,.515+j*.142),(.231,.107,.105),9,4,(0,.477,0))
                scroll(.128,-.211,.471,.244,och)
                scroll(.128,.211,.471,.244,och)
        box(och,0,0,h+.157,2*(w-run)+.24,.324,.364,.033)
        beam(och,(-w+run-.096,0,h+.41),(w-run+.096,0,h+.41),.123,12)
        for i in range(round((w-run)*2/.35)):
            for sg in (-1,1):ball(gold,(-w+run+.22+i*.35,sg*.176,h+.224),.066,6,3)
        if hip:vase(0,0,h+.519,.967,och,False)
# Five-step footprint of western hall.
for j,(x,f,w,d,k) in enumerate([(0,0,12.84,10.86,'core'),(-10.216,1.65,7.6,7.93,'wing'),(10.216,1.65,7.6,7.93,'wing'),(-18.10,.605,8.19,9.82,'end'),(18.10,.605,8.19,9.82,'end')]):
    group('01 正楼 | '+k+str(j))
    y=f+d*.5
    block(x,y,w,d)
    for a in [0,pi]:face(x,f if a==0 else f+d,a,w,3 if k=='core' else 2,kind=k,alt=a>0)
    if k=='end':
        sg=1 if x>0 else -1
        face(x+sg*w/2,y,sg*pi/2,d,2,kind='end',alt=True)
        blocky=3.27
        box(lim,x,-.912,2.404,w-.1,blocky,4.79,.044)
        for n in range(9):box(fr,x,-.912,.357+.475*n,w,blocky+.09,.459,.009)
        for a in [-1,1]:
            window(x+1.85*a,-2.608,.722,1.921,2.93,lower=True)
        for a in [-1,0,1]:pillar(x+3.734*a,-2.61,.242,4.291,.598)
        for zz,ll,e in [(.14,.28,.16),(4.575,.212,.18),(4.799,.16,.312),(4.931,.116,.351)]:
            box(iv,x,-.97,zz,w+e*2,blocky+2*e,ll,.025)
        bal(x-w/2,-2.71,x+w/2,-2.71,5.01)
        for a in [-1,1]:bal(x+a*(w/2-.14),-2.697,x+a*(w/2-.14),.535,5.01)
        for a in [-1,0,1]:post(x+a*(w/2-.14),-2.718,5.01,1.048,.618,.911 if a else 0)
    roof(x,y,w,d,11.14,2.884 if k=='end' else 2.46 if k=='core' else 1.84,k=='end')
# East hydraulic house. Mechanical rooms at ends, open tin-lined reservoir in between.
group('02 连廊 | PASSAGE')
box(fr,0,14,2.43,5.25,7.43,4.86,.06)
box(iv,0,14,4.91,5.98,7.82,.227,.024)
for sg in (-1,1):
    with loc((2.64*sg,14,0),sg*pi/2):
        for x in [-1.72,1.72]:window(x,0,.47,1.766,3.53,lower=True)
        for x in [-3,0,3]:
            pillar(x,0,.319,4.32,.458)
            post(x,-.15,5.015)
        bal(-3,-.15,3,-.15,5.015)
for j,y in enumerate([20.74,44.76]):
    group('03 水车房 | '+str(j+1))
    w=21.59;d=7.65
    block(0,y,w,d,10.842,False)
    for sg in [-1,1]:
        face(sg*w/2,y,sg*pi/2,d,2,10.842,'wing')
        face(0,y-sg*d/2,0 if sg>0 else pi,w,5,10.842,'rear' if (sg==-1 and j==1) else 'wing')
        bal(-w/2,y-sg*(d/2-.065),w/2,y-sg*(d/2-.065),11.04,.995)
        bal(sg*w/2,y-d/2,sg*w/2,y+d/2,11.04,.995)
        for k in [-2,-1,0,1,2]:
            post(w*k/4,y-sg*(d/2-.065),11.04,1.127,.645,.911 if abs(k)==2 else 0)
        post(sg*w/2,y,11.04,1.127,.635,.811)
    box(slates[1],0,y,11.056,w-.71,d-.71,.141,.039)
    for k in (0,1,2,3):box(iv,0,48.62+k*.381,.432-k*.12,4.638,.74,.216,.024)
group('04 锡海 | RESERVOIR')
block(0,32.752,10.93,16.45,10.842,False)
for sg in [-1,1]:
    face(5.468*sg,32.752,sg*pi/2,16.45,4,10.842,'tank')
    bal(sg*5.44,24.47,sg*5.44,41.08,11.04)
    for j in range(5):post(sg*5.44,24.48+j*4.102,11.043,1.1,.59,.86 if j==2 else 0)
    box(lim,sg*3.723,32.749,11.331,.379,14.27,.658,.049)
    box(iv,sg*3.72,32.749,11.71,.48,14.349,.132,.028)
    box(lim,0,32.752+sg*6.954,11.336,7.197,.38,.68,.037)
    box(iv,0,32.752+sg*6.954,11.71,7.57,.47,.132,.028)
box(bed,0,32.75,11.154,7.112,13.642,.273)
box(pool,0,32.75,11.529,7.106,13.652,.038)
flush()
