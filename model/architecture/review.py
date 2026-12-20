# Apply the approved-for-review camera positions to the geometry master.
import os,bpy as b,sys
from mathutils import Vector as V
base=os.path.dirname(os.path.abspath(__file__))
s=b.context.scene;cam=s.camera;cd=cam.data
def apply_cameras():
    global cam,cd
    src=open(os.path.join(base,'cam.py'),encoding='utf-8').read();exec(src[src.index('shots='):],globals())
    marks=[
        (1,'02','01 / 片门'),(49,'02','01 / 黑白'),(97,'02','02 / 破幕'),(145,'02','03 / 西面'),
        (217,'03','04 / 西南'),(337,'04','05 / 南面'),(457,'05','06 / 锡海'),(529,'11','07 / 东面'),
        (625,'13','08 / 北面'),(745,'07','09 / 西北'),(841,'09','10 / 兽首'),(949,'14','11 / 西池')]
    coll=b.data.collections.new('00 审片机位 | CAMERAS');s.collection.children.link(coll)
    targets={}
    for f,k,name in marks:
        if k not in targets:
            cd=b.data.cameras.new('光学 '+k);cam=b.data.objects.new('03 / 西面 · 兼 01 和 02' if k=='02' else name,cd)
            cd.clip_end=2500.;cd.clip_start=.07;cd.sensor_width=36.;cd.display_size=.95;cd.passepartout_alpha=1
            coll.objects.link(cam);frame(k)
            cam['camera_code']=k;cam['look_at']=list(shots[k][1]);cam['focal_mm']=shots[k][2]
            targets[k]=cam
        m=s.timeline_markers.new(name,frame=f);m.camera=targets[k]
    old=s.camera
    s.frame_set(145);s.camera=targets['02']
    if old and old not in targets.values():b.data.objects.remove(old,do_unlink=True)
    s.render.filepath='//Output/frame_'
    s.render.resolution_x=2160;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.cycles.samples=32
    for screen in b.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID'
                sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_shadows=True
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.clip_end=2500.
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=13.;sp.camera=targets['02']
    doc=b.data.texts.new('00 · 阅读我')
    doc.write('海晏堂 · 午正 | 第 1 轮关键帧\n九个三维机位。时间线标记只用来切换预览相机，未制作连续运镜。\n西面为正，南为 +X，东为 +Y，上为 +Z。\n01、02、03 共用西面底片，黑白胶片及破幕效果在渲染后叠加。\n水弧与水滴是午正瞬时造型，未做连续水流动画。\n选择输出位置后再渲染。按数字小键盘 0 可以切换相机视角。')
    s['review_status']='Stills only / 午正造型 / V1'
    s['orientation']='X = south, Y = east, Z = up'
    print('ASSET COUNTS',len(b.data.meshes),len(b.data.materials),sum(len(x.polygons) for x in b.data.meshes if x.users),len(targets))
    b.ops.wm.save_as_mainfile(filepath=os.path.abspath('base.blend'),compress=True)
apply_cameras()
