# Calibrated reflection, rapidly changing phase boundaries and capillary waves
def surface_water(m,ispond,air):
    t=m.node_tree;t.nodes.clear();out=nd(t,'ShaderNodeOutputMaterial',(814,71))
    v=normalout(t);ps=nd(t,'ShaderNodeBsdfPrincipled',(25,83))
    put(t,1.333,ps,'IOR')
    put(t,.025 if air else .016 if ispond else .010,ps,'Roughness')
    put(t,.639 if air else .949 if ispond else .986,ps,'Transmission Weight')
    put(t,(.49,.706,.643,1) if ispond else (.968,.989,1,1),ps,'Base Color')
    put(t,.066 if ispond else .0,ps,'Metallic')
    fog=.0004 if SHOT=='11' else .075
    if air:
        put(t,(.866,.975,1,1),ps,'Emission Color');put(t,fog,ps,'Emission Strength')
    if ispond:
        np1=noise(t,vm(t,v,'MULTIPLY',(.665,1.68,.624),(-1081,112)),3.52,3.0,.54,.32)
        np2=noise(t,v,18,2,.46,.1,(-770,-319))
        nrm=bump(t,np1,.059,.5,bump(t,np2,.0024,.43,None,(-420,-344)),(-234,-68))
    else:
        np1=noise(t,v,44,3,.596,.33)
        nrm=bump(t,np1,.0033,.39,None,(-269,116))
    put(t,nrm,ps,'Normal')
    shad=nd(t,'ShaderNodeLightPath',(42,648));tr=nd(t,'ShaderNodeBsdfTransparent',(284,477))
    put(t,(.823,.913,.892,1) if ispond else (.92,.95,.948,1),tr,0)
    ms=nd(t,'ShaderNodeMixShader',(565,225));put(t,shad.outputs['Is Shadow Ray'],ms,0);put(t,ps.outputs[0],ms,1);put(t,tr.outputs[0],ms,2)
    put(t,ms.outputs[0],out,0)
for i,m in enumerate([jet,pool,white]):surface_water(m,i==1,i==2)
# Windows look into shaded rooms at dawn and through varied gauze and flame light in the evening.
for m in b.data.materials:
    if not m.name.startswith('R2｜窗内'):continue
    idx=int(m.name[-2:]);p=PBR(m);t=m.node_tree
    pos=normalout(t)
    rag=noise(t,vm(t,pos,'MULTIPLY',(2.48,2.3,.192),(-1070,218)),1.221,3,.525,.073,(-830,50))
    n=noise(t,pos,.912,3,.58,.1,(-810,326))
    c=mix(t,.66,n,rag,'MULTIPLY',(-530,478))
    warm=ramp(t,c,[(.157,'50180a'),(.342,'ff8a2a'),(.523,'ffc469'),(.79,'fff0bc')],(-256,363))
    if SHOT!='11':warm=ramp(t,c,[(.157,'60200a'),(.342,'fd933b'),(.523,'ffe3a2'),(.79,'fff3c9')],(-256,363))
    socket(p,'Emission Color',warm)
    intensity=([.0006,.124,1.483,.486,.032] if SHOT=='11' else [.002,.016,.042,.015,.021])[idx]
    socket(p,'Emission Strength',intensity)
    m.cycles.emission_sampling='NONE'
# Surface variation at three scales and stone wetting.
def stone_shader(m,sculpt=False,wall=False):
    p=PBR(m);t=m.node_tree
    vec=normalout(t)
    a=noise(t,vec,2.32 if not sculpt else 5.83,5,.624,.53,(-1023,673))
    b1=noise(t,vec,19.8,4,.628,.236,(-789,994))
    joint=mix(t,.442,a,b1,xy=(-517,792))
    ca= [('807564','d0bca2','fcf1d8'),('46392f','857666','c2ae98'),('827566','c7b69c','f4e9d4')][0 if sculpt else (1 if wall else 2)]
    tone=ramp(t,joint,[(.32,ca[0]),(.47,ca[1]),(.64,ca[2])],(-275,783))
    pits=noise(t,vec,123,2,.645,.235,(-730,-326))
    deep=mapval(t,pits,.25,.397,.182,1.,(-433,-312))
    c=mix(t,.739,tone,deep,'MULTIPLY',(109,748))
    if sculpt or wall:
        streak=noise(t,vm(t,vec,'MULTIPLY',(2.281,1.843,.487),(-1050,1257)),1.867,4,.654,.367,(-799,1250))
        var=mapval(t,streak,.274,.619,.55,1.123,(-309,1258))
        c=mix(t,.686,c,var,'MULTIPLY',(305,916))
    socket(p,'Base Color',c)
    rough=mapval(t,a,.319,.704,.207 if sculpt else .352,.51 if sculpt else .716,(213,-283))
    socket(p,'Roughness',rough)
    if sculpt:
        socket(p,'Coat Weight',mapval(t,b1,.338,.583,.818,.046,(11,-886)))
        socket(p,'Coat Roughness',.114)
        socket(p,'Subsurface Weight',.073)
        socket(p,'Subsurface Scale',.006)
    nA=bump(t,pits,.00133 if sculpt else .00248,.535,None,(-247,-543))
    nr=bump(t,b1,.00157 if sculpt else .00473,.473,nA,(32,-478))
    socket(p,'Normal',nr)
    if sculpt:socket(p,'Coat Normal',nr)
    p.location=(799,138);t.nodes.get('Material Output').location=(1211,122)
