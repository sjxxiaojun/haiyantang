#include "geo.h"
bool oldGlass=getenv("ROUGH");
V sun,sunCol,hemi,ground,zenith,horizon;float sunset,morning,amber;
void settime(int index){
 ticks=index;clock24=.4f*index;timeS=index/60.f;code=codes[index];
 frameNo=int(clock24+.0001f);float f=key[index];
 float u=f/1008.f;morning=1-smooth(.0,.329,u);sunset=smooth(.422,.894,u);amber=morning*.80f+sunset;
 float a=-.72f,alt=.39f;
 if(code==3){a=-.967f;alt=.21f;amber=.8f;}
 if(code==4){a=.497f;alt=.542f;amber=.48f;}
 if(code==7){a=.765f;alt=.446f;amber=.301f;}
 if(code==8){a=2.28f;alt=.672f;amber=.28f;}
 if(code==12){a=-1.21f;alt=.222f;amber=.484f;}
 if(code==13){a=-.652f;alt=.431f;amber=.46f;}
 if(code==14){a=2.389f;alt=.493f;amber=.45f;}
 if(code==15){a=3.84f;alt=.51f;amber=.65f;}
 if(code==16){float t=(f-612)/299.f;a=-.85f-1.179f*t;alt=.652f-.457f*t;amber=.429f+.571f*t;}
 sun=norm({cosf(a),sinf(a),tanf(alt)});
 sunCol=mix(V(1.55f,1.392f,1.15f),V(1.755f,1.155f,.720f),amber);
 hemi=mix(V(.357f,.455f,.604f),V(.351f,.398f,.509f),amber);
 ground=mix(V(.334f,.258f,.191f),V(.32f,.243f,.19f),amber);
 zenith=mix(V(.035f,.144f,.365f),V(.133f,.233f,.523f),amber);
 horizon=mix(V(1.528f,1.965f,2.52f),V(2.71f,1.926f,1.56f),amber);
}
V sky(V d,bool full){
 float t=max(.0f,d.z);V b=mix(zenith,horizon,1/(1+9.3f*t+20.f*t*t));
 float p=sat(dot(d,sun));float L=1.0f/(1.021f-p);
 b+=sunCol*(.025f*L+.0000015f*L*L*L);
 if(full&&d.z>0){
    float x=2.2f*d.x/(t+.07f)+timeS*.017f,y=2.1f*d.y/(t+.076f);
    float w=.53f,acc=0;
    for(int j=0;j<7;j++){acc+=w*noise(x,y);w*=.54f;float r=x*1.82f-y*.889f;y=1.82f*y+.889f*x;x=r;}
    float z=smooth(.53f,.79f,acc)*.88f;
    b=mix(b,V(2.21f,2.31f,2.43f)+sunCol*(.27f+.018f*L),z);
 }
 return b;
}
float aoAt(Mesh&m,const Hit&h){
 Tri tr=m.tri[h.prim];return m.ao[tr.a]*(1-h.u-h.v)+m.ao[tr.b]*h.u+m.ao[tr.c]*h.v;
}
V foliage(Mesh&m,Hit&h,V n,V p,float ao,bool direct){
 const float e=rn(h.prim/2+312*h.inst[0]),d=.75f*abs(dot(n,sun))+.25f;
 V a=m.color*V(.876f,1.06f,.83f);
 if(m.id==28&&h.inst[0]!=~0u){
  float t=rn(h.inst[0]*47);a=mix(V(.008f,.019f,.004f),V(.168f,.219f,.024f),sat(-.04f+.116f*e+.232f*t+.079f*(m.sm[h.prim]-2)));
  if(inst[h.inst[0]].key<=2)a*=V(.42f,.62f,.9f);else a*=V(.766f,.853f,.94f);
 }
 float k=(.41f+.68f*ao)*(.75f+.37f*e);
 float vis=direct&&!blocked(p+sun*.005f,sun)?1:0;
 return a*(hemi*(k*(.30f+.614f*ao))+sunCol*(vis*(.28f+.87f*d)))+V(.037f,.045f,.017f)*(vis*e*e);
}
V gloss(V o,V d){
 Hit h;
 if(!shoot(o,d,h,155.f,2))return sky(d,true);
 Mesh&m=mesh(h);V n=normal(h,m),p=o+d*h.r.t;float ao=aoAt(m,h);
 if(m.id==28)return foliage(m,h,n,p,ao,true)*1.27f;
 float illum=sat(dot(n,sun));if(illum>0&&blocked(p+n*.0024f,sun))illum=0;
 return m.color*((hemi*(.5f+.39f*n.z)+ground*.45f)*(.34f+.66f*ao)+sunCol*(illum*.719f));
}
// A ray stays straight across all 20 lights and the arch. Treat the front
// and back air/glass interfaces as a thin dielectric with secondary reflection.
V glazing(V p,V n,V d,U seed){
    V gn=abs(n.z)>.93f?V(0,0,copysignf(1,n.z)):abs(n.y)>abs(n.x)?V(0,copysignf(1,n.y),0):V(copysignf(1,n.x),0,0);
    float nv=sat(-dot(d,gn));
    V r=d+gn*(2.f*nv);
    V origin=p+gn*.0014f;
    float c1=sqrtf(1-(1-nv*nv)/2.30129f);
    float F=.5f*(sq((nv-1.517f*c1)/(nv+1.517f*c1))+sq((1.517f*nv-c1)/(1.517f*nv+c1)));
    float rho=2*F/(1+F);
    V s=gloss(origin,r);
    if(r.z>.016f)s*=V(.781f,.958f,1.149f);
    s+=V(.08f,.113f,.162f)*sat((r.z+.19f)*3.14f);
    float hot=sat(dot(r,sun));
    if(hot>.983f&&!blocked(origin,r))s+=sunCol*(18.f*expf((hot-1.f)*981.f)+692.f*expf((hot-1.f)*49786.f));
    float z=abs(gn.x)>.5f?p.y:p.x;
    float interior=.73f+.27f*noise(z*2.17f,p.z*.73f);
    V through=V(.015f,.021f,.026f)*interior;
    float H=p.z+2.7f*d.z/max(.13f,nv);
    float X=abs(gn.x)>.5f?p.y+2.7f*d.y/max(.13f,nv):p.x+2.7f*d.x/max(.13f,nv);
    float beam=smooth(.342f,.481f,abs(frac(X*.71f)-.5f));
    float high=smooth(.447f,.486f,abs(frac(.735f*H-.34f)-.5f));
    float curtain=.042f+.55f*powf(.51f+.47f*sinf(X*11+.294f*cosf(.611f*H)),4);
    through+=(code==16?V(.111f,.055f,.021f):V(.129f,.060f,.021f))*curtain*(.88f-.7f*max(beam,high))*smooth(4.2f,6.3f,H);
    s*=V(1.053f,1.044f,1.051f);
    return through*(1.f-rho)+s*V(.872f,.985f,1.039f)*(rho*3.44f+.015f);
}
V material(Hit&h,V d,U seed){
 Mesh&m=mesh(h);U id=m.id;V n=normal(h,m);V p=h.r.p+d*h.r.t;
 float ao=aoAt(m,h);
 if(id==28)return foliage(m,h,n,p,ao,true);
 if(id==26&&h.r.t>81.f){
   float fs=noise(p.x*.54f,p.y*.62f)*.55f+noise(p.x*.161f,p.y*.161f)*.85f+noise(p.x*2.6f,p.y*2.6f)*.21f;
   return V(.066f,.086f,.029f)*sq(fs);
 }
 if(id==32)return mix(m.color,horizon,.621f);
 float x=p.x+.34f*p.y+.56f*p.z,y=p.z-.739f*p.y+.22f*p.x;
 if(id==19){
    float r=code==15?sqrtf(sq(p.x+14.034f)+sq(p.y-32.76f)):sqrtf(sq(p.x)+sq(p.y+14.87f));
    float u=1.3f*timeS+.67f;
    float a=noise(x*5.7f+u,y*6.9f-u*.16f),b=noise(x*11.3f,y*13.6f+u*2.44f);
    float peak=.074f*cosf(17*r-u*7.f)/(1+sq(.52f*r));
    n=norm(V(.126f*(a-.5f)+peak*p.x,.204f*(b-.5f)+.047f*sinf(y*32+2*u)+peak*(p.y+14.87f),1));
    if(code==15){
       float X=p.x+14.034f,Y=p.y-32.76f;
       float r1=hypotf(X,Y)+1e-4f;
       float dw=.041f*cosf(29.f*r1-11.3f*timeS+1.27f*a);
       V slope=V(.067f*(a-.5f)+X*dw/r1,.096f*(b-.5f)+.015f*sinf(x*59+2.78f*u)+Y*dw/r1,1);
       for(int j=0;j<12;j++){
           float phi=PI*j/6;
           bool up=p.z>1.25f;
           float dx=X-cosf(phi)*(up?1.331f:2.589f),dy=Y-sinf(phi)*(up?1.331f:2.749f);
           float r2=dx*dx+dy*dy;if(r2>1.39f)continue;
           float dr=sqrtf(r2+.00001f);
           float strength=(.13f+.097f*cosf(j+1.57f*timeS)) *cosf(43*dr-20*timeS+2.03f*j+.56f*a)/(1+6.5f*r2);
           slope+=V(dx,dy,0)*(strength/dr);
       }
       n=norm(slope);
    }
    float g=sat(-dot(d,n));V ref=d+n*(2*g);
    V c=gloss(p+V(0,0,.024f),ref);
    float fres=code==15?.097f+.76f*fifth(1-g):.025f+.49f*fifth(1-g);
    V water=(V(.072f,.155f,.14f)*(.61f+.63f*a+.26f*b))*(blocked(p+V(0,0,.014f),sun)?.62f:1.05f);
    return mix(water,c,min(.56f,fres))+sunCol*(39*powf(sat(dot(ref,sun)),1450));
 }
 if(id==20||id==21){
    float u=(noise(x*31.f+timeS*6.57f,y*47.f-timeS*12.f)+rn(seed)*.54f);
    V s=gloss(p+d*.006f,norm(d+n*(.035f+.084f*u)));
    if(code==15){
        float r=sqrtf(sq(p.x+14.034f)+sq(p.y-32.76f));
        float drift=r<.25f?p.z-2.94f*timeS:p.z+2.92f*timeS;
        float fine=noise(r*34.26f+timeS*2.1f,drift*7.9f);
        float q=sat(-dot(n,d));
        V refl=gloss(p+n*.009f,norm(d+n*(2*q)+V(fine-.5f,u-.69f,.044f)*.178f));
        float spec=sq(sat(u*.65f+.63f*fine-.184f));
        return mix(s*.772f,refl,.237f+.57f*fifth(1-q))+V(.526f,.579f,.626f)*(.37f*spec+.039f)+sunCol*(powf(spec,8)*1.88f);
    }
    float q=1-sat(-dot(n,d));
    V hi=hemi*.76f+sunCol*.354f;
    return mix(s,hi,(id==21?.38f:.13f)+.238f*u+.258f*q)+sunCol*(powf(sat(u-.272f),8)*1.76f+.24f*fifth(q));
 }
 if(id==14){
    if(!oldGlass)return glazing(p,n,d,seed);

    V gn=norm(n+V(noise(4.8*x,5*y)-.5f,noise(5*x,3.7*y)-.5f,noise(3.1*x,4*y)-.5f)*.033f);
    float g=sat(-dot(d,gn));
    V ref=d+gn*(2*g);V c=gloss(p+gn*.018f,ref);
    float fres=.155f+.76f*fifth(1-g);
    return V(.006f,.0085f,.01f)+V(.88f,.96f,1.026f)*c*fres+sunCol*(18.f*powf(sat(dot(ref,sun)),1300));
 }
 bool gild=id==7||id==13,metal=id==8||id==22||id==23,glaze=id==11||id==12||id==16;
 float nv=sat(-dot(n,d));float nl=sat(dot(n,sun));
 V al=m.color;
 float broad=noise(x*2.1f,y*2.1f),grain=noise(x*39.f,y*39.f);
 float strength=(id==1||id==2||id==15||id==5)?.879f:1.01f;
 if(id==1||id==2||id==15)al*=V(.959f,.989f,1.055f);
 if(id==15)strength=.91f;
 if(id==16)al*=V(.713f,.876f,.974f);
 if(gild)al*=V(.846f,.669f,.457f);
 if(id==10)al*=V(.765f,.81f,.69f);
 if(h.r.t<23.f){
    float aged=noise(x*4+.61f*grain,y*4-.23f*broad);
    float patina=noise(x*89.13f,y*94.28f);
    float wrinkle=noise(x*8.1f,y*12.5f)*.33f+noise(x*22.51f,y*23.07f)*.274f+.243f*grain+.18f*patina;
    if(gild||glaze||id==10){
       al*=.682f+.48f*aged+.189f*grain;
       if(gild)al*=V(1.f,.8f+.32f*patina,.6f+.71f*aged);
    }else if(id<=5){
       al*=V(1.0f,.963f+.072f*aged,.922f+.164f*aged)*(.734f+.487f*wrinkle);
       al*=1.f-.421f*smooth(.686f,.884f,wrinkle);
    }
    n=norm(n+V(.85f*grain-.425f,patina-.50f,wrinkle-.511f)*((glaze||gild)?.041f:.128f));
    nl=sat(dot(n,sun));nv=sat(-dot(n,d));
 }
 if(id==22||id==8)al*=V(.66f,.603f,.587f);
 al*=strength*(.753f+.353f*broad+.202f*(grain-.5f)+.079f*noise(x*9.f,y*9.f));
 V geoN=norm(h.n);if(h.inst[0]!=~0u)geoN=inst[h.inst[0]].rot(geoN);
 if(dot(geoN,d)>0)geoN=-geoN;
 V start=p+geoN*.00183f;
 float u=rn(seed),v=rn(seed*13+37);
 V shadowD=sun+V(u-.5f,v-.5f,rn(seed*67)-.5f)*(.014f+.033f*amber);
 float oc=nl>.0002f&&!blocked(start,shadowD)?1.f:0.f;
 float g=sat(.56f+.495f*n.z);
 float env=(.274f+.912f*ao);
 if(id==15||id==5||id==2||id==1){
    V ray=norm(n+V(u-.5f,v-.5f,rn(seed*39)-.5f)*2.0f);if(dot(ray,geoN)<0)ray=ray-geoN*(2.f*dot(ray,geoN));
    float detail=blocked(start,ray,.57f+rn(seed*71)*1.75f)?.709f:1.09f;
    env=(id==15?(.809f+.21f*ao):env)*detail;
 }
 V ambient=mix(ground,hemi,g)*env;
 if(code==7)ambient+=V(.137f,.132f,.102f)*(.24f+.76f*ao);
 if(code==16||code==8)ambient+=V(.128f,.113f,.106f)*(.26f+.74f*ao);
 V refl=V(.0f);V hv=norm(sun-d);float sp=sat(dot(n,hv));
 if(gild||metal||glaze||id==10||id==17||id==24){
    float f=glaze?.038f:gild?.19f:metal?.51f:.055f;
    float rough=glaze?.197f:gild?.22f:metal?.269f:.286f;
    float a=sq(sq(rough+.065f*grain)),div=(1-sp*sp)+sp*sp*a;
    float ggx=min(14.f,a/(.002f*a+4.8f*div*div*(nv+.145f)));
    V mirror=d+n*(2*nv);
    V spec=metal?V(.42f,.24f,.132f):gild?V(.996f,.656f,.296f):V(1.f);
    float fres=f+(1-f)*fifth(1-nv);
    V reflection=mix(ground,sky(mirror,false),smooth(-.08f,.78f,mirror.z))*(.18f+.72f*ao);
    refl=spec*((reflection*(fres*(glaze?.661f:.621f)))+sunCol*(oc*ggx*min(.94f,nl*6.f)*f));
    if(metal)al*=.42f;
    if(gild)al*=.82f;
    if(h.r.t<25&&(glaze||gild||id==10)){
      V envcol=gloss(start+geoN*.003f,mirror);float sparkle=sat(dot(mirror,sun));
      float coat=gild?.183f:glaze?.081f:.013f;
      V tint=gild?V(1,.719f,.326f):V(.971f,.991f,1.f);
      refl=refl*(id==10?.21f:.55f)+tint*(envcol*(coat+.31f*fifth(1-nv)) +sunCol*(oc*(id==10?.021f:5.1f)*powf(sparkle,560)));
    }
 }else refl=sunCol*(oc*.024f*powf(sp,21));
 return al*(ambient+sunCol*(oc*nl*(.934f+.066f*ao)))+refl;
}
V film(V c){
 // Shoulder compression with preserved white highlights.
 c*=1.048f;
 auto curve=[](float f){float a=max(f,0.f);return sqrtf(sat((a*(1.54f*a+.245f))/(a*(1.434f*a+1.046f)+.643f)));};
 V t={curve(c.x),curve(c.y),curve(c.z)};
 V out=mix(t,V(yval(t)),.129f);
 return out*V(.998f,.978f,.965f)+V(.008f,.0105f,.017f);
}
struct Sample{V c;float z;};
Sample sampleRay(Cam&cam,float u,float v,U seed){
 V d=norm(cam.dir(u,v));Hit h;float z=420;
 V c;
 V origin=cam.c;
 if(code>=12&&code<=15){
    // finite pupil, metered at the aiming plane
    float rho=sqrtf(rn(seed+5103))*(code==12?.012f:code==15?.035f:.023f);
    float a=rn(seed+6353)*6.2831853f;
    V focus=cam.c+d*(mag(cam.at-cam.c)/dot(cam.fw,d));
    origin=cam.c+(cam.rt*cosf(a)+cam.dn*sinf(a))*rho;
    d=norm(focus-origin);
 }
 if(shoot(origin,d,h)){
    c=material(h,d,seed);z=dot(cam.fw,d)*h.r.t;
    float fog=sat(.000169f*h.r.t+.00000068f*sq(h.r.t));fog*=.757f+.54f*amber;
    V air=mix(V(.644f,.764f,.971f),V(1.f,.654f,.456f),amber);
    fog=mix(fog,.52f,smooth(107,206,h.r.t));
    c=mix(c,air,fog);
 }else c=sky(d,true);
 float sunsep=1.018f-dot(d,sun);
 c+=sunCol*((.00051f+.0013f*amber)/sunsep);
 if(code==12&&frameNo<336){
    V r=V(d.x,-d.y,d.z);float z=max(0.f,1-dot(sun,r));
    c+=V(1.f,.73f,.48f)*(.073f*expf(-z*42.f)+.223f*expf(-z*390.f))*smooth(334,308,clock24);
 }
 if(code==16){float a=smooth(638,771,clock24)*smooth(872,782,clock24);c*=1.f+.43f*a;}
 
 float vig=1.f-.64f*sq(u-.5f)-.958f*sq(v-.25f);
 return {film(c*vig),z};
}
void aoRead(){
 FILE*f=fopen("cache/ao.bin","rb");
 for(auto &g:groups)for(auto&m:g.parts){m.ao=new float[m.nv];if(fread(m.ao,4,m.nv,f)!=m.nv)abort();}
 fclose(f);
}
