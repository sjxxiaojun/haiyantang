# Two curving stairs. Each riser and channel is solid. Water in this study is evaluated at noon.
def sweep(m,rows):
    n=len(rows[0]);k=len(rows)
    grid(m,rows,True,False,caps=True)
def arcblock(m,pts,wi,bot,top):
    rows=[]
    for i,p in enumerate(pts):
        v=V(p);d=V(pts[min(len(pts)-1,i+1)])-V(pts[max(0,i-1)]);d.z=0
        a=d.normalized().cross(Z)*wi/2
        rows.append([v+a+bot*Z,v-a+bot*Z,v-a+top*Z,v+a+top*Z])
    sweep(m,rows)
def tier(x,y,z,r=1):
    with loc((x,y,z),0,(r,r,r)):
        lathe(lim,0,0,0,[(0,.24),(.051,.29),(.132,.307),(.16,.29),(.283,.19),(.34,.21),(.389,.337),(.476,.448),(.6,.464),(.646,.51),(.711,.501),(.699,.445),(.519,.396),(.479,.03)],20,flute=.06)
        hoop(iv,0,0,.64,.51,.51,.034,20)
        lathe(pool,0,0,.673,[(0,.45),(.009,.45)],18)
def trickle(start,end,h,r=.022,n=14):
    a=V(start);c=V(end)
    pts=[a.lerp(c,j/n)+Z*(4*h*j/n*(1-j/n))+V((u(-.003,.003),u(-.003,.003),0)) for j in range(n+1)]
    tube(jet,pts,[r*u(.7,1.32) for p in pts],6)
    return pts
def splash(p,r,nb):
    v=V(p)
    for _ in range(nb):
        a=rr()*tau;dist=r*rr()**.63
        dd=u(.008,.023)
        ball(white if rr()<.42 else jet,v+V((dist*cos(a),dist*sin(a),u(.08,1.32)*r*(1-dist/r))), (dd,dd,dd*u(1.,2.46)),5,3)
def rills(p,r):
    for i in [1,2]:
        lines=[]
        for j in range(29):
            a=j/28*tau;d=(r*1.56*i+u(-.04,.04))
            lines.append(V(p)+V((cos(a)*d,sin(a)*d,.001*u(0,5))))
        tube(jet,lines,.011,5)
group('05 扶梯与叠水 | CASCADES')
box(lim,0,-2.57,2.45,5.37,5.17,4.99,.08)
for z,h,o,ma in [(.15,.3,.23,shad),(.36,.132,.142,iv),(3.22,.168,.112,iv),(4.41,.16,.195,lim),(4.68,.369,.28,iv),(4.915,.148,.414,lim)]:
    box(ma,0,-2.625,z,5.37+o*2,5.25+o*2,h,.018)
