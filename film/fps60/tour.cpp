// Time-stratified path samples are transported through the 3D shutter interval.
// Each neighbouring ray is projected through the new lens from its world-space hit.
#include "day.h"
struct Point{V p,c;};
struct Acc{V c;float w;void add(V col,float j){c+=col*j;w+=j;}};
constexpr int SPAN=7,L=SPAN*2+1;
vector<Point>pts[L];
vector<Acc>buf[L];
vector<V>plate,soft,temp;vector<RGB>rgb;
int last[L],spp;
void gen(int f){
 settime(f);int k=f%L;last[k]=f;
 auto&dst=pts[k];dst.resize(W*H*spp);auto&cam=cameras[f];
 float s=36.f/cam.mm;
 #pragma omp parallel for schedule(dynamic,3)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    int j=y*W+x;
    for(int i=0;i<spp;i++){
        U r=f*spp+i;float a=frac(r*.75487766f+.115f),b=frac(r*.56984029f+.735f);
        float u=(x+a)/W,v=(y+b)/W;Sample t=sampleRay(cam,u,v,j*3571u+7341667u*r);
        V p=cam.c+cam.dir(u,v)*(t.z*s);
        dst[j*spp+i]={p,t.c};
    }
 }
}
Cam cameraTween(int f,float a){
 Cam c=cameras[f],b=cameras[clamp(f+(a<0?-1:1),0,2519)];
 if(codes[f]!=codes[clamp(f+(a<0?-1:1),0,2519)])return c;
 a=fabsf(a);c.c=mix(c.c,b.c,a);c.at=mix(c.at,b.at,a);c.mm=mix(c.mm,b.mm,a);c.prep();return c;
}
void integrate(int f){
 int n=W*H;
 #pragma omp parallel for schedule(static,1)
 for(int j=0;j<L;j++){
   int g=f+j-SPAN,k=(g+L)%L;
   auto&b=buf[j];b.resize(n);fill(b.begin(),b.end(),Acc{});
   if(last[k]!=g||g<0||g>=2520||codes[g]!=codes[f])continue;
   float shutter=codes[f]==7?.41f:(codes[f]==8||codes[f]==16?.30f:.363f);
   Cam c=cameraTween(f,shutter*2.5f*((j-SPAN)/float(L-1)));
   float wt=1.f-.46f*sq((j-SPAN)/float(SPAN));
   float lens=c.mm*W/36.f;
   for(auto&v:pts[k]){
     V rel=v.p-c.c;float scale=lens/dot(c.fw,rel);
     float x=W*.5f-.5f+dot(c.rt,rel)*scale,y=H*.5f-.5f+dot(c.dn,rel)*scale;
     int ix=floorf(x),iy=floorf(y);if(ix<0||iy<0||ix>=W-1||iy>=H-1)continue;
     float dx=x-ix,dy=y-iy;
     dx=mix(dx,ss(dx),.5f);dy=mix(dy,ss(dy),.5f);
     int r=ix+iy*W;float a=wt*(1-dy),cc=wt*dy;
     b[r].add(v.c,(1-dx)*a);b[r+1].add(v.c,dx*a);b[r+W].add(v.c,(1-dx)*cc);b[r+W+1].add(v.c,dx*cc);
   }
 }
 plate.resize(n);soft.resize(n);temp.resize(n);rgb.resize(n);
 #pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){
   V col(0.f);float w=0;
   for(int j=0;j<L;j++){
     auto&q=buf[j][i];float k=1.f/max(float(spp),q.w*.698f);
     col+=q.c*k;w+=q.w*k;
   }
   plate[i]=w>.001f?col/w:pts[f%L][i*spp].c;
   V p=plate[i];soft[i]=p*sq(sat((yval(p)-.57f)*2.64f));
 }
 int R=W/184;
 for(int k=0;k<3;k++){
  #pragma omp parallel for
  for(int y=0;y<H;y++){
    int i=y*W;V s(0.f);
    for(int x=-R;x<=R;x++)s+=soft[i+max(0,x)];
    for(int x=0;x<W;x++){
       temp[i+x]=s/(2*R+1);s+=soft[i+min(W-1,x+R+1)]-soft[i+max(0,x-R)];
    }
  }
  #pragma omp parallel for
  for(int x=0;x<W;x+=16){
   V s[16]={};
   for(int y=-R;y<=R;y++)for(int j=0;j<16&&j+x<W;j++)s[j]+=temp[x+j+W*max(0,y)];
   for(int y=0;y<H;y++)for(int j=0;j<16&&j+x<W;j++){
      soft[x+j+y*W]=s[j]/(2*R+1);s[j]+=temp[x+j+W*min(H-1,y+R+1)]-temp[x+j+W*max(0,y-R)];
   }
  }
 }
 settime(f);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int i=y*W+x;
   V c=plate[i];float u=(x+.5f)/W,v=(y+.5f)/W;
   if(x>=2&&x<W-2&&y>=2&&y<H-2){
    V a=(plate[i-2]+plate[i+2]+plate[i-2*W]+plate[i+2*W])*.25f;
    c+=(c-a)*.103f;
   }
   float grain=(rn(i+f*15731u)+rn(i+f*225461u)-1)*.0125f;
   V haze=V(0.f);
   if(code==16)haze=V(.202f,.121f,.048f)*expf(-9.f*(sq(u-mix(.14f,1.1f,smooth(675,823,clock24)))+sq(v+.016f)))*smooth(653,735,clock24)*smooth(862,764,clock24);
   if(code==12){
      float a=smooth(270,354,clock24);
      haze=V(.076f,.05f,.028f)*smooth(338,308,clock24)*expf(-17.f*(sq(u-.518f-.31f*a)+sq(v-.131f)));
   }
   if(code==4)haze=V(.164f,.111f,.054f)*expf(-8.f*(sq(u-1.04f)+sq(v+.13f)))*(1-smooth(108,196,clock24));
   if(code==7)haze=V(.149f,.099f,.041f)*expf(-8.f*(sq(u-.12f+(clock24-189)*.00133f)+sq(v+.20f)));
   if(code==8)haze=V(.167f,.102f,.052f)*expf(-9.f*(sq(u-mix(.14f,1.1f,smooth(216,270,clock24)))+sq(v+.06f)));
   if(code==9)haze=V(.138f,.058f,.029f)*expf(-9.f*(sq(u-.18f)+sq(v+.17f)));
   V bright=soft[i]*V(.127f,.104f,.091f);
   c=c*V(.989f,.985f,.982f)+bright*(1.05f-.54f*yval(c))+haze*(1-.57f*yval(c));
   c=mix(c,V(.91f,.928f,.954f)*c,smooth(.64f,.14f,yval(c))*.29f);
   rgb[i]=pack(c+grain);
 }
}
int main(int argc,char**argv){
 if(argc<5)return 1;
 load();aoRead();getCams();W=atoi(argv[1]);H=W/2;spp=atoi(argv[2]);int start=atoi(argv[3]),end=atoi(argv[4]);
 int a=start,b=end;
 while(a>0&&codes[a-1]==codes[start]&&start-a<SPAN)a--;
 while(b<2520&&codes[b]==codes[end-1]&&b-end<SPAN)b++;
 fill(last,last+L,-1);double t=omp_get_wtime();
 for(int f=a;f<end+SPAN;f++){
  if(f<b)gen(f);
  int j=f-SPAN;if(j<start)continue;
  integrate(j);
  if(argc>5)writePPM(j,rgb);
  else if(fwrite(rgb.data(),3,rgb.size(),stdout)!=rgb.size())return 1;
  if((j-start)%30==0||j==end-1)fprintf(stderr,"Frame %d, elapsed %.2fs\n",j,omp_get_wtime()-t);
 }
}
