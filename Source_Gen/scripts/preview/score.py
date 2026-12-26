"""Sound for the preview: the teaser's own effects (without its music), the game's recorded mix, and a new score in the teaser's piano/strings voice.
usage: score.py <teaser root> <takes dir> <out.wav>"""
import sys,os,re,subprocess,numpy as np
from scipy.io import wavfile
from edl import timeline,SOUND
TR,TK,OUT=sys.argv[1:]; W=os.path.dirname(os.path.abspath(OUT)); os.makedirs(W+'/a/b',exist_ok=True); os.makedirs(W+'/a/audio',exist_ok=True)
src=open(TR+'/Source_Gen/scripts/audio.py').read()
sfx='\n'.join(l for l in src.split('\n') if not re.match(r'for a in\(\((38,1\.5|62,29\.3)',l)).replace("'../audio/mix.wav'",repr(W+'/teaser_sfx.wav')).replace("'../meshes/walker.json'",repr(TR+'/Source_Gen/meshes/walker.json'))
if not os.path.exists(W+'/teaser_sfx.wav'): exec(compile(sfx,'teaser_sfx','exec'),{})
lib=src[:src.index('duck=env')].replace('T=60','T=150').replace('default_rng(5)','default_rng(11)'); g={}; exec(compile(lib+src[src.index('def f(m)'):src.index('for a in((38,1.5')],'lib','exec'),g)
R,N,M,add,addw,bp,bow,piano,tt,HALL,rng,env=[g[k] for k in 'R N M add addw bp bow piano tt HALL rng env'.split()]
TL=timeline(); at=lambda src,n=0:[r[0] for r in TL if r[1]==src][n]; card=[r[0] for r in TL if r[1]=='CARD']
def boom(a,v=.5,f0=34): n,q=tt(4); x=np.sin(2*np.pi*(f0*q+1.6*(1-np.exp(-q*5))))*np.exp(-q*1.3)*np.minimum(1,q*80); add(x,a,v); addw(bp(rng.normal(size=n),60,500)*np.exp(-q*7),a,v*.12,HALL)
def pulse(a,b,v0,v1,bpm=86):
    t=a
    while t<b-.05:
        v=np.interp(t,[a,b],[v0,v1])
        for o,k in ((0,1),(.17,.6)): n,q=tt(.22); add(np.sin(2*np.pi*(56*q-22*q*q))*np.exp(-q*17)*np.minimum(1,q*250),t+o,v*k)
        t+=60/bpm
def riser(b,D,v): n,q=tt(D); x=bp(rng.normal(size=n),300,3000,1)*(q/D)**3; add(x,b-D,v*.3); addw(x,b-D,v*.06,HALL)
def run(a,b,notes,step,v):
    i=0
    while a<b: piano(notes[i%len(notes)],a,v*(1.15 if i%4==0 else .8)); a+=step; i+=1