for sg in [-1,1]:
    for x in [1.79,2.45]:pillar(x*sg,-5.17,.132,4.34,.482)
    # Small upper return balcony
    box(lim,sg*2.61,-1.157,4.92,.72,2.64,.18,.02)
    bal(sg*2.63,-.17,sg*2.63,-1.94,5.008,.975)
    post(sg*2.63,-1.94,5.008,1.07,.638,.696)
    stairN=38;ang=1.865;R=10.13
    def stair(t,dr=0,dz=0):
        return V((sg*(2.65+(R+dr)*sin(ang*t)),-13.63+(R+dr)*cos(ang*t),4.99*(1-t)+dz))
    for j in range(stairN):
        a=stair(j/stairN);c=stair((j+1)/stairN)
        for wi,off,lo,hi,ma in [(3.21,0,-.07,a.z-.101,fr),(3.396,.0,a.z-.142,a.z-.017,lim),(3.454,.0,a.z-.029,a.z+.008,iv)]:
            arcblock(ma,[V((q.x,q.y,0)) for q in (a,c+(c-a)*.056)],wi,lo,hi)
    for r in [-1.675,1.675]:
        pts=[stair(i/76,r,.011) for i in range(77)]
        arcblock(lim,pts,.467,-.24,.371)
        arcblock(iv,pts,.613,.315,.42)
        for d in [-.25,.25]:tube(iv,[stair(i/76,r+d,.51) for i in range(77)],.104,9)
        tube(pool,[stair(i/76,r,.445) for i in range(77)],.17,9)
        N=14 if r>0 else 11
        for j in range(N+1):
            a=stair(j/N,r,.318);tier(*a,.963)
            b1=a+Z*.992
            if j<N:
                b2=stair((j+1)/N,r,.944)
                for sh in [-.068,.043,.105]:
                    trickle(b1+X*sh,b2+X*sh,.137,.043)
            if j%2==1:
                p2=b1+V((.164*sg,-.189,0));trickle(b1,p2,u(.51,.81),.022)
                splash(b1+Z*.53,.138,13)
            if j==N:
                top=stair(1,r,-.019)
                lathe(iv,top.x,top.y,-.013,[(0,.613),(.146,.633),(.172,.518),(.311,.49),(.344,.51)],18)
    for i in range(1,10):
        zz=i*.464
        end=max(.032,.972-zz/4.99)
        pp=[stair(end*n/32,-1.613) for n in range(33)]
        tube(shad,[(p.x,p.y,zz) for p in pp],.007,5)
        for j in range(1,15):
            f=(j-.5*(i%2))*.071
            if f<end-.029:
                p=stair(f,-1.613);beam(shad,(p.x,p.y,zz),(p.x,p.y,zz-.466),.006,5)
    for i in range(6):
        t=.076+i*.151
        p=stair(t,2.088)
        if p.z>1:
            with loc((p.x,p.y,0),pi-sg*ang*t):
                pillar(0,.231,.11,p.z-.131,.528)
                rosette(0,-.156,p.z-.862,.232,iv)
# central escutcheon, scrolling aquatic relief
box(iv,0,-5.38,5.332,5.79,.63,.754,.081)
box(iv,0,-5.38,5.766,5.948,.752,.153,.067)
box(verd,0,-5.712,5.305,5.44,.067,.506,.023)
for sg in (-1,1):
    post(sg*2.63,-5.32,5.00,1.098,.68,.91)
    herb(1.746*sg,-5.792,5.186,.821,.365,iv)
    scroll(1.133*sg,-5.813,4.425,.617,iv,sg)
    scroll(1.34*sg,-5.818,3.98,.381,iv,sg,-1)
    ball(iv,(sg*.451,-5.419,6.007),(.7,.277,.299),16,9,(.23,.33*sg,0))
    tube(iv,bez([(sg*.706,-5.42,6.052),(-sg*.697,-5.49,5.749),(-sg*.351,-5.46,6.731),(sg*.607,-5.405,6.724)]),[.24-.013*i for i in range(15)],10)
    for j in range(5):
        tube(iv,bez([(sg*.414,-5.446,6.612),(sg*.617,-5.53,6.76),(sg*.656,-5.511,6.661+j*.102),(sg*(.984-.106*j),-5.405,6.598+.119*j)],7),[.069-.008*i for i in range(8)],6)
    ball(bronze,(sg*.839,-5.652,6.051),.057,8,4)
ball(lim,(0,-5.562,4.86),(.967,.423,1.047),24,14)
ring(iv,0,-5.895,4.892,.811,1.118,.116,34)
palmette(0,-6.034,5.067,.69,1.04,iv)
for sg in [-1,1]:scroll(sg*.405,-6.004,4.716,.227,iv,sg)
ball(dark,(0,-6.047,4.646),(.241,.057,.265),16,8)
ring(och,0,-6.062,4.658,.281,.296,.06,20)
# Expanded fluted stone clam. Low western lip, high back.
group('06 海贝 | SHELL')
lathe(wet,0,-6.78,.10,[(0,.94),(.36,1.17),(.612,1.03),(.735,.87),(1.31,.72),(1.68,1.012),(1.84,1.211)],32,sc=(1.46,.774),flute=.106)
lathe(iv,0,-6.78,1.758,[(0,1),(.14,1.158),(.298,1.26)],32,sc=(1.42,.866),flute=.095)
def shell(a,t):
    rib=.5+.5*cos(18*a);r=t*(1+.053*rib)
    return V((2.654*r*cos(a),-6.719+1.692*r*sin(a),1.973+t*t*(.811+.354*sin(a))+.181*t*sqrt(rib)))
