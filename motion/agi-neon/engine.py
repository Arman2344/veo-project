"""Small neon line-art engine: pycairo strokes + OpenCV bloom + Pillow RTL text."""
import math, os, functools
import cairo, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_DIR = os.environ.get('FONT_DIR', 'fonts')
CY, BL, TQ, VI, PK = (.16,.86,1), (.25,.5,1), (.2,1,.78), (.62,.36,1), (1,.36,.72)
RD, GD, GR, WH = (1,.2,.28), (1,.78,.18), (.25,1,.5), (.9,.96,1)
TAU = 2*math.pi

clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ez(t, a, d=.6):            # ease-out progress starting at a, lasting d
    x = clamp((t-a)/d); return 1-(1-x)**3
def back(t, a, d=.45):         # pop with overshoot
    x = clamp((t-a)/d)-1; return 0 if t <= a else 1+2.4*x**3+1.4*x*x
def pulse(t, a, d=.5):
    return 0 if t < a else math.exp(-(t-a)/d*3)
def mix(a, b, k): return tuple(a[i]+(b[i]-a[i])*k for i in range(3))
def rng(s): return np.random.default_rng(s)

def smooth(P, closed=False, n=10):
    P = [np.array(p, float) for p in P]; m = len(P); out = []
    g = (lambda i: P[i % m]) if closed else (lambda i: P[max(0, min(m-1, i))])
    for i in range(m if closed else m-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for k in range(n):
            u = k/n
            out.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    out.append(P[0] if closed else P[-1]); return np.array(out)
def mirror(h):                 # half contour (x>=0) -> closed symmetric contour
    return np.array(list(h)+[(-x, y) for x, y in reversed(list(h))])
def circ(x, y, r, a0=-90, a1=270, n=64):
    a = np.radians(np.linspace(a0, a1, n)); return np.c_[x+r*np.cos(a), y+r*np.sin(a)]
def rect(x, y, w, h, r=0):
    if not r: return np.array([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)], float)
    o = [circ(x+w-r, y+r, r, -90, 0, 8), circ(x+w-r, y+h-r, r, 0, 90, 8),
         circ(x+r, y+h-r, r, 90, 180, 8), circ(x+r, y+r, r, 180, 270, 8)]
    o = np.concatenate(o); return np.r_[o, o[:1]]

@functools.lru_cache(400)
def text_img(s, size, col=(255,255,255), hi=(41,219,255), weight='Black', outline=0, maxw=960):
    """RTL text; *word* is drawn in the highlight color, | breaks a line."""
    f = ImageFont.truetype(f'{FONT_DIR}/Vazirmatn-{weight}.ttf', size, layout_engine=ImageFont.Layout.RAQM)
    kw = dict(direction='rtl', language='fa'); sp = f.getlength(' ')*1.05
    lines = []
    for ln in s.split('|'):
        ws = [(w.replace('*', '').replace('_', ' '), w.startswith('*')) for w in ln.split()]
        lines.append([(w, h, f.getlength(w, **kw)) for w, h in ws])
    wd = [sum(x[2] for x in l)+sp*(len(l)-1) for l in lines]
    if max(wd) > maxw: return text_img(s, int(size*maxw/max(wd))-1, col, hi, weight, outline, maxw)
    pad = outline*2+12; lh = int(size*1.45)
    im = Image.new('RGBA', (int(max(wd))+2*pad, lh*len(lines)+2*pad)); d = ImageDraw.Draw(im)
    for ps in ((1, 0) if outline else (0,)):
        for i, l in enumerate(lines):
            x = im.width/2+wd[i]/2
            for w, h, lw in l:
                x -= lw
                c = (2,5,16,255) if ps else (*(hi if h else col), 255)
                d.text((x, pad+i*lh+lh/2), w, font=f, fill=c, anchor='lm', stroke_width=outline if ps else 0,
                       stroke_fill=c, **kw)
                x -= sp
    return np.array(im)

@functools.lru_cache(200)
def mask_surf(s, size, weight):
    a = text_img(s, size, weight=weight, maxw=2000)[:, :, 3]; h, w = a.shape
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    b = np.zeros((h, st), np.uint8); b[:, :w] = a
    return cairo.ImageSurface.create_for_data(b, cairo.FORMAT_A8, w, h, st), w, h, b

