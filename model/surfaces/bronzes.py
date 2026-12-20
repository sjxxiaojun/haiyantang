# Red copper. Anatomical lofts measured in metres. +depth along local -Y.
def bell(v):return exp(-v*v)
def soft_profile(knots,d):
    j=1
    while j<len(knots)-1 and d>knots[j][0]:j+=1
    a,o,p,q=knots[max(0,j-2)],knots[j-1],knots[j],knots[min(j+1,len(knots)-1)]
    h=p[0]-o[0];t=max(0,min(1,(d-o[0])/h))
    return tuple(o[k]+(p[k]-o[k])*(3-2*t)*t*t+h*t*(1-t)*((1-t)*(p[k]-a[k])/(p[0]-a[0])-t*(q[k]-o[k])/(q[0]-o[0])) for k in range(1,len(p)))
def sculpt_stroke(m,cur,r,n=9,root=.026,tip=.021,ex=.72):
    tube(m,cur,[r*(root+(tip-root)*k/(len(cur)-1)+abs(sin(pi*k/(len(cur)-1)))**ex) for k in range(len(cur))],n)
def lancet(m,control,r,root=.003,tip=.003,n=14,steps=24,ex=.71):
    pts=bez(control,steps)
    tube(m,pts,[r*(sin(pi*i/steps)**ex)+root*(1-i/steps)+tip*(i/steps) for i in range(steps+1)],n)
    return pts
def antler(control,r0):
    path=bez(control,29)
    tube(copper,path,[r0*(1-i/30)**.799 for i in range(30)],20)
    return path
# Hollow auricle. Convex back, concave bowl and individually swept helical lip.
def ear(sg,a0,dz,ang,width,high,side=.45):
    center=V((sg*a0,.063,dz))
    up=V((sg*ang,.165,1)).normalized();normal=V((sg*side,-.854,-.08))
    hor=normal.cross(up).normalized();normal=up.cross(hor).normalized()
    def surf(t,f,inner=True):
        p=center+up*t*high+X*(sg*.019*sin(pi*t))
        w=(.675+.476*sin(pi*t))*(1.002-t)**.61*width
        down=(.026-.027*t)+.044*(1.-(2*t-1)**2)
        if inner:
            am=(.57+.25*t)*down*abs(f)**2.4+down*(.32-.31*sin(pi*t))
        else:am=down*(-.53+.11*abs(f))
        return p+hor*w*f+normal*(am+.013*(1-t)+.013*sin(pi*t))
    for inside in (True,False):
        grid(copper,[[surf(j/30,i/12-1,inside) for i in range(25)] for j in range(31)],False,True,inside)
    for sign in (-1,1):
        grid(copper,[[surf(j/30,sign,inside) for inside in (True,False)] for j in range(31)],False)
        tube(copper,[surf(j/30,sign) for j in range(31)],[.011*(1-j/31)**.53+.0014 for j in range(31)],12)
    for k in range(-5,6):
        pts=[surf(.12+(1-abs(k)*.034)*.812*i/16,k*.143+.071*sin(i*.22)) for i in range(17)]
        sculpt_stroke(iris if k%3==0 else copper,pts,.00162,6)