rows=[[shell(a,t) for a in [j*tau/216 for j in range(216)]] for t in [.03,.234,.44,.63,.75,.846,.912,1.0]]
rows2=[[p-Z*(.312-.134*i/7) for p in row] for i,row in enumerate(rows)]
grid(lim,rows2,flip=True);grid(iv,rows);grid(iv,[rows2[-1],rows[-1]])
tube(iv,rows[-1],.095,9,True)
for j in range(18):
    a=j*pi/9
    tube(iv,[shell(a,t)-Z*(.283-.136*t) for t in [.18,.34,.51,.7,.86,.949,1]],[.187,.211,.239,.235,.224,.178,.103],10)
lathe(pool,0,-6.755,2.421,[(0,1),(.024,1)],42,sc=(2.275,1.554))
for i in range(10):
    p=(u(-.103,.103),-6.102,4.661+u(-.091,.091))
    q=(p[0]*1.88,-7.033+u(-.234,.234),2.441)
    trickle(p,q,.512,u(.033,.072),20)
splash((0,-7.041,2.433),.61,276)
for i in range(87):
    a=pi*1.5+u(-.996,.996);p=shell(a,1.)
    ed=p+V((cos(a)*u(.223,.557),sin(a)*u(.276,.776),.362-p.z))
    trickle(p+Z*.095,ed,u(.257,.561),u(.009,.038),17)
    splash(ed,.244,16)
# Curving pool rim and aged limestone paving
group('07 水钟池 | GREAT BASIN')
def outline(delta=0):
    pts=[(-3.133,-5.817+delta),(3.133,-5.817+delta),(8.416+delta,-13.57)]
    pts.extend([((8.416+delta)*cos(i*pi/90),-13.57-(8.514+delta)*sin(i*pi/90)) for i in range(1,91)])
    return pts
def plate(m,pts,z):
    geo(m,[(x,y,z) for x,y in pts],[tuple(reversed(range(len(pts))))])
plate(bed,outline(.11),.026);plate(pool,outline(.094),.346)
for i in range(len(outline())):
    a=outline(.242)[i];c=outline(.242)[(i+1)%len(outline())]
    d=V(c)-V(a);q=(V(c)+V(a))*.5
    for h,w,z,m in [(.374,.564,.174,wet),(.087,.64,.394,lim),(.147,.487,.50,iv)]:
        box(m,q.x,q.y,z,d.length+.028,w,h,.016,atan2(d.y,d.x))
# Stone basin receiving the twelve streams
cy=-14.873
lathe(wet,0,cy,.304,[(0,1.31),(.129,1.336),(.202,.913),(.324,.774),(.471,.746),(.592,1.04)],36,flute=.075)
lathe(iv,0,cy,.748,[(0,.83),(.182,1.217),(.282,1.366),(.321,1.496),(.444,1.494),(.49,1.316),(.351,1.264),(.298,.26)],56,flute=.056)
lathe(pool,0,cy,1.209,[(0,1.38),(.032,1.381)],56)
hoop(iv,0,cy,1.111,1.559,1.559,.056,44)
for j in range(108):
    a=j*tau/108+u(-.042,.042)
    tr=V((cos(a),sin(a),0))
    p=V((0,cy,1.259))+tr*1.532;ed=p+tr*u(.116,.397)-Z*.91
    trickle(p,ed,u(.087,.205),u(.009,.043));splash(ed,.22,22)
