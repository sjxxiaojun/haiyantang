day=SHOT=='03';night=SHOT=='11';goldhour=SHOT=='10'
s.render.film_transparent=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.11 if day else -.025 if night else -1.23
for o in list(b.data.objects):
    if o.type=='LIGHT':b.data.objects.remove(o,do_unlink=True)
s.world=b.data.worlds.new('三候 · '+SHOT);s.world.use_nodes=True;t=s.world.node_tree
bg=t.nodes['Background'];bg.location=(2214,266)
t.nodes['World Output'].location=(2473,257)
wc=nd(t,'ShaderNodeTexCoord',(-1780,-91)).outputs['Generated']
sep=nd(t,'ShaderNodeSeparateXYZ',(-1456,57));put(t,wc,sep,0);zz=sep.outputs[2]
h=mathnode(t,zz,'MAXIMUM',.025,(-1286,-251))
dp=mathnode(t,h,'ADD',.074,(-1139,-209))
project=vm(t,wc,'DIVIDE',dp,(-921,-214))
cnoise=noise(t,vm(t,project,'MULTIPLY',(.916,1.273,1),(-723,-477)),1.647,7.89,.683,.469,(-507,-441))
layer=mapval(t,cnoise,.492 if day else .48,.707,.0,.778,(-172,-224))
if day:
    locs=(.249,1.0,.191)
    colors=[(.0,(2.86,1.628,.842,1)),(.104,(.968,.733,.601,1)),(.249,(.109,.329,.701,1)),(.55,(.196,.499,1.,1)),(.97,(.10,.233,.541,1))]
    cloudcol=(2.57,1.69,1.281,1)
elif night:
    locs=(-.496,1.,.592)
    colors=[(.0,(.035,.078,.139,1)),(.204,(.009,.026,.058,1)),(.338,(.0029,.0125,.0305,1)),(.451,(.0011,.0055,.0174,1)),(.554,(.00029,.00282,.0094,1)),(.698,(.00046,.0015,.0048,1)),(.986,(.00021,.00067,.002,1))]
    cloudcol=(.0065,.0131,.026,1)
else:
    locs=(-.361,-1,.455)
    colors=[(.0,(1.561,.687,.29,1)),(.131,(1.175,.706,.415,1)),(.343,(.362,.527,.819,1)),(.96,(.154,.227,.464,1))]
    cloudcol=(2.433,1.64,1.273,1)
dome=ramp(t,zz,colors,(-288,201));env=mix(t,layer,dome,cloudcol,xy=(124,179))
sunvec=V(locs).normalized()
dif=vm(t,wc,'SUBTRACT',tuple(sunvec),(-809,641))
length=nd(t,'ShaderNodeVectorMath',(-592,607),operation='LENGTH');put(t,dif,length,0);dd=length.outputs['Value']
if night:
    halo=[(.0,(.152,.192,.264,1)),(.014,(.041,.067,.123,1)),(.031,(.014,.028,.061,1)),(.069,(.0058,.0114,.0232,1)),(.123,(.00133,.00371,.00837,1)),(.198,(.00031,.000646,.00147,1)),(.249,(0.,0.,0.,1))]
    runfile('starlight')
elif day:
    halo=[(.0,(9.14,4.376,1.67,1)),(.058,(4.97,2.148,.637,1)),(.182,(1.233,.525,.142,1)),(.449,(.21,.087,.021,1)),(.536,(0,0,0,1))]
else:
    halo=[(.0,(6.32,2.13,.732,1)),(.187,(1.35,.52,.13,1)),(.597,(0,0,0,1))]
env=mix(t,1.,env,ramp(t,dd,halo,(98,697)),'ADD',(761,307))
lc=nd(t,'ShaderNodeLightPath',(961,840))
cf=mathnode(t,lc.outputs['Is Camera Ray'],'MAXIMUM',lc.outputs['Is Glossy Ray'],(1219,793))
cf=mathnode(t,cf,'MAXIMUM',lc.outputs['Is Transmission Ray'],(1390,793))
rad=.00834 if night else .00833 if day else .012
cdisc=mapval(t,dd,rad-.00061,rad+.00035,1.,0.,(907,619))
e=mathnode(t,cf,'MULTIPLY',cdisc,(1497,566))
if night:
    moon=noise(t,wc,174.,4,.64,.357,(884,-301))
    suncolor=ramp(t,moon,[(.19,(.412,.433,.576,1)),(.525,(1.675,1.817,2.136,1)),(.683,(4.67,4.83,5.66,1))],(1256,-163))
else:suncolor=(299.,197.,83.,1) if day else (332.,134.,53.,1)
supercol=mix(t,e,env,suncolor,'ADD',(1778,323))
if night:
    # Moonlit banks of high cloud appear twice, in the sky and in the rippled glass.
    wv=vm(t,wc,'MULTIPLY',(2.352,2.634,12.77),(-867,-1273))
    patch=noise(t,wv,1.95,6.14,.65,.285,(-638,-1232))
    blush=mapval(t,patch,.502,.781,0.,1.0,(-323,-1221))
    lightpath=mathnode(t,lc.outputs['Is Glossy Ray'],'MULTIPLY',.92,(1423,-428))
    supercol=mix(t,blush,supercol,(.0029,.0063,.0123,1),'ADD',(1510,-474))
    supercol=mix(t,lightpath,supercol,(1.18,1.522,1.74,1),'MULTIPLY',(1829,-215))
if day:
    switch=mathnode(t,lc.outputs['Is Glossy Ray'],'MULTIPLY',.572)
    supercol=mix(t,switch,supercol,(.13,.72,1.61,1),'MULTIPLY',(1944,336))
