# A dim band of night haze and a field fixed to world directions. Each layer samples different star colours and flux.
def dot_of(vec,axis,xy):
    n=nd(t,'ShaderNodeVectorMath',xy,operation='DOT_PRODUCT')
    put(t,vec,n,0);put(t,tuple(axis),n,1)
    return n.outputs['Value']
def scl(z,q,xy):return mathnode(t,z,'MULTIPLY',q,xy)
cdir=V((-.441,-.269,1.)).normalized()
alt=dot_of(wc,cdir,(-1526,1257))
bandheight=mathnode(t,alt,'SUBTRACT',.031,(-1371,1304))
amplitude=mathnode(t,bandheight,'ABSOLUTE',0.,(-1187,1304))
veil=mapval(t,amplitude,.004,.147,1.,0.,(-912,1261))
dust=noise(t,vm(t,wc,'MULTIPLY',(1.,1.21,1.5),(-1389,1551)),9.7,7,.681,.49,(-1165,1635))
speckle=mapval(t,dust,.348,.639,0.,1.,(-911,1647))
pathshine=scl(scl(veil,veil,(-673,1275)),speckle,(-425,1301))
env=mix(t,pathshine,env,(.0082,.0147,.0271,1.),'ADD',(-124,1198))
# Keep stars away from the lunar disc, and let the thin cloud streaks partially veil them.
clear=mapval(t,dd,.015,.10,.0,1.,(-708,749))
hush=mapval(t,cnoise,.474,.71,1.,.25,(-813,860))
lm=scl(clear,hush,(-428,842))
bfield=None
for j,(sc,rad,lum) in enumerate([(33.8,.037,7.9),(65.16,.065,4.42),(119.4,.092,1.91),(197.2,.109,.522)]):
    y=2387+j*798
    points=nd(t,'ShaderNodeTexVoronoi',(-1690,y),feature='F1',voronoi_dimensions='3D')
    inp=vm(t,wc,'ADD',(.27151*j+.395,1.762*j,-.224*j),(-1933,y))
    put(t,inp,points,'Vector');put(t,sc,points,'Scale')
    tone=nd(t,'ShaderNodeSeparateRGB',(-1414,y-173));put(t,points.outputs['Color'],tone,0)
    cold=ramp(t,tone.outputs[0],[(.0,(1.,.653,.343,1.)),(.12,(1.,.867,.724,1.)),(.42,(.826,.914,1.,1.)),(1.,(.439,.645,1.,1.))],(-951,y-476))
    power=mapval(t,tone.outputs[1],.036,1.,.152,1.,(-1111,y-81))
    power=scl(power,power,(-925,y-181))
    w=mapval(t,tone.outputs[2],0.,1.,rad*.733,rad*1.17,(-1194,y+163))
    r=mathnode(t,points.outputs[0],'DIVIDE',w,(-854,y+114))
    core=mapval(t,r,.08,1.,1.,0.,(-674,y+235))
    wgt=scl(power,scl(core,core,(-455,y+177)),(-212,y+90))
    wgt=scl(wgt,lum,(60,y+56))
    if j>=2:wgt=scl(wgt,mapval(t,pathshine,0.,1.,.69,2.82,(-161,y-273)),(217,y+78))
    bfield=mix(t,wgt,bfield if bfield is not None else (0.,0.,0.,1.),cold,'ADD',(532,y))
env=mix(t,lm,env,bfield,'ADD',(484,1145))