rills((0,cy,.356),1.48)
flush()
# Carved plinth, seated robes, cast-red-copper zodiac heads.
copper=mat('22｜兽首 · 赤铜','936740',.387,.891,'1e1914',9.241,.0026,148,.093)
patina=mat('23｜铸造肌理','664534',.42,.816,'20352b',17,.00216,126,.07)
iris=mat('24｜瞳仁 · 磨光铜','2e2117',.196,.76,'0c0d0b',5,.0009,74,.34)
def seated(rank):
    for size,h,z,ma in [(1.39,.24,.166,wet),(1.293,.16,.341,lim),(1.182,.094,.47,iv),(1.04,.589,.771,lim),(1.16,.11,1.061,iv),(1.296,.133,1.158,lim),(1.32,.067,1.246,iv)]:
        box(ma,0,0,z,size,size*.93,h,.021)
    for a in (0,pi*.5,pi,pi*1.5):
        with loc((0,0,0),a):
            dy=-.489 if a%pi==0 else -.52
            box(shad,0,dy,.773,.867,.036,.423,.018)
            box(iv,0,dy-.016,.773,.805,.048,.368,.009)
            herb(0,dy-.068,.696,.383,.181,lim)
            for sg in [-1,1]:
                box(iv,sg*.437,dy-.012,.751,.087,.076,.511,.009)
            rosette(0,dy-.091,.787,.157,iv)
    # Folded legs under a long robe, sculpted lapels and sleeves.
    with loc((0,0,1.273)):
        lathe(lim,0,.081,.003,[(0,.366),(.078,.404),(.182,.371),(.312,.257),(.478,.196)],28,sc=(1.01,1.12),flute=.061)
        for sg in [-1,1]:
            ball(iv,(sg*.199,-.207,.233),(.221,.267,.192),16,9,(.16,sg*.28,0))
            ball(lim,(sg*.171,-.341,.141),(.14,.202,.096),14,7,(.13,sg*-.23,sg*.48))
            ball(iv,(sg*.18,-.421,.128),(.136,.142,.08),14,7)
            for j in range(4):
                pts=bez([(sg*.032,-.472,.092+j*.057),(sg*.208,-.552,.082+j*.065),(sg*.427,-.398,.105+j*.083),(sg*.394,-.109,.159+j*.055)],9)
                tube(iv,pts,[.009,.017,.021,.024,.024,.021,.02,.02,.017,.009],7)
        lathe(iv,0,.036,.262,[(0,.32),(.131,.276),(.238,.229),(.36,.251),(.47,.296),(.555,.266),(.623,.169),(.68,.152)],28,sc=(1,.824),flute=.043)
        for sg in (-1,1):
            dy=-.018*rank if sg>0 else .006*rank
            arm=bez([(sg*.203,.04,.764),(sg*.469,-.002,.581),(sg*.31,-.285,.397),(sg*.132,-.337,.431+dy)],15)
            tube(iv,arm,[.128+sin(pi*j/15)*.038+j*.002 for j in range(16)],14)
            for k in (5,9,12,14):
                p=arm[k];t=(arm[k+1]-arm[k-1]).normalized();ax=t.cross(Z).normalized();ax2=t.cross(ax)
                tube(lim if k==14 else iv,[p+(ax*a+ax2*c)*(.137+sin(k*pi/15)*.042+k*.002) for a,c in circ(15)],.015 if k!=14 else .021,6,True)
            ball(iv,(sg*.092,-.333,.434+dy),(.109,.087,.084),12,6)
            for j in range(4):
                tube(iv,bez([(sg*.137,-.372,.39+dy+j*.022),(sg*.114,-.434,.399+dy+j*.025),(sg*.067,-.437,.406+dy+j*.026),(sg*.038,-.411,.408+dy+j*.025)],6),[.012,.013,.016,.016,.014,.011,.008],6)
            tube(lim,bez([(sg*.164,-.048,.909),(sg*.14,-.206,.79),(-sg*.072,-.207,.673),(-sg*.18,-.146,.529)]),.039,8)
        hoop(lim,0,.041,.861,.184,.165,.048)
        hoop(iv,0,.041,.89,.205,.188,.032)