# opening
bow(38,1.5,11.5,.8); bow(45,6.5,7,.45); 
for m,a,v in ((62,4.,.5),(65,5.2,.4),(69,8.4,.45),(67,9.6,.4),(62,11.2,.5)): piano(m,a,v)
c1,c2,c3,c4=card
for c in (c1,c2,c3): boom(c+.05,.5)
# the cage: a pulse that tightens, drops out when he looks, then the run for the door
heard=[r for r in TL if r[1]=='cage'][1]; freeze=[r for r in TL if r[1]=='cage'][2]; brk=[r for r in TL if r[1]=='cage'][3]; out=[r for r in TL if r[1]=='cage'][4]
bow(38,c1+1.5,heard[0]+1.5-c1,.55); pulse(c1+4.3,heard[0]+1.5,.12,.26); pulse(heard[0]+1.5,freeze[0]+.4,.3,.42,112); bow(39,heard[0]+1.4,freeze[0]-heard[0],.7); bow(50,heard[0]+1.6,freeze[0]-heard[0]-.2,.35)
bow(38,freeze[0]+3.4,6,.5); riser(brk[0]+1.6,2.2,.8); boom(brk[0]+1.6,.42)
s=60/86/2; run(out[0],c2-.9,(50,57,62,65,62,57),s,1.15); pulse(out[0],c2-.6,.2,.32); bow(38,out[0]-.3,c2-out[0],1.1); bow(53,out[0]+3,c2-out[0]-3,.35)
# Broadway: warmer
a=c2+1.4
for m,o,D,v in ((41,0,9,.6),(48,.3,8.5,.4),(57,1.5,7,.3)): bow(m,a+o,D,v)
for m,o,v in ((65,.4,.6),(69,1.3,.5),(72,2.2,.55),(70,3.6,.45),(69,4.5,.5),(65,5.6,.5)): piano(m,a+o,v)
st1=[r for r in TL if r[1]=='street'][1][0]; run(st1+.2,st1+4.2,(53,60,65,69),s,.42); bl=at('blown'); riser(st1+6,2.4,.6); bow(37,st1+4.2,7,.75); pulse(st1+4.4,bl+1.4,.18,.36,104); boom(bl+1.5,.45)
cl=at('climb'); run(cl+.2,cl+5.4,(57,62,65,69,65,62),s*.98,.45); bow(50,cl,6.5,.35); bow(41,cl,7,.5)
sp=[r for r in TL if r[1]=='street'][2][0]
for m,o,D,v in ((41,0,7,.55),(46,5.2,8,.6),(53,5.4,8,.45),(57,6.5,7,.35)): bow(m,sp+o,D,v)
for m,o,v in ((65,.3,.5),(67,1.2,.45),(69,2.1,.55),(72,3.4,.5),(74,5.4,.65),(72,6.4,.55),(69,7.4,.55),(65,8.8,.6),(65,10.4,.45)): piano(m,sp+o,v)
rg=[r for r in TL if r[1]=='T'][3][0]; bow(38,rg-.4,6.5,.7)
for m,o,v in ((62,2.6,.8),(65,3.6,.6),(69,4.6,.6)): piano(m,rg+o,v)
# cold hands
a=c3+1.5; bow(34,a,9,.75); bow(41,a+1,8,.45)
for m,o,v in ((62,.6,.6),(61,2.,.5),(58,3.4,.5)): piano(m,a+o,v)
md=[r for r in TL if r[1]=='medics']; ss=at('spotted'); pulse(at('cine_night',1)+1.5,md[1][0],.14,.24,92); pulse(md[1][0],md[2][0]+.4,.26,.3,112); pulse(md[2][0]+1,ss+1.1,.2,.46,124); bow(38,md[1][0],11,.7); bow(39,md[2][0],9,.6); bow(51,md[2][0]+2,7,.3); riser(ss+1.05,3,.8); boom(ss+1.1,.3); boom(md[3][0]+.9,.4,30)
bts=[r for r in TL if r[1]=='T'][4][0]; bow(34,bts-.6,7,.6)
# closing: the teaser's own music at its own sync
o=[r for r in TL if r[1]=='T'][5]; o=o[0]-o[2]
for x in ((38,42.2,9.6,.95),(45,43.6,8,.6),(53,46.5,5.6,.5),(34,50.8,5,.9),(41,50.8,5,.5),(38,54.2,8.5,1.1),(45,54.2,8.5,.6),(54,54.4,8,.45)): bow(x[0],x[1]+o,*x[2:])
for x in ((74,43.0,.6),(69,44.6,.6),(65,46.2,.7),(67,47.8,.7),(62,49.4,.8),(65,51.6,.7),(62,53.0,.7),(50,54.3,1.2),(62,54.3,.8),(69,55.7,.6),(66,57.0,.6),(62,60.6,.6),(50,60.6,.8)): piano(x[0],x[1]+o,x[2])
boom(54.25+o,.5)
music=bp(M,28,None); music/=np.abs(music).max()
# effects and game sound, 60 ms joins; sound leads and trails each picture cut a little so cuts do not click
fx=np.zeros((N,2)); game=np.zeros((N,2)); cache={}
def load(s):
    if s not in cache:
        p=W+'/teaser_sfx.wav' if s=='T' else W+f'/{s}.wav'
        if s!='T': subprocess.run(['ffmpeg','-v','error','-y','-i',f'{TK}/{s}.wav' if os.path.exists(f'{TK}/{s}.wav') else f'{TK}/{s}.mkv','-ar',str(R),'-ac','2',p],check=True)
        r,x=wavfile.read(p); assert r==R; cache[s]=x/32768.
    return cache[s]
