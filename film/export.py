"""Blender 4.3 | export normalized world space geometry, passes and launch velocities."""
import os,sys,numpy as np,bpy as b,struct
from mathutils import Matrix
s=next(sc for sc in b.data.scenes if sc.name.startswith('03 |'))
b.context.window.scene=s
b.context.evaluated_depsgraph_get()
s.frame_set(1)
b.context.view_layer.update()
print([(list(o.location),list(o.matrix_basis.translation)) for o in s.objects if o.instance_type=="COLLECTION"][:4])
def uint(*a):f.write(struct.pack('<%dI'%len(a),*a))
def vec(a):f.write(np.asarray(a,np.float32).tobytes())
def mesh(o):
    m=o.data
    mm=o.active_material
    mn=mm.name
    if mn.startswith('R2'):
        tip=mn[3:5];idx={'微滴':20 if '细浪' in mn else 21,'手工':14,'窗内':9,'袍 ':1,'雕花':1}.get(tip,3)
    else:idx=int(mn[:2])
    a=np.array(o.matrix_basis,dtype=np.float32)
    p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel())
    n=np.empty_like(p);m.vertices.foreach_get('normal',n.ravel())
    if np.max(abs(a-np.eye(4)))>.000001:
        p=p@a[:3,:3].T+a[:3,3];n=n@np.linalg.inv(a[:3,:3])
        n/=np.maximum(1.e-8,np.linalg.norm(n,axis=-1)[:,None])
    tri=m.loop_triangles
    ts=np.empty((len(tri),3),np.uint32)
    tri.foreach_get('vertices',ts.ravel())
    smooth=np.empty(len(tri),bool)
    tri.foreach_get('use_smooth',smooth)
    if idx==28 and len(m.materials)>1:
        pc=np.empty(len(m.polygons),np.int32)
        m.polygons.foreach_get('material_index',pc)
        smooth=np.repeat(pc.astype(np.uint8)+2,2)
        assert len(smooth)==len(ts)
    uint(idx,len(p),len(ts),int(o.visible_camera),int(o.visible_shadow));vec(mm.diffuse_color[:3])
    if idx==14 and m.shape_keys and os.getenv('ROUGH') and len(p)==116580:
        m.shape_keys.key_blocks[1].data.foreach_get('co',p.ravel())
    vec(p);vec(n);f.write(ts.tobytes());f.write(smooth.tobytes())
    if mn.startswith('20｜') and '水线与飞沫' in o.users_collection[0].name:
        j=int(o.users_collection[0].name.split('| ')[1][:2])-1
        nr=26 if j in (2,4,6,8) else 13
        sg=1 if j%2==0 else -1;i=j//2
        jets[j]=list(p[:nr].mean(axis=0))+[sg*(.301+i*.081),-14.873+.691-.252*i,1.262,1.721+.211*i]
def group(col):
    objs=[o for o in col.objects if not o.hide_render and o.type=='MESH' and not o.get('water_preview')]
    uint(len(objs))
    for o in objs:mesh(o)
jets={}
os.makedirs('cache',exist_ok=True)
with open('cache/world0.bin' if os.getenv('ROUGH') else 'cache/world.bin','wb') as f:
    instances=[o for o in s.objects if not o.hide_render and o.instance_type=='COLLECTION']
    cols=sorted(set(o.instance_collection for o in instances),key=lambda c:c.name)
    uint(len(cols),len(instances));group(s)
    for col in cols:group(col)
    for o in instances:
        c=o.instance_collection
        mat=np.array(o.matrix_basis @ Matrix.Translation(-c.instance_offset))[:3,:]
        if '原高' in o:mat[2,2]=o['原高']
        uint(cols.index(c)+1);vec(mat)
print(jets,flush=True)
np.savetxt('cache/water',np.array([jets[j] for j in range(12)]))
