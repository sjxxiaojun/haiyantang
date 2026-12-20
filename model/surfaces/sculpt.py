group('R2 | 石像原型')
seated()
flush()
tpl=b.data.collections['R2 | 石像原型']
objs=list(tpl.objects)
cy=-14.873
for sg in [-1,1]:
    for i in range(6):
        j=2*i+(0 if sg==1 else 1)
        group('R2 | '+str(j+1).zfill(2)+' · '+'鼠牛虎兔龙蛇马羊猴鸡狗猪'[j]+'首')
        x=sg*(3.97+i*.868);y=-6.714-1.338*i
        q=V((sg*(.301+i*.081),cy+(.691-.252*i),1.262))
        a=atan2(q.x-x,y-q.y)
        with loc((x,y,0),a):
            length=zodiac(j)
            if j in (4,6):mane_body(j)
            mouth=T@V((0,-length,2.293))
            for o in objs:
                o2=o.copy();o2.data=o.data;o2.matrix_world=T.copy()
                tpl.objects.link(o2)
        group('R2 | '+str(j+1).zfill(2)+' · 水线与飞沫')
        r2jet(mouth,q,1.721+.211*i,.0256+.003*rr(),j in (2,4,6,8))
        flush()
for o in objs:b.data.objects.remove(o,do_unlink=True)
tpl.name='R2 | 水钟 · 十二石座'
