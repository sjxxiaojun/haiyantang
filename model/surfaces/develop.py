# Blender 4.3.x • render selected review cameras. In official binaries the normal Cycles denoiser suffices.
import bpy as b,sys,os,math,numpy as np,ctypes as ct
from mathutils import Vector as V
base=os.path.dirname(os.path.abspath(__file__));path=lambda x:os.path.join(base,x)
s=b.context.scene
cam=s.camera;cd=cam.data
K,width,ns,out=sys.argv[sys.argv.index('--')+1:][:4]
W=int(width);H=W//2
out=os.path.abspath(out);os.makedirs(out,exist_ok=True)
s.render.resolution_x=W;s.render.resolution_y=H
s.render.resolution_percentage=100
s.cycles.samples=int(ns);s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.066 if int(ns)<25 else .037
s.cycles.adaptive_min_samples=min(8,int(ns))
s.render.use_persistent_data=True
s.cycles.use_denoising=False
s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32'
import subprocess
aux=os.path.exists(path('../work/modules/oidn'))
s.cycles.use_denoising=not aux
if aux:
    s.view_layers[0].cycles.denoising_store_passes=True
    s.use_nodes=True;tree=s.node_tree;tree.nodes.clear()
    p=tree.nodes.new('CompositorNodeRLayers');q=tree.nodes.new('CompositorNodeComposite')
    tree.links.new(p.outputs['Image'],q.inputs[0]);f=tree.nodes.new('CompositorNodeOutputFile')
    f.base_path=out;f.format.file_format='OPEN_EXR';f.format.color_depth='32';f.format.color_mode='RGB'
    f.file_slots[0].path='n';f.file_slots.new('a')
    tree.links.new(p.outputs['Denoising Normal'],f.inputs[0]);tree.links.new(p.outputs['Denoising Albedo'],f.inputs[1])
def load(name):
    im=b.data.images.load(out+'/'+name+'.exr',check_existing=False)
    raw=np.empty((H,W,4),np.float32);im.pixels.foreach_get(raw.ravel());b.data.images.remove(im)
    return np.ascontiguousarray(raw[:,:,:3])
def develop(k):
    s.render.filepath=out+'/r.exr'
    b.ops.render.render(write_still=True)
    if aux:
        imgs={'color':load('r'),'albedo':load('a0001'),'normal':load('n0001'),'output':np.empty((H,W,3),np.float32)}
        np.save(out+'/input.npy',np.stack(list(imgs.values())[:3]))
        subprocess.run(['python3',path('denoise.py'),out],check=True)
        imgs['output']=np.load(out+'/result.npy')
        pic=b.data.images.new('Cycles Developed',width=W,height=H,float_buffer=True)
        rgba=np.ones((H,W,4),np.float32);rgba[:,:,:3]=imgs['output']
        pic.pixels.foreach_set(rgba.ravel());pic.update()
    else:
        pic=b.data.images.load(out+'/r.exr',check_existing=False)
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8'
    pic.save_render(filepath=out+'/'+k+'.png',scene=s);b.data.images.remove(pic)
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32'

s.frame_set(1)
s.cycles.samples=int(ns)
s.cycles.adaptive_threshold=.025 if int(ns)>=25 else .048 if int(ns)>=15 else .069
s.cycles.adaptive_min_samples=min(int(ns),9 if int(ns)>=20 else 4)
s.cycles.max_bounces=9;s.cycles.diffuse_bounces=3 if int(ns)>20 else 2
s.cycles.transparent_max_bounces=12;s.cycles.glossy_bounces=5;s.cycles.transmission_bounces=8
s.cycles.blur_glossy=.19;s.cycles.sample_clamp_indirect=7.5
s.cycles.filter_width=1.25
s.render.image_settings.file_format='OPEN_EXR'
s.cycles.use_light_tree=True
develop(K)
