"""Assemble the latest camera, sunlight, window and sound settings in a copy of the approved Blender master."""
import os,sys,bpy as b
import numpy as np
from math import sin,cos,pi,tan
from mathutils import Vector
sys.path.insert(0,os.path.abspath(os.path.dirname(__file__)))
from direct import frame,bounds,names
D=b.data
scenes={int(sc.name[:2]):sc for sc in D.scenes}
master=scenes[0];master.sequence_editor_clear()
for sound in list(D.sounds):D.sounds.remove(sound,do_unlink=True)
def prepare(sc,lo,hi):
    sc.frame_start=lo;sc.frame_end=hi;sc.timeline_markers.clear()
    sc.render.filepath='//Output/'+sc.name[:2]+'-'
    for i,(start,name) in enumerate(zip(bounds,names)):
        if lo<=start+1<=hi:sc.timeline_markers.new(str(i+1).zfill(2)+'  '+name,frame=start+1)
    sc['说明']='42 秒，10 段镜头。全片使用 00 连剪。关键帧从 1 开始，画面调整见随包说明。'
def on(o,k,f):o.keyframe_insert(data_path=k,frame=f)
def linear(o):
    if not o.animation_data:return
    for c in o.animation_data.action.fcurves:
        for pt in c.keyframe_points:pt.interpolation='LINEAR'
def sun(f):
    k=frame(f)[0]
    if k==16:
        t=(f-612)/299.;a=-.85-1.179*t;h=.652-.457*t
    else:
        a,h={4:(.497,.542),7:(.765,.446),8:(2.28,.672),12:(-1.21,.222),13:(-.652,.431),14:(2.389,.493),15:(3.84,.51),10:(-1.15,.27)}[k]
    return Vector((cos(a),sin(a),tan(h))).normalized()
def cameras(sc,lo,hi):
    c=sc.camera;d=c.data;c.animation_data_clear();d.animation_data_clear()
    c.rotation_mode='QUATERNION';last=None
    for i in range(lo,hi+1):
        k,p,a,mm=frame(i-1);v=Vector(a)-Vector(p)
        c.location=p;q=v.to_track_quat('-Z','Y')
        if last and q.dot(last)<0:q.negate()
        c.rotation_quaternion=q;last=q.copy()
        d.lens=mm
        d.dof.focus_distance=(Vector((6.45,-10.91,2.43))-Vector(p)).length if k==10 else v.length
        d.dof.aperture_fstop={10:1.67,12:2.2,13:2.4,14:2,15:2}.get(k,4.5)
        for prop in ['location','rotation_quaternion']:on(c,prop,i)
        for prop in ['lens','dof.focus_distance','dof.aperture_fstop']:on(d,prop,i)
    linear(c);linear(d)
def sunlight(s):
    for o in s.objects:
        if o.type=='MESH' and not o.visible_camera and o.visible_shadow:
            o.animation_data_clear();o.hide_render=False;on(o,'hide_render',108);o.hide_render=True;on(o,'hide_render',109)
        if o.type!='LIGHT' or o.data.type!='SUN':continue
        d=o.data;o.animation_data_clear();d.animation_data_clear()
        on(o,'rotation_euler',108);on(d,'energy',108);on(d,'color',108)
        if o.name.startswith('朝日'):
            d.energy=0;on(d,'energy',109)
        else:
            for i in range(109,913):
                v=sun(i-1);o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
                d.energy=5.4+.91*v.z;d.color=(1,.47+.49*v.z,.246+.724*v.z)
                on(o,'rotation_euler',i);on(d,'energy',i);on(d,'color',i)
            linear(o);linear(d)
    for i,ev in [(108,.11),(109,-.23),(316,-.44),(436,-.39),(630,-.35),(814,-.217),(912,-.17)]:
        s.view_settings.exposure=ev;on(s,'view_settings.exposure',i)
    for o in s.objects:
        if o.instance_type=='COLLECTION' and o.instance_collection.name.startswith('槐') and o.location.y>72 and abs(o.location.x)<42:
            o['原高']=float(o.scale.z)
            o.scale.z*=.578+.081*cos(o.location.x)
def lanterns(sc):
    for j,o in enumerate(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='POINT'):
        d=o.data;power=d.energy;d.animation_data_clear()
        for f in range(913,1009,3):
            d.energy=power*(1+.035*sin(f*.39+j*2.1)+.025*sin(f*.47+j*3.17));on(d,'energy',f)
def former(sc):
    o=next(o for o in sc.objects if o.type=='MESH' and o.active_material and o.active_material.name.startswith('R2｜手工玻璃'))
    arr=np.load('cache/former.npz')['v']
    if not o.data.shape_keys:
        basis=o.shape_key_add(name='平面玻璃',from_mix=False)
        k=o.shape_key_add(name='原曲面 · 仅供对照',from_mix=False)
        k.data.foreach_set('co',arr.ravel());k.value=0
        print('Glazing',len(k.data),flush=True)
for k,lo,hi in [(3,1,912),(10,535,612),(11,913,1008)]:
    s=scenes[k];b.context.window.scene=s;b.context.evaluated_depsgraph_get();s.frame_set(s.frame_start)
    s.animation_data_clear()
    prepare(s,lo,hi);cameras(s,lo,hi)
    if k==3:sunlight(s);former(s)
    if k==11:lanterns(s)
    s.frame_set(lo)
    print(s.name,s.frame_start,s.frame_end,flush=True)
from hydraulics import install
install(scenes)
master.name='00 | 总分总 · 水花定稿'
prepare(master,1,1008)
editor=master.sequence_editor_create()
for k,a,z,channel in [(3,1,534,1),(10,535,612,1),(3,613,912,2),(11,913,1008,1)]:
    sc=scenes[k];c=editor.sequences.new_scene(('环园整周' if a==613 else sc.name),sc,channel,sc.frame_start)
    c.scene_input='CAMERA'
    c.frame_offset_start=a-sc.frame_start;c.frame_offset_end=sc.frame_end-z
    print(c.name,c.frame_final_start,c.frame_final_end,c.channel,flush=True)
    assert c.frame_final_start==a and c.frame_final_end==z+1
sfx=editor.sequences.new_sound('水钟 · 42 秒混音',os.path.abspath('movie/mix.wav'),3,1)
b.ops.file.pack_all()
for snd in D.sounds: snd.filepath="//mix.wav"
for txt in list(D.texts):
    if txt.name.startswith('00 · '):D.texts.remove(txt)
txt=D.texts.new('00 · 分镜与使用.txt')
txt.write('海晏堂 · 四面观\n\n场景 00 连剪四段，内含 42 秒声音。场景 03 供修改总景、细节与环绕，场景 10 是落日铜首，场景 11 是星夜。\n\n'+''.join('%4d–%4d    %s\n'%(a+1,z,n) for a,z,n in zip(bounds,bounds[1:],names))+'\n宫窗保留了原弯曲面形态键，默认值零。水花有自由飞行节点。发行版使用独立的水花、反射和后期程序。')
b.context.window.scene=scenes[3];scenes[3].frame_set(296);master.frame_set(1)
for scr in D.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.use_local_camera=False;sp.camera=scenes[3].camera;sp.region_3d.view_perspective='CAMERA'
b.context.preferences.filepaths.save_version=0
master["source"]="https://github.com/sjxxiaojun/haiyantang"
master["license"]="CC BY 4.0 | sjxxiaojun | Haiyantang"
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('projects/Haiyantang_Final.blend'),compress=True,relative_remap=False)