CUES=[c for i,(t,s,a,d) in enumerate(TL) for c in ([(t+o,x,b,n) for x,b,o,n in SOUND[i]] if i in SOUND else [(t,s,a,d)])]
for t,s,a,d in CUES:
    if s=='CARD': continue
    x=load(s); pre=min(.12,a,t); post=.2; i=int((a-pre)*R); y=x[i:int((a+d+post)*R)].copy(); n=len(y); k=np.arange(n)/R; y*=(np.clip(k/pre if pre else 1+k,0,1)*np.clip((n/R-k)/post,0,1))[:,None]
    j=int((t-pre)*R); y=y[:N-j]; (fx if s=='T' else game)[j:j+len(y)]+=y*(1.35 if s=='T' else 1.)
lv=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); print('levels dB music %.1f teaser %.1f game %.1f'%(lv(music),lv(fx),lv(game)))
e=np.sqrt(np.maximum(1e-9,g['bp'](np.r_[(game**2).sum(1)],None,3))); duck=1-.62*np.clip(e/.10,0,1)
# find every spoken line in the game mix by matching the original recordings, then dip the music and lift the voice there
import glob; from scipy.signal import fftconvolve; vo=np.zeros(N); mono=bp(game.sum(1),200,4000)
for p in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../../audio/VO_*.wav')):
    r,v=wavfile.read(p); v=(v if v.ndim==1 else v.mean(1))/32768.
    if r!=R:
        from scipy.signal import resample_poly; v=resample_poly(v,R,r)
    v=bp(v,200,4000); K=int(1.0*R); hits=[]
    for part in range(0,len(v)-K//2,K):   # a cut may keep only part of a line
        u=v[part:part+K]; c=fftconvolve(mono,u[::-1])[len(u)-1:]; en=np.sqrt(np.maximum(1e-6,fftconvolve(mono**2,np.ones(len(u)))[len(u)-1:])*(u**2).sum()); q=c/en; i=int(q.argmax())
        if q[i]>.3: hits.append(round(i/R,1)); vo[max(0,i-R//6):i+len(u)+R//8]=1
    if hits: print('voice',os.path.basename(p)[3:-4],hits)
vo=np.convolve(vo[::480],np.hanning(41)/np.hanning(41).sum(),'same'); vo=np.interp(np.arange(N),np.arange(len(vo))*480,vo); duck*=1-.6*vo; game*=(1+.75*vo)[:,None]; fx*=(1-.4*vo)[:,None]
MG=float(os.environ.get('MUSIC','0.45')); mix=music*MG*duck[:,None]+fx+game*float(os.environ.get('GAME','2.0')); k=np.arange(N)/R; mix*=np.clip((150-k)/1.6,0,1)[:,None]*np.clip(k/.8,0,1)[:,None]
wavfile.write(W+'/raw.wav',R,(np.tanh(mix*.8)/np.tanh(.8*1.6)*32767*.8).clip(-32767,32767).astype(np.int16))
m=subprocess.run(['ffmpeg','-hide_banner','-i',W+'/raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; import json; j=json.loads(m[m.rindex('{'):m.rindex('}')+1]); print('raw loudness',j['input_i'],'peak',j['input_tp'],'range',j['input_lra'])
gain=-14.7-float(j['input_i']); subprocess.run(['ffmpeg','-v','error','-y','-i',W+'/raw.wav','-af',f'volume={gain}dB,alimiter=limit=0.74:attack=3:release=80:level=0','-ar',str(R),'-c:a','pcm_s16le',OUT],check=True)
print('per 10 s dB',[round(float(lv(np.asarray(wavfile.read(OUT)[1][i*R:(i+10)*R]/32768.))),1) for i in range(0,150,10)])
