# blender -b --factory-startup --python-exit-code 1 -P Source/create.py
import os,sys
base=os.path.dirname(os.path.abspath(__file__))
for src in ('make.py','front.py','garden.py','sky.py','cam.py','park_add.py','review.py'):
    script=os.path.join(base,src)
    txt=open(script,'r',encoding='utf-8').read()
    if src=='park_add.py':txt=txt.split('b.ops.wm.save_as_mainfile')[0]
    exec(compile(txt,script,'exec'),globals())
