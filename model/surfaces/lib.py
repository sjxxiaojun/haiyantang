# -*- coding: utf-8 -*-
# 海晏堂 · 午正 | geometry, surface and camera study. Blender 4.3 | no external assets
import os,sys,math,random,contextlib,time,collections,functools
from math import sin,cos,pi,tau,radians,hypot,sqrt,exp,atan2
import bpy as b,numpy as np
from mathutils import Vector as V, Matrix as M, Euler
base=os.path.dirname(os.path.abspath(__file__))
path=lambda x:os.path.join(base,x)
s=b.context.scene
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
def seated_old(rank):
    for size,h,z,ma in [(1.39,.24,.166,wet),(1.293,.16,.341,lim),(1.182,.094,.47,iv),(1.04,.589,.771,lim),(1.16,.11,1.061,iv),(1.296,.133,1.158,lim),(1.32,.067,1.246,iv)]:
        box(ma,0,0,z,size,size*.93,h,.021)
    for a in (0,pi*.5,pi,pi*1.5):
        with loc((0,0,0),a):
            dy=-.489 if a%pi==0 else -.52
            box(shad,0,dy,.773,.867,.036,.423,.018)
            box(iv,0,dy-.016,.773,.805,.048,.368,.009)
            herb(0,dy-.068,.696,.383,.181,lim)
            for sg in [-1,1]:
                box(iv,sg*.437,dy-.012,.751,.087,.076,.511,.009)
            rosette(0,dy-.091,.787,.157,iv)