def beast(j):
    long=j in [1,4,6,7,10]
    L=[.342,.362,.308,.268,.418,.273,.487,.366,.257,.338,.39,.341][j]
    W=[.178,.231,.226,.178,.216,.167,.187,.178,.194,.152,.194,.218][j]
    with loc((0,.024,2.33)):
        # Neck tapers to a continuous series of angled sections from poll to muzzle.
        ball(copper,(0,.05,-.044),(.164,.164,.217),19,12,(.26,0,0))
        rows=[]
        for tt,rx,rz,hh in [(-.97,.12,.066,.044),(-.8,.59,.138,.051),(-.52,.884,.202,.042),(-.224,.982,.207,.043),(0,1.,.194,.038),(.256,.94,.182,.024),(.466,.72,.139,.007),(.722,.583,.096,.013),(.859,.652,.096,.021),(.957,.596,.077,.017),(1,.277,.047,.018)]:
            yy=tt*(L if tt>0 else .201)
            rows.append([(a*W*rx,-yy,hh+c*rz*(.739 if j==5 else 1)) for a,c in circ(24)])
        grid(copper,rows,caps=True)
        ball(copper,(0,-L*.646,-.052),(W*.571,L*.36,.057),19,10,(-.047,0,0))
        for sg in [-1,1]:
            ball(copper,(sg*W*.62,-.031,-.028),(.094,.131,.128),16,10,(.417,sg*.20,0))
            # flared nostrils, eyelids, brow ridges
            if j!=9:
                ball(patina,(sg*W*.349,-L*.875,.063),(W*.264,L*.126,.052),13,8,(-.27,sg*.367,0))
                ball(iris,(sg*W*.393,-L*.959,.086),(.016,.0069,.011),13,7,(.13,-sg*.49,sg*.37))
                for z1 in range(5):
                    q=z1*.008
                    tube(patina,bez([(sg*W*(.687+q),-L*.673,.004+q),(sg*W*.842,-L*.547,.011+q),(sg*W*.915,-L*.422,.008+q),(sg*W*.847,-L*.321,.014+q)],7),[.0007,.0018,.0021,.0025,.0022,.0023,.0019,.0005],5)
            ex=sg*W*.794;ey=-L*.308;ez=.094
            ball(bronze,(ex,ey,ez),(.055,.058,.051),16,9)
            ball(iris,(ex+sg*.014,ey-.021,ez+.001),(.034,.038,.032),12,8)
            for k in [-1,1]:
                tube(copper,[(ex+sg*.026+sg*.033*sin(a),ey-.026+.053*sin(a),ez+k*.032*cos(a)) for a in [-pi*.5+i*pi/10 for i in range(11)]],.009,6)
            tube(copper,bez([(sg*W*.39,-L*.57,.087),(ex,-L*.45,.191),(sg*W*1.17,.015,.15),(sg*W*.81,.109,.146)],10),[.009,.018,.021,.024,.032,.03,.022,.018,.018,.014,.003],8)
            # ears
            if j not in (5,9):
                ea=.45;ew=.067;eh=.107;ang=.02
                if j in (0,2,8):ew=.081;eh=.079;ea=.93
                elif j==3:ew=.068;eh=.226;ea=.33
                elif j in (1,7,11):ew=.108;ea=1.53;eh=.164;ang=.22
                elif j==6:eh=.138;ew=.054;ea=.381
                elif j in (4,10):ea=.68;eh=.138
                p=V((sg*(W*.611+eh*sin(ea)*.621),.06,.138+eh*cos(ea)*.744))
                ball(copper,p,(ew,.051,eh),14,9,(ang,sg*ea,0))
                ball(patina,p+V((sg*.008,-.028,.021)),(ew*.653,.035,eh*.664),14,9,(ang,sg*ea,0))
            # horns, antlers and flowing mane
            if j in (1,4,7):
                if j==7:pts=[(sg*(.202-.147*cos(a)),.04+.172*sin(a),.152+.195*sin(a+.631)) for a in [i*5.45/22 for i in range(23)]]
                else:
                    pts=bez([(sg*.123,.076,.16),(sg*.268,.085,.281),(sg*.392,.039,.239),(sg*.434,.096,.456 if j==4 else .352)])
                tube(copper,pts,[.084*(1-i/len(pts))**.731 for i in range(len(pts))],12)
                if j==4:
                    tube(copper,bez([pts[7],(sg*.221,.193,.301),(sg*.191,.266,.399),(sg*.246,.346,.496)],7),[.044-i*.0057 for i in range(8)],10)
            if j in (2,4,6,10,7):
                n=13 if j in (4,6) else 6
                for i in range(n):
                    t=i/n
                    l=bez([(sg*W*(.138+t*.479),.007,.229-.041*t),(sg*W*(.54+t*.57),.137,.261-.174*t),(sg*W*1.14,.2+(.151 if j==4 else 0),.021-.132*t),(sg*W*(.81+t*.117),.188+.071*t,-.201+t*.059)],9)
                    tube(copper if i%3 else patina,l,[.008,.022,.026,.026,.026,.026,.022,.019,.012,.003],7)
            if j==4:
                tube(copper,bez([(sg*.099,-L*.817,.058),(sg*.279,-L*1.28,.009),(sg*.43,-L*.665,.166),(sg*.32,-.219,.186)]),[.016*(1-j/16) for j in range(15)],7)
                for i in range(6):
                    x=sg*(.06+i*.019)
                    tube(copper,bez([(x,-.22,-.059),(sg*.151,-.222,-.253),(sg*.24,-.069,-.049),(sg*.283,-.061,-.122+i*.036)],9),[.037-.0037*k for k in range(10)],7)
            if j==2:
                for i in range(4):
                    tube(patina,bez([(sg*.039,-.03+i*.021,.237),(sg*.097,-.051+i*.021,.195),(sg*.168,-.041+i*.019,.191),(sg*.19,.064,.081)],7),[.017-.0019*k for k in range(8)],6)
        if j==9:
            for i in range(6):
                ball(copper,(0,-.101+i*.057,.264-.007*(i-2)**2),(.045,.069,.089),12,7,(.29,0,0))
            tube(bronze,[(0,-.109,.071),(0,-.254,.079),(0,-.386,.012)],[.113,.081,.009],12)
            for sg in (-1,1):ball(bronze,(sg*.052,-.166,-.092),(.049,.059,.094))
        if j==11:
            ball(copper,(0,-L*.931,.06),(.141,.056,.094),19,11)
            for sg in [-1,1]:ball(iris,(sg*.061,-L*1.086,.079),(.024,.019,.031),11,6)
        if j==6:
            for sg in [-1,1]:
                for i in range(18):
                    f=i/18
                    tube(patina if i%2==1 else copper,bez([(sg*.026,.021+.114*f,.211),(sg*(.153+.067*f),.042+.086*f,.174),(sg*.19,.156+.056*f,.035),(sg*.095,.199+.021*f,-.082-.117*f)],12),[.0091-.00056*k for k in range(13)],5)
            for k in range(9):
                tube(copper,bez([((k-4)*.012,.126,.254),((k-4)*.025,.015,.295),((k-4)*.011,-.088,.267),((k-4)*.016,-.146,.167)],8),[.021-.0024*i for i in range(9)],7)
        ball(iris,(0,-L*.984,-.031),(.063,.039,.049),14,8)
        ring(copper,0,-L*1.019,-.037,.064,.048,.011,17)
    return L