class Neon:
    def __init__(s):
        s.buf = np.zeros((H, W, 4), np.uint8)
        s.surf = cairo.ImageSurface.create_for_data(s.buf, cairo.FORMAT_RGB24, W, H)
        s.c = cairo.Context(s.surf); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
        s.a = 1.
    def clear(s): s.buf[:] = 0
    class _T:
        def __init__(q, n, x, y, k, r, a): q.n, q.v = n, (x, y, k, r, a)
        def __enter__(q):
            x, y, k, r, a = q.v; c = q.n.c; c.save(); c.translate(x, y); c.rotate(math.radians(r))
            k = max(k, 1e-3); c.scale(k, k); q.o = q.n.a; q.n.a *= clamp(a)
        def __exit__(q, *e): q.n.c.restore(); q.n.a = q.o
    def at(s, x=0, y=0, k=1, r=0, a=1): return s._T(s, x, y, k, r, a)
    def path(s, P, p=1):
        P = np.asarray(P, float); c = s.c
        if p < 1:
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1]*max(p, 0)
            i = int(np.searchsorted(d, L)); i = max(1, min(i, len(P)-1))
            u = (L-d[i-1])/max(d[i]-d[i-1], 1e-6); P = np.r_[P[:i], [P[i-1]+(P[i]-P[i-1])*u]]
        c.move_to(*P[0])
        for q in P[1:]: c.line_to(*q)
    def line(s, P, col, w=5, p=1, a=1, core=True):
        a *= s.a
        if p <= 0 or a <= .004: return
        c = s.c; c.set_operator(cairo.OPERATOR_ADD); s.path(P, p)
        c.set_source_rgba(*col, .22*a); c.set_line_width(w*3); c.stroke_preserve()
        c.set_source_rgba(*col, .95*a); c.set_line_width(w)
        if core: c.stroke_preserve(); c.set_source_rgba(1, 1, 1, .6*a); c.set_line_width(w*.34)
        c.stroke()
    def fill(s, P, col, a=.15):
        c = s.c; c.set_operator(cairo.OPERATOR_ADD); s.path(P); c.close_path()
        c.set_source_rgba(*col, a*s.a); c.fill()
    def black(s, P, a=.93):        # occlude what is behind a shape
        c = s.c; c.set_operator(cairo.OPERATOR_OVER); s.path(P); c.close_path()
        c.set_source_rgba(0, 0, 0, a*s.a); c.fill()
    def dot(s, x, y, r, col, a=1):
        c = s.c; c.set_operator(cairo.OPERATOR_ADD); c.arc(x, y, max(r, .1), 0, TAU)
        c.set_source_rgba(*mix(col, (1,1,1), .35), clamp(a*s.a)); c.fill()
    def dots(s, P, r, col, a=1):
        c = s.c; c.set_operator(cairo.OPERATOR_ADD); c.set_line_width(r*2)
        for x, y in P: c.move_to(x, y); c.line_to(x+.01, y)
        c.set_source_rgba(*col, clamp(a*s.a)); c.stroke()
    def spot(s, x, y, r, col, a=.3):
        g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, clamp(a*s.a)); g.add_color_stop_rgba(1, *col, 0)
        s.c.set_operator(cairo.OPERATOR_ADD); s.c.set_source(g); s.c.arc(x, y, r, 0, TAU); s.c.fill()
    def text(s, t, x, y, size, col, a=1, k=1, weight='Black'):
        m, w, h, _ = mask_surf(t, size, weight); c = s.c
        if k <= 0 or a*s.a <= .004: return
        c.save(); c.translate(x, y); c.scale(k, k); c.set_operator(cairo.OPERATOR_ADD)
        c.set_source_rgba(*mix(col, (1,1,1), .25), clamp(a*s.a)); c.mask_surface(m, -w/2, -h/2); c.restore()
    def ring(s, x, y, r, col, w=4, a=1): s.line(circ(x, y, max(r, 1)), col, w, 1, a, core=a > .5)
    def shock(s, x, y, t, t0, col, R=900, d=.9):
        u = (t-t0)/d
        if 0 < u < 1: s.ring(x, y, R*(1-(1-u)**3), col, 14*(1-u)+2, (1-u)**1.3)
    def burst(s, x, y, t, t0, col, n=40, R=600, d=1.2, seed=1):
        u = (t-t0)/d
        if not 0 < u < 1: return
        g = rng(seed); an = g.uniform(0, TAU, n); sp = g.uniform(.3, 1, n); e = 1-(1-u)**3
        for q, v in zip(an, sp):
            r0, r1 = R*v*e, R*v*max(e-.09, 0)
            s.line([(x+r1*math.cos(q), y+r1*math.sin(q)), (x+r0*math.cos(q), y+r0*math.sin(q))], col, 5, 1, 1-u)
    def flow(s, P, t, col, n=5, speed=.35, r=6, a=1):   # particles running along a path
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        for i in range(n):
            u = ((t*speed+i/n) % 1)*d[-1]
            s.dot(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]), r, col, a*math.sin(math.pi*u/d[-1])**.4)
    def bloom(s, gain=1.):
        b = s.buf[:, :, :3]
        q = cv2.resize(b, (W//4, H//4), interpolation=cv2.INTER_AREA)
        g1 = cv2.GaussianBlur(q, (0, 0), 4)
        e = cv2.resize(q, (W//16, H//16), interpolation=cv2.INTER_AREA)
        g2 = cv2.resize(cv2.GaussianBlur(e, (0, 0), 5), (W//4, H//4), interpolation=cv2.INTER_LINEAR)
        g = cv2.resize(cv2.addWeighted(g1, .85*gain, g2, 1.0*gain, 0), (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.add(b, g)

def blit(img, spr, cx, cy, k=1., a=1.):
    """Alpha-composite an RGBA sprite centred at (cx,cy) onto a BGR frame."""
    if a <= 0 or k <= 0: return
    if abs(k-1) > .004: spr = cv2.resize(spr, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    h, w = spr.shape[:2]; x, y = int(cx-w/2), int(cy-h/2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x+w, W), min(y+h, H)
    if x0 >= x1 or y0 >= y1: return
    s = spr[y0-y:y1-y, x0-x:x1-x]; al = s[:, :, 3:4].astype(np.float32)*(a/255)
    r = img[y0:y1, x0:x1]; r[:] = (r*(1-al)+s[:, :, 2::-1]*al).astype(np.uint8)