def classic(j):
    long=j in [1,4,6,7,10]
    L=[.342,.362,.308,.268,.418,.273,.487,.366,.257,.338,.39,.341][j]
    W=[.178,.231,.226,.178,.216,.167,.187,.178,.194,.152,.194,.218][j]
    with loc((0,.024,2.33)):
        # Neck tapers to a continuous series of angled sections from poll to muzzle.
        ball(copper,(0,.05,-.044),(.164,.164,.217),19,12,(.26,0,0))
        rows=[]
        for tt,rx,rz,hh in [(-.97,.12,.066,.044),(-.8,.59,.138,.051),(-.52,.884,.202,.042),(-.224,.982,.207,.043),(0,1.,.194,.038),(.256,.94,.182,.024),(.466,.72,.139,.007),(.722,.583,.096,.013),(.859,.652,.096,.021),(.957,.596,.077,.017),(1,.277,.047,.018)]:
            yy=tt*(L if tt>0 else .201)
            rows.append([(a*W*rx,-yy,hh+c*rz*(.739 if j==5 else 1)) for a,c in circ(24)])
        grid(copper,rows,caps=True)
        ball(copper,(0,-L*.646,-.052),(W*.571,L*.36,.057),19,10,(-.047,0,0))
        for sg in [-1,1]:
            ball(copper,(sg*W*.62,-.031,-.028),(.094,.131,.128),16,10,(.417,sg*.20,0))
            # flared nostrils, eyelids, brow ridges
            if j!=9:
                ball(patina,(sg*W*.349,-L*.875,.063),(W*.264,L*.126,.052),13,8,(-.27,sg*.367,0))
                ball(iris,(sg*W*.393,-L*.959,.086),(.016,.0069,.011),13,7,(.13,-sg*.49,sg*.37))
                for z1 in range(5):
                    q=z1*.008
                    tube(patina,bez([(sg*W*(.687+q),-L*.673,.004+q),(sg*W*.842,-L*.547,.011+q),(sg*W*.915,-L*.422,.008+q),(sg*W*.847,-L*.321,.014+q)],7),[.0007,.0018,.0021,.0025,.0022,.0023,.0019,.0005],5)
            ex=sg*W*.794;ey=-L*.308;ez=.094
            ball(bronze,(ex,ey,ez),(.055,.058,.051),16,9)
            ball(iris,(ex+sg*.014,ey-.021,ez+.001),(.034,.038,.032),12,8)
            for k in [-1,1]:
                tube(copper,[(ex+sg*.026+sg*.033*sin(a),ey-.026+.053*sin(a),ez+k*.032*cos(a)) for a in [-pi*.5+i*pi/10 for i in range(11)]],.009,6)
            tube(copper,bez([(sg*W*.39,-L*.57,.087),(ex,-L*.45,.191),(sg*W*1.17,.015,.15),(sg*W*.81,.109,.146)],10),[.009,.018,.021,.024,.032,.03,.022,.018,.018,.014,.003],8)
            # ears
            if j not in (5,9):
                ea=.45;ew=.067;eh=.107;ang=.02
                if j in (0,2,8):ew=.081;eh=.079;ea=.93
                elif j==3:ew=.068;eh=.226;ea=.33
                elif j in (1,7,11):ew=.108;ea=1.53;eh=.164;ang=.22
                elif j==6:eh=.138;ew=.054;ea=.381
                elif j in (4,10):ea=.68;eh=.138
                p=V((sg*(W*.611+eh*sin(ea)*.621),.06,.138+eh*cos(ea)*.744))
                ball(copper,p,(ew,.051,eh),14,9,(ang,sg*ea,0))
                ball(patina,p+V((sg*.008,-.028,.021)),(ew*.653,.035,eh*.664),14,9,(ang,sg*ea,0))
            # horns, antlers and flowing mane
            if j in (1,4,7):
                if j==7:pts=[(sg*(.202-.147*cos(a)),.04+.172*sin(a),.152+.195*sin(a+.631)) for a in [i*5.45/22 for i in range(23)]]
                else:
                    pts=bez([(sg*.123,.076,.16),(sg*.268,.085,.281),(sg*.392,.039,.239),(sg*.434,.096,.456 if j==4 else .352)])
                tube(copper,pts,[.084*(1-i/len(pts))**.731 for i in range(len(pts))],12)
                if j==4:
                    tube(copper,bez([pts[7],(sg*.221,.193,.301),(sg*.191,.266,.399),(sg*.246,.346,.496)],7),[.044-i*.0057 for i in range(8)],10)
            if j in (2,4,6,10,7):
                n=13 if j in (4,6) else 6
                for i in range(n):
                    t=i/n
                    l=bez([(sg*W*(.138+t*.479),.007,.229-.041*t),(sg*W*(.54+t*.57),.137,.261-.174*t),(sg*W*1.14,.2+(.151 if j==4 else 0),.021-.132*t),(sg*W*(.81+t*.117),.188+.071*t,-.201+t*.059)],9)
                    tube(copper if i%3 else patina,l,[.008,.022,.026,.026,.026,.026,.022,.019,.012,.003],7)
            if j==4:
                tube(copper,bez([(sg*.099,-L*.817,.058),(sg*.279,-L*1.28,.009),(sg*.43,-L*.665,.166),(sg*.32,-.219,.186)]),[.016*(1-j/16) for j in range(15)],7)
                for i in range(6):
                    x=sg*(.06+i*.019)
                    tube(copper,bez([(x,-.22,-.059),(sg*.151,-.222,-.253),(sg*.24,-.069,-.049),(sg*.283,-.061,-.122+i*.036)],9),[.037-.0037*k for k in range(10)],7)
            if j==2:
                for i in range(4):
                    tube(patina,bez([(sg*.039,-.03+i*.021,.237),(sg*.097,-.051+i*.021,.195),(sg*.168,-.041+i*.019,.191),(sg*.19,.064,.081)],7),[.017-.0019*k for k in range(8)],6)
        if j==9:
            for i in range(6):
                ball(copper,(0,-.101+i*.057,.264-.007*(i-2)**2),(.045,.069,.089),12,7,(.29,0,0))
            tube(bronze,[(0,-.109,.071),(0,-.254,.079),(0,-.386,.012)],[.113,.081,.009],12)
            for sg in (-1,1):ball(bronze,(sg*.052,-.166,-.092),(.049,.059,.094))
        if j==11:
            ball(copper,(0,-L*.931,.06),(.141,.056,.094),19,11)
            for sg in [-1,1]:ball(iris,(sg*.061,-L*1.086,.079),(.024,.019,.031),11,6)
        if j==6:
            for sg in [-1,1]:
                for i in range(18):
                    f=i/18
                    tube(patina if i%2==1 else copper,bez([(sg*.026,.021+.114*f,.211),(sg*(.153+.067*f),.042+.086*f,.174),(sg*.19,.156+.056*f,.035),(sg*.095,.199+.021*f,-.082-.117*f)],12),[.0091-.00056*k for k in range(13)],5)
            for k in range(9):
                tube(copper,bez([((k-4)*.012,.126,.254),((k-4)*.025,.015,.295),((k-4)*.011,-.088,.267),((k-4)*.016,-.146,.167)],8),[.021-.0024*i for i in range(9)],7)
        ball(iris,(0,-L*.984,-.031),(.063,.039,.049),14,8)
        ring(copper,0,-L*1.019,-.037,.064,.048,.011,17)
    return L
