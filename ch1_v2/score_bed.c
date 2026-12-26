// quiet temporary score: one continuous bed for the whole film (wind + low pad + sparse plucked notes + soft drums)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define SR 48000
static int N; static float *L,*Rr;
static double rnd(){return rand()/(double)RAND_MAX*2-1;}
static void wav(const char*fn){FILE*f=fopen(fn,"wb");int n=N*4,x;short s;fwrite("RIFF",1,4,f);x=36+n;fwrite(&x,4,1,f);fwrite("WAVEfmt ",1,8,f);x=16;fwrite(&x,4,1,f);s=1;fwrite(&s,2,1,f);s=2;fwrite(&s,2,1,f);x=SR;fwrite(&x,4,1,f);x=SR*4;fwrite(&x,4,1,f);s=4;fwrite(&s,2,1,f);s=16;fwrite(&s,2,1,f);fwrite("data",1,4,f);fwrite(&n,4,1,f);
 for(int i=0;i<N;i++){for(int c=0;c<2;c++){double v=(c?Rr:L)[i];v=v>1?1:v<-1?-1:v;s=(short)(v*32000);fwrite(&s,2,1,f);}}fclose(f);memset(L,0,N*4);memset(Rr,0,N*4);}
int main(int a,char**v){ // synth cues.txt outprefix seconds
 double T=atof(v[3]);N=(int)(T*SR);L=calloc(N,4);Rr=calloc(N,4);char fn[512],k[16];double t,p,q,d;srand(7);
 FILE*f=fopen(v[1],"r");
 static double lt[64],lw[64],lp[64],lb[64];int nl=0; // level points: time wind pad bright
 while(fscanf(f,"%15s",k)==1){
  if(!strcmp(k,"level")){if(fscanf(f,"%lf %lf %lf %lf",&lt[nl],&lw[nl],&lp[nl],&lb[nl])==4)nl++;}
 }
 // wind
 double b1=0,b2=0,b3=0,c1=0,c2=0,c3=0;int s=0;
 #define LV(arr) (arr[s]+(arr[s+1]-arr[s])*u)
 for(int i=0;i<N;i++){t=i/(double)SR;while(s<nl-2&&t>lt[s+1])s++;double u=(t-lt[s])/(lt[s+1]-lt[s]);u=u<0?0:u>1?1:u;
  double g=.6+.4*sin(t*.37)*sin(t*.13+1),fc=(400+200*sin(t*.21)+100*sin(t*.077+2))/SR*6.283;
  b1+=fc*(rnd()-b1);b2+=fc*(b1-b2);b3+=.0015*(b2-b3);c1+=fc*(rnd()-c1);c2+=fc*(c1-c2);c3+=.0015*(c2-c3);
  double w=LV(lw)*g;L[i]=w*(b2-b3)*3;Rr[i]=w*(c2-c3)*3;}
 snprintf(fn,512,"%s_wind.wav",v[2]);wav(fn);
 // pad: D A D (E G A B by section) as slow detuned harmonics
 rewind(f);
 while(fscanf(f,"%15s",k)==1){ if(strcmp(k,"chord")){char buf[512];if(!fgets(buf,512,f))break;continue;}
  double t0,t1;int n;double m[8];if(fscanf(f,"%lf %lf %d",&t0,&t1,&n)!=3)break;for(int j=0;j<n;j++)if(fscanf(f,"%lf",&m[j])!=1)return 1;
  double at=3.5,rl=4.5;
  for(int j=0;j<n;j++)for(int h=1;h<=5;h++)for(int c=0;c<2;c++)for(int e=0;e<2;e++){
   double fr=440*pow(2,(m[j]-69)/12)*h*(1+(e?1:-1)*.0011*(c?1.3:1)),ph=rnd()*3.14,am=.05/n/pow(h,1.45),lf=.05+.03*fabs(rnd()),lp0=rnd()*3;
   int i0=(int)((t0-at*.5)*SR),i1=(int)((t1+rl*.5)*SR);if(i0<0)i0=0;if(i1>N)i1=N;s=0;double w=6.2831853*fr/SR,cw=cos(w),sw=sin(w),x=cos(ph),y=sin(ph);
   for(int i=i0;i<i1;i++){t=i/(double)SR;double z=x*cw-y*sw;y=x*sw+y*cw;x=z;while(s<nl-2&&t>lt[s+1])s++;
    double u=(t-lt[s])/(lt[s+1]-lt[s]);u=u<0?0:u>1?1:u;double en=(t-(t0-at*.5))/at,ex=((t1+rl*.5)-t)/rl;en=en>1?1:en;ex=ex>1?1:ex;en=sin(en*1.5708)*sin(ex*1.5708);
    double br=h==1?1:pow(LV(lb),(h-1)*.6);(c?Rr:L)[i]+=am*en*LV(lp)*br*(.75+.25*sin(6.283*lf*t+lp0))*y;}}}
 snprintf(fn,512,"%s_pad.wav",v[2]);wav(fn);
 // plucked notes (string model) and drums
 for(int pass=0;pass<2;pass++){rewind(f);
  while(fscanf(f,"%15s",k)==1){int isn=!strcmp(k,"note"),isd=!strcmp(k,"drum");if(!isn&&!isd){char buf[512];if(!fgets(buf,512,f))break;continue;}
   if(isn){if(fscanf(f,"%lf %lf %lf %lf",&t,&p,&q,&d)!=4)break;if(pass)continue; // time midi vel pan
    double fr=440*pow(2,(p-69)/12);double per=SR/fr-.5;int P=(int)per;double fra=per-P;float*b=malloc((P+2)*4);double lp=0;
    for(int i=0;i<=P;i++){lp+=.35*(rnd()-lp);b[i]=lp;}
    int len=(int)(5.5*SR),i0=(int)(t*SR),pos=0;double y1=0,dc=0,ap=0,apx=0;double ag=(1-fra)/(1+fra),dec=pow(.001,1/(fr*(p<60?6.5:4.8)));
    for(int i=0;i<len&&i0+i<N;i++){double x=b[pos],nx=dec*(.5*x+.5*y1);y1=x;double o=ag*nx+apx-ag*ap;apx=nx;ap=o;b[pos]=o;pos=(pos+1)%P;
     dc+=.002*(x-dc);double e=i<96?i/96.:1;double ot=(x-dc)*q*e;if(i0+i>=0){L[i0+i]+=ot*(1-d);Rr[i0+i]+=ot*(1+d);}}
    free(b);}
   else{if(fscanf(f,"%lf %lf",&t,&q)!=2)break;if(!pass)continue; // time vel
    int i0=(int)(t*SR);double ph=0,n1=0;for(int i=0;i<2.6*SR&&i0+i<N;i++){double u=i/(double)SR,fr=48+34*exp(-u*22);ph+=6.2831853*fr/SR;n1+=.03*(rnd()-n1);
     double o=q*(sin(ph)*exp(-u*2.6)+.35*sin(ph*1.59)*exp(-u*7)+1.6*n1*exp(-u*30))*(i<200?i/200.:1);if(i0+i>=0){L[i0+i]+=o;Rr[i0+i]+=o;}}}}
  snprintf(fn,512,pass?"%s_drum.wav":"%s_pluck.wav",v[2]);wav(fn);}
 // hall reverb impulse
 int M=(int)(2.4*SR);N=M;for(int c=0;c<2;c++){double l=0;for(int i=0;i<M;i++){double u=i/(double)SR;double al=.55*exp(-u*1.6)+.05;l+=al*(rnd()-l);(c?Rr:L)[i]=i<700?0:(float)(l*exp(-u*2.9)*.5);}}
 snprintf(fn,512,"%s_hall.wav",v[2]);wav(fn);return 0;}
