# Viewed in raking light, the actual relief on the jambs is only a few centimetres high.
if day or night:
    group('R2 | 石雕 · 回纹与垂花')
    for x,f,w,k in [(0,0,12.84,'core'),(-10.216,1.65,7.6,'wing'),(10.216,1.65,7.6,'wing'),(-18.10,.605,8.19,'end'),(18.10,.605,8.19,'end')]:
        n=3 if k=='core' else 2
        pitch=(w-.66)/n
        for i in range(n):
            a=x+(i-(n-1)/2)*pitch;door=(k=='core' and i==1) or k=='end'
            r=min(2.126 if k=='core' else 1.934,pitch*.558)/2
            with loc((a,f,5.09 if door else 5.702)):
                height=3.85 if door else 3.28
                for sg in (-1,1):
                    dx=sg*(r+.143)
                    for z in [.36,height*.515,height-.558]:
                        with loc((dx,-.346,z)):
                            rosette(0,-.031,0,.089,iv,8)
                            for direc in [-1,1]:
                                with loc((0,0,0),0,(1,1,direc)):
                                    palmette(0,-.024,.067,.142,.237,iv,5)
                                    ball(och,(0,-.051,.312),(.023,.023,.059),7,4)
                    beam(iv,(dx-.066,-.354,.293),(dx-.066,-.354,height-.323),.016)
                    beam(iv,(dx+.066,-.354,.293),(dx+.066,-.354,height-.323),.016)
                    for zz in [.103,.15,.25,.829,.858]:
                        box(och,dx,-.349,height*zz,.193,.04,.021)
                    for j in (1,2,3,4):
                        xx=sg*r/2
                        ball(och,(xx,-.222,height*j/5),(.022,.016,.024),7,4)
                    xx=sg*.124
                    if not door:
                        ring(gold,xx,-.249,height*.165,.053,.076,.011,17)
                        ball(gold,(xx,-.248,height*.187),.031,10,5)
                    else:
                        for j in range(2):
                            y0=height*(.092+j*.219)
                            box(och,sg*r/2,-.305,y0,r*.71,.02,.024)
                        ring(och,sg*r/2,-.316,height*.203,.227,.281,.015,23)
                for sg in (-1,1):
                    with loc((sg*(r+.137),-.331,height+.07)):
                        for dx in (-.113,.113):scroll(dx,-.078,.085,.096,iv,sg,-1)
                        rosette(0,-.153,.084,.132,iv,7)
        for j in range(n+1):
            a=x+(j-n*.5)*pitch
            if k=='core' and j in (1,2):continue
            with loc((a,f-.358,0)):
                for z in (6.138,8.927):
                    rosette(0,-.091,z,.14,iv,8)
                    for sg in [-1,1]:
                        scroll(.163*sg,-.115,z+.055,.126,iv,sg)
                        tube(iv,bez([(.26*sg,-.12,z),(.16*sg,-.152,z-.11),(.163*sg,-.118,z-.194),(0,-.117,z-.244)]),.037,8)
                    ball(iv,(0,-.148,z-.274),(.061,.059,.106),10,6)
    flush()
    # More broken liquid sheets and sparkling drops where the jets hit the central shell
    group('R2 | 压水盘 · 碎珠')
    drops=[m for m in b.data.materials if m.name.startswith('R2｜微滴')]
    if drops:
        for k in range(1650):
            a=rr()*tau;rr1=u(.11,1.52);ht=1.421+.934*(1.-rr1/1.76)*rr()**1.68
            r=.0026+.0097*rr()**2
            ball(drops[0 if rr()>.083 else 1],(rr1*cos(a),-14.873+rr1*sin(a),ht),(r,r,r*u(1.1,2.2)),6,4)
    flush()
if day:
    group('R2 | 石地疏影')
    def plane(r):
        for i in range(166):
            pt=r+V((u(-6.7,6.7),u(-4.7,4.7),u(-.65,.88)))
            for j in range(14):
                a=rr()*tau;dx=V((sin(a),cos(a),0))*u(.085,.21);dy=V((-cos(a),sin(a),0))*u(.037,.094)
                p=pt+V((u(-.642,.642),u(-.61,.611),u(-.18,.194)))
                geo(bark,[p+dx*q+dy*w for q,w in circ(8)],[tuple(range(8))])
    plane(V((6.901,-28.91,2.67)))
    plane(V((1.22,-17.19,1.57)))
    flush()
    for ob in b.data.collections['R2 | 石地疏影'].objects:
        ob.visible_camera=False;ob.visible_glossy=False;ob.visible_transmission=False
if night:
    for sg in [-1,1]:
        area('月光过水',(sg*1.824,-11.61,4.165),(sg*4.774,-14.811,1.57),.5,2.3,(.42,.642,1.),12.81)
        area('池中夕照',(sg*4.74,-16.72,1.55),(sg*5.029,-10.33,2.03),1.849,.247,(1.,.368,.086),7.11)
    area('正中回光',(0,-11.85,1.614),(0,-15.22,1.08),1.412,.34,(1.,.467,.159),9.7)
if day:
    # Projected branch shadows on the paving and fallen leaves.
    sunob=lobj('树隙中的阳光','SPOT',(14.16,-29.271,5.684),4178,(1,.684,.359),.128,(0,-25.9,.09),gloss=0)
    sunob.data.spot_size=radians(46);sunob.data.spot_blend=.594
    group('R2 | 槐花与落叶')
    leaves=[m for m in b.data.materials if m.name.startswith('28｜')]
    for i in range(233):
        k=u(-7.78,7.78)
        a=rr()*tau;lx=V((cos(a),sin(a),.089))*u(.028,.091);ly=V((-sin(a),cos(a),0))*u(.01,.034)
        v=V((k,-22.54-5.813*rr(),.008))
        grid(pick(leaves[4:14]),[[v+lx*f+ly*q*sqrt(1.003-f*f)+Z*(.012*f+q*.004) for q in (-1,0,1)] for f in [-1.,-.562,.02,.61,1]],False)
    flush()
if night:
    # Broken ribbons of amber under the pairs of standing lamps. These soft sources only contribute to the specular lobe.
    for sg in (-1,1):
        for x,y,z,rad,h1,energy in [(3.41,-7.07,1.625,.407,.855,13.54),(7.98,-12.648,1.46,.301,.62,6.22)]:
            ref=area('灯影 · 水上金线',(x*sg,y,z),(x*.43*sg,-18.54,.314),rad,h1,(1.,.298,.053),energy)
            ref.visible_diffuse=False
            ref.visible_transmission=False
        # Cool stone rims are strongest along the north side, on top-facing edges.
        o=area('月光 · 兽首轮廓',(sg*7.2,-8.92,4.357),(sg*5.714,-12.66,2.217),.865,1.546,(.378,.64,1),11.43 if sg==-1 else 7.432)
        o.visible_diffuse=False
    moonrim=lobj('檐脊上的月色','SUN',(-.647,1.,.445),.679,(.373,.60,1),1.57,(0,0,0))
    moonrim.visible_diffuse=False
    # The high return restores texture to the central carving and keeps the corners in silhouette.
    lobj('檐心 · 微弱天光','SPOT',(-5.18,-6.243,14.232),62.341,(.256,.509,.942),.483,(0,-.44,11.886),gloss=0).data.spot_size=.861
    for sg in [-1,1]:
        rim=area('檐下 · 铜面暗光',(sg*4.34,-7.812,3.36),(sg*5.44,-9.264,2.284),1.78,.647,(.364,.517,.899),3.67)
        rim.visible_diffuse=False
