#pragma once
// Ballistic water pass. Input is the opaque plate. The source meshes serve
// only as plumbing, so a disconnected bead can never lock to the camera.
namespace Fountain {
struct Pipe {
 Arc path; float R; int region,index;
 float T; V v,x,y;U id;
 Pipe(Arc a,float r,int g,int k):path(a),R(r),region(g),index(k){
    T=sqrtf(8*a.alt/9.81f);v=(a.q-a.p)/T+V(0,0,4.905f*T);
    x=norm(cross(v,V(0,0,1)));y=norm(cross(v,x));id=92761483u*(1+k)+g*1072369u;
 }
};
vector<Pipe>pipes;
void setup(){
 if(!pipes.empty())return;
 int n=0;
 for(auto &m:groups[0].parts){
   if(m.id!=20||!m.visible)continue;
   ++n;if(n>4)break;
   vector<U>end(m.nv);
   for(U j=0;j<m.nt;j++){
     auto&t=m.tri[j];U a=min(t.a,min(t.b,t.c));end[a]=max(end[a],max(t.a,max(t.b,t.c)));
   }
   int count=0;
   for(U j=0;j<m.nv;){
     U hi=j;
     for(U i=j;i<=hi;i++)hi=max(hi,end[i]);
     int size=hi-j+1;
     if(size==90||size==108||size==126){
       int rows=size/6;
       auto centroid=[&](int l){V c(0);for(int k=0;k<6;k++)c+=m.p[j+6*l+k];return c/6;};
       V p=centroid(0),q=centroid(rows-1);
       float x=floorf(rows*.5f)/(rows-1),h=(centroid(rows/2).z-mix(p.z,q.z,x))/(4*x*(1-x));
       float r=0;for(int i=0;i<rows;i++)r+=mag(m.p[j+6*i]-centroid(i));
       r/=rows;
       if(n==4){if(p.z>3&&q.z<2){p.z-=.036f;q.z=1.922f;}else if(p.z<2.4f){q.z=.374f;p.z-=.044f;}}
       pipes.emplace_back(Arc{p,q,h},r,n,count++);
     }
     j=hi+1;
   }
   fprintf(stderr,"Water zone %d, %d moving streams\n",n,count);
 }
 for(int i=0;i<12;i++)pipes.emplace_back(jets[i],.034f,5,i);
}
constexpr V Z(0,0,1);
struct Pass{
 Cam cam; vector<V>&out;vector<V>dry;vector<float>zbuf;
 bool hero,night,macro,close;float T,dx,dy,focal;
 Pass(Cam eye,vector<V>&buffer,float time,float shiftX=0,float shiftY=0):cam(eye),out(buffer),dry(buffer),zbuf(W*H,0),T(time),dx(shiftX),dy(shiftY){
   hero=code==3||code==10||code==11;night=code==11;macro=code==10;close=code==15;focal=W*cam.mm/36.f;
 }
 V project(V p){
    V u=cam.pt(p);return V(u.x*W-.5f+dx,u.y*W-.5f+dy,u.z);
 }
 bool front(int x,int y,float z,float eps){
    float &d=zbuf[x+W*y];if(d==0){
      V ray=norm(cam.dir((x+.5f-dx)/W,(y+.5f-dy)/W));Hit h;
      d=shoot(cam.c,ray,h)?dot(ray,cam.fw)*h.r.t:1.e5f;
    }
    return z<d+eps;
 }
 V at(int x,int y){return dry[clamp(x,0,W-1)+clamp(y,0,H-1)*W];}
 bool inside(V p,int m=12){return p.z>.49f&&p.x>=-m&&p.y>=-m&&p.x<W+m&&p.y<H+m;}
 V skyTint(U k){
   if(night)return rn(k)<.36f?V(1.062f,.771f,.504f):V(.661f,.792f,1.038f);
   if(macro)return V(1.20f,1.121f,1.041f);
   return mix(V(.822f,.942f,1.04f),V(1.201f,1.116f,.981f),rn(k));
 }
 // Finite shutter, independent circles of confusion and a tiny rim highlight.
 void mote(V p,V v,float r,float alpha,U k,float age,float shutter,bool big=false){
    V a=project(p);if(!inside(a)||alpha<.006f)return;
    V d=project(p+v*shutter)-a;
    float len=hypotf(d.x,d.y)+1e-6f;
    float u=d.x/len,w=d.y/len;
    if(len<1.e-4f){u=1;w=0;}
    float tail=min(len,macro?10.5f:close?8.f:night?5.5f:3.8f)*.5f;
    float blur=macro?min(7.6f,abs(1/a.z-1/4.836f)*61.5f):close?min(2.9f,abs(1/a.z-1/mag(cam.at-cam.c))*21.f):0;
    if(macro)tail/=1+.39f*blur;
    float size=focal*r/a.z;
    float rad=min(9.f,sqrtf(.303f+sq(size)+sq(blur*.79f)));
    float shimmer=.5f+.5f*sinf(age*(49+31*rn(k*383))+rn(k*81)*6.283f);
    float spec=rn(k+714);
    float shine=(.45f+.62f*shimmer)*(.25f+.87f*spec);
    if(big)shine*=1.13f;
    float power=alpha*sat((size+.055f)*1.9f/(.51f+rad+.188f*tail));
    if(power<.018f)return;
    V high=skyTint(k*913)*(.692f+.612f*shine);
    if(night)high*=.722f;
    bool dim=rn(k*7+3)<(night?.094f:.189f);
    V core=dim?V(.111f,.131f,.171f):high;
    int extent=ceilf(1.45f*rad+tail);
    for(int y=max(0,int(a.y)-extent);y<=min(H-1,int(a.y)+extent);y++)
      for(int x=max(0,int(a.x)-extent);x<=min(W-1,int(a.x)+extent);x++){
       float x0=x-a.x,y0=y-a.y,along=x0*u+y0*w,side=x0*w-y0*u;
       float b=(sq(max(0.f,abs(along)-tail))+sq(side))/sq(rad);
       if(b>2.07f||!front(x,y,a.z,macro?.012f:close?.017f:.058f))continue;
       float cov=expf(-1.86f*b);
       if(blur>1.13f)cov=mix(cov,.49f*smooth(1.331f,.52f,b)+.28f*expf(-23*sq(b-.836f)),sat(blur-1.13f));
       float h=power*cov;
       auto&pix=out[y*W+x];
       V c=core;
       if(size>1&&blur<1.f){
         float refl=sat(1.06f-b);
         V q=at(x-int(3*x0),y-int(3*y0));
         c=mix(core,q*(.571f+.53f*b),.5f*refl)+high*expf(-6.f*(sq(x0/rad-.43f)+sq(y0/rad+.37f)))*.7f;
       }
       pix=mix(pix,c,sat(h*(dim?.488f:shine)));
      }
 }
 // A pressure wave leaves each nozzle. Its time argument is the birth time
 // of the water seen partway along the free stream, rather than frame noise.
 V spot(const Pipe&s,float a,float seed){
    float b=T-a*s.T;
    float r=a*s.R;
    V wobble=(s.x*(.34f*sinf(seed+8.81f*b)+.115f*sinf(15.47f*b-seed))+
      s.y*(.26f*sinf(9.76f*b-seed)+.174f*sinf(21.8f*b+.83f*seed)))*r;
    float pulse=(.009f*sinf(5.65f*b+seed)+.0063f*sinf(2.77f*b-seed*.487f)+.0038f*sinf(13.46f*b+2*seed));
    return s.path.pos(a)+wobble+Z*(s.path.alt*4*a*(1-a)*pulse);
 }
 // Rasterise the translucent core as a perspective strip, with time-varying
 // refraction, a specular rim and narrow filaments convected through the jet.
 void ribbon(const Pipe&s,float scale){
   float seed=rn(s.id)*62.8318f;
   bool spire=s.region==4&&s.path.q.z>3,main=s.region==5;
   int N=clamp(int((s.T*mag(s.v))*scale*.32f),27,535);
   V a=project(spot(s,0,seed));
   for(int j=0;j<N;j++){
     float f=(j+1.f)/N;V b=project(spot(s,f,seed));
     V p=a;a=b;
     if(!inside(p,28)&&!inside(b,28))continue;
     V d=b-p;
     float len=sqrtf(d.x*d.x+d.y*d.y+1.e-9f);
     float ux=d.x/len,uy=d.y/len;
     float r=s.R*focal/p.z,cut=2.91f*r+1.21f;
     int x0=max(0,int(min(p.x,b.x)-cut)),x1=min(W-1,int(max(p.x,b.x)+cut));
     int y0=max(0,int(min(p.y,b.y)-cut)),y1=min(H-1,int(max(p.y,b.y)+cut));
     for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
        float xx=x-p.x,yy=y-p.y,w=xx*ux+yy*uy;
        if(w<0||w>=len)continue;
        float a=(j+w/len)/N,l=(a*s.T-T);
        float side=yy*ux-xx*uy;
        float beam=(.965f-.325f*a)*(1+.172f*sinf(57*l+seed)+.109f*sinf(93*l-seed));
        beam*=min(1.398f,sqrtf(mag(s.v)/max(.56f,mag(s.v-Z*(9.81f*a*s.T)))));
        float rough=noise(l*46+seed,side*2.72f+.17f*T);
        float q=max(.16f,r*beam*(.752f+.453f*rough));
        float edge=sat(.67f+q-abs(side));if(edge<=0)continue;
        float z=p.z+d.z*w/len;if(!front(x,y,z,.03f))continue;
        float t=side/q;
        float wrap=noise(l*17.f+seed,t*9.2f+1.05f*sinf(35*l));
        float broken=noise(63*l+1.5f*wrap,t*13.f+seed);
        float gl=noise(36*l-seed,t*6+rough*2.78f);
        float rim=sq(sat(abs(t)));
        float hot=sq(sat((gl*.65f+.29f*wrap+.461f*rough-.583f)*1.7f));
        float angle=t*1.47f+rough*1.76f-1.04f;
        float bend=(2.23f+q*1.14f)*sinf(2.44f*angle+wrap);
        V bg=at(x-roundf(uy*bend+4.13f*(broken-.5f)),y+roundf(ux*bend+3.4f*(wrap-.5f)));
        V reflected=V(.596f,.667f,.719f)*(.228f+.763f*wrap+.46f*rough);
        if(close)reflected*=V(.985f,.986f,.967f);
        float refl=.184f+.51f*rim+.35f*rough;
        V c=mix(bg*(.584f+.718f*broken),reflected,sat(refl));
        c+=V(.97f,.94f,.905f)*(.797f*hot+.38f*powf(sat(1.37f*broken-.235f),9));
        if(spire)c*=V(.952f,.967f,.99f);
        float alpha=edge*sat(r*1.84f)*(.805f+.136f*wrap);
        alpha*=1.f-(main?.67f:.46f)*smooth(.42f,1,a)*smooth(.742f,.16f,broken);
        if(spire)alpha*=1.f-.51f*smooth(.295f,.51f,a);
        V &dst=out[x+W*y];dst=mix(dst,c,sat(alpha));
     }
   }
 }
 // Real ballistic droplets from lip to impact and across the fine outer spray.
 void stream(const Pipe&s,float scale){
    bool main=s.region==5,spire=s.region==4&&s.path.q.z>3;
    float seed=rn(s.id)*62.8318f;
    int count=main?(macro?2430:night?760:hero?483:300):close?(spire?1160:316):s.region==4?42:s.region==1?11:18;
    for(int j=0;j<count;j++){
       U k=s.id+j*977131u;
       float a=frac(rn(k+61)+T/s.T);float dt=a*s.T;
       if(macro&&a>.49f)continue;
       float emit=T-dt;
       k+=U(int(floorf(emit*4.21f+rn(k)*13.17f)))*483791u;
       float angle=rn(k+15)*6.283f;
       V N=s.x*cosf(angle)+s.y*sinf(angle);
       float focus=rn(k+3491);
       float asym=rn(k+36);
       float spring=(.023f+sq(sq(asym))*(main?(macro?1.19f:.498f):spire?.393f:.256f));
       float offset=s.R*(.735f+.46f*rn(k+57));
       V dir=s.v+N*spring;
       V p=spot(s,a,seed)+N*(offset+dt*spring)-Z*(dt*spring*.133f);
       V v=dir-Z*(9.81f*dt);
       if(p.z<s.path.q.z-.01f)continue;
       float size=macro?.00058f+.00289f*sq(focus):main?.00184f+.0093f*sq(focus):.0017f+.0078f*sq(focus);
       float bright=macro?.817f:hero?(night?.623f:.941f):.877f;
       if(close&&spire){size*=1.22f;bright*=1.22f;}
       if(!close&&!hero)size*=1.24f;
       mote(p,v,size,bright*smooth(0,.019f,a),k,dt,macro?.00122f:close?.0056f:.0082f);
    }
 }
 // Clustered impacts. All fragments in a clump share an impact time. Ejection
 // speed, direction and size change at each new birth, not during the flight.
 void rebound(V origin,U key,int count,float size,float span,float speed,float speed2,float alpha,int fragments=3){
   if(!inside(project(origin),int(28+focal*1.5f/max(.7f,project(origin).z))))return;
   float period=speed2/4.905f+.094f;
   for(int j=0;j<count;j++){
     U k=key+732517u*(j+1);
     float t=T+rn(k)*period;
     int tick=int(floorf(t/period));float dt=t-tick*period;
     k+=tick*471893u;
     float strength=.56f+.44f*noise(6.7f*(T-dt),rn(key)*188.6f);
     float vz=mix(speed,speed2,rn(k+7))*strength;
     float angle=rn(k+810)*2*PI;
     float az=rn(k+93)*6.283f;
     V center=origin+V(cosf(az),sinf(az),0)*span*sqrtf(rn(k+27));
     float sp=(.207f+rn(k+2)*.675f)*speed2*.533f;
     float body=rn(k+442);
     int n=1+int(rn(k+46)*fragments);
     if(dt>vz*.25f+.06f)continue;
     for(int i=0;i<n;i++){
        U h=k+58181*i;float b=dt-i*.0043f;if(b<0)continue;
        float phi=angle+(rn(h+957)-.5f)*.344f;
        V v0=V(cosf(phi)*sp,sinf(phi)*sp,vz)*(1.f+.22f*(rn(h+14)-.5f)-.034f*i);
        V v=v0-Z*(9.81f*b);
        V p=center+v0*b-Z*(4.905f*b*b);
        if(p.z<origin.z)continue;
        float radius=size*(.244f+.32f*rn(h+21)+.602f*sq(body))/(1+.29f*i);
        float a=alpha*smooth(0.f,.032f,p.z-origin.z)*(.573f+.521f*rn(h+3));
        mote(p,v,radius,a,h,b,(close?.0083f:night?.0078f:.011f),true);
     }
   }
 }
 void ring(V center,U key,float maxR,float amp){
   if(!inside(project(center),124))return;
   for(int n=0;n<4;n++){
     float t=frac(T*.871f+rn(key)+n*.25f);
     float r=.013f+maxR*t;
     V p=center+V(.055f*cosf(n*1.7f+rn(key)),.052f*sinf(n*1.4f+rn(key)),0);
     int N=clamp(int(5.4f*r*focal/project(center).z),12,485);
     for(int j=0;j<N;j++){
       float phi=6.2831853f*j/N;
       V d(cosf(phi),sinf(phi),0);
       float a=noise(d.x*7+rn(key)*31,d.y*7+T*3);
       V b=project(p+d*(r+.015f*(a-.5f)));
       if(!inside(b,-3))continue;
       int x=b.x,y=b.y;
       if(!front(x,y,b.z,.063f))continue;
       float f=amp*(1-t)*sq(max(.0f,1.92f*a-.672f));
       for(int l=0;l<2;l++){
         int k=x+W*(y+l);
         out[k]=mix(out[k],l?V(.065,.104,.125):V(.743,.813,.84),sat(f*(l?.62f:1.f)));
       }
     }
   }
 }
 void leaks(const Pipe&s){
   // Gravity takes the slower pearls from the lower edge of the muzzle.
   V p=s.path.p;V h=norm(V(s.v.x,s.v.y,0)),side=norm(cross(h,Z));
   for(int i=0;i<87;i++){
      U k=s.id+i*17291u;
      float t=frac(T*2.21f+rn(k))*.45249f;
      if(t>.374f)continue;
      k+=int(floorf(T*2.21f+rn(k)))*346127u;
      float a=rn(k+41);
      V v=h*(.023f+.608f*sq(a))+side*((rn(k+13)-.5f)*.413f)-Z*(.026f+.34f*rn(k+32));
      V center=p-Z*.042f+side*(rn(k+61)-.5f)*.062f;
      V pos=center+v*t-Z*(4.905f*t*t);
      if(pos.z<1.731f)continue;
      mote(pos,v-Z*(9.81f*t),.00098f+.00321f*sq(rn(k+813)),.937f*smooth(1.747f,1.939f,pos.z),k,t,.00366f,true);
   }
 }
 void render(){
   setup();
   vector<pair<float,int>>order;
   for(int i=0;i<(int)pipes.size();i++){
      auto&s=pipes[i];
      if((macro&&s.region!=5)||(hero&&s.region==4)||(close&&s.region!=4))continue;
      if(macro&&(s.index%2||s.index==10))continue;
      if(close&&s.path.p.x>0)continue;
      V p=project(s.path.pos(.5f));
      if(!inside(p,100)&&!inside(project(s.path.p),100)&&!inside(project(s.path.q),100))continue;
      order.push_back({-p.z,i});
   }
   sort(order.begin(),order.end());
   for(auto&a:order){
     const Pipe &s=pipes[a.second];float scale=focal/max(.33f,-a.first);
     bool main=s.region==5;
     if(!hero)ribbon(s,scale);
     if(macro){leaks(s);stream(s,scale);continue;}
     if(s.region==4){
       bool spire=s.path.q.z>3;
       if(spire){
          V apex=s.path.pos(.502f)-Z*.090f;
          rebound(apex,s.id,close?213:50,.0106f,.063f,.71f,2.38f,1.1f,3);
       }else{
          V p=s.path.q;p.z=p.z>1?1.946f:.383f;
          ring(p,s.id,p.z>1?.381f:.772f,.64f);
          rebound(p,s.id,close?149:40,.0105f,.055f,.69f,1.71f,1.235f);
          rebound(p,s.id*31,close?34:14,.0062f,.047f,1.46f,2.388f,1.09f);
       }
     }
     if(main){
        V p=s.path.q;
        if(!hero)ring(p,s.id,.61f,.48f);
        rebound(p,s.id,hero?260:69,night?.0157f:.0142f,.153f,1.58f,4.32f,night?1.086f:1.162f,4);
        rebound(p,s.id+76832,hero?111:46,.012f,.202f,.54f,2.36f,1.21f);
     }else if(s.region==3||s.region==2){
        V p=s.path.q;
        if(p.z<1.f)p.z=.362f;
        rebound(p,s.id,hero?(s.region==3?17:9):6,.0091f,.04f,.37f,1.87f,night?.642f:.919f);
     }else if(s.region==1)rebound(s.path.q,s.id,8,.012f,.062f,.48f,1.42f,.69f);
     stream(s,scale);
   }
 }
};
}
