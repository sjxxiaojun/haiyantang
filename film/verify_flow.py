import bpy as b,numpy as np
from collections import Counter
S={int(s.name[:2]):s for s in b.data.scenes}
assert len(S[0].timeline_markers)==10
assert [m.frame for m in sorted(S[0].timeline_markers,key=lambda x:x.frame)]==[1,109,190,271,355,415,475,535,613,913]
for k,first in [(3,495),(10,566),(11,944)]:
    s=S[k];b.context.window.scene=s
    pool=[o for o in s.objects if o.type=='MESH' and any(m.type=='NODES' and m.name.startswith('飞沫') for m in o.modifiers)]
    assert len(pool)>=60
    def take(f):
        s.frame_set(f);dg=b.context.evaluated_depsgraph_get();dg.update();out=[]
        for o in pool:
            obj=o.evaluated_get(dg)
            p=np.empty((len(obj.data.vertices),3),np.float32);obj.data.vertices.foreach_get("co",p.ravel())
            assert len(p)==len(o.data.vertices)
            assert np.isfinite(p).all()
            out.append(p)
        return out
    A=take(first);B=take(first+1);C=take(first+5)
    moved=[]
    for n,o in enumerate(pool):
        w=np.empty((len(A[n]),3),np.float32);o.data.attributes['hy_gravity'].data.foreach_get("vector",w.ravel())
        valid=w[:,2]>.001
        if not valid.any():continue
        d=np.linalg.norm(B[n][valid]-A[n][valid],axis=-1);e=np.linalg.norm(C[n][valid]-A[n][valid],axis=-1)
        assert np.mean(np.maximum(e,d)>1e-5)>.9999, (o.name,np.mean(np.maximum(e,d)>1e-5))
        assert np.max(np.abs(A[n]))<50,o.name
        moved.append(d)
    print(k,len(pool),'systems',len(moved),'with free drops',len(np.hstack(moved)),'points, displacement median (mm/frame)',np.median(np.hstack(moved))*1000,flush=True)
