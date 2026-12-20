# Sitting figure • lapped collar, sleeve borders, fingers and a small stone pearl in cupped hands.
gown=mat('R2｜袍 · 暖玉石','e1cdb1',.441)
band=mat('R2｜雕花 · 衣缘','e3cdae',.391)
def brocade(paths,step=13):
    # Paths from the two braid edges in equal fractions of arc length.
    grid(band,paths,False)
    def at(t,v):
        N=len(paths)-1;t=max(0,min(.99999999,t))*N;i=int(t);t-=i
        w=(v+.99999)*.5*(len(paths[0])-1);w=max(.001,min(w,len(paths[0])-1.000001))
        k=int(w);w-=k
        return paths[i][k].lerp(paths[i][k+1],w).lerp(paths[i+1][k].lerp(paths[i+1][k+1],w),t)
    for v,r0 in [(-1.,.0039),(-.746,.0022),(.746,.0028),(1.,.0039)]:
        tube(gown,[at(k/(step*6),v) for k in range(step*6+1)],r0,6)
    for j in range(step):
        for sg in [-1,1]:
            pts=[]
            for k in range(14):
                t=k/13
                pts.append(at((j+.505+sg*.437*cos(5.312*t)*(1-.878*t))/step,sg*(.247+.445*sin(5.312*t)*(1-.797*t))))
            tube(gown,pts,[.0031+.00136*sin(pi*k/13) for k in range(14)],6)
def sleeve(sg,rank=2):
    dy=0.009*rank if sg==1 else -.0034
    curve=bez([(sg*.182,.075,.767),(sg*.469,.019,.689),(sg*.447,-.256,.402),(sg*.143,-.347,.427+dy)],70)
    def cross(t,a,ext=0):
        n=t*70;i=min(69,int(n));p=curve[i].lerp(curve[i+1],n-i)
        ab=(curve[min(i+2,70)]-curve[max(i-1,0)]).normalized()
        ax=ab.cross(Z).normalized();ay=ab.cross(ax)
        f=t+.028*cos(a+.631*t)-.016*sin(2*a+.076)
        r=.124+.042*sin(pi*t)**.71+.046*t**2
        r+=.013*sin(4*a+1.267*t)*t+.008*sin(6*a+1.176*t)
        r+=.025*bell((f-.312)/.063)-.011*bell((f-.392)/.032)+.022*bell((f-.562)/.058)+.021*bell((f-.753)/.045)+.011*bell((f-.902)/.046)
        r+=.0034*sin(19*t+sin(a*3.0)*.671)
        return p+(ax*cos(a)+ay*sin(a))*(r+ext)-Z*.118*max(0,-sin(a))*t**2
    grid(gown,[[cross(t/64,tau*k/72) for k in range(72)] for t in range(65)],caps=True)
    for t1,r1 in [(.315,.018),(.577,.013),(.744,.017),(.857,.029),(.987,.014)]:
        tube(gown,[cross(t1+.012*sin(tau*k/80),tau*k/80,.0022) for k in range(80)],r1,11,True)
    for t1,wide in [(.291,.056),(.927,.054)]:
        rows=[]
        for idx in range(145):
            a=tau*idx/144
            rows.append([cross(t1+q*wide/6,a,.0142+.0037*(1-(q/6)**2)) for q in range(-6,7)])
        brocade(rows,19)
    # cuff inner folds
    for j in range(3):
        path=[cross(.99,tau*k/60,-.012-.023*j)-sg*X*(.012+j*.0113) for k in range(60)]
        tube(gown,path,.014,10,True)
    hand=V((sg*.109,-.359,.433+dy))
    ball(gown,hand,(.076,.083,.071),23,14)
    for k in range(4):
        y0=-.457-.008*cos(.93*(k-1))
        line=bez([(sg*.155,-.404,.398+dy+.024*k),(sg*.105,y0,.372+.027*k+dy),(sg*.085,y0,.379+.026*k+dy),(sg*(.031+.0034*k),y0+.014,.398+.021*k+dy)],11)
        tube(gown,line,[.014,.016,.017,.016,.015,.016,.0159,.0156,.015,.015,.0141,.0126],10)
        ball(gown,line[-1],.01255,12,6)
    tube(gown,bez([(sg*.143,-.382,.461+dy),(sg*.131,-.404,.493+dy),(sg*.08,-.431,.489+dy),(sg*.053,-.426,.471+dy)],9),[.023-i*.0009 for i in range(10)],10)
    ball(gown,(sg*.054,-.426,.471+dy),.0154,13,7)
def seated():
    seated_old(0)
    with loc((0,0,1.273)):
        # hem and gathered pleats
        lathe(gown,0,.056,.001,[(0,.359),(.026,.411),(.103,.442),(.216,.406),(.316,.327),(.481,.249)],64,sc=(1.043,1.064))
        for sg in (-1,1):
            ball(gown,(sg*.192,-.186,.195),(.247,.294,.18),34,21,(.16,sg*.24,0))
            ball(gown,(sg*.146,-.333,.111),(.147,.202,.094),29,14,(.13,sg*-.234,sg*.472))
            for h1 in range(4):
                points=bez([(sg*.028,-.449,.085+h1*.046),(sg*.203,-.57,.068+h1*.057),(sg*.472,-.397,.075+h1*.079),(sg*.417,-.109,.176+h1*.049)],24)
                sculpt_stroke(gown,points,.0243,11,.321,.19)
        lathe(gown,0,.036,.246,[(0,.332),(.109,.292),(.224,.298),(.363,.284),(.482,.298),(.553,.282),(.623,.183),(.688,.154)],58,sc=(1,.809))
        hoop(gown,0,.039,.874,.17,.158,.047,47)
        hoop(gown,0,.037,.907,.173,.16,.023,48)
        for sg in [-1,1]:
            dy=.043 if sg==1 else 0.
            pts=bez([(sg*.166,.011,.924),(sg*.189,-.226,.818),(-sg*.099,-.235,.615),(-sg*.167,-.169,.475)],52)
            pts=[p-dy*Y*sin(pi*i/52) for i,p in enumerate(pts)]
            tube(gown,pts,.041,18)
            rows=[]
            for i,p in enumerate(pts):
                t=i/52;normal=V((sg*1.02*(1-t)**2.3,-1,.516-.53*t)).normalized()
                dr=pts[min(i+1,52)]-pts[max(i-1,0)]
                side=dr.cross(normal).normalized()
                out=side.cross(dr).normalized()
                rows.append([p+side*.0316*(q/6)+out*(.0448-.0082*(q/6)**2) for q in range(-6,7)])
            brocade(rows,10)
            sleeve(sg)
        ball(gown,(0,-.379,.454),.094,38,22)
        for j in range(2):
            ball(band,(.015-.024*j,-.244,.619-.059*j),.023,14,8)