horseknots=[(-.211,.007,-.011,.01),(-.192,.093,-.084,.123),(-.136,.145,-.143,.208),(-.051,.177,-.156,.241),(.019,.182,-.156,.231),(.102,.16,-.145,.208),(.172,.141,-.126,.17),(.229,.121,-.113,.134),(.321,.099,-.099,.106),(.382,.113,-.116,.099),(.424,.113,-.122,.097),(.47,.085,-.108,.072),(.491,.043,-.087,.038),(.5,.013,-.071,.018)]
dragonknots=[(-.218,.009,-.093,.099),(-.166,.146,-.126,.192),(-.08,.195,-.144,.231),(.025,.197,-.137,.228),(.079,.185,-.159,.209),(.146,.176,-.13,.167),(.204,.148,-.082,.125),(.269,.127,-.079,.142),(.337,.137,-.091,.15),(.374,.128,-.085,.117),(.42,.051,-.072,.035)]
def zodiac(j):
    if j not in [4,6]:
        return classic(j)*1.019-.024
    kn=horseknots if j==6 else dragonknots
    L=kn[-1][0]
    @functools.lru_cache(8200)
    def profile(d):return soft_profile(kn,d)
    def width(d,z):
        rw,low,high=profile(d);v=(2*z-high-low)/(high-low)
        half=rw*max(.0001,1-v*v)**.446
        if j==6:
            half*=1+.11*bell((d-.031)/.099)*bell((z+.025)/.088)
            half+=.0096*bell((z-.368*d+.067)/.027)*bell((d-.217)/.118)
            half-=.012*bell((d-.123)/.054)*bell((z-.118)/.047)
            half+=.017*bell((d-.108)/.071)*bell((z-.158)/.027)
            half-=.033*bell((d-.434)/.025)*bell((z-.038)/.024)
            half-=.012*bell((d-.419)/.066)*bell((z+.061-.021*bell((d-.382)/.032))/.006)
        else:
            half+=.013*sin(54*d+61*z)*bell((d-.049)/.148)*bell((z-.064)/.129)
        return half
    def skin(d,z,sg=1,off=0):
        return V((sg*(width(d,z)+off),-d,z))
    def striate(sg,ctrl,rad,metal=copper,n=21,off=0):
        coords=bez(ctrl,n)
        pts=[skin(q.x,q.y,sg,off) for q in coords]
        sculpt_stroke(metal,pts,rad,7)
    with loc((0,.024,2.33)):
        rows=[]
        for i in range(194):
            d=kn[0][0]+i/193*(L-kn[0][0]);rw,lo,hi=profile(d);row=[]
            for c,sn in circ(158):
                z=(lo+hi)/2+(hi-lo)*.5*sn
                x=(width(d,z)*(1 if c>=0 else -1))
                row.append((x*(1.+.0016*sin(z*162+d*112)), -d,z))
            rows.append(row)
        grid(copper,rows,caps=True)
        # Neck and throat behind the jaw
        rows=[]
        for i in range(30):
            t=i/29;z=-.226+.38*t
            rows.append([((.156-.022*sin(pi*t)+.018*t)*a,.065-.037*t+.154*c,z+.061*t*c) for a,c in circ(80)])
        grid(copper,rows,caps=True)
        for sg in (-1,1):
            # Cast eyeball inside the bony arch. Nested almond-shaped bezels.
            ed=.125 if j==6 else .144;ez=.116 if j==6 else .114
            for k,(df,zf,of,ma) in enumerate([(.044,.019,.004,iris),(.037,.015,.011,bronze),(.021,.013,.016,iris),(.0102,.0101,.0183,iris)]):
                eye=[]
                for i in range(12):
                    r=1-i/11*.997
                    eye.append([skin(ed+df*r*a,ez+zf*r*c-.0042*a*r,sg,of+.0042*(1-r*r)) for a,c in circ(40)])
                grid(ma,eye)
            for sign in (-1,1):
                for idx in range(3):
                    line=[]
                    for i in range(35):
                        t=i/34;d=ed+(.101+.018*idx)*(t-.5)
                        z=ez+.009*(.5-t)+sign*(.019+.0088*idx)*sin(pi*t)**1.64
                        line.append(skin(d,z,sg,.0077 if idx==0 else .003))
                    sculpt_stroke(copper if idx!=1 else iris,line,[.0074,.00278,.00315][idx],9)
            for i in range(6):
                f=i/5
                striate(sg,[(.221,.079+.017*f),(.158,.133+f*.032),(.105,.19+f*.023),(-.041,.128+.027*f)],.0065 if i==3 else .0032,copper,30,.0006)
            for i in range(33):
                f=i/32;xx=u(-.017,.017);dz=u(-.007,.007)
                striate(sg,[(.365-.168*f+xx,-.025+.085*f+dz),(.231,.025+.049*f),(.101,-.035+.093*f),(.042-.095*f+xx,-.02+.134*f+dz)],u(.00088,.00213),iris if i%7==1 else copper,25)
            for i in range(21):
                f=i/20
                striate(sg,[(.103+u(-.022,.023),.02+.07*f),(.047,.039+.042*f),(-.016,-.076+.119*f),(-.125+u(-.023,.032),-.057+.196*f)],u(.0008,.00179),copper,21)
            # Recessed nostril, swept upper lip, mouth seam
            noz=.435 if j==6 else .35
            nz=.038 if j==6 else .093
            def nost(r,off):
                line=[]
                for a1,c1 in circ(42):
                    d=noz+.0278*r*a1
                    z=nz+.0245*r*c1-.007*r*a1
                    x=width(noz,nz)+.027+.003*c1*r-.025*a1*r+off
                    line.append(V((sg*x,-d,z)))
                return line
            grid(iris,[nost(d,a1) for d,a1 in [(.01,.005),(.53,.009),(.864,.011),(1.,.015)]])
            grid(copper,[nost(d,a1) for d,a1 in [(.924,.012),(1.,.016),(1.13,.018),(1.39,.014),(1.52,.008),(1.68,-.005),(1.85,-.044)]])
            tube(copper,nost(1.122,.018),.0032,7,True)
            if j==6:
                ear(sg,.117,.164,.32,.068,.202,.724)
                line=[]
                for i in range(36):
                    d=.477-.134*i/35
                    line.append(skin(d,-.06+.019*bell((d-.369)/.031),sg,.008))
                sculpt_stroke(iris,line,.0068,8)
                sculpt_stroke(copper,[p-Z*.011 for p in line],.0066,8)
                for i in range(4):
                    striate(sg,[(.425,-.034+i*.005),(.386,-.027+i*.005),(.354,-.019+i*.005),(.29,-.031+i*.004)],.0021)
            else:
                dragon_details(sg)
        if j==6:forelock()
        mane(j)
        if j==6:
            for sg in [-1,1]:
                for k in range(6):
                    f=k/5
                    lancet(copper,[(sg*.126,-.132,.148),(sg*.156,-.093,.19+.016*f),(sg*.165,.022,.144+f*.025),(sg*.148,.069,.159)],.0043,.0011,.001)
        # Cast nozzle, open bore and thin polished rim concentric with the jet
        yy=-L
        ball(iris,(0,yy+.014,-.037),(.062,.026,.05),35,17)
        for off,rad,sz,m in [(-.013,.056,.009,copper),(-.024,.047,.0062,bronze),(-.031,.039,.003,copper)]:
            ring(m,0,yy+off,-.037,rad,rad*.95,sz,46)
        grid(iris,[[(a*.042,yy+off,-.037+c*.042) for a,c in circ(47)] for off in [-.032,.027]])
        # Isolated beads clinging to the bottom lip
        for k in range(6):
            p=V((u(-.049,.049),-L+.006+u(-.008,.019),-.09-u(0,.017)))
            r=u(.00122,.0051)
            ball(jet,p,(r,r,r*1.45),8,5)
    return L+.006
