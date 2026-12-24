"""Fully synthesized soundtrack (no samples, no licence issues), synced to scenes.py."""
import sys, numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
from scenes import SC,SPK,KICK
from timing import CUES,V,VDUR as DUR
SR=48000; N=SR*DUR; t=np.arange(N)/SR; rng=np.random.default_rng(5); mus=np.zeros((2,N)); fx=np.zeros((2,N))
flt=lambda x,f,b,o=2: sosfilt(butter(o,f,b,fs=SR,output='sos'),x)
def put(buf,s,at,g=1,pan=0):
    i=int(at*SR); 
    if i<0: s=s[-i:]; i=0
    n=min(len(s),N-i)
    if n>0: buf[0,i:i+n]+=s[:n]*g*np.sqrt((1-pan)/2); buf[1,i:i+n]+=s[:n]*g*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
# pad + arp: 90 bpm, Am F C G
beat=60/90; bar=4*beat; CH=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]
for b in range(int(DUR/bar)+1):
    ch=CH[b%4]; q=T(bar+1.2); e=np.minimum(q/1.,1)*np.clip((bar+1.2-q)/1.2,0,1)
    for j,m in enumerate(ch):
        for d in(-.08,.07):
            x=sum(np.sin(2*np.pi*hz(m+d)*k*q+k*j)/k**1.7 for k in(1,2,3,4)); put(mus,x*e,b*bar,.05 if j else .1,d*7)
    if 1<=b<DUR/bar-2:
        for i in range(8):
            q=T(.9); m=ch[1:][(i*2)%3]+12*(1+(i%4==3)); put(mus,(np.sin(2*np.pi*hz(m)*q)+.3*np.sin(4*np.pi*hz(m)*q))*np.exp(-q*6),b*bar+i*beat/2,.05,.6*(-1)**i)
        for i in(0,2):
            q=T(.4); put(mus,np.sin(2*np.pi*(48*q+40*(1-np.exp(-q*25))/25))*np.exp(-q*9),b*bar+i*beat,.28)
        for i in range(8): q=T(.05); put(mus,flt(rng.normal(size=len(q)),7000,'high')*np.exp(-q*90),b*bar+(i+.5)*beat/2,.025,.3)
def _whoosh(at,g=.3):
    q=T(.9); n=rng.normal(size=len(q)); e=np.exp(-((q-.45)/.17)**2); put(fx,(flt(n,[300,1500],'band')*(1-q/.9)+flt(n,[1500,6000],'band')*q/.9)*e,at-.45,g)
def _hit(at,g=.7):
    q=T(1.6); put(fx,np.sin(2*np.pi*(38*q+70*(1-np.exp(-q*14))/14))*np.exp(-q*3.2)+.25*flt(rng.normal(size=len(q)),900,'low')*np.exp(-q*14),at,g)
def _zap(at,g=.3):
    q=T(.35); put(fx,np.sin(2*np.pi*(250*q+1900*(1-np.exp(-q*22))/22))*np.exp(-q*11)+.4*flt(rng.normal(size=len(q)),3000,'high')*np.exp(-q*40),at,g)
def _tick(at,g=.12,f=1300,pan=0): q=T(.12); put(fx,np.sin(2*np.pi*f*q)*np.exp(-q*45),at,g,pan)
def _bell(at,m=81,g=.13):
    q=T(1.8); put(fx,sum(np.sin(2*np.pi*hz(m)*k*q)*np.exp(-q*(2.5+k))/k for k in(1,2.76,5.4)),at,g)
def _riser(a,b,g=.16):
    q=T(b-a); u=q/(b-a); put(fx,(np.sin(2*np.pi*(180*q+500*q*u/2))*.4+flt(rng.normal(size=len(q)),2500,'high')*.6)*u**2.5,a,g)
warp=lambda f:lambda at,*k,**w:f(V(at),*k,**w)
hit,zap,tick,bell,whoosh=map(warp,(_hit,_zap,_tick,_bell,_whoosh)); riser=lambda a,b,g=.16:_riser(V(a),V(b),g)
hit(.02,.9); hit(3.3,.8); riser(1.6,3.3); [whoosh(a) for a,_,_ in SC[1:]]
riser(22.3,25.2,.2); [(zap(25.2+1.7*i,.3)) for i in range(3)]; hit(25.2,.6)
[tick(k,.16,900+i*40) for i,k in enumerate(KICK)]; [(zap(s,.35),hit(s,.5)) for s in SPK]
[tick(x,.12,1500) for x in(43.6,43.8,44,45.5,47.2)]; bell(52.4,84); hit(56.1,.7); zap(56.9,.2)
bell(69.3,83); bell(72.8,74); [bell(x,m) for x,m in((76.4,76),(79.4,79),(82.6,83))]; riser(88,89.6); hit(89.7,.7)
[tick(94.1+.2*i,.1,1000+150*i) for i in range(4)]; [bell(99.5+.18*i,76+4*i) for i in range(3)]
for x in(17.6,18.1,18.6,19.6): tick(x,.1,1600)
q=T(1.6); ir=rng.normal(size=(2,len(q)))*np.exp(-q*4.2); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
env=np.convolve(np.abs(fx).max(0),np.ones(4800)/4800,'same'); mus*=1/(1+3.5*env)
# narration: Gemini TTS voice "Charon"; warm EQ, light compression, short room
vo=np.zeros(N)
for f,a,b,at in CUES:
    sr,x=wavfile.read(f'voice/s{f}.wav'); x=x.astype(float)/32768; x=x if x.ndim==1 else x.mean(1)
    a0=max(0,a-.08); x=x[int(a0*sr):int((b+.2)*sr)]; n=int(.03*sr); x[:n]*=np.linspace(0,1,n); m=int(.12*sr); x[-m:]*=np.linspace(1,0,m)
    x=resample_poly(x,SR,sr); i=int((at-(a-a0))*SR); vo[i:i+len(x)]+=x
vo=flt(vo,75,'high'); vo+=.28*flt(vo,[110,240],'band')+.18*flt(vo,[3000,7500],'band')
e=np.sqrt(np.convolve(vo**2,np.ones(1440)/1440,'same')); ref=np.sqrt((vo[e>.02]**2).mean()); vo*=np.minimum(1,(ref*.9/np.maximum(e,1e-6))**.45); vo*=.19/np.sqrt((vo[e>.02]**2).mean())
act=np.convolve((e>.012).astype(float),np.ones(int(.35*SR))/int(.35*SR),'same'); duck=1-.62*np.clip(act*1.6,0,1); mus*=duck; fx*=1-.5*np.clip(act*1.6,0,1)
room=np.stack([fftconvolve(vo,ir[i]*np.exp(-q*3))[:N] for i in(0,1)])
mix=mus+fx; mix=mix+.22*np.array([fftconvolve(flt(mix[i],250,'high'),ir[i])[:N] for i in(0,1)])
bed=mix*.55/np.percentile(np.abs(mix),99.9); mix=bed+vo+.10*room; mix*=np.clip((DUR-t)/1.5,0,1); wavfile.write(sys.argv[1],SR,(np.tanh(mix)*.95*32000).astype(np.int16).T)
