# Actual curved glazing in front of the mullion backings. Thin glass BSDF with an angle-dependent reflection lobe.
def reflector():
    m,t,out=shader_mat('R2｜手工玻璃 · 双面反射')
    m.diffuse_color=col('263c44')
    pos=normalout(t)
    coarse=noise(t,vm(t,pos,'MULTIPLY',(1.18,.97,.592),(-1050,-332)),4.137,2,.56,.206,(-833,-322))
    gn=bump(t,coarse,.0093,.36,None,(-479,-356))
    gl=nd(t,'ShaderNodeBsdfAnisotropic',(12,88))
    put(t,(.924,.98,1.,1.),gl,'Color');put(t,.026,gl,'Roughness');put(t,gn,gl,'Normal')
    tr=nd(t,'ShaderNodeBsdfTransparent',(12,-166));put(t,(.912,.971,.956,1),tr,'Color')
    F=nd(t,'ShaderNodeFresnel',(-244,280))
    put(t,1.531,F,0);put(t,gn,F,1)
    f=mapval(t,F.outputs[0],.04,1,.194,.97,(42,414))
    mx=nd(t,'ShaderNodeMixShader',(461,213))
    put(t,f,mx,0);put(t,tr.outputs[0],mx,1);put(t,gl.outputs[0],mx,2)
    put(t,mx.outputs[0],out,0);return m
glaze=reflector()
def recess(i):
    m=mat('R2｜窗内 · %02d'%i,'110e0a',.69,.0)
    return m
interior=[recess(i) for i in range(5)]
group('R2 | 宫窗玻璃')
def windowpane(c,n,rt,w,h,rise,m):
    def pt(xx,zz,d):return c+rt*xx+Z*zz+n*d
    for j in range(5):
        for k in range(4):
            X0=-w*.5+k*w/4;z0=-h*.5+j*h/5
            dep=u(.009,.0135);a=u(-.0032,.0032);b1=u(-.0026,.0026);power=u(.002,.0065)*pick([1,-1])
            tilt= u(-.0021,.0021)
            rows=[]
            for q in range(7):
                V0=q/6
                row=[]
                for l in range(7):
                    U=l/6
                    e=dep+(U-.5)*a+(V0-.5)*b1+power*(sin(U*pi)*sin(V0*pi))+.00054*sin(4.3*U+2.5*V0)+tilt*U*V0
                    row.append(pt(X0+U*w/4,z0+V0*h/5,e))
                rows.append(row)
            grid(glaze,rows,False)
    # Keep the subdivided fanlight above the window.
    geo(glaze,[pt(w*.5*cos(i*pi/24),h/2+rise*sin(i*pi/24),.011) for i in range(25)],[tuple(range(25))])
    a=[pt(-w/2,-h/2,.0021),pt(w/2,-h/2,.0021)]+[pt(w*.5*cos(i*pi/26),h/2+rise*sin(i*pi/26),.0021) for i in range(27)]
    geo(m,a,[tuple(range(len(a)))])
    # inner shadow bead
    for sign in (-1,1):
        beam(bronze,pt(sign*(w*.5-.044),-h*.47,.076),pt(sign*(w*.5-.044),h*.498,.076),.012,6)
num=0
rngwin=random.Random(1764)
for o in list(b.data.objects):
    if o.type!='MESH' or o.active_material!=glass:continue
    mesh=o.data
    for i in range(0,len(mesh.polygons),7):
        f=mesh.polygons[i+2];n=f.normal.copy();c=f.center.copy()
        rt=Z.cross(n).normalized()
        pts=[mesh.vertices[p].co for p in f.vertices];w=max(p.dot(rt) for p in pts)-min(p.dot(rt) for p in pts);h=max(p.z for p in pts)-min(p.z for p in pts)
        rise=max(mesh.vertices[j].co.z for j in mesh.polygons[i+6].vertices)-c.z-h*.5
        if n.y<-.8 and c.y<4 and c.z>=5:
            ix=int(round((c.x+18.236)/3.643))
            typ=[1,3,0,1,4,2,1,0,3,1,0][max(0,min(ix,10))]
        elif c.y<1 and c.z<5:typ=rngwin.choice([0,0,1,4])
        else:typ=rngwin.choice([0,0,1,2,3,4])
        windowpane(c,n,rt,w,h,rise,interior[typ]);num+=1
print(num,'windows',num*20,'lights')
flush()
# Low courtyard roofline, outside the lens, visible through the glass reflection.
group('R2 | 映入窗内的园廊')
for sg in [-1,1]:
    with loc((sg*10,-57.3,0)):
        for i in range(-3,4):
            lathe(lac,i*2.805,0,0,[(0,.2),(.23,.21),(.31,.159),(4.39,.14)],12)
        for j in (-1,1):
            for i in range(74):
                x=(i-36.5)*.242
                pts=[(x,j*2.18*f,6.36-1.97*f+.321*f*f+.366*(x/9)**10) for f in [q/8 for q in range(9)]]
                tube(tiles,pts,.129,6)
        beam(och,(-9,0,6.59),(9,0,6.59),.152,12)
        box(lac,0,0,4.4,17.98,3.968,.29,.036)
        box(fr,0,-1.41,2.25,17.46,.217,4.4)
flush()