def forelock():
    # hair combed over the poll. Small intentional breaks in the parting
    paths=[]
    for i in range(53):
        t=i/52*2-1
        l=bez([(.076*t,.158,.141),(.072*t,.102,.337),(.116*t,-.083,.273),(.053*t-.009,-.174+.032*abs(t),.169+.006*abs(t)+u(-.005,.007))],31)
        paths.append(l)
        if i%2==0:
            tube(copper if i%4==0 else patina,l,[.0024+.0023*sin(pi*k/31)+.0011*sin(4*pi*t+.5) for k in range(32)],7)
    grid(copper,paths,False)
    for i in range(2):
        sculpt_stroke(copper,[l[22+i*2]+Z*.0021 for l in paths],.0034)
def mane(j):
    # Profile of the horsehair crest and multi-tined dragon mane.
    for sg in (-1,1):
        paths=[]
        for i in range(45):
            t=i/44;f=t+.016*sin(t*21)
            wide=.224 if j==4 else .176
            h=0 if j==6 else .058*sin(t*7.5)+.022
            pts=bez([(sg*(.024+f*.135),.044+.103*(1-t),.223-.071*f), (sg*(.013+wide*f),.283+.087*(1-f),.234+.038*sin(t*6.28)),(sg*(.066+wide*t),.404-.259*t,.042+h),(sg*(.08+.111*t),.288-.104*f,-.282+.091*t+h)],29)
            pts=[p+Y*.019*sin(11.64*k/29+f*4.1) for k,p in enumerate(pts)]
            paths.append(pts)
            if i%6==0:
                sculpt_stroke(copper,pts,.0162 if j==6 else .0268,10,.76,.093)
            else:
                sculpt_stroke(copper if i%3 else iris,[p+V((sg*.011,.0147,0)) for p in pts],u(.00144,.00446),6,.669)
        grid(copper,paths,False)
