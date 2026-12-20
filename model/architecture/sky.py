world=b.data.worlds.new('北地 · 晴岚');s.world=world;world.use_nodes=True
t=world.node_tree; sky=nd(t,'ShaderNodeTexSky',(-710,230),sky_type='NISHITA')
sky.sun_disc=False;sky.sun_elevation=radians(36);sky.sun_rotation=radians(-50);sky.air_density=1.13;sky.dust_density=1.42;sky.ozone_density=1.24
bg=t.nodes['Background'];put(t,sky.outputs[0],bg,0);put(t,.213,bg,1)
sun=b.data.lights.new('薄日','SUN');sun.angle=radians(.89);sun.energy=7.836;sun.color=(1.0,.804,.59)
so=b.data.objects.new('薄日',sun);s.collection.objects.link(so)
so.location=(47,-39,41);so.rotation_euler=(-so.location).to_track_quat('-Z','Y').to_euler()
# A procedural, graded day sky for the camera and water, separate calibrated skylight for diffuse rays.
tex=nd(t,'ShaderNodeTexCoord',(-1530,-180)).outputs['Generated']
sep=nd(t,'ShaderNodeSeparateXYZ',(-1310,-90));put(t,tex,sep,0)
def mathnode(t,v,op,q,xy):
    n=nd(t,'ShaderNodeMath',xy,operation=op)
    put(t,v,n,0);put(t,q,n,1);return n.outputs[0]
zdir=mathnode(t,sep.outputs[2],'MULTIPLY',1.66,(-1120,-110))
zg=mathnode(t,zdir,'MAXIMUM',.05,(-931,-190))
zp=mathnode(t,zg,'ADD',.088,(-725,-260))
pv=vm(t,tex,'DIVIDE',zp,(-485,-252))
# Cloud strata in perspective
hc=noise(t,pv,1.116,7,.638,.27,(-235,-226))
skyc=ramp(t,zdir,[(.0,(2.026,1.918,1.681,1)),(.168,(.417,.795,1.29,1)),(.48,(.155,.422,.808,1)),(.92,(.06,.224,.51,1))],(74,-286))
cloud=ramp(t,hc,[(.493,(0,0,0,1)),(.673,(.96,.96,.96,1))],(49,-563))
cl=mix(t,cloud,skyc,(2.96,2.7,2.28,1),xy=(410,-240))
lp=nd(t,'ShaderNodeLightPath',(30,510))
fac=mathnode(t,lp.outputs['Is Camera Ray'],'MAXIMUM',lp.outputs['Is Glossy Ray'],(343,570))
bb=nd(t,'ShaderNodeBackground',(653,110));put(t,cl,bb,0);put(t,1.04,bb,1)
ms=nd(t,'ShaderNodeMixShader',(903,299));put(t,fac,ms,0);put(t,bg.outputs[0],ms,1);put(t,bb.outputs[0],ms,2)
t.nodes['World Output'].location=(1154,217);put(t,ms.outputs[0],t.nodes['World Output'],0)
