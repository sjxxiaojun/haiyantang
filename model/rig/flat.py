"""Ground the reflected image on a single plane through each arched opening.
Does not change the curved exterior stonework. Preserve the original editable rig."""
import os,bpy as b,numpy as np
from mathutils import Vector
seen=set()
for sc in b.data.scenes:
 for o in sc.objects:
    if o.type!='MESH' or not o.active_material:continue
    ma=o.active_material
    if not ma.name.startswith('R2｜手工玻璃'):continue
    m=o.data
    if m not in seen:
        a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
        np.savez_compressed("cache/former.npz",v=a)
        faces=a.reshape((-1,1005,3))
        err=[]
        for p in faces:
            ax=int(np.argmin(np.ptp(p,axis=0)))
            err.append(np.ptp(p[:,ax]))
            p[:,ax]=np.mean(p[-25:,ax])
        m.vertices.foreach_set('co',a.ravel())
        m.polygons.foreach_set('use_smooth',np.zeros(len(m.polygons),bool))
        m.update();seen.add(m)
        print('Glazing',len(faces),'openings. Peak former bulge, mm',1000*max(err),'now',max(np.ptp(p,axis=0).min() for p in faces))
    nodes=ma.node_tree.nodes;links=ma.node_tree.links
    for n in list(nodes):
        if n.type=='BUMP':
            nodes.remove(n)
        elif n.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'):
            if n.inputs.get('Roughness'):n.inputs['Roughness'].default_value=.005
        elif n.type=='MAP_RANGE':
            n.inputs[3].default_value=.241
            n.inputs[4].default_value=.992
        elif n.type=='FRESNEL':n.inputs[0].default_value=1.517
    ma['玻面']='整樘共面，保留独立木棂、亮子和反射层'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('projects/Flat.blend'),compress=True)
