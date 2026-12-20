# Load the editable first-round .blend with Blender -b and run this script.
import os,sys
ROOT=os.path.dirname(os.path.abspath(__file__))
def runfile(n):
    p=os.path.join(ROOT,n+'.py')
    exec(compile(open(p,encoding='utf8').read(),p,'exec'),globals())
import bpy as b
iv=next(m for m in b.data.materials if m.name.startswith('01｜'))
runfile('lib')
def material(i):return next(m for m in b.data.materials if m.name.startswith('%02d｜'%i))
iv,lim,shad,tuff,fr,coral,gold,bronze,dark,lac,verd,blue,och,glass,slate,tiles,wet,bed,pool,jet,white,copper,patina,iris,bark=[material(i) if i!=6 else None for i in range(1,26)]
def runname():
    return sys.argv[sys.argv.index('--')+1]
def currname(k):return str(k)
def restore_cam(k):
    global cam,cd
    if len(s.timeline_markers):
        cam=next(m.camera for m in s.timeline_markers if m.name.startswith(k+' /'))
        camname=cam.name
        s.timeline_markers.clear()
        s.camera=cam;s.frame_set(1)
    cam=s.camera;cd=cam.data
    if k=='10':
        cd.dof.use_dof=True;cd.dof.aperture_fstop=1.67;cd.dof.aperture_blades=9
        cd.dof.focus_distance=(V((6.45,-10.91,2.43))-cam.location).length
    elif k=='11':cd.dof.aperture_fstop=4.0
    else:cd.dof.aperture_fstop=4.5
def dropgroup(prefix):
    for g in [c for c in b.data.collections if c.name.startswith(prefix)]:
        for o in list(g.objects):b.data.objects.remove(o,do_unlink=True)
        b.data.collections.remove(g)
def PBR(m):return m.node_tree.nodes.get('Principled BSDF')
def socket(n,attr,val):
    i=n.inputs[attr]
    for lnk in list(i.links):n.id_data.links.remove(lnk)
    put(n.id_data,val,n,attr)
def normalout(t):return nd(t,'ShaderNodeNewGeometry',(-1300,0)).outputs['Position']
def mathnode(t,a,op,q,xy=(-210,360),cl=False):
    n=nd(t,'ShaderNodeMath',xy,operation=op);put(t,a,n,0);put(t,q,n,1);n.use_clamp=cl;return n.outputs[0]
def mapval(t,a,lo,hi,x=0.,y=1.,xy=(-330,255)):
    n=nd(t,'ShaderNodeMapRange',xy)
    for i,v in enumerate([a,lo,hi,x,y]):put(t,v,n,i)
    return n.outputs[0]
def bump(t,a,d,stren=.47,nor=None,xy=(0,-290)):
    bp=nd(t,'ShaderNodeBump',xy);put(t,a,bp,'Height');put(t,d,bp,'Distance');put(t,stren,bp,'Strength')
    if nor is not None:put(t,nor,bp,'Normal')
    return bp.outputs[0]
def shader_mat(name):
    m=b.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    out=nd(t,'ShaderNodeOutputMaterial',(821,183));return m,t,out
def emission(name,c,e):
    m,t,out=shader_mat(name);em=nd(t,'ShaderNodeEmission',(414,230))
    put(t,col(c),em,'Color');put(t,e,em,'Strength');put(t,em.outputs[0],out,'Surface')
    m.diffuse_color=col(c)
    return m
def lobj(name,typ,p,en,co,rad,aim=None,h=None,gloss=1.0):
    d=b.data.lights.new(name,typ);d.energy=en;d.color=co
    if typ=='AREA':
        d.shape='DISK' if h is None else 'RECTANGLE';d.size=rad
        if h is not None:d.size_y=h
    if typ in ('POINT','SPOT'):d.shadow_soft_size=rad
    if typ=='SUN':d.angle=radians(rad)
    o=b.data.objects.new(name,d);o.location=p
    if aim is not None:o.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
    c=b.data.collections.get('R2 | 光场')
    if c is None:c=b.data.collections.new('R2 | 光场');s.collection.children.link(c)
    c.objects.link(o)
    if gloss==0:o.visible_glossy=False
    return o
def fin():
    flush()
    print('MASTER',len(s.objects),sum(len(m.polygons) for m in b.data.meshes if m.users),'polygons',flush=True)
    b.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--')+2]),compress=True)
SHOT=runname()
if SHOT=='sculpt':
    dropgroup('08 生肖')
    runfile('water')
    runfile('bronzes')
    runfile('robe')
    runfile('sculpt')
    fin()
elif SHOT=='glass':
    runfile('glazing')
    runfile('pond')
    fin()
else:
    if 'SAVE' in sys.argv:
        for me in b.data.meshes:me['shared']=me.name
    restore_cam(SHOT)
    random.seed(1791)
    runfile('materials')
    runfile('lights')
    runfile('practicals')
    runfile('finishing')
    runfile('macro')
    flush()
    if 'SAVE' in sys.argv:
        s.name={'03':'03 | 清晨 · 西立面','10':'10 | 落日 · 马首与龙首','11':'11 | 星夜 · 西池'}[SHOT]
        s.camera.name='机位 '+SHOT
        s.render.resolution_x=2304;s.render.resolution_y=1152;s.render.resolution_percentage=100
        s.render.filepath='//Output/'+SHOT+'-';s.use_nodes=False
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
        s.cycles.samples=48;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=9;s.cycles.adaptive_threshold=.029
        s.cycles.max_bounces=9;s.cycles.diffuse_bounces=3;s.cycles.transparent_max_bounces=12
        s.cycles.glossy_bounces=5;s.cycles.transmission_bounces=8;s.cycles.filter_width=1.25
        s.cycles.blur_glossy=.19;s.cycles.sample_clamp_indirect=7.5;s.cycles.use_denoising=True;s.cycles.use_light_tree=True
        s.frame_start=1;s.frame_end=1
        s['机位']=SHOT
        s['说明']='星夜版静帧。镜头与时间见说明文件。彩色审片图另做了镜头辉光和色调处理。'
        for screen in b.data.screens:
            for area1 in screen.areas:
                if area1.type=='VIEW_3D':
                    space=area1.spaces.active;space.region_3d.view_perspective='CAMERA'
                    space.region_3d.view_camera_zoom=4
                    space.overlay.show_overlays=False
                    space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
        if SHOT=='10':
            for ob in b.data.objects:
                if ob.type=='MESH' and ob.active_material==jet and any('水线' in c.name for c in ob.users_collection):
                    ob.data['shared']='macro.'+ob.data.name
        b.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('SAVE')+1]),compress=True)
    else:runfile('develop')