def arcjet(p,q,alt,rad,detail=1):
    p=V(p);q=V(q)
    def pos(t):
        return p.lerp(q,t)+Z*(4*alt*t*(1-t))
    n=84 if detail else 40
    pts=[pos(i/n)+V((sin(i*.64)*.006,cos(i*.53)*.006,u(-.005,.005))) for i in range(n+1)]
    tube(jet,pts,[rad*(1+.173*sin(i*1.107)+u(-.178,.178))*(1-.509*i/n) for i in range(n+1)],10)
    for j in range(3 if detail else 1):
        th=u(0,tau)
        ps=[pos(i/n)+V((sin(th+i*.448),cos(th+i*.37),cos(th+i*.317)))*(rad*.796*(1+i/n*.63))+V((u(-.006,.006),0,u(-.007,.007))) for i in range(n+1)]
        tube(white if j==0 else jet,ps,[rad*u(.062,.28) for _ in ps],5)
    if detail:
        for j in range(393):
            t=rr()**.61;dd=u(.021,.214)*t**.718+.027
            a=rr()*tau;d=u(.003,.017)
            point=pos(t)+V((cos(a)*dd,u(-dd,dd),sin(a)*dd-t*t*dd))
            ball(white if rr()<.42 else jet,point,(d,d,d*u(1,2.33)),5,3)
        splash(q,.64,257)
for sg in [-1,1]:
    group('08 生肖 | '+('南' if sg==1 else '北'))
    for i in range(6):
        j=2*i+(0 if sg==1 else 1)
        x=sg*(3.97+i*.868);y=-6.714-1.338*i
        q=V((sg*(.301+i*.081),cy+(.691-.252*i),1.262))
        a=atan2(q.x-x,y-q.y)
        with loc((x,y,0),a):
            seated(i);length=beast(j)
            mouth=T@V((0,-length-.002,2.296))
        arcjet(mouth,q,1.721+.211*i,.037+.004*rr())
        for p in [V((x,y,.354))]:splash(p,.49,12)
splash((0,cy,1.257),.749,347)
flush()
