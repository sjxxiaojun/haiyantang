// Resolve reflected motion inside the shutter of this frame only. Sharp front
// occluders and the reflection have different optical flow in a lateral track.
#include "day.h"
int main(int argc,char**argv){
 load();aoRead();getCams();W=argc>3?atoi(argv[3]):2560;H=W/2;
 int a=argc>1?atoi(argv[1]):675,e=argc>2?atoi(argv[2]):885;
 vector<RGB> neg(W*H),out(W*H);vector<V> shade(W*H);
 double t=omp_get_wtime();
 for(int f=a;f<e;f++){
   settime(f);Cam c=cameras[f];int next=f<884?f+1:f-1;
   if(fread(neg.data(),3,neg.size(),stdin)!=neg.size())return 1;
   #pragma omp parallel for schedule(dynamic,3)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
     int j=x+y*W;float u=(x+.5f)/W,v=(y+.5f)/W;
     Hit h;V d=norm(c.dir(u,v));shade[j]=V(-1.f);
     if(!shoot(c.c,d,h)||mesh(h).id!=14)continue;
     V p=c.c+d*h.r.t;V n=normal(h,mesh(h));
     V m=(cameras[next].c-c.c)*.6125f;
     V target(0.f);
     int ns=(d.z<.076f?4:2);
     for(int i=0;i<ns;i++){
        U k=j*11+572333u*i;
        float s=((i+rn(k))*(1.f/ns)-.5f);
        V pos=c.c+m*s;
        V r=norm(p-pos+c.rt*((rn(k+1)-.5f)*.0067f)+c.dn*((rn(k+2)-.5f)*.0067f));
        V light=glazing(p,n,r,k);
        float fog=.000169f*h.r.t+.00000068f*sq(h.r.t);
        light+=V(.72f,.741f,.82f)*fog+sunCol*((.00051f+.0013f*amber)/(1.018f-dot(r,sun)));
        float z=max(0.f,1-dot(sun,V(r.x,-r.y,r.z)));
        light+=V(1.f,.73f,.48f)*(.073f*expf(-z*42.f)+.223f*expf(-z*390.f))*smooth(334,308,clock24);
        float vig=1.f-.64f*sq(u-.5f)-.958f*sq(v-.25f);
        target+=film(light*vig);
     }
     shade[j]=target/float(ns);
   }
   #pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
     int j=x+y*W;out[j]=neg[j];V s=shade[j];if(s.x<0||x<3||y<3||x>=W-3||y>=H-3)continue;
     V z=V(neg[j].r,neg[j].g,neg[j].b)/255.f;
     float wt=0;V val(0.f);float a=.94f;
     for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++){
        V q=shade[j+u+v*W];if(q.x<0){a=.14f;continue;}
        float w=1.f/((1+u*u*1.45f)*(1+v*v*1.45f));
        val+=w*q;wt+=w;
     }
     if(shade[j-2].x<0||shade[j+2].x<0||shade[j-2*W].x<0||shade[j+2*W].x<0)a=min(a,.47f);
     s=val/wt;s*=V(.991f,.986f,.983f);
     float q=smooth(.53f,.91f,yval(s));s+=V(.06f,.048f,.036f)*q;
     float u=(x+.5f)/W,v=(y+.5f)/W;
     s+=V(.067f,.046f,.025f)*smooth(338,308,clock24)*expf(-17.f*(sq(u-.518f-.31f*smooth(270,354,clock24))+sq(v-.131f)));
     s+=V((rn(j+f*15731u)+rn(j+f*225461u)-1)*.011f);
     out[j]=pack(mix(z,s,a));
   }
   if(fwrite(out.data(),3,out.size(),stdout)!=out.size())return 1;
   if((f-a)%30==0||f==e-1)fprintf(stderr,"Pane %d %.2fs\n",f,omp_get_wtime()-t);
 }
}
