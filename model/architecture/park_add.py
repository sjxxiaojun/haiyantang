# Distant tree belts keep the south camera's sight line within the garden.
import bpy as b,random,os
random.seed(182);u=random.uniform;s=b.context.scene
c=b.data.collections['10 植栽 | TREES']
for j in range(8):
    for i in range(26):
        proto=b.data.collections['槐 | '+str(random.randrange(5))]
        o=b.data.objects.new('槐 · 远林',None);o.instance_type='COLLECTION';o.instance_collection=proto;c.objects.link(o)
        o.location=(-72-j*6.42+u(-2.5,2.5),-73+i*7.4+u(-2.58,2.53),-.03)
        o.rotation_euler.z=u(0,6.28)
        k=u(1.125,1.956)
        o.scale=(k,k,k);o.empty_display_size=.12
for o in b.data.collections['12 园墙及远景 | PARK'].objects:
    if '远岫' in o.name:
        o.scale.z=.711
        mod=o.modifiers.new('远山平滑','SUBSURF');mod.levels=1;mod.render_levels=2
b.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'Garden.blend'),compress=False)