for m in b.data.materials:
    if m.name.startswith('R2｜袍') or m.name.startswith('R2｜雕花'):stone_shader(m,True,False)
    if m==iv:stone_shader(m)
    if m==fr:stone_shader(m,False,True)
if SHOT=='10':
    # projected focus patterns of the returning light on the staircase
    for m in [fr,lim,iv]:
        t=m.node_tree;ps=PBR(m);v=normalout(t);v2=vm(t,v,'MULTIPLY',(1.4,1.1,1.35),(-1010,1808))
        wt=noise(t,v2,1.6,2.3,.542,.34,(-955,2031))
        n=nd(t,'ShaderNodeTexNoise',(-989,1691));put(t,v2,n,0);put(t,2.711,n,'Scale');put(t,2.1,n,'Detail')
        warp=vm(t,n.outputs['Color'],'MULTIPLY',(.287,.226,.213),(-713,1578))
        vr=nd(t,'ShaderNodeTexVoronoi',(-433,1779),feature='DISTANCE_TO_EDGE')
        put(t,vm(t,v2,'ADD',warp,(-629,1803)),vr,'Vector');put(t,3.07,vr,'Scale')
        v3=mapval(t,vr.outputs[0],.0,.029,1.,0.,(-62,1861))
        mask=mapval(t,wt,.517,.724,0.,1.,(-174,2142))
        res=mathnode(t,v3,'MULTIPLY',mask,(166,1989))
        socket(ps,'Emission Color',(1,.588,.212,1))
        socket(ps,'Emission Strength',mathnode(t,res,'MULTIPLY',1.23,(413,1806)))
        m.cycles.emission_sampling='NONE'
for m in [copper,patina,bronze,iris]:
    t=m.node_tree;ps=PBR(m);obj=normalout(t)
    f1=noise(t,obj,12.64,5,.643,.31,(-902,788))
    f2=noise(t,obj,79.,3,.616,.184,(-873,1055))
    f3=noise(t,obj,322,2,.563,.103,(-923,-494))
    f=mix(t,.514,f1,f2,xy=(-539,887))
    old=['112825','32241c','714c33','966c51','c58e5f'] if m!=iris else ['08120e','19140e','51331e','70462a','ac744b']
    cc=ramp(t,f,list(zip([.244,.356,.489,.589,.726],old)),(-119,879))
    socket(ps,'Base Color',cc)
    socket(ps,'Metallic',.912 if m!=patina else .827)
    socket(ps,'Roughness',mapval(t,mix(t,.62,f,f3,xy=(-423,1252)),.337,.67,.419,.175,(-100,1196)))
    n1=bump(t,f3,.00053,.408,None,(-477,-632))
    n2=bump(t,f2,.00062,.416,n1,(-102,-611))
    socket(ps,'Normal',n2);socket(ps,'Coat Normal',n2)
    socket(ps,'Coat Weight',mapval(t,f1,.22,.681,.065,.343,(199,-404)));socket(ps,'Coat Roughness',.132 if m!=iris else .073)
    ps.location=(603,207);t.nodes['Material Output'].location=(994,197)
if SHOT in ('03','11'):
    g=next(m for m in b.data.materials if m.name.startswith('R2｜手工玻璃'))
    t=g.node_tree
    rg=next(n for n in t.nodes if n.type=='MAP_RANGE')
    rg.inputs[3].default_value=.265 if SHOT=='03' else .325
    gn=next(n for n in t.nodes if n.type=='BUMP')
    gn.inputs['Distance'].default_value=.0137
    gn.inputs['Strength'].default_value=.473
    gl=next(n for n in t.nodes if n.bl_idname=='ShaderNodeBsdfAnisotropic')
    gl.inputs['Color'].default_value=(.513,.751,1,1)
    gl.inputs['Roughness'].default_value=.017
# Microdroplets. A small unresolved reflected solar image is represented by a view-dependent glint.
for m in b.data.materials:
    if not m.name.startswith('R2｜微滴'):continue
    bright=m.name.endswith('高光')
    p=PBR(m);t=m.node_tree
    socket(p,'Base Color',(.947,.984,1.,1))
    socket(p,'Transmission Weight',.729 if bright else .904)
    socket(p,'IOR',1.333)
    socket(p,'Emission Color',(1.,.829,.563,1.) if SHOT=='10' else (.724,.896,1.,1))
    c=nd(t,'ShaderNodeLayerWeight',(-417,631))
    aa=mapval(t,c.outputs['Facing'],.001,.759,.052 if bright else .014,1.)
    val=10.51 if bright else .669
    if SHOT=='10':val*=1.745 if bright else 1.134
    if SHOT=='11':val*=.148 if bright else .078
    if SHOT=='03':val*=.739
    socket(p,'Emission Strength',mathnode(t,aa,'MULTIPLY',val,(-197,565)))
    m.cycles.emission_sampling='NONE'
if SHOT=='10':
    for m in [jet,white]:
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(p,'Emission Color',(.759,.884,1,1))
        socket(p,'Emission Strength',.024 if m==jet else .161)
if SHOT=='03':
    for m in b.data.materials:
        if not m.name.startswith('15｜御道石'):continue
        t=m.node_tree;p=PBR(m)
        a=noise(t,normalout(t),1.62,6,.719,.192,(-921,853))
        c=mapval(t,a,.32,.654,.094,.587,(-365,789))
        socket(p,'Roughness',c)
        socket(p,'Coat Weight',mapval(t,a,.31,.61,.479,.013,(-329,952)))
        socket(p,'Coat Roughness',.15)
