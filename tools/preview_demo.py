#!/usr/bin/env python3
"""Pictures of both plugins as MPC draws them, from the built skins (build_port.sh) with the real engine's values; README's
docs/*.png are these:   python3 tools/preview_demo.py <mpc-vst-plugins checkout> <out dir>      (needs Pillow, gcc)
"""
import json,glob,os,sys,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
MV,S=os.path.abspath(sys.argv[1]),sys.argv[2]; os.makedirs(S,exist_ok=True)
F=sorted(glob.glob(MV+'/tools/html_art/fonts/*'))
DUMP=r'''#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "engine.h"
int main(int c,char**v){const mpc_engine_t*e=mpc_engine();void*p=e->create(NULL);static int16_t in[256],o[256];
for(int i=2;i<c;i++){char b[64];strcpy(b,v[i]);char*q=strchr(b,'=');*q=0;e->set_param(p,b,q+1);e->process(p,in,o,128);}
unsigned s=1;float lp=0,l2=0;for(int i=0;i<900;i++){for(int j=0;j<128;j++){s=s*1664525u+1013904223u;float r=(int)(s>>16)-32768;lp+=.03f*(r-lp);l2+=.3f*(r-l2);in[2*j]=in[2*j+1]=(int16_t)(lp*1.2f+l2*.04f);}e->process(p,in,o,128);}
FILE*f=fopen(v[1],"r");char k[64],k2[96],a[128],d[128];while(fscanf(f,"%63s",k)==1){a[0]=d[0]=0;e->get_param(p,k,a,128);snprintf(k2,96,"%s_display",k);e->get_param(p,k2,d,128);printf("%s\t%s\t%s\n",k,a,d);}}
'''
font=lambda h:ImageFont.truetype(next((f for f in F if 'itillium' in f and 'emi' in f and f.endswith('ttf')),next(f for f in F if f.endswith('ttf'))),int(h*.78))
def go(v,nb,fine,out,sets):
    T=tempfile.mkdtemp(); d=glob.glob(R+v+'/build/skin/*/Plugin Skins')[0]; t=json.load(open(d+'/TUI.json')); P=json.load(open(R+v+'/params.json'))['params']
    open(T+'/d.c','w').write(DUMP)
    subprocess.run(['g++','-O2','-std=gnu++11','-DSHAPEY_BANDS=%d'%nb,'-DSHAPEY_FINE=%d'%fine,'-I'+MV+'/wrapper','-c',R+'src/engine.cpp','-o',T+'/s.o'],check=True)
    subprocess.run(['gcc','-I'+MV+'/wrapper',T+'/d.c',T+'/s.o','-lstdc++','-lm','-o',T+'/d%d'%nb],check=True)
    open(T+'/k','w').write('\n'.join(p['key'] for p in P))
    lines=subprocess.run([T+'/d%d'%nb,T+'/k']+sets,capture_output=True,text=True).stdout.splitlines()
    val=[];txt=[]
    for p,l in zip(P,lines):
        k,a,dd=l.split('\t'); assert k==p['key']
        if 'options' in p: n=len(p['options'])-1; x=float(a or 0)/n; tx=p['options'][int(float(a or 0))]
        elif p.get('momentary'): x=0;tx=''
        else: x=(float(a or 0)-p['min'])/(p['max']-p['min']); tx=dd or a
        val.append(min(1,max(0,x))); txt.append(tx)
    defs={q['key']:q['value'] for q in t['pageData']['componentDefinitions']['localComponentDefinitions']}
    im=Image.new('RGBA',(1280,628)); miss=set(); cnt=[0,0]
    def V(h): 
        n=int(h.split()[-1]) if h.startswith('Parameter') else -1
        return (val[n],txt[n]) if 0<=n<len(val) else (0,'')
    def vis(h):
        a=h.split('/')
        if a[0]!='IndexedEnabling': return True
        return round(V(a[3])[0]*(int(a[2])-1))==int(a[1])
    def img(fn,w=None,h=None):
        try: i=Image.open(d+'/'+fn).convert('RGBA')
        except Exception: miss.add(fn); return None
        return i.resize((w,h)) if w and i.size!=(w,h) else i
    def col(c): c=c.rjust(8,'0'); return tuple(int(c[i:i+2],16) for i in(2,4,6,0))
    def draw(k,ox,oy,m,clip=None):
        cnt[1]+=1
        if not all(vis(m.get(h,h)) for h in k['bounds']['additionalInvalidatingHandles']): return
        if k['bounds']['whenVisible']=='WhenFocussed': return
        cnt[0]+=1
        x,y,w,h=(int(float(q)) for q in k['bounds']['bounds'].split()); x+=ox;y+=oy
        cd=k['componentData']; D=cd['data']; m2={q['key']:m.get(q['value'],q['value']) for q in k['handle remapping']['map']}
        H=lambda s:(lambda z:m2.get(z,m.get(z,z)))(D[s])
        ty=cd['type']
        if ty in defs: 
            for c in defs[ty]['componentsData']: draw(c,x,y,m2,(x,x+w) if ty.startswith('spSeg') else clip)
            return
        L=Image.new('RGBA',(w,h))
        def text(s,st):
            g=ImageDraw.Draw(L); g.text((w/2,h/2),s,font=font(st['font']['height']),fill=col(st['colour']),anchor='mm')
        if ty=='Slider':
            a=V(H('handleName'))[0]
            if D['sliderType']=='ColourBar':
                yy=2+round((h-4)*(1-a)); z=h//2 if D['isBipolar'] else h-2; a0,b0=sorted((yy,z))
                if b0>a0: ImageDraw.Draw(L).rectangle((2,a0,w-3,b0-1),fill=col(D['valueColour']))
            elif D.get('revealedImage'):
                i=img(D['revealedImage']); t=round(h*(1-a)); L.paste(i.crop((0,t,w,h)),(0,t))
            else:
                i=img(D['thumbImage']); L.paste(i,((w-i.width)//2,round((h-i.height)*(1-a))))
        elif ty=='Envelope':
            q=[V(m.get(D['pitchEnvelope%sHandle'%z]))[0] for z in('Level1','Level2','Level3','Sustain')]; u=(w-7)//5
            B=Image.new('RGBA',(w*4,h*4)); ImageDraw.Draw(B).line([(8+i*u*4,8+(1-a)*(h-4)*4) for i,a in enumerate(q)]+[(8+4*u*4,8+(1-q[3])*(h-4)*4)],fill=col(D['lineColour']),width=D['lineWidth']*4); L=B.resize((w,h),Image.BOX)
        elif ty=='XYPad':
            i=img(D['image']); X,Yy=V(H('xPositionHandle'))[0],V(H('yPositionHandle'))[0]
            L.alpha_composite(i,(round(X*(w-i.width)),round((1-Yy)*(h-i.height))))
        elif ty=='Image':
            i=img(D['image'],w,h); L=i or L
        elif ty=='Button':
            on=V(H('handleName'))[0]>.5; i=img(D['onImage'] if on else D['offImage'],w,h); L=i or L
        elif ty=='Knob' and D['knobType']=='ValueSlider': text(V(H('handleName'))[1],D['textStyle'])
        elif ty=='Label':
            if D['type']=='Value': text(V(H('handleName'))[1],D['textStyle'])
        if clip:
            a,b=max(x,clip[0]),min(x+w,clip[1]); L=L.crop((a-x,0,b-x,h)); x=a
        im.alpha_composite(L,(x,y))
    for c in defs['SHAPEY|SHAPEY']['componentsData']: draw(c,0,0,{})
    im.convert('RGB').save(out); print(v,'parts',cnt[1],'shown',cnt[0],'missing',miss)
go('vst',8,144,S+'/shapey-eq.png',['analyzer=1','b1_on=1','b1_freq=100','b3_freq=330','b3_gain=-60','b4_freq=560','b4_gain=90','b6_freq=800','b6_gain=-50','b7_on=1','b7_gain=40','pick_4=1'])
go('vst5',5,144,S+'/shapey-5-band-eq.png',['theme=2','analyzer=1','b1_on=1','b1_freq=130','b2_on=1','b2_type=5','b2_freq=330','b3_freq=640','b3_gain=80','b4_on=1','b4_gain=40','b4_freq=860','pick_3=1'])
