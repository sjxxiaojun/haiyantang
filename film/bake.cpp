#include "geo.h"
int main(){
load();
double t=omp_get_wtime();
FILE*f=fopen("cache/ao.bin","wb");
int ib=0;
for(auto&g:groups){
 for(auto&m:g.parts){
  vector<float>ao(m.nv,1.f);
  if((m.id<19||m.id>21)&&m.id!=14&&m.id!=32){
    int k=ib?10:m.id>=22?16:40;
    #pragma omp parallel for schedule(dynamic,128)
    for(U i=0;i<m.nv;i++){
      V n=norm(m.n[i]),x=norm(cross(abs(n.z)>.9?V(1,0,0):V(0,0,1),n)),y=cross(n,x);
      float sum=0,weight=0;float a0=rn(i*131)*6.28318f;
      for(int s=0;s<k;s++){
        float r2=(s+.5f)/k, phi=a0+2.39996323f*s;
        V d=n*sqrtf(1-r2)+(x*cosf(phi)+y*sinf(phi))*sqrtf(r2);
        float w=.85f+.50f*d.z;
        sum+=w*(!blocked(m.p[i]+n*.0032f,d,.13f+6.3f*sq(rn(i*5+s*271)),g.scene));
        weight+=w;
      }
      ao[i]=sum/weight;
    }
  }
  fwrite(ao.data(),4,m.nv,f);
 }
 fprintf(stderr,"group %d %.1f s\n",ib++,omp_get_wtime()-t);
}
fclose(f);
}
