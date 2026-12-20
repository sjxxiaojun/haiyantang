"""原创声音《水钟》 | 48 kHz stereo. No samples. Render in seconds."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
import os
os.makedirs('movie',exist_ok=True)
S=48000;dur=42;N=dur*S;R=np.random.default_rng(1760)
t=np.arange(N)/S
def q(n):return np.arange(int(n*S),dtype=np.float64)/S
def unit(v):return v/(np.std(v)+1.e-10)
def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3-2*x)
def win(t,l,r):return smooth((t-l)/(r-l))
def interp(x,p):
    a,b=zip(*p);return np.interp(x,a,b)
def env(x,p):
    a,b=zip(*p);k=np.clip(np.searchsorted(a,x)-1,0,len(a)-2)
    a,b=np.array(a),np.array(b)
    return b[k]+(b[k+1]-b[k])*smooth((x-a[k])/(a[k+1]-a[k]))
def band(n,lo,hi):
    return unit(signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=S,output='sos'),R.standard_normal(n)))
def wind(n,c):
    v=np.linspace(0,n/S,int(n/S*c)+3);return np.interp(np.arange(n)/S,v,R.standard_normal(len(v)))
def pitch(m):return 440*2**((m-69)/12.)
def put(dst,start,src,gain=1,pan=0,delay=0):
    for k,f in [(0,1),(1,-1)]:
        m=int(S*(start+max(0,pan*f)*.00049+k*delay));i=max(0,-m);j=min(len(src),len(dst)-m)
        if i<j:dst[i+m:m+j,k]+=src[i:j]*(gain*np.sqrt(.5-.5*pan*f))
def reverb(x,length=3.6,pre=.036,t60=2.9):
    out=np.zeros_like(x);v=q(length)
    for k in range(2):
        ir=(band(len(v),205,3440)*np.exp(-v*7/t60)+.57*band(len(v),429,10336)*np.exp(-v*11/t60)+.4*band(len(v),90,770)*np.exp(-v*6/t60))*win(v,pre,pre+.046)
        ir/=np.sqrt(np.sum(ir**2))
        for step,amp in [(.031,.188),(.058,.153),(.096,.107),(.122,-.094),(.141,.085),(.156,-.092),(.218,.081)]:
            ir[int((step+R.uniform(-.006,.006))*S)]+=amp
        out[:,k]=signal.oaconvolve(x[:,k]*.79+x[:,1-k]*.36,ir,mode='full')[:N]
    return out
def blank():return np.zeros((N,2),float)
garden=blank();score=blank();fx=blank()
# Pressure of the waterfall, tiny bubbles and reflective underside of the marble stairs
proximity=env(t,[(0,.39),(2.87,.55),(3.36,.91),(4.31,.936),(4.83,.27),(6.5,.25),(7.17,.085),(9.31,.086),(9.68,.22),(11.16,.24),(11.77,.56),(14.5,.55),(15.11,.167),(19.35,.113),(19.95,.932),(22.11,.89),(22.64,1.19),(25.28,1.17),(26.57,.576),(28.7,.256),(31.49,.108),(33.9,.175),(36.13,.353),(37.92,.699),(38.36,1.05),(41.5,.932),(42,.68)])
for pan in [-.82,0,.73]:
    ch=band(N,342,2400)*.45+band(N,88,614)*.28+band(N,2100,12386)*.22
    ripple=wind(N,2.57)*.048+wind(N,6.8)*.036+wind(N,16.9)*.029+wind(N,.52)*.062
    put(garden,0,ch*proximity*(1+ripple),.0228,pan)
    put(garden,0,band(N,5800,13815)*(.54+wind(N,9.41)*.076)*proximity**1.46,.0081,pan)
for pan in [-.66,.57]:
    rustle=band(N,247,1777)*.58+band(N,1584,8491)*.343
    put(garden,0,rustle*env(t,[(0,.1),(6,.6),(12,.87),(17,.42),(20,.69),(22,.5),(27,.89),(31,.52),(36,.25),(40,.113)])*(.812+wind(N,.809)*.18),.012,pan)
    put(garden,0,band(N,38,231)*(.6+.13*wind(N,.62)),.009,pan)
for k in range(5500):
    start=R.uniform(.05,41.98);fr=R.uniform(520,3890);x=q(.042)
    drop=np.sin(2*np.pi*fr*(x+1.74*x**2+10.3*x**3))*np.exp(-x*fr**.665*2.22)*smooth(x*3800)
    vol=R.uniform(.08,1.)**2*.047*proximity[int(start*S)]
    put(garden,start,drop,vol,R.uniform(-.83,.83))
# Falling water. Hundreds of short groups of near-field impacts, each with an
# upward-sweeping bubble resonance and a brief spray of broad-band noise.
old_state=R.bit_generator.state
for j in range(970):
    a=R.uniform(.02,41.96);gate=proximity[int(S*a)]
    az=R.uniform(-.88,.88);loud=R.uniform(.33,1.04)**2
    az*=min(1,.317+.72*gate)
    for k in range(R.integers(3,9)):
        phase=R.random()
        fr=R.uniform(606,3231) if k else R.uniform(315,1098)
        x=q(.035)
        s=np.sin(2*np.pi*(phase+fr*(x+4.3*x*x)))
        drop=smooth(x*4100)*np.exp(-x*(88+.119*fr))*s
        if k==0:
            drip=R.standard_normal(len(x))
            drop+=.36*signal.lfilter([.4,.4],[1,-.68],drip)*np.exp(-x*152)*smooth(x*3180)
        put(garden,a+R.uniform(.0,.067),drop,.047*loud*gate**1.15*R.uniform(.47,1.12),az)
R.bit_generator.state=old_state

# Birds nest in different parts of the garden. Increasing distance cuts high notes.
def bird(start,pan,v,base):
    for a,d,coeff in [(0,.113,[.879,1.167,.955]),(.178,.084,[1.024,1.27,1.22]),(.33,.156,[1.12,1.31,.991]),(.514,.044,[.968,1.,.883])]:
        x=q(d);f=interp(x,list(zip((0,.53*d,d),coeff)))*base*(1+.012*np.sin(184*x));ph=2*np.pi*np.cumsum(f)/S
        put(garden,start+a,(np.sin(ph)+.136*np.sin(2*ph)+.044*np.sin(3*ph))*np.sin(np.pi*x/d)**1.34,v*R.uniform(.74,1),pan)
for a in [(5.419,-.66,.0117,2145),(6.206,.27,.0062,2645),(9.230,-.47,.004,2218),(14.791,.71,.005,2365),(19.206,-.62,.0067,1947),(20.21,-.59,.0035,1959),(24.89,.66,.006,1883)]:bird(*a)
for p in [-.708,.51]:
    for d in [38.25,38.96,39.68,40.31,40.99]:
        for i in range(4):
            x=q(.036);f=R.uniform(3850,4090)*(1+p*.055)
            put(garden,d+i*.049+(p+.78)*.2,np.sin(2*np.pi*f*(x-.26*x*x))*np.sin(np.pi*x/.036)**2,.004*R.uniform(.4,1),p)
# Hand-cranked gate, shutter, then the irregular burn front
for j in range(132):
    a=j/24+R.normal(0,.00031)
    x=q(.034);clank=(.78*R.standard_normal(len(x))+.42*np.sin(x*2*np.pi*1190)+.68*np.sin(x*2*np.pi*251))*np.exp(-x*274)
    put(fx,a,clank,R.uniform(.045,.071)*[1,.43,.69,.48][j%4]*(1-smooth((a-2.26)/.94)),-.24)
put(fx,0,(.4*band(N,80,318)+.151*band(N,1200,4888))*(1-win(t,2.16,3.34)),.028,-.17)
for j in range(181):
    a=R.uniform(2.18,3.44)
    x=q(.038);crackle=R.standard_normal(len(x))*np.exp(-x*R.uniform(131,821))
    put(fx,a,crackle,.035*R.uniform(.33,1)*np.sin(np.pi*(a-2.18)/1.26),R.uniform(-.72,.72))
for k in [-1,1]:
    x=q(3.4)
    layer=.21*band(len(x),62,346)+.12*band(len(x),351,1985)+.044*band(len(x),2318,9304)
    put(fx,1.072,layer*env(x,[(0,0),(.644,.15),(1.326,.613),(1.98,1),(2.53,.14),(3.4,0)]),.146,k*.59)
    for a,d in [(4.47,1.51),(11.25,1.93),(19.7,1.52),(22.25,1.09),(25.51,1.91),(38.,1.32)]:
        x=q(d)
        put(fx,a-d*.49,(.65*band(len(x),64,233)+.311*band(len(x),211,927)+.114*band(len(x),1900,7308))*np.sin(np.pi*x/d)**3,.019 if a!=25.51 else .026,k*.63)
def resonance(a,m,v,pan):
    x=q(5.36);ph=2*np.pi*x*pitch(m);snd=np.zeros_like(x)
    for k,h in enumerate([1.,2.005,2.687,3.792,5.21,5.476,7.955,10.81]):
        snd+=np.sin(ph*h+.331*k)*np.exp(-x*(.864+.147*k))*[1,.551,.151,.239,.205,.073,.137,.083][k]
    put(score,a,snd*win(x,0,.003),v,pan)
def string(a,m,vol,pan,slide=0,artic='silk'):
    f=pitch(m);x=q(4.74 if f<360 else 3.87)
    T=1.78*(220/f)**.443
    if artic=='mute':T*=.46
    if artic=='harmonic':T*=1.32
    bend=slide*win(x,.145,.446)*win(x,1.11,.78)
    fm=1+.0078*np.exp(-x*28)+.00061*np.sin(2*np.pi*4.73*x)*win(x,.154,.510)
    ph=2*np.pi*f*np.cumsum(fm*2**(bend/12.))/S
    snd=np.zeros_like(x);d=R.uniform(.105,.23)
    for k in range(1,min(22,round(11700/f))):
        w=(.88*np.sin(np.pi*k*d)+.209)/k**1.16
        w*=.82+.29*np.sin(1.37+k*f*.0141)
        if artic=='harmonic':w*=.3 if k not in (1,2,4) else 1.2
        e=np.exp(-x*(1+.237*k+.0091*k*k)/T)
        snd+=w*e*(np.sin(ph*k*np.sqrt(1+.000092*k*k))+np.sin(ph*k*1.00131+.42*k)*.187)
    atk=(band(len(x),563,6186)*.071+band(len(x),161,1762)*.087)*np.exp(-x*69)
    s=snd*win(x,0,.0037)+atk*win(x,0,.0014)
    put(score,a,s/(np.std(s[:S//3])+.014),vol,pan)
def flute(a,notes,vol,p):
    d=notes[-1][0];x=q(d+.24)
    gliss=interp(x,notes)
    breath=wind(len(x),18)*.013+wind(len(x),3.6)*.047
    pitchf=440*2**((gliss-69)/12.)
    ph=np.cumsum(pitchf*(1+win(x,.263,1.)*.0043*np.sin(x*2*np.pi*(5.19+.073*np.sin(5.4*x)))+.012*breath))*2*np.pi/S
    snd=np.sin(ph)+.18*np.sin(2*ph+.37)+.092*np.sin(3*ph+.7)+.027*np.sin(4*ph+.25)
    snd+=band(len(x),804,5133)*(.043+.086*np.exp(-x*9.67))
    tone=win(x,0,.219)*win(x,d+.23,d-.25)*(.852+breath)
    for (u,j),(v,k) in zip(notes,notes[1:]):
        if abs(k-j)>.8:tone*=(1-.314*np.exp(-((x-v)/.046)**2))
    put(score,a,snd*tone,vol,p)
def bed(a,d,notes,v):
    x=q(d);e=win(x,0,min(1.81,d/3))*win(x,d,d-min(2.25,d/3))
    for j,m in enumerate(notes):
        f=pitch(m);g=v*(.74**j)
        for pan in (-.46,.46):
            vib=wind(len(x),1.93)*.00139
            ph=2*np.pi*np.cumsum(f*(1+pan*.0031+vib))/S+R.uniform(0,6)
            snd=np.sin(ph)+.37*np.sin(2*ph+.16)+.151*np.sin(3*ph)+.061*np.sin(4*ph)+.031*np.sin(7*ph)
            put(score,a,snd*e*(.98+.066*wind(len(x),2.47)),g,pan)
# D · Gong. Paired high and low courses, freely timed.
for data in [(1.64,7.4,[38,45,52,62],.036),(7.11,6.04,[35,42,50,57],.029),(10.05,7.82,[31,43,50,59],.034),(15.12,6.44,[33,45,52,62],.031),(19.26,5.63,[35,42,57,59],.033),(22.73,6.75,[31,43,50,57],.036),(27.05,6.16,[33,45,52,59],.031),(31.31,7.07,[35,42,50,57],.026),(36.56,4.99,[38,45,50,62],.031)]:bed(*data)
resonance(.243,62,.029,-.12);resonance(3.261,50,.038,.28);resonance(21.76,74,.024,-.33);resonance(38.038,74,.047,-.17)
for a,m,g in [(.85,50,.017),(2.52,57,.019),(3.38,62,.016),(4.39,64,.013),(4.565,66,.017),(4.771,69,.019),(5.08,74,.029),(6.137,71,.016),(6.62,69,.022),(7.047,59,.027),(7.268,66,.015),(7.549,69,.019),(8.84,66,.023),(9.48,64,.014),(9.76,62,.023),(10.582,57,.014),(10.732,59,.017),(10.871,62,.019),(11.051,69,.029),(11.73,50,.018),(12.544,57,.017),(13.73,62,.023),(14.68,66,.018),(15.09,69,.019),(15.51,71,.024),(16.418,69,.017),(17.66,64,.022),(18.48,57,.023),(19.174,62,.018),(19.747,64,.016),(20.055,66,.023),(21.14,64,.019),(21.746,59,.027),(22.102,54,.017),(22.83,62,.016),(23.614,66,.026),(24.75,69,.015),(25.304,71,.019),(25.738,74,.022),(26.814,69,.019),(27.5,57,.033),(27.59,64,.013),(27.72,69,.016),(28.559,66,.019),(29.336,64,.025),(29.881,62,.016),(30.528,59,.025),(31.68,54,.016),(32.46,57,.018),(32.69,62,.022),(33.681,64,.017),(34.53,66,.019),(35.36,69,.020),(36.15,71,.018),(37.143,57,.012),(37.407,64,.012),(37.601,69,.011),(38.012,50,.029),(38.123,57,.014),(38.337,62,.023),(39.352,74,.016),(40.025,69,.011)]:
    string(a,m,g,(-.31 if m>61 else .157)+R.uniform(-.09,.09),1.94 if a in (2.52,8.84,14.68,20.055,28.559,32.69) else 0,'harmonic' if m>=71 else 'silk')
flute(6.063,[(0,68.5),(.2,69),(.743,69),(.86,71),(1.64,71),(1.74,69),(2.17,69),(2.31,66),(3.57,66),(3.76,65.75)],.031,.21)
flute(11.13,[(0,70.55),(.176,71),(.966,71),(1.08,74),(2.19,74),(2.31,76),(2.76,76),(2.83,74),(3.63,74),(3.74,71),(4.1,71),(4.32,69),(5.59,69)],.033,.23)
flute(17.9,[(0,65.68),(.16,66),(1.1,66),(1.24,64),(1.73,64),(1.84,62),(2.91,62)],.022,.18)
flute(22.04,[(0,68.86),(.29,69),(.9,69),(1.046,71),(2.33,71),(2.41,74),(3.3,74),(3.4,76),(4.21,76),(4.39,74),(5.017,74)],.033,.16)
flute(27.61,[(0,70.55),(.2,71),(.681,71),(.76,69),(1.31,69),(1.43,66),(2.421,66),(2.59,64),(3.62,64)],.025,.19)
flute(31.94,[(0,63.61),(.23,64),(.83,64),(.96,66),(1.68,66),(1.79,69),(2.85,69),(3.11,71),(3.72,71),(3.87,69),(4.71,69),(4.91,66),(5.37,66)],.024,.108)
for a,m,v in [(3.17,38,.091),(11.25,31,.061),(19.75,33,.049),(22.25,35,.046),(25.5,31,.095),(31.75,35,.049),(37.99,38,.078)]:
    x=q(1.84);ph=np.cumsum(pitch(m)*(1+1.41*np.exp(-x*35)))*2*np.pi/S
    put(fx,a,(np.sin(ph)+.225*np.sin(2.012*ph))*np.exp(-x*3.146)*win(x,0,.004),v)
score+=reverb(score)*.491
garden+=reverb(garden,1.37,.022,1.23)*.181
score*=win(t,41.39,39.69)[:,None]
garden*=win(t,42,41.66)[:,None]
mix=(garden*.91+score+fx*.8)*win(t,0,.08)[:,None]
mix=signal.sosfilt(signal.butter(2,32,btype='highpass',fs=S,output='sos'),mix,axis=0)
for name,v in [('水钟',score),('庭院',garden),('放映与转场',fx),('mix',mix)]:
    print(name,'pk',abs(v).max(),'rms',np.mean(v**2)**.5)
    if name=='mix':v=.926*np.tanh(2.67*v)
    wavfile.write('movie/'+name+'.wav',S,(np.clip(v,-1,1)*32767).astype('<i2'))
