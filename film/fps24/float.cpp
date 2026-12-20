#include "day.h"
#include "spray.h"
int main(int argc,char**argv){
 load();getCams();
 W=atoi(argv[1]);H=W/2;
 int n=W*H;vector<RGB>raw(n);vector<V>im(n);
 double start=omp_get_wtime();
 for(int f=atoi(argv[2]);f<atoi(argv[3]);f++){
   if(fread(raw.data(),3,n,stdin)!=n)return 1;
   for(int j=0;j<n;j++){auto&p=raw[j];im[j]=V(p.r,p.g,p.b)/255.f;}
   settime(f);
   Fountain::Pass pass(cameras[f],im,timeS);pass.render();
   for(int j=0;j<n;j++)raw[j]=pack(im[j]);
   if(argc>4)writePPM(f,raw);
   else if(fwrite(raw.data(),3,n,stdout)!=n)return 2;
   if(f%24==0||f==atoi(argv[3])-1)fprintf(stderr,"Water pass %d, time %.2fs\n",f,omp_get_wtime()-start);
 }
}
