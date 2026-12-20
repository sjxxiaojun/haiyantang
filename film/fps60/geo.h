#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <string>
#include <omp.h>
using namespace std;
using U=uint32_t;using B=unsigned char;using Obj=void*;
constexpr float PI=3.14159265f;
struct V{
 float x,y,z;
 V()=default;constexpr V(float a,float b,float c):x(a),y(b),z(c){}
 constexpr V(float a):x(a),y(a),z(a){}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float f)const{return {x*f,y*f,z*f};}
 V operator/(float f)const{return *this*(1.f/f);}
 void operator+=(V b){*this=*this+b;}
 void operator*=(float t){*this=*this*t;}
 void operator*=(V t){*this=*this*t;}
};
V operator*(float r,V a){return a*r;}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
V norm(V a){return a*(1.f/sqrtf(dot(a,a)+1.e-20f));}
float mag(V a){return sqrtf(dot(a,a));}
float sat(float a){return min(1.f,max(0.f,a));}
float ss(float x){x=sat(x);return x*x*(3-2*x);}
float smooth(float a,float b,float x){return ss((x-a)/(b-a));}
float mix(float a,float b,float t){return a+(b-a)*t;}
V mix(V a,V b,float t){return a+(b-a)*t;}
float sq(float x){return x*x;}
float fifth(float x){float u=x*x;return u*u*x;}
float frac(float x){return x-floorf(x);}
float rn(U i){i^=i>>16;i*=0x7feb352dU;i^=i>>15;i*=0x846ca68bU;i^=i>>16;return i*2.3283064e-10f;}
float yval(V a){return .27f*a.x+.65f*a.y+.08f*a.z;}
float noise(float x,float y){
 int ix=floorf(x),iy=floorf(y);U j=ix+iy*17371;float u=ss(x-ix),v=ss(y-iy);
 return mix(mix(rn(j),rn(j+1),u),mix(rn(j+17371),rn(j+17372),u),v);
}
struct Cam{
 V c,at;float mm;V fw,rt,dn;
 void prep(){fw=norm(at-c);rt=norm(cross(fw,{0,0,1}));dn=cross(fw,rt);}
 V dir(float u,float v)const{return fw*(mm/36.f)+rt*(u-.5f)+dn*(v-.25f);}
 V pt(V p)const{p=p-c;float t=dot(fw,p);float z=mm/(36*t);return {.5f+dot(rt,p)*z,.25f+dot(dn,p)*z,t};}
};
struct alignas(16) Ray{V p;float minT;V d;float tm,t;U mask,id,flags;};
struct alignas(16) Hit{Ray r;V n;float u,v;U prim,geo,inst[16];};
extern "C"{
 Obj rtcNewDevice(const char*);Obj rtcNewScene(Obj);Obj rtcNewGeometry(Obj,int);void* rtcSetNewGeometryBuffer(Obj,int,U,U,size_t,size_t);
 void rtcSetGeometryInstancedScene(Obj,Obj);void rtcSetGeometryTransform(Obj,unsigned,int,const void*);void rtcCommitGeometry(Obj);U rtcAttachGeometry(Obj,Obj);void rtcReleaseGeometry(Obj);void rtcCommitScene(Obj);void rtcIntersect1(Obj,Hit*,void*);void rtcOccluded1(Obj,Ray*,void*);int rtcGetDeviceError(Obj);void rtcSetGeometryMask(Obj,U);void rtcSetDeviceErrorFunction(Obj,void(*)(void*,int,const char*),void*);void rtcSetSceneBuildQuality(Obj,int);
}
struct Tri{U a,b,c;};
struct Mesh{U id,nv,nt,visible,shadow;V color;V *p,*n;Tri *tri;B *sm;float *ao;};
struct Group{Obj scene;vector<Mesh> parts;};
vector<Group> groups;
struct Inst{U key;V x,y,z,w;
 V rot(V n){return norm(x*n.x+y*n.y+z*n.z);}
};
vector<Inst> inst;
Obj root,dev;
struct Arc{V p,q;float alt;V pos(float t)const{return mix(p,q,t)+V(0,0,4*alt*t*(1-t));}};
Arc jets[12];
void fail(void*,int c,const char*msg){fprintf(stderr,"Embree error %d %s\n",c,msg);exit(2);}
void load(){
 double t=omp_get_wtime();
 FILE*f=fopen(getenv("ROUGH")?"cache/world0.bin":"cache/world.bin","rb");if(!f)abort();
 auto read=[&](void*p,size_t n){if(fread(p,1,n,f)!=n)abort();};
 dev=rtcNewDevice("threads=8");rtcSetDeviceErrorFunction(dev,fail,nullptr);
 U ng,ni;read(&ng,4);read(&ni,4);groups.resize(ng+1);
 unsigned long nt=0;
 for(int j=0;j<=ng;j++){
    auto&g=groups[j];g.scene=rtcNewScene(dev);
    U n;read(&n,4);g.parts.resize(n);
    for(auto&m:g.parts){
        read(&m,32);Obj o=rtcNewGeometry(dev,0);
        m.p=(V*)rtcSetNewGeometryBuffer(o,1,0,0x9003,12,m.nv);
        m.tri=(Tri*)rtcSetNewGeometryBuffer(o,0,0,0x5003,12,m.nt);
        m.n=new V[m.nv];m.sm=new B[m.nt];m.ao=nullptr;
        read(m.p,m.nv*12);read(m.n,m.nv*12);read(m.tri,m.nt*12);read(m.sm,m.nt);nt+=m.nt;
        rtcSetGeometryMask(o,(m.visible?((m.id==20||m.id==21)?4:1):0)|((m.visible&&m.shadow&&(m.id<19||m.id>21)&&m.id!=14)?2:0));
        rtcCommitGeometry(o);rtcAttachGeometry(g.scene,o);rtcReleaseGeometry(o);
    }
    if(j)rtcCommitScene(g.scene);
 }
 root=groups[0].scene;inst.resize(ni+groups[0].parts.size());
 for(int i=0;i<ni;i++){
   U k;float a[12];read(&k,4);read(a,48);
   if(k>=3&&k<=7&&a[7]>72.f&&abs(a[3])<42)a[10]*=.578f+.081f*cosf(a[3]);
   Obj o=rtcNewGeometry(dev,121);rtcSetGeometryMask(o,3);rtcSetGeometryInstancedScene(o,groups[k].scene);
   rtcSetGeometryTransform(o,0,0x9134,a);rtcCommitGeometry(o);U id=rtcAttachGeometry(root,o);rtcReleaseGeometry(o);
   inst[id]={k,{a[0],a[4],a[8]},{a[1],a[5],a[9]},{a[2],a[6],a[10]},{a[3],a[7],a[11]}};
 }
 fclose(f);rtcCommitScene(root);
 f=fopen("cache/water","r");
 for(auto&j:jets)fscanf(f,"%f%f%f%f%f%f%f",&j.p.x,&j.p.y,&j.p.z,&j.q.x,&j.q.y,&j.q.z,&j.alt);
 fclose(f);fprintf(stderr,"loaded %lu triangles in %.2fs.\n",nt,omp_get_wtime()-t);
}
bool shoot(V o,V d,Hit&h,float far=1500.f,U mask=1){
 h.r={o,.0006f,d,0.f,far,mask,0,0};h.inst[0]=h.geo=~0u;rtcIntersect1(root,&h,nullptr);return h.geo!=~0u;
}
bool blocked(V o,V d,float dist=250.f,Obj sc=nullptr){
 Ray r={o,.0015f,d,0.f,dist,2,0,0};rtcOccluded1(sc?sc:root,&r,nullptr);return r.t<0;
}
Mesh& mesh(const Hit&h){return groups[h.inst[0]==~0u?0:inst[h.inst[0]].key].parts[h.geo];}
V normal(const Hit&h,Mesh&m){
 V n=h.n;
 if(m.sm[h.prim]==1){Tri tr=m.tri[h.prim];n=m.n[tr.a]*(1-h.u-h.v)+m.n[tr.b]*h.u+m.n[tr.c]*h.v;}
 if(h.inst[0]!=~0u)n=inst[h.inst[0]].rot(n);else n=norm(n);
 return dot(n,h.r.d)>0?-n:n;
}
int W,H,frameNo,code;float timeS;
Cam cameras[2520],srcams[12];int codes[2520],ticks;float key[2520],clock24;
void getCams(){
 auto read=[](FILE*f,int&k,Cam&c){fscanf(f,"%d%f%f%f%f%f%f%f",&k,&c.c.x,&c.c.y,&c.c.z,&c.at.x,&c.at.y,&c.at.z,&c.mm);c.prep();};
 FILE*f=fopen("cache/take","r");for(int i=0;i<2520;i++){read(f,codes[i],cameras[i]);fscanf(f,"%f",&key[i]);}fclose(f);
 f=fopen("cache/axes","r");for(int i=0;i<3;i++){Cam c;int k;read(f,k,c);srcams[k]=c;}fclose(f);
}
struct RGB{B r,g,b;};
RGB pack(V a){return {B(sat(a.x)*255+.5f),B(sat(a.y)*255+.5f),B(sat(a.z)*255+.5f)};}
void writePPM(int frame,vector<RGB>&rgb){
 char fn[100];sprintf(fn,"preview/t%04d.ppm",frame);FILE*f=fopen(fn,"wb");
 fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(rgb.data(),3,rgb.size(),f);fclose(f);
}
