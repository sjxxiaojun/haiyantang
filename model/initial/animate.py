"""Bake three physical camera rigs and editable water motion into the Blender master.
Launch from the kit root with blender -b StarryKit/Haiyantang_StarryNight.blend -P studio/animate.py.
"""
import os, sys, math
import bpy as b
from mathutils import Vector as V
import numpy as np
sys.path.insert(0,os.path.abspath(os.path.dirname(__file__)))
from direct import frame,names,bounds,mix
from math import sin,cos,pi
D=b.data
outpath=os.path.abspath('projects/Haiyantang_40s.blend')
os.makedirs(os.path.dirname(outpath),exist_ok=True)
jets=np.loadtxt('cache/water')
def linear(block):
    if not block.animation_data:return
    for c in block.animation_data.action.fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
def keyed(ob,path,idx):
    ob.keyframe_insert(data_path=path,frame=idx)
def settings(sc,a,z):
    sc.frame_start=a;sc.frame_end=z
    r=sc.render;r.fps=24;r.resolution_percentage=100;r.resolution_x=1920;r.resolution_y=960
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.filepath='//Output/'+sc.name[:2]+'-'
    sc.use_fake_user=True;sc.timeline_markers.clear();sc.use_nodes=False
    for f,name in zip(bounds,names):
        if a<=f+1<=z:sc.timeline_markers.new(name,frame=f+1)
    sc['说明']='每个镜头与正片同一时间轴。高品质再渲染用 Cycles。电影的胶片、飞沫和调光在独立合成程序中实现。'
    if 'review_status' in sc:del sc['review_status']
def animate_cam(sc,lo,hi,k):
    c=sc.camera;c.animation_data_clear();d=c.data;d.animation_data_clear()
    c.rotation_mode='QUATERNION'
    last=None
    for f in range(lo-1,hi):
        shot,p,a,lens=frame(f);c.location=p;delta=V(a)-V(p)
        q=delta.to_track_quat('-Z','Y')
        if last and q.dot(last)<0:q.negate()
        c.rotation_quaternion=q;last=q.copy()
        d.lens=lens
        d.dof.focus_distance=(V((6.45,-10.91,2.43))-V(p)).length if k==10 else delta.length
        keyed(c,'location',f+1);keyed(c,'rotation_quaternion',f+1)
        keyed(d,'lens',f+1);keyed(d,'dof.focus_distance',f+1)
    linear(c);linear(d);c.name='移镜 · '+sc.name
    sc.cycles.samples=48;sc.cycles.use_denoising=False
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.36
def sunpos(f):
    shot=frame(f)[0]
    if shot==4:
        x=(f-168)/96;a=mix(-.61,-.38,x);alt=.409+.10*x
    if shot==5:
        x=(f-264)/162;a=mix(-.26,-.88,x);alt=.928+.094*sin(x*pi)
    if shot==7:
        x=(f-426)/96;a=mix(-.94,-1.065,x);alt=.81-.133*x
    if shot==8:
        x=(f-522)/138;a=mix(-1.35,-1.97,x);alt=.684-.29*x
    if shot==9:
        x=(f-660)/72;a=mix(-1.795,-1.923,x);alt=.328-.092*x
    return V((cos(a),sin(a),math.tan(alt))).normalized()
def lights(sc,k):
    if k==11:
        for j,o in enumerate(ob for ob in sc.objects if ob.type=='LIGHT' and ob.data.type=='POINT'):
            e=o.data.energy
            for f in range(853,961,3):
                o.data.energy=e*(1+.045*sin(f*.391+j*2.16)+.026*sin(f*.463+j*3.45))
                keyed(o.data,'energy',f)
        return
    if k!=3:return
    for o in sc.objects:
        if o.type=='MESH' and not o.visible_camera and o.visible_shadow:
            o.hide_render=False;keyed(o,'hide_render',168);o.hide_render=True;keyed(o,'hide_render',169)
        if o.type=='LIGHT' and o.data.type=='SUN':
            d=o.data
            keyed(d,'energy',168);keyed(d,'color',168);keyed(o,'rotation_euler',168)
            if o.name.startswith('朝日'):
                d.energy=0;keyed(d,'energy',169)
            else:
                for f in range(168,732):
                    v=sunpos(f);o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
                    d.energy=5.4+v.z*.91;d.color=(1,.47+.49*v.z,.246+.724*v.z)
                    keyed(o,'rotation_euler',f+1);keyed(d,'energy',f+1);keyed(d,'color',f+1)
                linear(o);linear(d)
            if o.name.startswith('东南照壁'):o.name='午后 · 斜阳'
    for f,e in [(168,.11),(169,-.20),(316,-.58),(489,-.43),(600,-.37),(732,-.22)]:
        sc.view_settings.exposure=e;keyed(sc,'view_settings.exposure',f)
