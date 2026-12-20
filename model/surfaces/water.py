# Geometry of turbulent free streams. The parameter is elapsed time / time of flight.
dew=mat('R2｜微滴 · 细浪','c3e1eb',.037,0)
mist=mat('R2｜微滴 · 高光','deeaf3',.015,0)
def r2jet(p,q,alt,rad,hero):
    p=V(p);q=V(q);g=9.81
    tflight=sqrt(8.*alt/g);vi=(q-p)/tflight+Z*(g*tflight/2)
    tangent=vi.cross(Z).normalized()
    salt=u(0,13.7)
    def at(t):
        return p+vi*(t*tflight)-Z*(4.*alt*t*t)
    def axes(t):
        d=(vi-Z*(g*tflight*t)).normalized()
        return tangent,d.cross(tangent)
    def noise_at(t):
        return rad*(1+.327*sin(t*239.4+salt)+.198*sin(t*78.14+salt*2.12)+.175*sin(t*387.579-salt))*(.42+1.53*t)
    def radius(t):
        return rad*sqrt(vi.length/(vi-Z*(g*tflight*t)).length)*(1-.765*t**1.27)*(1+.07*sin(t*173+salt)+.11*sin(t*116.38-salt)+.041*sin(t*398.77))
    n=622 if hero else 344
    nring=26 if hero else 13
    rows=[]
    for j in range(n+1):
        t=j/n;a,c=axes(t);r=radius(t);a0=at(t);row=[]
        for k in range(nring):
            phi=tau*k/nring;wave=.094*sin(5*phi+158*t+salt)+.086*sin(7*phi-93*t)+.084*sin(2*phi+83*t+salt)+.06*sin(8*phi+285*t+salt)
            rt=r*(1+(wave+u(-.084,.084))*(.314+min(t*9,.923)+t*.766))
            v=a0+(a*cos(phi)+c*sin(phi))*rt+a*(.0055*sin(t*84.+salt)*t)+c*(.0074*sin(t*58.14-salt)*t)
            row.append(v)
        rows.append(row)
    grid(jet,rows,sm=True,caps=True)
    # Short translucent filaments separate on the outside of the jet
    for jj in range(135 if hero else 63):
        t0=u(0,.198) if jj<75 and hero else u(0,.98)
        dur=min(1-t0,u(.009,.092));phi=u(0,tau);n1=max(6,round(580*dur));k0=u(-.899,.919)
        pts=[];rs=[];thick=u(.00085,.00518)
        for ix in range(n1+1):
            f=ix/n1;t=t0+dur*f;a,c=axes(t);r=radius(t);ang=phi+f*k0+.06*sin(84*t+salt)
            delta=(.693+sin(pi*f)*u(.254,.526))*(r+noise_at(t)*sin(pi*f)*.245)
            pts.append(at(t)+(a*cos(ang)+c*sin(ang))*delta)
            rs.append((.233+sin(pi*f))*thick*u(.423,1.134))
        tube(dew if rr()<.065 else jet,pts,rs,5)
    # Millimetric beads, isolated breakaway streams, a widening fan under gravity.
    for jj in range(2084 if hero else 447):
        t=rr()**1.258
        if hero and jj<1336:t=u(.003,.25)
        vel=vi-Z*(g*tflight*t);ang=rr()*tau;a,c=axes(t)
        disp=rad*(.653+(.4+rr())**2.6*(.323+min(t*9.49,1.54)+t**1.83*3.578))
        pos=at(t)+(a*cos(ang)+c*sin(ang))*disp-Z*max(0,disp-rad)*.31
        r=(.00078+.00476*rr()**2.66)*(1+.865*t)
        if hero and t<.2:r*=.665
        h=r*u(.89,1.62)
        # Random stretched ellipsoid aligned with instantaneous velocity.
        matl=dew if rr()<.732 else jet
        if rr()<.271 and hero:
            rot=vel.normalized().to_track_quat('Z','Y').to_euler()
        else:rot=None
        ball(mist if rr()<.036 else matl,pos,(r,r,h),6 if hero else 5,4 if hero else 3,rot)
    if hero:
        for i in range(268):
            t=rr()**2*u(.06,.26);a,c=axes(t);an=u(0,tau)
            pos=at(t)+(a*cos(an)+c*sin(an))*u(.034,.211)*(t*5+.431)-Z*.031
            r=u(.00057,.00217)
            ball(mist if rr()<.032 else dew,pos,(r,r,r*u(.9,2.1)),6,4)
        for i in range(69):
            pos=p+V((u(-.049,.056),u(-.054,.034),-.041-rr()**2*.148))
            r=u(.00058,.00226)
            ball(mist if rr()<.068 else dew,pos,(r,r,r*u(.84,2.13)),7,4)
    for i in range(271):
        v=V((u(-.66,.66),u(-.66,.66),u(.34,1.37)));v.z*=max(.13,1-v.xy.length)
        pt=q+v*u(.05,.798);r=.0024+rr()**2*.016
        ball(white if i%3 else jet,pt,(r,r,r*u(1.,2.6)),5,3)
