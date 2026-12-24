"""python3 render.py out.mp4 [t0 t1]   |   python3 render.py --stills dir t1 t2 ..."""
import sys, subprocess
from multiprocessing import Pool
from scenes import *
from timing import U,VDUR
def background():
    y,x=np.mgrid[0:H,0:W].astype(np.float32); b=np.zeros((H,W,3),np.float32); b[:]=(26,9,5)
    for cx,cy,r,col in((180,420,850,(70,18,42)),(920,1350,900,(72,42,6))):
        b+=np.exp(-((x-cx)**2+(y-cy)**2)/(r*r)*2.2)[...,None]*np.array(col,np.float32)
    b[24::54,24::54]+=38; b[25::54,24::54]+=22; b[24::54,25::54]+=22
    b+=np.random.default_rng(0).uniform(-1,1,b.shape); return np.dstack([b.clip(0,255),np.zeros((H,W))]).astype(np.uint8)
r=np.random.default_rng(2); STARS=r.uniform(0,1,(150,5))
ND=r.uniform((0,0),(W,H),(34,2)); ED=[(i,j) for i in range(34) for j in np.argsort(np.hypot(*(ND-ND[i]).T))[1:4] if i<j]
def bgnet(c,t):
    pos=ND+np.c_[np.sin(t*.25+np.arange(34)),np.cos(t*.21+np.arange(34)*2)]*22
    for n,(i,j) in enumerate(ED):
        c.move_to(*pos[i]); c.line_to(*pos[j]); c.set_source_rgba(*BLUE,.13); c.set_line_width(2); c.stroke()
        k=(t*.28+n*.27)%2
        if k<1: q=pos[i]+(pos[j]-pos[i])*k; dot(c,*q,4,CYAN,.35*math.sin(k*math.pi))
    for q in pos: dot(c,*q,5,VIO,.25)
    for a,b,s,f,d in STARS: dot(c,(a*W+t*(6+10*d))%W,(b*H-t*(4+8*s))%H,1+2.2*s,(.8,.9,1),.15+.5*(.5+.5*math.sin(t*(1+3*f)+a*40)))
BG=None
def frame(t,tv=None):
    global BG
    if BG is None: BG=background()
    L=np.zeros((H,W,4),np.uint8); sf=cairo.ImageSurface.create_for_data(L,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(sf)
    c.set_source_rgb(0,0,0); c.paint(); bgnet(c,t if tv is None else tv)
    for i,(a,b,f) in enumerate(SC):
        al=(ramp(t,a-.25,a+.25) if i else 1.)*(1-ramp(t,b-.25,b+.25) if i<len(SC)-1 else 1.)
        if al<=.004: continue
        z=1+.045*(t-a)/(b-a)
        for pt,am in PUNCH:
            if t>=pt: z+=am*math.exp(-(t-pt)*6)
        z-=.02; c.save(); c.translate(W/2,780); c.scale(z,z); c.translate(-W/2,-780)
        if al<.999: c.push_group()
        f(c,t)
        if al<.999: c.pop_group_to_source(); c.paint_with_alpha(al)
        c.restore()
    sf.flush(); out=cv2.add(cv2.add(BG,L),bloom(L))
    if t<.25: out=cv2.addWeighted(out,1,np.full_like(out,255),.55*(1-t/.25),0)
    if t>DUR-.6: out=cv2.convertScaleAbs(out,alpha=clamp((DUR-t)/.6))
    out=out.copy(order='C'); s2=cairo.ImageSurface.create_for_data(out,cairo.FORMAT_RGB24,W,H); c=cairo.Context(s2)
    for a,b,s in SUBS:
        if a<=t<b:
            im,(w,h)=sub_surf(s); k=max(pop(t,a,.28),.01); al=min(1,(t-a)*8+.1,(b-t)*8)
            c.save(); c.translate(W/2,1405); c.scale(.8+.2*k,.8+.2*k); c.set_source_surface(im,-w/2,-h/2); c.paint_with_alpha(clamp(al)); c.restore()
    s2.flush(); return out
def chunk(a):
    n0,n1,fn=a; cv2.setNumThreads(1)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-threads','1','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for n in range(n0,n1): p.stdin.write(frame(U(n/FPS),n/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; print(fn,flush=True); return fn
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for v in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/f{float(v):06.2f}.png',frame(U(float(v)),float(v))[...,:3])
    else:
        import tempfile; d=tempfile.mkdtemp(); N=VDUR*FPS; st=240
        with Pool() as po: fs=po.map(chunk,[(i,min(i+st,N),f'{d}/{i:05d}.mp4') for i in range(0,N,st)],1)
        open(f'{d}/l.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
        subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{d}/l.txt','-c','copy',sys.argv[1]])
