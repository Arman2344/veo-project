"""Neon drawing toolkit: pycairo strokes + bloom, RTL text through Pillow/raqm."""
import math, os
from functools import lru_cache
import cairo, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
CYAN=(.13,.88,1); BLUE=(.25,.5,1); TEAL=(.1,1,.78); VIO=(.66,.42,1); PINK=(1,.42,.78)
RED=(1,.27,.4); YEL=(1,.86,.2); WHITE=(1,1,1); GREEN=(.3,1,.5); GREY=(.55,.65,.85)

def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def ramp(t,a,b): return ease((t-a)/(b-a))
def pop(t,a,d=.35):
    x=clamp((t-a)/d)
    return 0 if x<=0 else 1+2.2*(x-1)**3+1.2*(x-1)**2
def mix(a,b,k): return tuple(a[i]+(b[i]-a[i])*k for i in range(3))

def smooth(pts,n=14,closed=False):
    """Catmull-Rom through pts."""
    p=np.array(pts,float)
    q=np.vstack([p[-1],p,p[0],p[1]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    out=[]; u=np.linspace(0,1,n,endpoint=False)[:,None]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        out.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3))
    out.append(q[-2][None])
    return np.vstack(out)

def at(pts,k):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; s=clamp(k)*d[-1]
    return float(np.interp(s,d,pts[:,0])),float(np.interp(s,d,pts[:,1]))

def path(c,pts,p=1.):
    if p<1:
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; s=p*d[-1]
        n=int(np.searchsorted(d,s)); pts=np.vstack([pts[:max(n,1)],at(pts,p)])
    c.new_path(); c.move_to(*pts[0])
    for q in pts[1:]: c.line_to(*q)

def stroke(c,pts,col,w=5,p=1.,a=1.,core=.75):
    if p<=0 or a<=0: return
    pts=np.asarray(pts,float); path(c,pts,p)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*col,a*.18); c.set_line_width(w*2.6); c.stroke_preserve()
    c.set_source_rgba(*col,a); c.set_line_width(w); c.stroke_preserve()
    if core: c.set_source_rgba(1,1,1,a*core); c.set_line_width(max(1,w*.3)); c.stroke()
    c.new_path()

def circ(x,y,r,n=72,a0=-math.pi/2):
    th=np.linspace(a0,a0+2*math.pi,n); return np.c_[x+r*np.cos(th),y+r*np.sin(th)]
