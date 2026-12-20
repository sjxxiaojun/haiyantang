# Horticulture: branched pagoda trees, leaf clusters, clipped junipers, low parterres. All meshes local.
rng=np.random.default_rng(1786)
bark=mat('25｜老干','604633',.78,0,'221c15',6,.024,20)
lawn=mat('26｜苔草','7b813f',.81,0,'253518',2,.018,43)
soil=mat('27｜盆土','483b2b',.91,0,'231b14',3,.006)
leafm=[mat('28｜绿荫 %d'%j,colr,.57,0,None,leaf=True) for j,colr in enumerate(['14251a','21341d','283f24','384e28','4d6427','647732','81913d','9caa48','a7a14c','978136','ce9e45','6e6a32','616627','3f4c22','304126','49622e','c7b852'])]
flor=[mat('29｜花 %s'%cl,cl,.514,0,leaf=True) for cl in ['ee9846','f3cdb0','b53521','ffac6d','943f3c']]
def clump(p,r):
    q=rng.normal(size=(p,3));q/=np.linalg.norm(q,axis=1)[:,None]
    return q*rng.random((p,1))**.441*np.array(r)
def leaves(cl,centers,sizes,num,sz,basecol,span=4,dark=0,vector=False):
    # paired folded leaves with independent blade axes
    a=[];colors=[];g=rng
    for i,pt in enumerate(centers):
        n=int(num*u(.73,1.26));dr=clump(n,sizes[i]);a.append(dr+np.array(pt))
        f=g.integers(0,span,n)+basecol+int(u(-.99,1.52))+np.round(dr[:,2]*1.423).astype(int)
        colors.append(np.clip(f,dark,len(leafm)-1))
    a=np.vstack(a);colors=np.concatenate(colors);n=len(a)
    ax=g.uniform(0,2*pi,n);beta=g.uniform(-.69,1.13,n);szs=g.uniform(.63,1.31,n).reshape(-1,1)*sz
    h=np.column_stack((np.cos(ax)*np.cos(beta),np.sin(ax)*np.cos(beta),np.sin(beta)))*szs
    q=np.column_stack((-np.sin(ax),np.cos(ax),g.uniform(-.75,.75,n)))*szs*.46
    z=np.array([0,0,1])*szs*.23
    if vector:
        vs=np.stack([a-h*.53,a+q*.631,a+h*.51+z*.47,a-q*.43],axis=1).reshape(-1,3).astype(np.float32)
        fs=np.arange(4*n,dtype=np.int32)
    else:
        vs=np.stack([a-h*.47,a+q*.48,a+h*.53+z*.39,a-q*.48],axis=1).reshape(-1,3).astype(np.float32)
        fs=np.arange(4*n,dtype=np.int32)
    me=b.data.meshes.new('叶丛');me.vertices.add(4*n);me.vertices.foreach_set('co',vs.ravel())
    me.loops.add(n*4);me.loops.foreach_set('vertex_index',fs)
    me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4)
    for material in leafm:me.materials.append(material)
    me.polygons.foreach_set('material_index',colors.astype(np.int32));me.update()
    o=b.data.objects.new('叶丛',me);cl.objects.link(o)
def prototype(nam):
    global current
    flush();current=nam
def finishprot():
    flush();c=b.data.collections[current];s.collection.children.unlink(c);return c
