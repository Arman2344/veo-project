"""usage: render.py <narration.mp4> <out.mp4> | render.py <narration.mp4> --still t1,t2 out.png"""
import sys, subprocess, os, tempfile
import multiprocessing as mp
from scenes import *
cv2.setNumThreads(1)
FPS = 30
def envelope(src):
    a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar','12000','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768
    k = 12000//FPS; r = np.sqrt((a[:len(a)//k*k].reshape(-1,k)**2).mean(1)); r = np.convolve(r,[.2,.3,.5],'same'); return np.clip(r/np.percentile(r,97),0,1), len(a)/12000
G = rng(3); ST = np.c_[G.uniform(0,W,170),G.uniform(0,H,170),G.uniform(.8,3.2,170),G.uniform(0,TAU,170),G.uniform(4,26,170)]
yy, xx = np.mgrid[0:H,0:W].astype(np.float32)
VIG = np.clip(1.12-((xx-540)/1080)**2*.75-((yy-860)/1920)**2*.9,0,1)[...,None]
del xx
def background(t, tint):
    s = np.zeros((H//8,W//8,3),np.float32); s[:] = (30,11,5)
    y, x = np.mgrid[0:H//8,0:W//8]; 
    for cx, cy, c, a in ((95+18*math.sin(t*.21),70+20*math.cos(t*.17),tint,46),(35+20*math.cos(t*.13),185,BL,30)):
        s += np.exp(-((x-cx)**2+(y-cy)**2)/(2*52**2))[...,None]*np.array(c[::-1])*a
    return cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR)
def frame(n, t, env, dur):
    n.clear(); e = float(env[min(int(t*FPS),len(env)-1)]); c = n.c
    i = max(k for k in range(10) if t >= CUTS[k]); tint = TINT[i]
    u = clamp((t-CUTS[i])/.5) if i else 1; tint = mix(TINT[i-1],tint,u) if i else tint
    for x, y, r, ph, v in ST:                       # stars
        n.dot((x+v*.35*t)%W,(y-v*t)%H,r,CY if ph<4 else GD,.35+.35*math.sin(t*2+ph))
    for j in range(-9,10): n.line([(540+j*36,1500),(540+j*230,1930)],tint,2,1,.3*(1-abs(j)/11),core=False)   # floor
    for j in range(9): z=((j+t*.8)%9)/9; n.line([(0,1500+430*z**2.2),(W,1500+430*z**2.2)],tint,2,1,.38*z,core=False)
    def cam(k0, a):                                  # zoom + punch + shake
        b = max([pulse(t,x,.55) for x in BEATS if t >= x] or [0]); k = k0*(1+.075*b)
        c.save(); c.translate(540+9*b*math.sin(t*71),700+9*b*math.cos(t*83)); c.scale(k,k); c.translate(-540,-700); n.a = a
    X_ = .36                                         # crossfade with push-in
    if i < 9 and CUTS[i+1]-t < X_/2:
        q = .5+(t-CUTS[i+1])/X_; a, b = i, i+1
    elif i and t-CUTS[i] < X_/2:
        q = .5+(t-CUTS[i])/X_; a, b = i-1, i
    else: q = None
    if q is None: cam(1+.05*(t-CUTS[i])/(CUTS[i+1]-CUTS[i]),1); SCENES[i](n,t,e); c.restore()
    else:
        cam(1.05+.9*q*q,(1-q)**1.4); SCENES[a](n,t,e); c.restore()
        cam(1-.35*(1-q)**2,q**1.4); SCENES[b](n,t,e); c.restore()
    n.a = 1
    fl = max([pulse(t,x,.16) for x in (1.7,20.4,57.75,84.95,106.25,130.05) if t >= x] or [0])
    n.line(rect(60,96,960,8,4),BL,2,1,.35); n.line([(1020,100),(1020-960*t/dur,100)],GD,7); n.dot(1020-960*t/dur,100,10,GD)
    for j in range(5): h=6+26*e*abs(math.sin(t*11+j*1.7)); n.line([(236+j*16,172-h),(236+j*16,172+h)],GD if j%2 else CY,7)
    im = n.bloom(1+.25*e)
    out = np.minimum(background(t,tint)*VIG+im,255)
    if fl > .02: out = np.minimum(out+np.array(tint[::-1])*fl*120,255)
    out = out.astype(np.uint8)
    blit(out,text_img('هوش عمومی مصنوعی؛ راز آینده',40,(235,245,255),weight='Bold',outline=3),590,170)
    for a, b, s in SOURCES:
        if a <= t < b: blit(out,text_img(s,36,(190,225,255),weight='Bold',outline=5),540,1545,1,min(ez(t,a,.4),1-ez(t,b-.25,.25)))
    if 133.5 <= t < 139.6:
        blit(out,text_img('منابع: METR (افق زمانی)، Good_1965، بیانیهٔ CAIS|Grace_et_al_2023,_arXiv:2401.02843',36,(190,225,255),weight='Bold',outline=5),540,1590,1,ez(t,133.5,.4))
    for a, b, s in SUBS:
        if a <= t < b:
            k = .72+.28*back(t,a-.03,.26) if t < a+.3 else 1+.012*e
            blit(out,text_img(s,84,(255,214,40),outline=9),540,1390,k,min(clamp((t-a+.04)/.1),clamp((b-t)/.08)))
    return out
def work(a):
    f0, f1, path, env, dur = a; n = Neon()
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','21','-threads','1','-pix_fmt','yuv420p','-g','60',path],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(frame(n,f/FPS,env,dur).tobytes())
    p.stdin.close(); assert p.wait() == 0; return path
if __name__ == '__main__':
    src = sys.argv[1]; env, dur = envelope(src)
    if sys.argv[2] == '--still':
        ts = [float(x) for x in sys.argv[3].split(',')]; n = Neon()
        ims = [cv2.resize(frame(n,t,env,dur),(360,640),interpolation=cv2.INTER_AREA) for t in ts]
        while len(ims)%6: ims.append(ims[-1]*0)
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])); sys.exit()
    N = int(dur*FPS); tmp = os.environ.get('CHUNKS') or tempfile.mkdtemp(); os.makedirs(tmp,exist_ok=True); step = 180
    jobs = [(a,min(a+step,N),f'{tmp}/{a:05d}.mp4',env,dur) for a in range(0,N,step)]
    with mp.Pool(int(os.environ.get('JOBS',4))) as P:
        for q in P.imap(work,jobs): print(q,flush=True)
    open(f'{tmp}/l.txt','w').write(''.join(f"file '{j[2]}'\n" for j in jobs))
    # the narration stream is copied bit-exact, never re-encoded
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{tmp}/l.txt','-i',src,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',sys.argv[2]],check=True)