def rrect(x,y,w,h,r):
    o=[]
    for cx,cy,s in((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):
        th=np.radians(np.linspace(s,s+90,10)); o.append(np.c_[cx+r*np.cos(th),cy+r*np.sin(th)])
    o=np.vstack(o); return np.vstack([o,o[:1]])
def fill(c,pts,col,a):
    path(c,np.asarray(pts)); c.close_path(); c.set_source_rgba(*col,a); c.fill()
def glow(c,x,y,r,col,a=1.):
    if a<=0 or r<=0: return
    g=cairo.RadialGradient(x,y,0,x,y,r)
    g.add_color_stop_rgba(0,1,1,1,a); g.add_color_stop_rgba(.25,*col,a*.8); g.add_color_stop_rgba(1,*col,0)
    c.set_source(g); c.new_path(); c.arc(x,y,r,0,7); c.fill()
def dot(c,x,y,r,col,a=1.):
    c.new_path(); c.arc(x,y,r,0,7); c.set_source_rgba(*col,a); c.fill()

@lru_cache(None)
def font(size,wt): return ImageFont.truetype(f'{HERE}/fonts/Vazirmatn-{wt}.ttf',size,layout_engine=ImageFont.Layout.RAQM)
def is_fa(s): return (s[-1:]==':' and s[0]>'\u0600') or any('\u0600'<=ch<='\u06ff' and not '۰'<=ch<='۹' and ch!='٫' for ch in s)
def kw(s): return dict(direction='rtl',language='fa') if is_fa(s) else dict(direction='ltr')

def to_surface(im):
    a=np.asarray(im).astype(np.float32); al=a[...,3:]/255
    b=np.dstack([a[...,2::-1]*al,a[...,3]]).round().astype(np.uint8).copy(order='C')
    return cairo.ImageSurface.create_for_data(b,cairo.FORMAT_ARGB32,b.shape[1],b.shape[0])

@lru_cache(4000)
def text_surf(s,size,col,wt,ol):
    f=font(size,wt); pad=ol+8; w=int(f.getlength(s,**kw(s)))+2*pad; h=int(size*1.75)+2*pad
    im=Image.new('RGBA',(w,h),(0,0,0,0)); c8=tuple(int(v*255) for v in col)
    ImageDraw.Draw(im).text((pad,h//2),s,font=f,fill=c8,anchor='lm',stroke_width=ol,stroke_fill=(3,6,20),**kw(s))
    return to_surface(im),w,h

def text(c,s,x,y,size=40,col=WHITE,a=1.,wt='Bold',ol=0,anchor='m',scale=1.):
    if a<=0 or scale<=0: return
    sf,w,h=text_surf(s,size,col,wt,ol)
    c.save(); c.translate(x,y); c.scale(scale,scale)
    ox={'m':-w/2,'l':0,'r':-w}[anchor]
    c.set_source_surface(sf,ox,-h/2); c.paint_with_alpha(clamp(a)); c.restore()

@lru_cache(None)
def sub_surf(s,size=74,maxw=930):
    """*word* = cyan keyword. Lines are laid out right-to-left by hand; NBSP keeps Latin runs whole."""
    f=font(size,'Black'); toks=[]; key=False
    for part in s.split('*'):
        for w in ([part.replace(' ','\u00a0')] if key else part.split(' ')):
            if w: toks.append((w,key))
        key=not key
    # punctuation directly after a keyword sticks to it
    merged=[]
    for w,k in toks:
        if merged and w in('؟','،','!',':','...','.'): merged[-1]=(merged[-1][0]+w,merged[-1][1])
        else: merged.append((w,k))
    sp=f.getlength(' '); wid=lambda w:f.getlength(w,**kw(w))
    total=sum(wid(w)+sp for w,_ in merged)-sp
    target=maxw if total<=maxw else max(total/2*1.08,max(wid(w) for w,_ in merged))
    lines=[[]]; cur=0
    for w,k in merged:
        ww=wid(w)
        if lines[-1] and cur+ww>target: lines.append([]); cur=0
        lines[-1].append((w,k,ww)); cur+=ww+sp
    if (len(lines)>2 or max(sum(q[2]+sp for q in l) for l in lines)>maxw+sp) and size>50: return sub_surf(s,size-4,maxw)
    lh=int(size*1.42); im=Image.new('RGBA',(W,lh*len(lines)+50),(0,0,0,0)); d=ImageDraw.Draw(im)
    for pas in(0,1):
        for i,l in enumerate(lines):
            x=W/2+(sum(q[2] for q in l)+sp*(len(l)-1))/2; y=25+lh*i+lh//2
            for w,k,ww in l:
                x-=ww
                d.text((x,y),w,font=f,fill=((40,235,255) if k else (255,222,40)),anchor='lm',
                       stroke_width=9 if pas==0 else 0,stroke_fill=(3,6,20),**kw(w))
                x-=sp
    return to_surface(im),im.size

def bloom(arr):
    s=cv2.resize(arr,(W//4,H//4),interpolation=cv2.INTER_AREA)
    b1=cv2.GaussianBlur(s,(0,0),3); s2=cv2.resize(s,(W//8,H//8),interpolation=cv2.INTER_AREA)
    b2=cv2.resize(cv2.GaussianBlur(s2,(0,0),8),(W//4,H//4))
    return cv2.resize(cv2.addWeighted(b1,.75,b2,.75,0),(W,H),interpolation=cv2.INTER_LINEAR)
