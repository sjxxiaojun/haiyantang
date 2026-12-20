import bpy as b, os,sys
folder,target=sys.argv[sys.argv.index('--')+1:]
D=b.data
# All buildings, robes and castings share the same underlying meshes, but their materials belong to the scene-specific objects.
for k in ('03','10'):
    with D.libraries.load(os.path.abspath(os.path.join(folder,k+'.blend')),link=False) as (src,dst):
        dst.scenes=[n for n in src.scenes if n.startswith(k+' |')]
    print('appended',k,flush=True)
shared={}
count=0
for ob in list(D.objects):
    if ob.type!='MESH' or not ob.data.get('shared'):continue
    label=ob.data['shared']
    if label not in shared:shared[label]=ob.data
    me=shared[label]
    if ob.data==me:continue
    assert len(me.vertices)==len(ob.data.vertices) and len(me.polygons)==len(ob.data.polygons) and len(me.materials)==len(ob.data.materials)
    materials=[slot.material for slot in ob.material_slots]
    ob.data=me
    for i,ma in enumerate(materials):
        if ma!=me.materials[i]:
            ob.material_slots[i].link='OBJECT'
            ob.material_slots[i].material=ma
    count+=1
for m in list(D.meshes):
    if not m.users:b.data.meshes.remove(m)
    elif m.get('shared'):del m['shared']
print('Reused',count,'meshes. Standalone meshes',len(D.meshes),flush=True)
for s in D.scenes:
    print(s.name,len(s.objects),s.camera.name,s.world.name,flush=True)
    s.use_fake_user=True
    s['review_status']='R02.1 · 星夜修订 · 仅静帧'
    assert len(s.objects)>1880
    assert s.world is not None
    assert s.camera in list(s.objects)
    assert s.cycles.max_bounces==9
    s.render.filepath='//Output/'+s.name[:2]+'-'
assert len(D.scenes)==3
for txt in list(D.texts):
    if txt.name.startswith('00 · 阅读我'):D.texts.remove(txt)
for scr in D.screens:
    for area1 in scr.areas:
        if area1.type=='VIEW_3D':
            sp=area1.spaces.active
            sp.use_local_camera=False
            sp.camera=b.context.scene.camera
intro=b.data.texts.new('00 · 三时光影.txt')
intro.write('海晏堂 · 三时光影\n\n03  清晨，西立面\n10  日落，马首与龙首\n11  星夜，西池。打开时默认显示这个场景。\n\n切换右上方的场景可选择机位。三场共用建筑主体网格，世界、光源、可见物件和若干材质各自独立。\n这是三张定帧的工程，时间线没有连续动画。审片文件另外做了镜头光晕与色彩处理。完整说明随工程附上。')
b.ops.wm.save_as_mainfile(filepath=os.path.abspath(target),compress=True)
