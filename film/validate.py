"""Check cameras, sequencer timing and the plane error. Optional Cycles test render."""
import bpy as b,os,sys,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"fps24"))
from direct import frame,bounds
from mathutils import Vector
scenes={int(s.name[:2]):s for s in b.data.scenes};master=scenes[0]
assert len(b.data.sounds)==1 and b.data.sounds[0].packed_file
assert len(b.data.shape_keys)>=62 and master.frame_end==1008
for i in range(1008):
    s=scenes[3 if i<534 or 612<=i<912 else 10 if i<612 else 11]
    seg=[c for c in master.sequence_editor.sequences if c.type=='SCENE' and c.frame_final_start<=i+1<c.frame_final_end]
    assert len(seg)==1 and seg[0].scene==s
    assert i+1-seg[0].frame_start+s.frame_start==i+1
    if i not in bounds and i+1 not in bounds and i%29: continue
    b.context.window.scene=s;dg=b.context.evaluated_depsgraph_get();s.frame_set(i+1);dg.update()
    k,p,aim,lens=frame(i);cam=s.camera.evaluated_get(dg)
    assert abs(cam.data.lens-lens)<.0001 and (cam.location-Vector(p)).length<.0001
    look=(Vector(aim)-Vector(p)).normalized()
    assert abs((cam.rotation_quaternion@Vector((0,0,-1))).dot(look)-1)<.0001
o=next(o for o in scenes[3].objects if o.type=='MESH' and o.active_material and o.active_material.name.startswith('R2｜手工玻璃'))
m=o.data;p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel())
assert len(p)==116580 and np.ptp(p.reshape((-1,1005,3)),axis=1).min(axis=1).max()<.00001
assert m.shape_keys.key_blocks[1].value==0
print('42 seconds, camera checks passed, 116 plane arrays, packed stereo.',flush=True)
if 'RENDER' in sys.argv:
    for s in b.data.scenes:
        s.render.resolution_percentage=18;s.cycles.samples=2;s.cycles.use_denoising=False;s.render.use_motion_blur=False
        s.cycles.max_bounces=3;s.cycles.use_adaptive_sampling=False
    b.context.window.scene=master
    for i in [301,565,786,943]:
        master.frame_set(i);master.render.filepath=os.path.abspath('preview/vse%d.png'%i)
        b.ops.render.render(scene=master.name,write_still=True)
