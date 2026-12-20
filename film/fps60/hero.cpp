// Cycles camera-lightfield key views, reprojected from dense, material-aware
// 3D ray intersections. All times are in seconds. +Z is up, 1 unit = 1 m.
#include "day.h"
#include "spray.h"
constexpr int sw=2304,sh=1152,sz=sw*sh;
struct Light{V p,n;int id;};
struct Stream{float dx,dy,t,weight,across;int idx;};
struct Splat{V rgb;float z,w;};
vector<Light>pr;
vector<Stream>flow;
vector<V>base,lit,img,aux;vector<Splat> screen;
vector<RGB>dst;
Cam eye,refcam;
bool night,macro;float local;
V look(const vector<V>&src,float x,float y,int w=sw,int h=sh){
 x=clamp(x,.0f,w-1.001f);y=clamp(y,.0f,h-1.001f);
 int ix=int(x),iy=int(y),i=iy*w+ix;
 return mix(mix(src[i],src[i+1],x-ix),mix(src[i+w],src[i+w+1],x-ix),y-iy);
}
vector<unsigned char> mist,zone;
vector<float> envelope;
// A hole in the negative left by a removed droplet is repaired from nearby
// dry samples at a matching scale. A wet ray is replaced by the ray behind it.
void wash(){
 vector<B>mask(sz,0);
 for(int y=0;y<sh;y++)for(int x=0;x<sw;x++){
    int i=y*sw+x;if(!mist[i])continue;
    int r=macro?(pr[i].p.y<-11.45f?13:pr[i].p.y<-10.3f?4:8):2;
    if(macro&&flow[i].weight>.53f)r=2;
    for(int Y=max(0,y-r);Y<=min(sh-1,y+r);Y++)
      for(int X=max(0,x-r);X<=min(sw-1,x+r);X++){
         int j=X+Y*sw;
         if(sq(X-x)+sq(Y-y)>sq(r)+.2f||(!mist[j]&&flow[j].weight>.85f))continue;
         if(!mist[j]&&macro&&r>3&&yval(base[j])<.64f&&abs(X-x)+abs(Y-y)>r*.84f)continue;
         mask[j]=1;
      }
 }
 vector<int>holes;holes.reserve(147000);
 for(int i=0;i<sz;i++)if(mask[i]){
    holes.push_back(i);
    if(mist[i]){
       int x=i%sw,y=i/sw;
       V d=norm(refcam.dir((x+.5f)/sw,(y+.5f)/sw));Hit h;
       if(shoot(refcam.c,d,h)){
         Mesh&m=mesh(h);pr[i]={refcam.c+d*h.r.t,normal(h,m),int(m.id)};
       }
    }
 }
 vector<V> fill(holes.size());
 for(int k=0;k<48;k++){
   int n=0;
   for(int i:holes){
      V c(0);float w=0;int x=i%sw,y=i/sw;
      for(int r=-1;r<=1;r++)for(int t=-1;t<=1;t++){
         if(x+t<0||x+t>=sw||y+r<0||y+r>=sh)continue;
         int j=i+t+sw*r;if(mask[j])continue;
         float a=r*t?.69f:1;c+=base[j]*a;w+=a;
      }
      if(w>0)fill[n]=c/w;else fill[n]=V(-1);
      n++;
   }
   n=0;
   for(int j=0;j<(int)holes.size();j++){
      int i=holes[j];if(fill[j].x<0){holes[n++]=i;continue;}
      base[i]=fill[j];mask[i]=0;
   }
   holes.resize(n);if(n==0)break;
 }
 // Remove high-frequency residuals of the stationary crown in the source
 // exposure. Retain the pool colour and the moving lamp reflection under it.
 if(!macro){
    V p=refcam.pt(V(0,-14.873f,1.258f))*sw;float unit=sw*refcam.mm/(36*(p.z/sw));
    vector<V> copy(base);
    for(int y=0;y<sh;y++)for(int x=0;x<sw;x++){
       float X=(x-p.x)/unit,Y=(p.y-y)/unit;
       float a=smooth(1.64f,1.24f,abs(X))*smooth(1.23f,.66f,Y)*smooth(-.024f,.092f,Y);
       if(a<.001f)continue;
       int i=x+sw*y;envelope[i]=a;
       V bg(0);int n=0;
       for(int y1=-12;y1<=12;y1+=3)for(int x1=-12;x1<=12;x1+=3){
          int j=i+y1*sw+x1;float l=yval(copy[j]);
          bg+=copy[j]*min(1.f,(night?.20f:.746f)/max(.01f,l));n++;
       }
       base[i]=mix(copy[i],bg/n*(night?.765f:.89f),a*.984f);
    }
 }
}
void analyse(){
 night=code==11;macro=code==10;refcam=srcams[code];
 mist.assign(sz,0);zone.assign(sz,0);envelope.assign(sz,0);pr.resize(sz);flow.assign(sz,{});base.resize(sz);lit.resize(sz);
 char name[60];sprintf(name,"cache/%02d.rgb",code);
 FILE*f=fopen(name,"rb");if(!f)abort();
 vector<RGB>orig(sz);if(fread(orig.data(),3,sz,f)!=sz)abort();fclose(f);
 vector<vector<B>>bead(groups[0].parts.size());
 for(int q=0;q<(int)bead.size();q++){
   auto&m=groups[0].parts[q];if(m.id!=20&&m.id!=21)continue;
   vector<U>end(m.nv);bead[q].assign(m.nv,0);
   for(U j=0;j<m.nt;j++){
     auto&t=m.tri[j];U a=min(t.a,min(t.b,t.c));end[a]=max(end[a],max(t.a,max(t.b,t.c)));
   }
   for(U j=0;j<m.nv;){
     U hi=j;for(U i=j;i<=hi;i++)hi=max(hi,end[i]);
     if(hi-j+1<=40)fill(bead[q].begin()+j,bead[q].begin()+hi+1,1);
     j=hi+1;
   }
 }
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<sh;y++)for(int x=0;x<sw;x++){
   int i=y*sw+x;auto&k=orig[i];base[i]=V(k.r,k.g,k.b)/255.f;
   V d=norm(refcam.dir((x+.5f)/sw,(y+.5f)/sw));Hit h;
   if(shoot(refcam.c,d,h,1500.f,5)){
     Mesh&m=mesh(h);
     if(m.id==20||m.id==21){
       int part=0;for(auto&piece:groups[0].parts){if(piece.id!=20||!piece.visible)continue;part++;if(&piece>=&m)break;}
       zone[i]=min(5,part);
       auto tri=m.tri[h.prim];

       // Each loose bead is very small. Determine actual connected component
       // below, independent of the depth of field of the painted-through ray.
       mist[i]=(m.id==21 || m.nv==45540 || bead[h.geo][tri.a]);
     }
     pr[i]={refcam.c+d*h.r.t,normal(h,m),int(m.id)};
   }else pr[i]={refcam.c+d*720.f,V(0),0};
 }
 for(int j=0;j<12;j++){
   auto&r=jets[j];
   for(int m=0;m<=3600;m++){
      float t=m/3600.f;V a=r.pos(t);
      V p=refcam.pt(a);
      if(p.z<=.43f||p.x<-.1f||p.x>1.1f||p.y<-.1f||p.y>.6f)continue;
      float s=sw*refcam.mm/(36*p.z);p=p*sw-V(.5f);
      V vel=refcam.pt(r.pos(t+.0005f))-refcam.pt(r.pos(t-.0005f));vel.z=0;vel=norm(vel);
      float rad=(.029f*(1-.49f*t)+.008f*t)*s+1.57f;
      float rmax=rad*1.76f+1;
      for(int y=max(0,int(p.y-rmax));y<=min(sh-1,int(p.y+rmax));y++)
       for(int x=max(0,int(p.x-rmax));x<=min(sw-1,int(p.x+rmax));x++){
        float rr=sqrtf(sq(x-p.x)+sq(y-p.y))/rad;
        if(rr>1.772f)continue;
        int i=x+y*sw;auto&fl=flow[i];float wt=1-smooth(.49f,1.77f,rr);
        if(pr[i].id==20||pr[i].id==21)wt+=.13f;
        wt*=1.0f-.28f*rr;
        if(wt>fl.weight)fl={vel.x,vel.y,t,wt,((x-p.x)*vel.y-(y-p.y)*vel.x)/rad,j};
       }
   }
 }
 wash();
 screen.resize(W*H);img.resize(W*H);aux.resize(W*H);dst.resize(W*H);
}
V lightAt(int x,int y){
 int i=x+y*sw;auto&l=pr[i];int id=l.id;V p=l.p,c=base[i];
 float t=local;float L=yval(c);
 auto&fl=flow[i];
 if(fl.weight>.001f && !mist[i]){
    auto&s=jets[fl.idx]; float dt=sqrtf(8*s.alt/9.81f),delay=fl.t*dt;
    float tau=t*(macro?.192f:.888f),k=delay-tau+.2174f*fl.idx;
    float a=noise(k*(macro?58:21),fl.across*7.22f),b=noise(k*(macro?138:49),fl.across*5.1f+33.f);
    float vis=sat(fl.weight*1.21f)*smooth(.0001f,macro?.0039f:.012f,fl.t);
    float xshift=(a-.5f)*(macro?6.14f:1.86f);
    V localRef=look(base,x+fl.dx*(b-.5f)*4-fl.dy*xshift,y+fl.dy*(b-.5f)*4+fl.dx*xshift);
    // Advection through overlapping spatial windows keeps the texture
    // travelling away from each animal's mouth without an end-of-loop cut.
    float period=macro?.108f:.221f;
    float u=frac(tau/period+.174f*fl.idx);
    V moving(0);float normW=0;
    V origin=refcam.pt(s.pos(fl.t));
    for(int j=0;j<2;j++){
       float x0=frac(u+j*.5f);float w0=1-abs(2*x0-1);
       float r=fl.t+(1-x0)*period/dt*.826f;
       if(r>.998f)r=fl.t-(.28f+x0*.58f)*period/dt;
       if(r<.001f)continue;
       V p=refcam.pt(s.pos(r));V delta=(p-origin)*sw;
       float fx=x+delta.x-fl.dy*xshift,fy=y+delta.y+fl.dx*xshift;
       if(fx<1||fy<1||fx>=sw-2||fy>=sh-2)continue;
       V z=look(base,fx,fy);
       float u1=flow[int(fx+.5f)+int(fy+.5f)*sw].weight;
       float weight=w0*sat(2*u1);
       moving+=z*weight;normW+=weight;
    }
    V stream=mix(localRef,moving/max(.0001f,normW),sat(normW*1.46f)*(macro?.734f:.422f));
    stream*=.659f+.442f*a+.25f*b;
    float spark=powf(sat((a*b-.247f)*1.733f),3);
    stream+=(night?V(.25f,.329f,.47f):V(.397f,.355f,.305f))*spark;
    if(macro&&fl.t>.002f)stream+=V(.062f,.057f,.046f)*sinf(336.71f*k+fl.across*1.5f+2.1f*b);
    return mix(c,stream,vis);
 }
 if(id==19&&p.z<.56f){
    float r=sqrtf(sq(p.x)+sq(p.y+14.87f));
    float a=noise(6.1f*p.x+.91f*t,7.2f*p.y-t*2.221f),b=noise(7.6f*p.x-1.73f*t,4.21f*p.y-1.37f*t);
    float phase=18.5f*r-9.2f*t+.617f*sinf(3.41f*p.x+5.642f*p.y);
    float amp=night?1.f:.64f;
    float dx=((a-.5f)*11.f+1.94f*cosf(phase))*amp,dy=((b-.5f)*7.21f+1.35f*sinf(phase))*amp;
    V w=look(base,x+dx,y+dy),w2=look(base,x-1.362f*dx,y-.762f*dy);
    float k=.52f+.43f*sinf(phase*1.167f+6.74f*b);
    c=mix(w,w2,k)*(.72f+.51f*a+.145f*b);
    c+=V(.11f,.119f,.156f)*powf(sat((b-.382f)*1.89f),8.f)*(.27f+.73f*sat(L*2));
    return c;
 }
 if(id==20||id==21||envelope[i]>.03f){
    float delay=-sqrtf(max(.0001f,(zone[i]==2?4.76f:1.38f)-p.z)*.20387f);
    float adv=delay+t+3.f;
    float a=noise(x*.178f-t*1.3f,adv*22.f);
    float b=noise(x*.536f+1.44f*t,adv*57.4f);
    float dx=(a-.5f)*(night?5.18f:2.63f);
    float dy=(b-.5f)*(night?22.5f:12.15f);
    V c1=look(base,x+dx,y+dy),c2=look(base,x-dx*.81f,y-dy*.92f);
    V w=mix(c1,c2,b)*(.434f+.663f*a+.407f*b);
    float sparkle=sq(sat((a*b-.24f)*2.4f));
    w+=(night?V(.061f,.087f,.137f):V(.203f,.235f,.265f))*sparkle;
    return mix(c,w,(id==20||id==21)?.969f:envelope[i]);
 }
 if(id==14){
    // The glass is shaded from the moving camera. Preserve the warmer lights
    // behind it in the evening, and the physical frames in the original negative.
    V incoming=norm(p-eye.c);
    V reflected=glazing(p,l.n,incoming,i);
    if(!night){
       V lobe=film(reflected*1.13f);
       c=mix(c,lobe,.894f);
    }else{
       float lamp=smooth(.072f,.36f,c.x-c.z);
       V glint=film(reflected*V(.055f,.104f,.218f));
       c=mix(c,glint,.356f*(1-lamp)); 
    }
 }
 if(macro&&(id==22||id==23||id==24)){
    V n=l.n;V halfV=norm(norm(refcam.c-p)+norm(V(-.94f,-.381f,.63f)));
    float a=dot(n,halfV);
    V next=norm(norm(eye.c-p)+norm(V(-.94f,-.381f,.63f)));
    float b=dot(n,next);
    c+=V(1.f,.762f,.536f)*(.372f*(powf(sat(b),97)-powf(sat(a),97)));
    float r=(p.x-6.25f)*4+(p.z-2.4f)*1.42f;
    c*=1.f+.041f*sinf(r*2.16f-1.65f*t)+.213f*smooth(.31f,.66f,L)*sinf(2.3f*t+r*1.7f);
 }
 if(macro&&p.y>-9.6f){
    int j=x+sw*y;
    if(x>3&&x<sw-4&&y>3&&y<sh-4)c=mix(c,(base[j-2]+base[j+2]+base[j+2*sw]+base[j-2*sw])*.25f,.37f);
 }
 if(macro){
   float leaf=noise(p.x*5.24f+.61f*t,p.z*3.2f+.191f*t+p.y*.49f);
   c*=.92f+.148f*leaf+.018f*sinf(t*1.76f+p.x*2.36f);
 }
 if(night){
   float lamp=sat((c.x-c.z)*3.24f)*smooth(.132f,.703f,c.x);
   c*=1.f+lamp*(.046f*sinf(9.378f*t+.0112f*x)+.041f*sinf(4.21f*t-.02736f*x));
   if(id==0&&L>.174f&&L<.972f)c*=1.f+.196f*sinf(3.4f*t+rn(i)*3.1f);
 }else if(!macro){
   float r=sq((x-1688.f)/651.f)+sq((y-174.f)/576.f);c+=V(.024f,.015f,.008f)*(sinf(t*1.136f)+.34f)*expf(-r);
 }
 return c;
}
void splat(){
 fill(screen.begin(),screen.end(),Splat{});
 #pragma omp parallel for schedule(static)
 for(int y=0;y<sh;y++)for(int x=0;x<sw;x++)lit[y*sw+x]=lightAt(x,y);
 // Depth-tested elliptical point splats, followed by directional disocclusion fill.
 float offsetX=frameNo<86?(rn(frameNo*77+3)-.5f)*(1.93f*4/3)*(1-smooth(49,85,frameNo)):0;
 float offsetY=frameNo<86?(rn(frameNo*381+13)-.5f)*(2.37f*4/3)*(1-smooth(49,85,frameNo)):0;
 for(int i=0;i<sz;i++){
   V p=pr[i].p;
   V q=eye.pt(p);
   float x=q.x*W-.5f+offsetX,y=q.y*W-.5f+offsetY;
   if(!macro&&!night&&pr[i].id==28&&q.z<18){
      x+=.77f*sinf(2.05f*local+p.z*2.06f+p.x);y+=.63f*sinf(2.81f*local+p.y*2.06f+p.x);
   }
   int ix=floorf(x),iy=floorf(y);if(ix<-1||ix>=W||iy<-1||iy>=H)continue;
   auto add=[&](int X,int Y,float w){
     if(X<0||X>=W||Y<0||Y>=H||w<.0003f)return;
     auto&s=screen[Y*W+X];
     if(s.w>0&&q.z>s.z*1.021f&&s.w>.177f)w*=.31f;
     if(s.w==0||q.z<s.z*.979f){
       if(w>.177f){s.rgb*=.285f;s.w*=.285f;}
       s.z=q.z;
     }
     s.rgb+=lit[i]*w;s.w+=w;
   };
   float u=x-ix,v=y-iy;
   add(ix,iy,(1-u)*(1-v));add(ix+1,iy,u*(1-v));add(ix,iy+1,(1-u)*v);add(ix+1,iy+1,u*v);
 }
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int i=x+y*W;auto&s=screen[i];
   if(s.w>.067f){img[i]=s.rgb/s.w;continue;}
   V col(0);float weight=0;float z=0;
   for(int d=0;d<8;d++){
      int dx[]={-1,1,0,0,-1,1,-1,1},dy[]={0,0,-1,1,1,1,-1,-1};
      for(int j=1;j<56;j++){
        int u=x+j*dx[d],v=y+j*dy[d];if(u<0||u>=W||v<0||v>=H)break;
        auto&a=screen[u+W*v];if(a.w<.24f)continue;
        if(a.z>z*1.105f){col*=.125f;weight*=.125f;z=a.z;}
        float r=(a.z<z*.89f?.095f:1.f)/(.4f+j);
        col+=a.rgb*(r/a.w);weight+=r;break;
      }
   }
   img[i]=weight==0?look(base,x*sw/float(W),y*sw/float(W)):col/weight;
 }
}
void water(){
 float ox=frameNo<86?(rn(frameNo*77+3)-.5f)*(1.93f*4/3)*(1-smooth(49,85,frameNo)):0;
 float oy=frameNo<86?(rn(frameNo*381+13)-.5f)*(2.37f*4/3)*(1-smooth(49,85,frameNo)):0;
 Fountain::Pass pass(eye,img,local*(macro?.192f:.888f),ox,oy);pass.render();
}
float fissure(float u,float v){
 float d=0,w=.122f;
 for(int j=0;j<6;j++){d+=w*(noise(u,v)-.5f);u=u*2.021f+3.1f;v=v*2.095f-.671f;w*=.658f;}
 return d;
}
vector<float> dust;
void negative(){
 dust.assign(W*H,0);
 for(int j=0;j<216;j++){
  U n=frameNo*17017+j*713;int x=rn(n)*W,y=rn(n+24)*H;
  float s=(.41f+2.18f*sq(rn(n+2)))*W/1920.f,g=rn(n+14)>.56f?.426f:-.406f;
  for(int i=max(0,y-4);i<min(H,y+5);i++)for(int k=max(0,x-4);k<min(W,x+5);k++)
    dust[k+i*W]+=g*sat(s+.42f-sqrtf(sq((i-y)*.845f)+sq(k-x)));
 }
 for(int j=0;j<14;j++){
  U k=frameNo/31+j*31;
  float x=rn(k+11)*W+1.71f*sinf(local*.81f+j*1.27f)+.51f*rn(frameNo+j);
  float y=rn(k+15)*H,tilt=(rn(k+5)-.5f)*.0071f;
  float gain=(rn(k)-.274f)*.286f*(.79f+.21f*sinf(frameNo*.278f+j));
  for(int i=0;i<H;i++){
   float xi=x+tilt*i+.29f*noise(12*i/float(H),j*3.1f);int x0=int(xi);
   if(x0>=0&&x0<W-1){
     float a=gain*sat(1.5f-abs(i-y)/(.617f*H));
     dust[i*W+x0]+=a*(1-frac(xi));dust[i*W+x0+1]+=a*frac(xi);
   }
  }
 }
}
void develop(){
 bool old=frameNo<85;
 if(old)negative();
 float sep=(clock24-51.f)/31.f;
 float flicker=(rn(frameNo*97)-.5f)*.039f+(rn(frameNo/3)-.5f)*.033f;
 float lev=.835f+.165f*smooth(-1.f,7.f,clock24);
 #pragma omp parallel for schedule(dynamic,10)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int i=y*W+x;V c=img[i];float u=(x+.5f)/W,v=(y+.5f)/H;
   float grain=rn(i+ticks*3215441u)+rn(i*19+ticks*331501u)+rn(i*47+ticks*771543u)-1.5f;
   float rad=sq(u*2-1)+.74f*sq(v*2-1);
   V blur=c;
   if(x>0&&y>0&&x+1<W&&y+1<H)blur=(img[i-1]+img[i+1]+img[i+W]+img[i-W])*.25f;
   if(x>2&&y>2&&x+3<W&&y+3<H)c+=(c-(img[i-2]+img[i+2]+img[i-2*W]+img[i+2*W])*.25f)*.158f;
   c+=V(grain*(night?.0094f:.01f));
   if(old){
      float m=0,edge=0,halo=0,ash=0,core=0;
      if(sep>-.05f){
        float n=fissure(u*8.314f+1,v*4.179f-.33f);
        float q=max(0.f,sep);
        float r=1.317f*powf(q,1.524f);
        float d=hypotf((u-.531f)*1.74f,(v-.549f)*.849f)-r;
        d=min(d,hypotf((u-.731f)*1.8f,(v-.237f)*.904f)-.73f*(r-.149f));
        d=min(d,hypotf((u-.359f)*2.01f,(v-.578f)*1.21f)-.69f*(r-.24f));
        d+=n*(.47f+.71f*smooth(-.02,.454,q))+.001f*grain+.006f*sinf(86*v+34*u+local*7);
        m=smooth(.0f,-.0047f,d);edge=expf(-abs(d)*134.f);halo=expf(-abs(d)*23.f);core=expf(-abs(d)*395.f);
        ash=expf(-sq((d-.016f)*62.f))*.94f;
      }
      float grey=yval(mix(c,blur,.96f));
      if(x>=3&&x+3<W&&y>=3&&y+3<H)grey=mix(grey,yval(img[i-3]+img[i+3]+img[i-3*W]+img[i+3*W])*.25f,.318f);
      float bw=grey*1.133f-.079f+flicker+grain*.091f+dust[i];
      bw+=.018f*(noise(u*8+1.4f*local,v*6)-.5f)+.02f*(noise(3.84f,19*v+4*local)-.5f);
      bw=(.052f+sat(bw)*.928f)*(1-.207f*rad);
      float gate=.0172f-hypotf(max(0.f,abs(u-.5f)-.476f)*2.f,max(0.f,abs(v-.5f)-.477f));
      bw=mix(.013f,bw,smooth(-.001f,.003f,gate));
      V oldcol=V(1.014f,1.006f,.976f)*bw*lev;
      c=mix(oldcol*(1-ash),c,m)+V(1.46f,.424f,.027f)*edge+V(.321f,.093f,.016f)*halo+V(1.05f,.897f,.576f)*core;
   }
   if(frameNo>995)c*=1-smooth(996,1008,clock24);
   dst[i]=pack(c);
 }
}
int main(int argc,char**argv){
 load();aoRead();getCams();W=atoi(argv[1]);H=W/2;
 int st=atoi(argv[2]),end=atoi(argv[3]),prev=-1;double t=omp_get_wtime();
 for(int j=st;j<end;j++){
   int f=argc>4?atoi(argv[4+j-st]):j;
   settime(f);eye=cameras[f];
   if(code!=prev){analyse();prev=code;}
   local=(f-(macro?1335:night?2280:0))/60.f;
   splat();water();develop();
   if(argc>4)writePPM(f,dst);else if(fwrite(dst.data(),3,dst.size(),stdout)!=dst.size())return 1;
   if((j-st)%30==0||argc>4||j==end-1)fprintf(stderr,"F%d in %.2fs\n",f,omp_get_wtime()-t);
 }
}
