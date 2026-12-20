# Additional geometry only resolved by the 54 mm insert.
if goldhour:
    def insert():
        random.seed(1704)
        group('R2 | 近景 · 碎水脊与落珠')
        dew=next(m for m in b.data.materials if m.name.endswith('· 细浪'))
        mist=next(m for m in b.data.materials if m.name.endswith('· 高光'))
        for j in [2,4,6,8]:
            co=next(c for c in b.data.collections if c.name.startswith('R2 | %02d · 水线'%(j+1)))
            ob=next(o for o in co.objects if o.active_material==jet)
            # The central jet has a section every 15-20 mm. Compress and expand it as the head of water pulsates.
            me=ob.data
            xyz=np.empty((len(me.vertices),3),np.float32)
            me.vertices.foreach_get('co',xyz.reshape(-1))
            core=xyz[:623*26].reshape(623,26,3)
            ctr=core.mean(axis=1)
            f=np.arange(623)/622.
            k=(.814+.124*np.sin(f*409.+3.6*j)+.085*np.sin(f*187.+j)+.061*np.sin(f*724.-j)).reshape(-1,1,1)
            core[:]=ctr[:,None,:]+(core-ctr[:,None,:])*k
            me.vertices.foreach_set('co',xyz.reshape(-1));me.update()
            def axis(t):
                n=t*622;i=int(n);return V(ctr[i]).lerp(V(ctr[i+1]),n-i)
            # A narrow transparent blade catches the glint before shedding a string of separate pearls.
            for r in range(75 if j!=6 else 137):
                t=u(.002,.218);dt=u(.005,.037)
                d=(axis(t+.001)-axis(t)).normalized();o=d.cross(Z).normalized();o2=d.cross(o)
                a=rr()*tau;side=o*cos(a)+o2*sin(a)
                start=u(.015,.029);end=u(.027,.044)
                pts=[];sizes=[];amp=u(.005,.018)
                for i in range(13):
                    f=i/12;z=axis(t+dt*f);z+=side*(start*(1-f)+end*f+amp*sin(pi*f*1.426))
                    pts.append(z);sizes.append(.00049+u(.00051,.00215)*sin(pi*f))
                tube(dew if r%4 else jet,pts,sizes,6)
                for i in range(5):
                    ofs=side*u(.004,.022)+V((u(-.004,.004),u(-.004,.004),u(-.009,.004)))
                    sz=u(.00061,.00173)
                    ball(mist if (i+2*r)%13==1 else dew,pts[pick([3,5,6,9,12])]+ofs,sz,6,4)
        flush()
        # Rain beads rest directly on the sculpture, distributed by face area. The normals are taken from the actual mesh.
        group('R2 | 近景 · 袍袖上的水珠')
        import bisect
        rng=random.Random(446)
        def spray(o,N,sz):
            P=o.data.polygons;nm=o.matrix_world.to_3x3()
            weights=[];total=0
            for face in P:
                total+=face.area;weights.append(total)
            for _ in range(N):
                idx=bisect.bisect_left(weights,rng.random()*total)
                g=P[idx];p=o.matrix_world@g.center;n=nm@g.normal
                if p.z<1.218 or p.z>2.59:continue
                if n.dot(V((-.115,-.74,.69)))<.05:continue
                r=rng.uniform(.00074,sz)
                p=p+n*(.077*r)
                rot=n.to_track_quat('Z','Y').to_euler()
                ball(jet if rr()<.834 else dew,p,(r,r*1.14,r*u(.528,.946)),9,5,rot)
        for o in list(b.data.collections['R2 | 水钟 · 十二石座'].objects):
            if o.location.x<4.71 or o.location.x>7.57:continue
            if o.active_material.name.startswith('R2｜袍'):spray(o,937,.00453)
            elif o.active_material==iv:spray(o,674,.0046)
        for c in b.data.collections:
            if c.name.startswith('R2 | 07 · 马') or c.name.startswith('R2 | 05 · 龙'):
                for ob in c.objects:
                    if ob.active_material==copper:spray(ob,373,.00284)
        flush()
    insert()