def dragon_details(sg):
    a=antler([(sg*.123,.025,.174),(sg*.131,.101,.305),(sg*.316,.154,.211),(sg*.357,.157,.437)],.061)
    antler([a[13],(sg*.175,.221,.33),(sg*.12,.342,.313),(sg*.159,.389,.441)],.037)
    antler([a[9],(sg*.071,.081,.288),(sg*.117,.077,.313),(sg*.084,.021,.392)],.029)
    for k in range(4):
        q=a[1+k]
        hoop(copper,q.x,q.y,q.z,.06-.0017*k,.057-.0024*k,.0064,22)
    for k in range(6):
        f=k*.015
        lancet(copper,[(sg*.09,-.205,.119+f*.097),(sg*.167,-.151,.211+f),(sg*.214,.006,.113+f),(sg*.27,.099,.204+f)],.008,.012,.0007,9)
        lancet(copper,[(sg*.109,-.233,.056-f),(sg*.237,-.162,.002-f),(sg*.182,-.073,.151-f),(sg*.298,.054,.126-f)],.012,.014,.0002,8)
        lancet(copper,[(sg*.08,-.243,-.016),(sg*(.176+f),-.26,-.205-f),(sg*.172,-.13,-.061),(sg*.258,-.142,-.092+f)],.016,.023,.00085,9)
    for k in range(3):
        f=k*.009
        lancet(copper,[(sg*.072,-.333,.038+f),(sg*.171,-.459,.085+f),(sg*.193,-.245,-.036+f),(sg*.255,-.203,.024+f)],.008,.008,.003)
    # undercut nostril volutes
    for i in range(4):
        y0=-.356+.034*i
        lancet(copper,[(sg*.073,y0,.019),(sg*.135,y0-.051,.022),(sg*.122,y0-.071,.061),(sg*.142,y0-.022,.078)],.007,.01,.0017)
    # fangs and maxillary ridge
    lancet(iris,[(sg*.054,-.399,-.043),(sg*.132,-.287,.013),(sg*.108,-.254,-.065),(sg*.19,-.085,-.059)],.012,.02,.008)
    lancet(copper,[(sg*.057,-.392,-.067),(sg*.104,-.286,-.021),(sg*.109,-.219,-.106),(sg*.186,-.119,-.068)],.012,.011,.004)
    for kk in range(3):
        yy=-.32+.036*kk
        tube(bronze,[(sg*.116,yy,.003),(sg*.129,yy,-.025),(sg*.125,yy+.014,-.047)],[.013,.008,.0011],11)
    for k in range(6):
        for i in range(7):
            alpha=.981-i*.369+.172*(k%2);c=cos(alpha);sn=sin(alpha)
            normal=V((sg*c,sn,0));side=V((-sg*sn,c,0));p=normal*(.158+.027*k/6)+V((0,.046,.107-.046*k))
            rows=[]
            for j in range(7):
                f=j/6
                rows.append([p+side*(.039*a1*(1-.32*f))+Z*(-.059*f*(1-.492*a1*a1))+normal*(.023*(1-a1*a1)*f+.002) for a1 in [i/5-1 for i in range(11)]])
            grid(copper,rows,False)
            sculpt_stroke(bronze,rows[-1],.0034,6,.3,.3)
def mane_body(j):
    # A continuous neck crest beneath the combed locks
    with loc((0,.024,2.33)):
        for sg in [-1,1]:
            rows=[]
            for i in range(46):
                t=i/45;f=t+.014*sin(t*19)
                ctrl=[(sg*(.071+.036*f),.089,.185+.009*sin(6.28*f)),
                      (sg*(.203-.078*f),.086+.293*f,.145+.099*f),
                      (sg*(.194-.031*f),.078+.251*f,-.042+.012*sin(14*f)),
                      (sg*(.145-.026*f),.098+.181*f,-.193-.132*f+.027*sin(10*f))]
                pts=bez(ctrl,27)
                pts=[p+Y*.014*sin(k*.311+f*5.7)+X*(sg*.003*sin(k*.273+f*4)) for k,p in enumerate(pts)]
                rows.append(pts)
                if i%3==0:sculpt_stroke(copper,pts,.0081,9,.441,.03)
                else:sculpt_stroke(copper if i%4 else iris,[p+X*sg*.006 for p in pts],.0022,6,.467,.057)
            grid(copper,rows,False)