put(t,supercol,bg,0);put(t,.62 if goldhour else 1.0,bg,1)
# Cycles path lighting. Rectangular sources are soft reflected skylight and the bounce from the water.
def area(name,p,look,size,ht,c,en,g=1):return lobj(name,'AREA',p,en,c,size,look,ht,g)
if day:
    lobj('朝日 · 云间','SUN',sunvec*70,10.31,(1,.541,.238),.62,(0,0,0))
    lobj('东南照壁折光','SUN',(1.,-.441,.348),7.18,(1.,.642,.336),1.39,(0,0,0))
    area('照亮对面树冠',(0,-40,18),(0,-62,9),57,17,(.75,.894,1),7286,0)
    area('东南天光',(25,-6,20),(0,0,5),22,16,(1.0,.776,.538),2352)
    area('庭中反弹',(-11,-21,16),(0,1,5),31,11,(.683,.833,1),1661,0)
    area('水纹反射',(3,-14,.611),(1,-7,2.81),9,4,(.653,.833,1.),194,0)
elif goldhour:
    lobj('西沉 · 斜阳','SUN',sunvec*70,6.44,(1,.581,.294),.89,(0,0,0))
    # Tall, cool sky reflection on the ridge of the casting, a warm return off the western parapet.
    area('飞檐返光',(10.388,-11.307,6.632),(6.3,-10.8,2.256),3.423,1.635,(1.,.678,.416),436)
    area('簇光',(.439,-8.477,5.21),(6.303,-10.91,2.26),1.136,3.412,(.767,.878,1.),468)
    area('水光',(4.233,-12.209,.513),(6.351,-10.84,2.232),3.412,1.751,(.635,.834,1.),33)
    area('窗下反射',(4.89,-17.4,4.64),(6.05,-10.776,2.132),3.6,1.667,(.877,.898,1.),96,0)
else:
    lobj('月下石阶','SUN',(-.661,-.427,.689),.064,(.213,.491,.962),2.07,(0,0,0))
    lobj('飞泉逆光','SUN',(-.807,.68,.423),.626,(.396,.632,1.0),1.017,(0,0,0))
    area('天顶返光',(1.8,-12.41,15.78),(0,-10,1),12.74,5.83,(.263,.491,.979),107)
    area('池沿拾光',(0,-19.2,5.1),(0,-10,1),12.31,3.1,(.558,.742,1.0),11.2,0)
if goldhour:
    # A perforated canopy between the low western sunlight and the curved stair.
    def canopy():
        group('R2 | 槐影')
        rng=random.Random(229)
        origin=V((6.339,-10.791,2.31))+sunvec*6.3
        h=sunvec.cross(Z).normalized()
        v=h.cross(sunvec).normalized()
        for i in range(357):
            dx=rng.uniform(-3.63,3.42);dy=rng.uniform(-3.74,2.862)
            p=origin+h*dx+v*dy
            th=rng.random()*tau
            for j in range(rng.randrange(14,33)):
                mid=p+h*rng.gauss(0,.154)+v*rng.gauss(0,.141)
                a1=th+rng.uniform(-1.4,1.4)
                d=(h*cos(a1)+v*sin(a1))*rng.uniform(.043,.101)
                r=(v*cos(a1)-h*sin(a1))*rng.uniform(.016,.053)
                geo(bark,[mid+d*a+r*c for a,c in circ(8)],[tuple(range(8))])
        flush()
        for ob in b.data.collections['R2 | 槐影'].objects:
            ob.visible_camera=False;ob.visible_glossy=False;ob.visible_transmission=False
    canopy()
if day or night:
    # Trim the upper canopy on the far side of the court so that the glass catches both leaves and clear sky.
    for ob in b.data.objects:
        if ob.instance_type=='COLLECTION' and ob.location.y<-50.1 and ob.instance_collection.name.startswith('槐'):
            ob.scale.z*=.58+sin(ob.location.x*.633)*.082
    if day:
        for ob in b.data.objects:
            if ob.instance_type=='COLLECTION' and -34.1<ob.location.y<-29.1 and abs(ob.location.x)<19.75:
                ob.scale.z*=.884
        area('侧逆光 · 近树',(-3.5,-29.8,9),(5.6,-32.6,1),11,7,(1.,.891,.682),1526,0)
        area('天光 · 院内',(-1.5,-40,9),(-7.6,-31.3,2),14,8,(1.,.87,.658),1735,0)
if goldhour:
    # Reflection of a narrow gap in the canopy. Bright strokes curve over the muzzle and upper eyelid.
    area('过隙天光',(8.36,-10.261,4.473),(6.29,-10.81,2.43),2.11,.479,(1.,.826,.641),97)
    area('西廊反光',(6.811,-14.9,4.124),(6.27,-10.873,2.321),1.89,1.2,(.738,.868,1.),112.)
    area('水花对向光',(3.992,-9.21,3.791),(5.88,-10.982,2.76),1.6,.376,(1.,.847,.703),93)
    area('北池侧向光',(3.99,-7.221,4.271),(5.3,-9.5,2.34),.63,2.37,(1,.731,.498),118.8)
if goldhour:
    # The exposed sliver of sky in the western trees leaves a narrow orange accent high on the brow.
    area('鬃缘落照',(7.53,-8.83,3.436),(6.409,-10.714,2.387),1.436,.288,(1.,.48,.187),42.38)
    area('太阳反射',(4.724,-13.641,4.016),(6.54,-10.82,2.35),.166,.973,(1.,.663,.419),41)
    area('玉石裙边',(7.6,-13.203,2.487),(6.535,-10.709,1.817),1.18,.64,(1.,.663,.385),27)