def maketree(j):
    prototype('槐 | %d'%j)
    tt=u(.84,1.2)
    trunk=[(0,0,0),(.085,-.095,.51),(-.04,.174,1.98),(.153,.083,2.96),(.176,.276,3.68),(.326,.039,5.15),(.207,.117,6.48),(-.43,.14,7.77)]
    tube(bark,trunk,[.421,.319,.254,.221,.203,.147,.104,.049],11)
    for sg in [-1,1]:
        for i in range(6):
            ang=rr()*tau
            tube(bark,[(sg*.154,.115,.72),(cos(ang)*.32,sin(ang)*.32,.143),(cos(ang)*.882,sin(ang)*.886,-.042)],[.157,.134,.04],7)
    locs=[];sizes=[]
    for i in range(13):
        a=i*2.397+u(-.314,.314);az=V((cos(a),sin(a),0));side=az.cross(Z)
        start=V(trunk[i//3+2 if i<12 else 6])
        length=(1.17-(i/14)**1.64)*u(2.446,3.562)
        tip=start+az*length+Z*u(1.486,3.214)
        mid=start+az*(length*.554)+side*u(-.681,.681)+Z*u(.581,1.84)
        tube(bark,[start,start.lerp(mid,.419)-Z*.214,mid,mid.lerp(tip,.536)+Z*.259,tip],[.134-i*.0047,.117-i*.0041,.083-i*.002,.056,.029],7)
        for k in range(7):
            ss=mid.lerp(tip,k*.154);d=V((u(-1.338,1.338),u(-1.439,1.483),u(.429,1.847)))
            end=ss+d
            tube(bark,[ss,ss+d*.523-Z*.228,end],[.048,.032,.014],6)
            for p in range(5):
                e=end+V((u(-.71,.756),u(-.686,.723),u(-.423,.787)))
                beam(bark,ss.lerp(end,.813),e,[.018,.006],5)
                locs.append(e);sizes.append((u(.48,.88),u(.51,.92),u(.46,.87)))
    c=finishprot()
    leaves(c,locs,sizes,157 if j<4 else 94,.161 if j<4 else .213,[1,2,2,3,2,1][j],5)
    return c
def cypress(j):
    prototype('桧 | %d'%j)
    tube(bark,[(0,0,0),(0,.022,2),(.058,0,4.47)],[.184,.125,.02],9)
    pts=[];rads=[]
    for i in range(196):
        frac=i/196;h=.724+4.879*frac
        g=frac**1.265
        r=(1-g)*.886+.081;a=2.4*i
        v=V((cos(a),sin(a),0))*r*u(.72,1);p=V((0,0,h))+v
        tube(bark,[(0,.019,h-.602),p-Z*.169,p],[.034,.019,.008],5)
        pts.append(p);rads.append((.29-.182*g,.28-.175*g,.471-.23*g))
    c=finishprot();leaves(c,pts,rads,117,.126,j,4,0,True);return c
def shrub(j):
    prototype('花篱 | %d'%j)
    if j==0:
        box(lawn,0,0,.321,1.83,.808,.621,.09)
        pts=[(u(-.91,.91),u(-.405,.405),u(.097,.624)) for _ in range(103)]
    else:
        ball(lawn,(0,0,.498),(.624,.597,.502),12,7)
        pts=[(.664*cos(a)*sin(b),.641*sin(a)*sin(b),.551+.519*cos(b)) for a,b in [(u(0,tau),u(0,pi*.806)) for _ in range(136)]]
        if j==2:
            for i in range(64):
                a=u(0,tau);b1=u(0,pi*.526);p=(.787*cos(a)*sin(b1),.741*sin(a)*sin(b1),.553+.696*cos(b1))
                ball(pick(flor),p,(.051,.066,.055),7,4)
    c=finishprot();leaves(c,pts,[(.175,.184,.196)]*len(pts),82,.122,2 if j==1 else 3,4);return c
trees=[maketree(i) for i in range(5)]
cyps=[cypress(i) for i in range(2)]
bushes=[shrub(i) for i in range(3)]
parterre=b.data.collections.new('10 植栽 | TREES');s.collection.children.link(parterre)
def plant(c,x,y,z=0,k=1,turn=None):
    o=b.data.objects.new(c.name,None);o.instance_type='COLLECTION';o.instance_collection=c
    o.location=(x,y,z);o.rotation_euler[2]=u(0,tau) if turn==None else turn
    o.scale=k if isinstance(k,tuple) else (k,k,k)
    o.empty_display_size=.25;parterre.objects.link(o)
def hedge(x,y,w,d,ht):
    box(lawn,x,y,ht*.424,w-.121,d-.117,ht*.837,.036)
    n=max(1,round(max(w,d)/1.94));a=pi*.5 if d>w else 0
    for j in range(n):
        f=(j+.5)/n-.5
        plant(bushes[0],x+cos(a)*f*w,y+sin(a)*f*d,.041,(max(w,d)/n*.521,min(w,d)*1.059,ht*1.281),a)
group('11 甬道 | COURSEWORK')
box(shad,0,0,-.133,175,195,.207)
box(lawn,0,0,-.34,967,965,.51)
# Laid limestone slabs, actual irregular joints.
for iy in range(-30,53):
    y=iy*1.215
    for ix in range(-17,18):
        x=(ix+.5*(iy%2))*2.055
        if (-1<y<10 and abs(x)<20.2) or (17<y<48 and abs(x)<4.4):continue
        box(pick(slates if abs(x)>4 else slates[:3]),x,y,-.043+u(-.003,.003),2.038,1.203,.077,.007)
for sg in [-1,1]:
    for j in range(36):
        box(lim,sg*3.716,-23.25-1.53*j,.002,.193,1.524,.026,.007)
    for a in [1,-1]:
        for j in range(29):box(lim,sg*(4.12+j*1.073),-25.845+a*2.659,.002,1.068,.162,.021,.005)
# Garden urns and narrow border beds
def gardenurn(x,y,z=0,k=1):
    with loc((x,y,z),0,(k,k,k)):
        box(lim,0,0,.087,.882,.89,.183,.025)
        lathe(blue,0,0,.161,[(0,.267),(.067,.331),(.112,.338),(.16,.23),(.276,.224),(.367,.41),(.681,.529),(.864,.514),(.947,.591),(.991,.586)],21,flute=.051)
        for t1,w in [(.252,.342),(.602,.475),(.976,.531),(1.134,.609)]:
            hoop(och,0,0,t1,w,w,.031,21)
        lathe(soil,0,0,1.141,[(0,.532),(.012,.529)])
    plant(bushes[2],x,y,z+1.018*k,k*.894)
for sg in [-1,1]:
    for i in range(5):
        x=sg*(8.537+i*4.33);y=-29.807
        gardenurn(x,y,k=.85)
    for x,y in [(9.414,-18.107),(16.28,-11.754),(17.838,-5.008),(23.348,-2.15),(11.578,49.447),(12.19,15.763),(3.912,52.048)]:
        gardenurn(sg*x,y,k=1.027)
    for j in range(4):
        plant(bushes[1],sg*(16.78+j*1.644),-3.99,.016,u(.862,1.198))
    # Ornamental side pools at the long sides of the hydraulic building.
    with loc((sg*14.034,32.76,0),0):
        lathe(wet,0,0,.0,[(0,4.464),(.29,4.464),(.37,4.614),(.456,4.614),(.462,4.132),(.111,4.107),(.101,.12)],64,sc=(.786,1.263))
        hoop(iv,0,0,.438,3.474,5.546,.143,64)
        lathe(pool,0,0,.353,[(0,4.306),(.029,4.33)],65,sc=(.786,1.262))
        lathe(lim,0,0,.327,[(0,1.49),(.188,1.532),(.247,.78),(.491,.663),(.88,.511),(1.046,.604),(1.139,1.39),(1.337,1.72),(1.524,1.828),(1.644,1.73),(1.491,1.513)],24,flute=.069)
        lathe(pool,0,0,1.869,[(0,1.56),(.071,1.64)],24)
        vase(0,0,1.936,1.352,iv,False)
        for a,c in circ(12):
            trickle((.081*a,.081*c,3.372),(a*1.331,c*1.331,1.925),1.126,.026)
            trickle((1.848*a,1.848*c,1.989),(a*2.589,c*2.749,.391),.519,.029)
            splash((a*2.589,c*2.749,.391),.269,13)
        trickle((0,0,3.363),(.188,.073,3.172),2.74,.061)
        splash((0,0,5.81),.41,56)
    for x0,y0,w,d in [(24,-12.85,9.7,13.21),(31.286,15.9,9.318,38.2),(25.941,42.5,8.93,12.36),(17.841,59.951,21,12),(17.241,-39.663,22.869,16.56)]:
        x=sg*x0;y=y0
        box(lawn,x,y,.039,w,d,.148,.041)
        for side in [-1,1]:
            hedge(x+side*(w/2-.621),y,.905,d-.18,.684)
            hedge(x,y+side*(d/2-.626),w-1.62,.923,.679)
            box(lim,x+side*w/2,y,.104,.188,d+.124,.215,.012)
            box(lim,x,y+side*d/2,.104,w,.169,.207,.012)
            for sy in [-1,1]:
                plant(pick(cyps),x+side*(w/2-1.713),y+sy*(d/2-1.734),.078,u(.62,.82))
        for _ in range(round(w*d/5.4)):
            plant(pick([bushes[1],bushes[2]]),x+u(-w*.4,w*.4),y+u(-d*.395,d*.395),.086,u(.341,.883))
        if y0==15.9:
            for j in range(7):plant(pick(trees),x+u(-1.15,1.15),y-15+5*j,.082,u(.58,.97))
        else:
            for side in [-1,1]:plant(pick(trees),x+side*.19*w,y+u(-.13,.13)*d,.081,u(.733,.994))
    for j in range(10):plant(pick(cyps),sg*22.09,13.817+j*3.289,.014,u(.784,.964))
    for sy in [-1,1]:
        for j in range(4):
            plant(bushes[2],sg*(7.126+j*1.63),32.66+sy*6.804,.076,u(.636,1.07))
    for j in range(16):
        plant(pick(cyps),sg*(6.421+j*1.446),-31.983,.159,u(.55,.779))
    for j in range(5):
        plant(pick(cyps),sg*(6.862+j*3.761),55.748,.12,u(.71,.912))
    for j in range(7):plant(pick(bushes[1:]),sg*(8.463+j*1.669),13.253,.062,u(.79,1.19))
flush()
# Low boundaries and distant park. Leave gaps for the garden alleys.
group('12 园墙及远景 | PARK')
grey=mat('30｜灰瓦','68665a',.51,0,'282928',3,.006)
redwall=mat('31｜宫墙赭红','ab5542',.684,0,'653629',.55,.007)
def wall(x,y,a,w):
    with loc((x,y,0),a):
        box(redwall,0,0,1.332,w,.53,2.774,.023)
        box(lim,0,0,.205,w,.691,.458,.026)
        for z,d,h,m in [(2.624,.698,.132,fr),(2.759,.86,.173,grey),(2.902,.581,.129,grey),(3.007,.211,.139,grey)]:
            box(m,0,0,z,w,d,h,.012)
        for j in range(round(w/5)+1):
            a=-w/2+j*w/round(w/5)
            box(redwall,a,0,1.416,.614,.689,2.714,.018)
            box(grey,a,0,2.867,.82,.898,.206,.02)
        for j in range(round(w/.217)):
            xx=-w/2+.13+j*.217
            for sg in [-1,1]:beam(grey,(xx,.0,3.063),(xx,.495*sg,2.804),.066,6)
for sg in (-1,1):
    wall(sg*39.7,11.6,pi*.5,119.9)
    wall(sg*23.03,-48.167,0,33.3)
    wall(sg*23.03,71.56,0,33.3)
    for j in range(46):
        y1=-46+j*2.54
        plant(pick(trees),sg*u(43.5,52.637),y1,.04,u(.616,1.374))
        plant(pick(trees),sg*u(55.4,73.514),y1+u(-9,9),.04,u(1.176,1.524))
        plant(bushes[1],sg*u(36.7,38.4),y1,.034,u(.998,2.492))
    for sy in [-1,1]:
        for j in range(18):
            plant(pick(trees),sg*u(4.51,46.37),12+sy*u(65.511,78.119),.031,u(.847,1.942))
            plant(pick(trees),sg*u(6.64,59.37),12+sy*u(79.315,107.389),.031,u(.957,2.42))
    for sy in [-1,1]:
        for j in range(11):
            plant(pick(cyps),sg*34.994,11.3+sy*(5.4*j+1.9),0,u(.66,.991))
    for j in range(8):
        plant(pick(cyps),sg*5.426,54.73+j*1.946,0,u(.738,.974))
    for j in range(6):
        plant(pick(cyps),sg*6.569,-31.74-j*2.341,0,u(.714,.898))
# Subdued silhouettes in atmospheric perspective
for j in range(3):
    hill=mat('32｜远岫 '+str(j),['617375','839393','9cacae'][j],.928,0,['304342','4b5e63','788692'][j],.024,emis=.547+.315*j)
    rows=[]
    N=564
    for k in range(13):
        row=[]
        for i in range(N):
            a=tau*i/N
            frac=k/12
            r=195+j*87+frac*59+u(-2,2)
            high=.053+j*.025+.029*sin(a*7+j*63)+.013*cos(a*16-j*4)+.010*sin(34*a+j*1.6)+.006*sin(61*a)
            z=-.96+(high+u(-.006,.006))*frac*r
            row.append((r*cos(a),r*sin(a),z))
        rows.append(row)
    grid(hill,rows,flip=True)
flush()