def shape(o,p,offset,name,period,phase):
    key=o.shape_key_add(name=name,from_mix=False);key.slider_min=-1;key.slider_max=1
    key.data.foreach_set('co',(p+offset).astype(np.float32).ravel())
    for i in range(17):
        key.value=math.sin(pi*i/8+phase);key.keyframe_insert(data_path='value',frame=1+period*i/16)
def animate_water(o):
    m=o.data;ma=o.active_material
    if m.shape_keys or not ma:return
    g=next((c.name for c in o.users_collection if '水线与飞沫' in c.name),None)
    sheet=ma.name.startswith('19｜') and len(m.vertices)>200000
    if not g and not sheet:return
    if g and not (ma.name.startswith(('20｜','21｜','R2｜微滴'))):return
    p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel())
    o.shape_key_add(name='Basis',from_mix=False)
    if sheet:
        x,y,z=p.T;r=np.hypot(x,y+14.873);theta=x*6.73+y*8.51+.44*np.sin(2.4*x-3.6*y)
        for j,ang in enumerate([theta,16.31*r+.86*np.sin(x*4.3)+np.sin(y*3.1)]):
            for l in (0,1):
                offset=np.zeros_like(p);offset[:,2]=(.008 if j==0 else .013/(1+.33*(r-1.2)**2))*np.sin(ang+pi/2*l)
                shape(o,p,offset,'涟漪 %d.%d'%(j,l),[29.8,18.4][j],l*pi/2)
    else:
        idx=int(g.split('| ')[1][:2])-1;a=jets[idx,:3];b1=jets[idx,3:6];h=jets[idx,-1]
        delta=b1-a;delta[2]=0;T=np.clip(((p-a)@delta)/np.dot(delta,delta),0,1)
        lateral=np.cross(delta,[0,0,1]);lateral/=np.linalg.norm(lateral)
        a1=(46.75+idx*1.34)*T+idx
        amp=np.minimum(T*12,1)*(.003+.009*T+.013*T*T)
        if not ma.name.startswith('20｜'):amp*=2.73
        amp+=np.where(T>.755,(T-.755)*.049,0)
        for l in (0,1):
            offset=(amp*np.sin(a1+l*pi/2))[:,None]*lateral
            offset[:,2]=amp*(.72*np.cos(a1+l*pi/2)+.42*np.sin(2*a1-l*pi/2))
            shape(o,p,offset,'水钟 %02d · %d'%(idx+1,l),6.48+idx*.196,l*pi/2)
    for fc in m.shape_keys.animation_data.action.fcurves:fc.modifiers.new('CYCLES')
scenes={int(sc.name[:2]):sc for sc in D.scenes}
for k,lo,hi in [(3,1,732),(10,733,852),(11,853,960)]:
    sc=scenes[k];b.context.window.scene=sc
    if k==3:sc.name='03 | 西池晨光与环园'
    settings(sc,lo,hi);animate_cam(sc,lo,hi,k);lights(sc,k)
    for o in sc.objects:
        if o.type=='MESH':animate_water(o)
    sc.frame_set(lo)
    print('Rig',sc.name,sc.frame_start,sc.frame_end,flush=True)
master=D.scenes.new('00 | 四十秒 · 三段连剪')
settings(master,1,960);master.render.engine='CYCLES';master.view_settings.view_transform='Standard'
editor=master.sequence_editor_create()
for k,a,z in [(3,1,732),(10,733,852),(11,853,960)]:
    sc=scenes[k]
    clip=editor.sequences.new_scene(sc.name,sc,1,a)
    clip.scene_input='CAMERA'
    print('VSE',clip.name,clip.frame_final_start,clip.frame_final_end,flush=True)
    assert clip.frame_final_start==a and clip.frame_final_end==z+1
sfx=editor.sequences.new_sound('水钟 · 立体声',os.path.abspath('movie/mix.wav'),2,1)
b.ops.file.pack_all()
for text in list(D.texts):
    if text.name.startswith('00 · '):D.texts.remove(text)
txt=D.texts.new('00 · 先读.txt')
txt.write('海晏堂 · 一日\n\n03  清晨与环园，1–732 帧。\n10  马首与龙首，733–852 帧。\n11  星夜，853–960 帧。\n\n00  场景在视频序列编辑器中连剪三段，带立体声。\n摄像机、光线、波纹与水柱可在时间轴上调整。三段镜头共用建筑网格。\n成片另做光追、粒子和胶片显影，完整复现见随包说明。')
b.context.window.scene=scenes[3];scenes[3].frame_set(141)
for scr in D.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.use_local_camera=False;sp.camera=scenes[3].camera
            sp.region_3d.view_perspective='CAMERA';sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0
print('Water actions',len(D.shape_keys),flush=True)
b.ops.wm.save_as_mainfile(filepath=outpath,compress=True)
