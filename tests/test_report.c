/* the whole plugin as MPC loads it (its real build flags): a gain change must reach the host as new curve heights, not from the
 * audio thread. tests/test_report.sh builds and runs it for both plugins */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <math.h>
#include <pthread.h>
#include "params.h"
typedef struct AEffect AEffect; typedef intptr_t (*MC)(AEffect*,int32_t,int32_t,intptr_t,void*,float);
struct AEffect{int32_t magic;intptr_t(*dispatcher)(AEffect*,int32_t,int32_t,intptr_t,void*,float);void(*process)(AEffect*,float**,float**,int32_t);void(*setParameter)(AEffect*,int32_t,float);float(*getParameter)(AEffect*,int32_t);};
AEffect*VSTPluginMain(MC);
static int n[4096];static float last[4096];static pthread_t aud;static int onaud;
static intptr_t m(AEffect*e,int32_t op,int32_t i,intptr_t v,void*p,float o){if(op==0){n[i]++;last[i]=o;if(pthread_equal(pthread_self(),aud))onaud++;}if(op==1)return 2400;return 0;}
int main(){int bad=0;aud=pthread_self();AEffect*e=VSTPluginMain(m);e->dispatcher(e,0,0,0,0,0);e->dispatcher(e,10,0,0,0,44100);e->dispatcher(e,11,0,128,0,0);e->dispatcher(e,12,0,1,0,0);
static float a[4][128];float*in[2]={a[0],a[1]},*out[2]={a[2],a[3]};int ix=-1,g=-1;
for(int i=0;i<NPARAMS;i++){if(!strcmp(PARAMS[i].key,"k0"))ix=i;if(!strcmp(PARAMS[i].key,"b3_x"))g=i;}
for(int r=0;r<3;r++){if(r)e->setParameter(e,g,r==1?.8:.3);for(int b=0;b<150;b++){e->process(e,in,out,128);usleep(2900);}
int c=0,t=0;for(int i=0;i<NPARAMS;i++){if(i>=ix&&n[i])c++;t+=n[i];}float mx=0,mn=1;for(int i=ix;i<NPARAMS&&PARAMS[i].key[0]=='k';i++){float q=e->getParameter(e,i);if(q>mx)mx=q;if(q<mn)mn=q;}
printf("round %d: reports %d, fine params reported %d, engine k range %.3f..%.3f, on audio thread %d\n",r,t,c,mn,mx,onaud);if(r&&(c<60||fabsf(r==1?mx-mn:mx-mn)<.1f||onaud>20))bad=1;memset(n,0,sizeof n);onaud=0;}puts(bad?"FAIL":"PASSED");return bad;}
