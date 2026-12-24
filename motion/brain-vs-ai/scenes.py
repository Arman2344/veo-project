from core import *
rng=np.random.default_rng(11)

# (start, end, phrase) — *keyword*
SUBS=[(0.3,3.3,'هوش مصنوعی از *مغز انسان* الهام گرفته'),(3.3,6.9,'اما آیا واقعاً *مثل هم* کار می‌کنند؟'),
(7.2,10.8,'یک نورون در مغز، یک نورون در *هوش مصنوعی*'),(10.8,14.8,'هر دو چند ورودی می‌گیرند و *جمع* می‌کنند'),
(15.2,18.7,'سلول عصبی سیگنال‌های *برقی* و *شیمیایی* می‌گیرد'),(18.7,21.8,'و اثر آن‌ها را *با گذشت زمان* جمع می‌کند'),
(21.8,25,'اگر ولتاژ غشا به *آستانه* برسد...'),(25,28.8,'یک ضربهٔ برقی می‌فرستد: *پتانسیل عمل*'),
(29.2,32.4,'مدل ریاضی ساده‌اش: *Leaky Integrate-and-Fire*'),(32.4,35.4,'هر سیگنال، ولتاژ را *بالا* می‌برد'),
(35.4,38.4,'بین سیگنال‌ها، بخشی از آن *نشت* می‌کند'),(38.4,41.8,'به آستانه رسید؟ *شلیک* و شروع دوباره'),
(42.2,45.4,'هر ورودی در یک *وزن* ضرب می‌شود'),(45.4,48.8,'نتیجه‌ها جمع می‌شوند و *بایاس* اضافه می‌شود'),
(48.8,52.2,'بعد از *تابع فعال‌سازی* می‌گذرد، مثل سیگموید'),(52.2,55.8,'خروجی سیگموید: عددی *بین صفر و یک*'),
(56.2,58.8,'اما شباهت، *برابری* نیست!'),(58.8,62,'مغز: پالس‌هایی که *زمان* آن‌ها مهم است'),
(62,65,'شبکهٔ معمولی: *عدد* و عملیات ریاضی'),
(65.2,68.8,'مغز از *زمان‌بندی* پالس‌ها هم یاد می‌گیرد'),(68.8,72.2,'اول فرستنده، بعد گیرنده: پیوند *قوی‌تر*'),
(72.2,75.8,'ترتیب برعکس: پیوند *ضعیف‌تر*'),
(76.2,79.4,'۱۹۰۷: *لاپیک* و مدل تحریک عصب'),(79.4,82.6,'۱۹۴۳: مدل ریاضی *مک‌کالک و پیتس*'),
(82.6,86,'امروز: شبکه‌های *اسپایکی* به مغز نزدیک‌تر می‌شوند'),
(86.2,89.6,'برای هوش پیشرفته‌تر باید مغز را *کپی* کنیم؟'),(89.6,93.8,'یا بدون تقلید، از آن *جلو* بزنیم؟')]

# ---------- brain (side view, front = left) ----------
_o=np.array([(-.95,.05),(-.93,-.22),(-.77,-.5),(-.46,-.71),(-.1,-.79),(.28,-.75),(.62,-.59),(.85,-.33),(.95,-.02),
 (.88,.2),(.66,.31),(.4,.33),(.15,.42),(-.15,.5),(-.42,.47),(-.57,.36),(-.55,.23),(-.72,.27),(-.9,.2)])
OUT=smooth(_o,16,True)
_n=np.gradient(OUT,axis=0); _n/=np.hypot(*_n.T)[:,None]+1e-9
_l=np.r_[0,np.cumsum(np.hypot(*np.diff(OUT,axis=0).T))]
OUT=OUT+np.c_[_n[:,1],-_n[:,0]]*(np.abs(np.sin(_l*math.pi/.21))*.03)[:,None]
SULCI=[smooth(p,12) for p in [
 [(-.54,.24),(-.3,.13),(0,.03),(.27,-.08),(.4,-.2)],[(.04,-.77),(-.01,-.57),(.07,-.38),(-.02,-.2),(.02,-.05)],
 [(-.18,-.74),(-.2,-.56),(-.13,-.4),(-.21,-.22),(-.16,-.06)],[(.25,-.73),(.2,-.55),(.28,-.4),(.2,-.24)],
 [(-.3,-.58),(-.5,-.5),(-.66,-.36),(-.8,-.25)],[(-.26,-.33),(-.46,-.28),(-.6,-.13),(-.82,-.06)],
 [(-.3,-.05),(-.46,-.02),(-.56,.1),(-.78,.1)],[(.34,-.42),(.5,-.48),(.62,-.36),(.78,-.3)],
 [(-.38,.3),(-.12,.23),(.16,.16),(.4,.04),(.56,-.1)],[(-.3,.41),(-.02,.35),(.25,.27),(.5,.18)],
 [(.86,-.14),(.7,-.08),(.62,.04),(.74,.14)],[(.5,-.6),(.44,-.5),(.5,-.42)],[(-.55,-.62),(-.44,-.52)],[(.48,-.24),(.62,-.2),(.7,-.22)]]]
CEREB=smooth([(.36,.36),(.6,.36),(.82,.3),(.88,.44),(.76,.6),(.55,.65),(.38,.56)],12,True)
FOLIA=[smooth(p,10) for p in [[(.38,.43),(.6,.44),(.84,.38)],[(.38,.49),(.6,.51),(.84,.46)],[(.42,.56),(.6,.58),(.78,.54)]]]
STEM=[smooth(p,10) for p in [[(.1,.44),(.17,.58),(.22,.75),(.27,.92)],[(.35,.5),(.37,.65),(.4,.78),(.43,.9)]]]
CIRC=[]
_r=np.random.default_rng(4)
for i in range(22):
    y=-.72+i*.055; x=.0; pts=[(x,y)]
    for _ in range(3):
        x+=_r.uniform(.12,.3); pts.append((x,y)); d=_r.choice([-1,1])*_r.uniform(.03,.08); x+=abs(d); y+=d; pts.append((x,y))
    CIRC.append(np.array(pts))
def inside(p): return cv2.pointPolygonTest(OUT.astype(np.float32),(float(p[0]),float(p[1])),False)>=0
CIRC=[np.array([q for q in c if inside(q)]) for c in CIRC]; CIRC=[c for c in CIRC if len(c)>1]
def brain(c,x,y,s,p,t,col=CYAN,half=False,a=1.):
    T=lambda q:np.asarray(q)*s+(x,y)
    def organic(cl):
        fill(c,T(OUT),cl,.07*a*p); stroke(c,T(OUT),cl,7,ramp(p,0,.7),a)
        for i,q in enumerate(SULCI): stroke(c,T(q),mix(cl,VIO,.35),4.5,ramp(p,.2+.03*i,.6+.03*i),a*.9)
        stroke(c,T(np.vstack([CEREB,CEREB[:1]])),VIO,5,ramp(p,.4,.9),a)
        for q in FOLIA: stroke(c,T(q),VIO,3,ramp(p,.6,1),a*.7)
        for q in STEM: stroke(c,T(q),cl,5,ramp(p,.5,1),a*.9)
    if not half: organic(col); return
    c.save(); c.rectangle(x-2*s,y-2*s,2*s-8,4*s); c.clip(); organic(PINK); c.restore()
    c.save(); c.rectangle(x+8,y-2*s,2*s,4*s); c.clip()
    fill(c,T(OUT),CYAN,.07*p*a); stroke(c,T(OUT),CYAN,7,ramp(p,0,.7),a)
    stroke(c,T(np.vstack([CEREB,CEREB[:1]])),CYAN,5,ramp(p,.4,.9),a)
    for q in STEM: stroke(c,T(q),CYAN,5,ramp(p,.5,1),a*.9)
    for i,q in enumerate(CIRC):
        k=ramp(p,.2+.02*i,.5+.02*i); stroke(c,T(q),mix(BLUE,CYAN,i%3/2),4,k,a)
        if k>=1: dot(c,*T(q[-1]),7,CYAN,a); dot(c,*T(q[-1]),3,WHITE,a); glow(c,*at(T(q),(t*.5+i*.37)%1),20,CYAN,a)
    c.restore()
    k=ramp(p,.1,.5); stroke(c,[(x,y-s*.98),(x,y+s*.98)],WHITE,3,k,a*.8)

# ---------- biological neuron ----------
def tree(root,ang,ln,dep,r,out,parent):
    x,y=root; pts=[(x,y)]; an=ang
    for _ in range(4): an+=r.normal(0,.13); x+=math.cos(an)*ln/4; y+=math.sin(an)*ln/4; pts.append((x,y))
    pl=smooth(pts,6); full=np.vstack([parent,pl]) if parent is not None else pl; out.append((pl,full,dep))
    if dep<2:
        for s in(-1,1): tree((x,y),an+s*r.uniform(.3,.6),ln*r.uniform(.6,.78),dep+1,r,out,full)
def neuron(angs,seed,R=78,L=170):
    r=np.random.default_rng(seed); o=[]
    for a in angs: tree((math.cos(a)*R,math.sin(a)*R),a,L*r.uniform(.9,1.1),0,r,o,None)
    th=np.linspace(0,2*math.pi,60,endpoint=False)
    rad=R*(1+.0*th)
    for a in angs:
        d=np.angle(np.exp(1j*(th-a))); rad=rad+R*.3*np.exp(-(d/.2)**2)
    return o,np.c_[rad*np.cos(th),rad*np.sin(th)]
def draw_neuron(c,N,x,y,s,p,t,col,a=1.,hot=0.,pulses=True,rate=.55):
    tr,so=N; o=np.array((x,y))
    for pl,_,d in tr: stroke(c,pl*s+o,mix(col,VIO,.25*d),(11-3.2*d)*max(s,.6),ramp(p,.15+.22*d,.5+.22*d),a)
    S=np.vstack([so,so[:1]])*s+o; fill(c,S,col,(.14+.4*hot)*a*ramp(p,0,.4)); stroke(c,S,mix(col,WHITE,hot*.6),7*max(s,.65),ramp(p,0,.45),a)
    glow(c,x,y,(48+60*hot)*s,mix(col,YEL,hot),a*ramp(p,.1,.5)*(.6+.4*hot))
    if pulses and p>=1:
        for i,(_,f,d) in enumerate(tr):
            if d==2:
                k=(t*rate+i*.381)%1.6
                if k<1: glow(c,*at(f[::-1]*s+o,k),26*max(s,.7),YEL if i%3 else PINK,a)
N1=neuron([math.radians(v) for v in(150,195,238,285,95)],3)
N2=neuron([math.radians(v) for v in(125,165,200,240,285)],8)
NL=neuron([math.radians(v) for v in(140,185,235,280)],5,R=60,L=95)

def panel(c,x,y,w,h,col,p=1.,a=1.):
    q=rrect(x,y,w,h,34); fill(c,q,(.03,.06,.16),.75*a*ramp(p,0,.5)); stroke(c,q,col,4,p,a,.5)
def title(c,s,t,a0,col=CYAN,y=250,sub=None):
    k=pop(t,a0); text(c,s,W/2,y,76,col,clamp(k),'Black',scale=max(k,.01))
    if sub: text(c,sub,W/2,y+82,40,(.8,.88,1),ramp(t,a0+.3,a0+.8),'Bold')
def label(c,s,tx,ty,px,py,t,a0,col=WHITE,anchor='m',size=42):
    k=ramp(t,a0,a0+.5)
    if k<=0: return
    stroke(c,[(tx,ty),(px,py)],col,3,k,.8); dot(c,px,py,7*k,col)
    dy=-36 if ty<=py else 36; text(c,s,tx,ty+dy,size,col,k,'Bold',ol=4,anchor=anchor)
def spike_shape(u):
    """Action potential template, u in 0..1 → −70..+35 mV."""
    return np.interp(u,[0,.22,.36,.42,.5,.62,.72,.85,1],[-70,-62,-55,25,35,-20,-76,-74,-70])

# ---------- scenes (t = global seconds) ----------
def s_hook(c,t):
    p=ramp(t,0,1.3)*.75+.25
    brain(c,W/2,790,430*(1+.012*math.sin(t*3)),p,t,half=True)
    for a0 in(.25,3.3):
        k=clamp((t-a0)/1.1)
        if 0<k<1: stroke(c,circ(W/2,760,120+900*ease(k)),CYAN if a0<1 else PINK,10*(1-k)+1,1,(1-k)*.9)
    k=pop(t,.5); text(c,'مغز',290,300,84,PINK,clamp(k),'Black',scale=max(k,.01))
    k=pop(t,.8); text(c,'هوش مصنوعی',760,300,72,CYAN,clamp(k),'Black',scale=max(k,.01))
    k=pop(t,3.3)
    if k>0: text(c,'؟',W/2,790,430,YEL,clamp(k),'Black',ol=10,scale=k*(1+.04*math.sin(t*6)))
def ann(c,x,y,p,t,a=1.,s=1.):
    for i in range(3):
        yy=y+(i-1)*150*s; ln=np.array([(x-330*s,yy),(x-85*s,y+(i-1)*34*s)])
        stroke(c,ln,CYAN,6,ramp(p,.1,.6),a); stroke(c,circ(x-365*s,yy,32*s),BLUE,5,ramp(p,0,.4),a)
        if p>=1:
            k=(t*.6+i*.21)%1.4
            if k<1: glow(c,*at(ln,k),28,CYAN,a)
    stroke(c,circ(x,y,88*s),CYAN,8,ramp(p,.3,.8),a); fill(c,circ(x,y,88*s),BLUE,.18*a*p)
    text(c,'+',x,y-4,int(100*s),WHITE,a*ramp(p,.6,1),'Black')
    o=np.array([(x+90*s,y),(x+330*s,y)]); stroke(c,o,TEAL,6,ramp(p,.6,1),a)
    if p>=1: glow(c,*at(o,(t*.6+.5)%1),28,TEAL,a)
def s_pair(c,t):
    text(c,'نورون زیستی',W/2,235,56,PINK,ramp(t,7.1,7.6),'Black'); panel(c,70,290,940,440,PINK,ramp(t,7,7.9))
    draw_neuron(c,NL,500,515,.8,ramp(t,7.2,8.6),t,PINK,hot=.2+.2*math.sin(t*4),rate=.6)
    ax=smooth([(552,528),(700,560),(800,530),(930,555)]); stroke(c,ax,PINK,8,ramp(t,8,8.8))
    if t>9: glow(c,*at(ax,(t*.7)%1),30,YEL)
    text(c,'نورون مصنوعی',W/2,800,56,CYAN,ramp(t,8.1,8.6),'Black'); panel(c,70,855,940,420,CYAN,ramp(t,8,8.9))
    ann(c,540,1065,ramp(t,8.3,9.6),t,s=.98)

AX=smooth([(440,742),(500,800),(600,830),(700,880),(745,990),(830,1070)],20)
TERM=[smooth([(830,1070),(880+dx*.4,1100+dy*.3),(900+dx,1130+dy)],10) for dx,dy in((60,-70),(75,20),(20,90),(-60,110))]
_c=[at(f,.6)for _,f,d in N1[0] if d==1]; DP=max(_c,key=lambda q:q[0]-q[1]); DP=(DP[0]*.84+400,DP[1]*.84+690)
def s_bio(c,t):
    title(c,'۱. نورون زیستی',t,15,PINK)
    p=ramp(t,15,17); fire=25.2; cyc=(t-fire)%1.7 if t>fire else 9
    hot=ramp(t,18.7,25)*.8 if t<fire else max(0,1-cyc*1.6)
    draw_neuron(c,N1,400,690,.84,p,t,PINK,hot=hot,rate=.5+.35*ramp(t,18.7,24))
    stroke(c,AX,CYAN,9,ramp(t,16,17.4))
    for i in range(5):
        a0,a1=.1+.17*i,.1+.17*i+.125
        d=np.array([at(AX,k) for k in np.linspace(a0,a1,8)]); k=ramp(t,16.6+.12*i,17+.12*i)
        if k>0: path(c,d); c.set_line_width(40); c.set_source_rgba(*BLUE,.3*k); c.stroke(); stroke(c,d,BLUE,14,k,.7,.2)
    for q in TERM:
        stroke(c,q,CYAN,6,ramp(t,17.2,17.9)); dot(c,*q[-1],13*ramp(t,17.7,18),TEAL)
    if cyc<1.1: glow(c,*at(AX,cyc/.8),70,YEL,1 if cyc<.8 else 0)
    if .8<cyc<1.4:
        for q in TERM:
            k=(cyc-.8)/.6; glow(c,*at(q,k*1.4),34,YEL,1-k*.5)
            for j in range(4): an=j*1.6+q[-1][0]; dot(c,q[-1][0]+math.cos(an)*50*k,q[-1][1]+math.sin(an)*50*k,5,PINK,1-k)
    label(c,'دندریت',800,455,*DP,t,17.6,PINK); label(c,'جسم سلولی',810,640,470,685,t,18.1,WHITE)
    label(c,'آکسون',890,880,735,950,t,18.6,CYAN)
    # membrane-voltage gauge → action-potential trace
    x,y,w,h=80,960,450,290; pp=ramp(t,20.8,21.6)
    if pp>0:
        panel(c,x,y,w,h,TEAL,pp); Y=lambda v:y+h-40-(v+80)/125*(h-75)
        q=np.array([(x+24+i*12,Y(-55)) for i in range(34)])
        for i in range(0,33,2): stroke(c,q[i:i+2],RED,3,1,pp*.9,0)
        text(c,'آستانه',x+w-30,Y(-55)-28,30,RED,pp,'Bold',anchor='r')
        if t<fire:
            xs=np.linspace(0,1,60); v=-70+14.5*np.power(xs,1.5)+.8*np.sin(xs*40)*(1-xs)
            stroke(c,np.c_[x+30+xs*(w-60),Y(v)],YEL,5,ramp(t,21.8,25.2))
        else:
            xs=np.linspace(0,1,120); u=clamp(cyc/1.2); stroke(c,np.c_[x+30+xs*(w-60),Y(spike_shape(xs))],YEL,6,max(u,.02))
        text(c,'mV',x+36,y+34,28,GREY,pp,'Bold',anchor='l')
    k=pop(t,19.6)*(1-ramp(t,24.2,24.6))
    if k>0:
        q=rrect(W/2-330,1532,660,76,38); fill(c,q,(.2,.1,.4),.8*clamp(k)); stroke(c,q,VIO,4,1,clamp(k),.4)
        text(c,'قسمت ۱ · فالو کن تا قسمت ۲',W/2,1568,40,WHITE,clamp(k),'Bold')

# LIF: tau*dV/dt = -(V-Vrest); kicks of +6 mV; threshold −55 → spike, reset −70
T0=31.; TE=41.6; KICK=[32.7,33.6,34.3,38.55,38.85,39.15,39.45,40.25,40.5,40.75,41.0,41.25]
def lif():
    dt=.01; ts=np.arange(T0,TE,dt); v=np.empty(len(ts)); V=-70.; sp=[]; ki=0
    for i,tt in enumerate(ts):
        V+=dt*-(V+70)/1.25
        if ki<len(KICK) and tt>=KICK[ki]: V+=5.4; ki+=1
        if V>=-55: sp.append(float(tt)); v[i]=-55; V=-70.; continue
        v[i]=V
    return ts,v,sp
LT,LV,SPK=lif()
def s_lif(c,t):
    title(c,'مدل «نشت و شلیک»',t,29,TEAL,sub='Leaky Integrate-and-Fire')
    x,y,w,h=70,420,940,560; panel(c,x,y,w,h,TEAL,ramp(t,29.2,30.2)); g=ramp(t,30,30.8)
    X=lambda tt:x+130+(tt-T0)/(TE-T0)*(w-170); Y=lambda v:y+h-70-(v+72)/25*(h-120)
    for v,s,cl in((-70,'−70',GREY),(-55,'−55',RED)):
        for i in range(0,38,2): stroke(c,[(X(T0)+i*20,Y(v)),(X(T0)+i*20+20,Y(v))],cl,3,1,g*.8,0)
        text(c,s,x+75,Y(v),36,cl,g,'Bold')
    text(c,'mV',x+75,y+45,32,GREY,g,'Bold'); text(c,'آستانه',x+140,Y(-55)-36,38,RED,g,'Bold',anchor='l')
    n=int((t-T0)/.01)
    if n>2:
        n=min(n,len(LT)-1); px=[];
        for i in range(0,n+1): px.append((X(LT[i]),Y(LV[i])))
        px.append((X(LT[n]),Y(LV[n]))); stroke(c,np.array(px),YEL,7)
        glow(c,*px[-1],36,YEL)
        for s in SPK:
            if t>s: stroke(c,[(X(s),Y(-55)),(X(s),y+42)],WHITE,8,ramp(t,s,s+.08)); glow(c,X(s),y+50,60,YEL,max(.35,1-(t-s)*1.2))
    k=ramp(t,35.5,36)*(1-ramp(t,38.2,38.6))
    if k>0: text(c,'نشت',X(36.2),Y(-63.5),54,CYAN,k,'Black',ol=4); a=X(36.9); b=Y(-66.7)-12
    panel(c,x,1020,w,230,BLUE,ramp(t,30,31)); text(c,'ورودی‌ها',x+40,1070,38,CYAN,g,'Bold',anchor='l')
    stroke(c,[(X(T0),1215),(X(TE),1215)],GREY,3,g,.7,0)
    for q in KICK:
        if t>q:
            stroke(c,[(X(q),1215),(X(q),1120)],CYAN,7,ramp(t,q,q+.1)); glow(c,X(q),1120,44,CYAN,max(.2,1-(t-q)*2))
    for s in SPK:
        k=clamp((t-s)/.6)
        if 0<k<1: stroke(c,circ(X(s),y+50,40+240*k),YEL,6*(1-k)+1,1,1-k)

XV=[('۰٫۹',.9),('۰٫۴',.4),('۰٫۷',.7)]; WV=[('× ۱٫۲',1.2),('× −۰٫۸',-.8),('× ۰٫۵',.5)]
def s_ann(c,t):
    title(c,'۲. نورون مصنوعی',t,42,CYAN); cx,cy=560,600
    for i in range(3):
        yy=400+i*200; ln=np.array([(195,yy),(cx-118,cy+(i-1)*50)]); col=TEAL if WV[i][1]>0 else RED
        stroke(c,circ(135,yy,60),BLUE,6,ramp(t,42.2+.15*i,42.9+.15*i)); fill(c,circ(135,yy,60),BLUE,.2*ramp(t,42.5,43))
        text(c,XV[i][0],135,yy,44,WHITE,ramp(t,42.6,43.1),'Black')
        stroke(c,ln,col,4+7*abs(WV[i][1]),ramp(t,43+.15*i,43.8+.15*i),.9)
        mx,my=at(ln,.42); text(c,WV[i][0],mx,my-46,42,col,ramp(t,43.6+.2*i,44+.2*i),'Black',ol=5)
        if t>44.4:
            k=(t*.7+i*.2)%1.3
            if k<1: glow(c,*at(ln,k),34,col)
    pu=1+.03*math.sin(t*5)
    stroke(c,circ(cx,cy,118*pu),CYAN,9,ramp(t,43.4,44.4)); fill(c,circ(cx,cy,118),BLUE,.2*ramp(t,44,44.6))
    text(c,'جمع',cx,cy-34,50,WHITE,ramp(t,44.2,44.7),'Black')
    v,o=('۱٫۱۱',0) if t<47.2 else ('۰٫۸۱',1); k=ramp(t,45.5,45.9)
    text(c,v,cx,cy+38,60,YEL,k,'Black',scale=1+.4*max(0,1-abs(t-(47.2 if o else 45.5))*3) if t>=(47.2 if o else 45.5) else 1)
    b=np.array([(cx,850),(cx,cy+122)]); stroke(c,b,VIO,6,ramp(t,46.4,47.1)); 
    if t>47.1: glow(c,*at(b,(t*.8)%1),30,VIO)
    text(c,'بایاس',cx+30,810,40,VIO,ramp(t,46.2,46.7),'Bold',anchor='l',ol=4); text(c,'−۰٫۳',cx-30,810,44,VIO,ramp(t,46.2,46.7),'Black',anchor='r',ol=4)
    # sigmoid
    x,y,w,h=70,880,700,390; pp=ramp(t,48.8,49.7); panel(c,x,y,w,h,TEAL,pp)
    S=lambda z:1/(1+math.exp(-z)); X=lambda z:x+100+(z+5)/10*(w-150); Y=lambda q:y+h-60-q*(h-125)
    if pp>0:
        for q,s in((0,'۰'),(1,'۱')):
            stroke(c,[(X(-5),Y(q)),(X(5),Y(q))],GREY,2.5,pp,.6,0); text(c,s,x+58,Y(q),40,WHITE,pp,'Black')
        z=np.linspace(-5,5,90); stroke(c,np.c_[X(z),[Y(S(q)) for q in z]],TEAL,8,ramp(t,49.3,50.6))
        text(c,'سیگموید',x+130,y+130,42,TEAL,ramp(t,49.6,50.1),'Black',anchor='l')
        k=ramp(t,50.8,51.8)
        if k>0:
            zz=-5+(5+.81)*k; glow(c,X(zz),Y(S(zz)),50,YEL)
        k=ramp(t,51.8,52.6); stroke(c,[(X(.81),Y(S(.81))),(X(5)+10,Y(S(.81))),(850,Y(S(.81)))],YEL,5,k)
        k=pop(t,52.4)
        if k>0:
            yy=Y(S(.81)); fill(c,circ(920,yy,86),YEL,.14); stroke(c,circ(920,yy,86*k),YEL,8)
            text(c,'۰٫۶۹',920,yy,64,YEL,clamp(k),'Black',scale=k); text(c,'خروجی',920,yy+128,42,WHITE,ramp(t,52.6,53),'Bold')

_rr=np.random.default_rng(21); RAST=[np.sort(_rr.uniform(0,1,_rr.integers(9,15))) for _ in range(6)]
def s_diff(c,t):
    k=pop(t,56.1); text(c,'شبیه',330,255,92,TEAL,clamp(k),'Black',scale=max(k,.01))
    text(c,'برابر',750,255,92,RED,clamp(k),'Black',scale=max(k,.01)); k=pop(t,56.6)
    if k>0:
        text(c,'=',W/2,255,120,WHITE,clamp(k),'Black',scale=k); stroke(c,[(505,315),(575,195)],RED,11,ramp(t,56.9,57.2))
    hi=ramp(t,58.8,59.2)*(1-ramp(t,62,62.4)); lo=ramp(t,62,62.4)
    A1=1-.55*lo; A2=1-.55*hi
    text(c,'مغز: پالس در زمان',W/2,375,48,PINK,ramp(t,56.8,57.3)*A1,'Black'); panel(c,70,425,940,370,PINK,ramp(t,56.8,57.8),A1)
    for i,r in enumerate(RAST):
        y=475+i*54; stroke(c,[(110,y+16),(970,y+16)],GREY,2,ramp(t,57,57.8),.35*A1,0)
        for q in r:
            u=(q-t*.13)%1; xx=110+860*u; e=min(1,u*12,(1-u)*12)
            stroke(c,[(xx,y+16),(xx,y-20)],mix(PINK,YEL,i/6),6,ramp(t,57.3,58),A1*e)
            if u<.04: glow(c,xx,y,30,YEL,A1*e)
    text(c,'شبکهٔ عصبی معمولی: عدد',W/2,860,48,CYAN,ramp(t,57.4,57.9)*A2,'Black'); panel(c,70,910,940,360,CYAN,ramp(t,57.4,58.4),A2)
    g=ramp(t,58,58.6)*A2; W3=[[.9,-.4,.2],[.1,.7,-.6],[-.3,.5,.8]]; 
    ph=t*.6; xv=[.5+.4*math.sin(ph+i*2.1) for i in range(3)]; xv=[round(v,1) for v in xv]
    fa=lambda v:(('−' if v<-.049 else '')+f'{abs(v):.1f}').translate(str.maketrans('0123456789.','۰۱۲۳۴۵۶۷۸۹٫'))
    def br(x0,x1):
        for a,s in((x0,1),(x1,-1)): stroke(c,[(a+22*s,955),(a,955),(a,1225),(a+22*s,1225)],WHITE,5,1,g)
    br(115,525); br(600,730); br(825,965); text(c,'×',562,1090,56,WHITE,g,'Black'); text(c,'=',778,1090,56,WHITE,g,'Black')
    for i in range(3):
        yy=1000+i*90
        for j in range(3): text(c,fa(W3[i][j]),190+j*130,yy,44,CYAN if W3[i][j]>0 else RED,g,'Bold')
        text(c,fa(xv[i]),665,yy,44,YEL,g,'Bold'); text(c,fa(sum(W3[i][j]*xv[j] for j in range(3))),895,yy,44,TEAL,g,'Black')

def s_stdp(c,t):
    title(c,'یادگیری با زمان',t,65,VIO,sub='STDP')
    ph=0 if t<68.8 else 1 if t<72.2 else 2; st={0:1.,1:1+.9*ramp(t,69.4,71.6),2:1.9-1.45*ramp(t,72.9,75)}[ph]
    A,B=(235,560),(845,560); p=ramp(t,65.2,66.4); cy=(t-(68.8 if ph<2 else 72.2))%1.7
    tp,tq=(.1,.75) if ph<2 else (.75,.1); f=lambda q:max(0,1-abs(cy-q)*4) if t>66.6 else 0
    for (x,y),cl,q,s in((A,PINK,tp,'فرستنده'),(B,CYAN,tq,'گیرنده')):
        h=f(q); stroke(c,circ(x,y,92),mix(cl,YEL,h),8,p); fill(c,circ(x,y,92),mix(cl,YEL,h),.15+.4*h); glow(c,x,y,70+90*h,mix(cl,YEL,h),.6+.4*h)
        text(c,s,x,y+140,46,cl,p,'Black')
    ax=np.array([(330,560),(585,560)]); stroke(c,ax,PINK,10,p)
    bul=smooth([(585,560-45),(622,560-50*st**.4),(622,560+50*st**.4),(585,560+45)],8); stroke(c,bul,PINK,8,p)
    stroke(c,[(752,560),(690,560)],CYAN,10,p); stroke(c,smooth([(672,560-62*st**.4),(690,560),(672,560+62*st**.4)],10),CYAN,8+9*(st-.4),p)
    if t>66.6:
        k=(cy-tp)/.35
        if 0<k<1: glow(c,*at(ax,k),44,YEL)
        k=(cy-tp-.35)/.35
        if 0<k<1:
            for j in range(int(4+7*st)): dot(c,625+45*k,560+((j*37)%80-40)*st**.4,6,YEL,1-k*.4)
    if ph: 
        s,cl=(('پیوند قوی‌تر',GREEN),('پیوند ضعیف‌تر',RED))[ph-1]; k=pop(t,69.3 if ph==1 else 72.8); text(c,s,W/2,430,58,cl,clamp(k),'Black',scale=max(k,.01),ol=5)
    x,y,w,h=70,770,940,440; panel(c,x,y,w,h,VIO,ramp(t,66,67)); g=ramp(t,66.8,67.4); mx,my=W/2,y+h/2
    stroke(c,[(x+50,my),(x+w-50,my)],GREY,3,g,.8,0); stroke(c,[(mx,y+35),(mx,y+h-35)],GREY,3,g,.8,0)
    u=np.linspace(.03,1,60); P=np.c_[mx+u*400,my-165*np.exp(-u*3.2)]; D=np.c_[mx-u*400,my+140*np.exp(-u*3.2)]
    stroke(c,P,GREEN,8,ramp(t,67,68.2),1 if ph!=2 else .45); stroke(c,D,RED,8,ramp(t,67,68.2),1 if ph!=1 else .45)
    text(c,'قوی‌تر',mx+230,y+70,46,GREEN,g,'Black'); text(c,'ضعیف‌تر',mx-230,y+h-65,46,RED,g,'Black')
    text(c,'فرستنده زودتر',mx+240,my+40,34,(.8,.88,1),g,'Bold'); text(c,'گیرنده زودتر',mx-240,my-40,34,(.8,.88,1),g,'Bold')
    if ph: glow(c,*at(P if ph==1 else D,.12+.1*math.sin(t*3)),50,YEL)
    text(c,'آزمایش روی نورون‌های کشت‌شدهٔ هیپوکامپ موش صحرایی · Bi & Poo 1998',W/2,1250,29,(.72,.8,.95),g,'Medium')

def s_hist(c,t):
    title(c,'بیش از ۱۰۰ سال تاریخ',t,76,YEL); L=np.array([(890,390),(890,1250)]); stroke(c,L,YEL,6,ramp(t,76.3,83.4))
    for i,(a0,yr,nm,cl) in enumerate(((76.4,'۱۹۰۷','Louis Lapicque',PINK),(79.4,'۱۹۴۳','McCulloch & Pitts',CYAN),(82.6,'امروز','Spiking Neural Networks',TEAL))):
        y=480+i*300; k=pop(t,a0)
        if k<=0: continue
        act=1 if t<(79.4,82.6,99)[i] else .5
        dot(c,890,y,20*k,cl); stroke(c,circ(890,y,34*k),cl,5); panel(c,70,y-125,770,250,cl,ramp(t,a0,a0+.7),.5+.5*act)
        text(c,yr,800,y-62,72,cl,clamp(k)*act,'Black',anchor='r'); text(c,nm,800,y+72,38,WHITE,ramp(t,a0+.3,a0+.8)*act,'Bold',anchor='r')
        q=ramp(t,a0+.4,a0+1.5); u=np.linspace(0,1,140)
        if i==0:    # nerve membrane charging toward threshold
            z=np.c_[110+u*320,y+50-130*(1-np.exp(-u*3))]; stroke(c,z,cl,6,q,act)
            for j in range(0,16,2): stroke(c,[(110+j*20,y-68),(130+j*20,y-68)],RED,3,q,act,0)
            glow(c,*at(z,(t*.6)%1),30,YEL,act*q)
        elif i==1:  # binary threshold unit
            for j in(-1,0,1): stroke(c,[(125,y+j*62),(245,y+j*18)],cl,5,q,act); text(c,'۱' if (int(t*2)+j)%3 else '۰',105,y+j*62,34,WHITE,q*act,'Black')
            stroke(c,circ(290,y,46),cl,6,q,act); stroke(c,[(266,y+20),(290,y+20),(290,y-20),(314,y-20)],YEL,5,q,act); stroke(c,[(338,y),(420,y)],cl,5,q,act)
        else:       # small spiking net
            P=[(130,y-70),(130,y+10),(130,y+85),(270,y-40),(270,y+55),(410,y+5)]
            for a,b in((0,3),(1,3),(1,4),(2,4),(0,4),(2,3),(3,5),(4,5)):
                ln=np.array([P[a],P[b]]); stroke(c,ln,cl,3,q,act*.7); kk=(t*1.1+a*.31+b*.17)%1.8
                if kk<1 and q>=1: glow(c,*at(ln,kk),22,YEL,act)
            for a in P: dot(c,*a,17*q,cl,act); dot(c,*a,8*q,WHITE,act)

def s_quest(c,t):
    k=ramp(t,86,87.4); g=ramp(t,89.6,90.4)
    text(c,'کپی کنیم؟',285,270,74,PINK,pop(t,86.4) and clamp(pop(t,86.4))*(1-.4*g),'Black'); text(c,'جلو بزنیم؟',795,270,74,CYAN,clamp(pop(t,89.7)),'Black')
    brain(c,W/2-240*(1-0)*1,640,255,k,t,PINK,a=1-.35*g)
    x,y=W/2+255,640; s=150+14*g*math.sin(t*4)
    stroke(c,rrect(x-s,y-s,2*s,2*s,30),CYAN,8,ramp(t,86.6,87.6)); fill(c,rrect(x-s,y-s,2*s,2*s,30),BLUE,.16*k); stroke(c,rrect(x-85,y-85,170,170,18),TEAL,6,ramp(t,87,88)); text(c,'AI',x,y-4,96,WHITE,k,'Black')
    for i in range(5):
        for d in((1,0),(-1,0),(0,1),(0,-1)):
            o=(i-2)*52; a=(x+d[0]*s+(o if d[0]==0 else 0),y+d[1]*s+(o if d[1]==0 else 0)); stroke(c,[a,(a[0]+d[0]*42,a[1]+d[1]*42)],CYAN,6,ramp(t,87.4,88))
    # two curves: follow vs overtake
    x0,y0,w,h=70,900,940,350; panel(c,x0,y0,w,h,VIO,ramp(t,87,88)); u=np.linspace(0,1,80)
    br=np.c_[x0+50+u*840,y0+150+0*u]; stroke(c,br,PINK,6,ramp(t,87.6,88.6)); text(c,'مغز',x0+130,y0+105,42,PINK,ramp(t,88,88.5),'Black')
    a1=np.c_[x0+50+u*840,y0+310-150*(1-np.exp(-3.5*u))]; a2=np.c_[x0+50+u*840,y0+310-262*u**2.2]
    stroke(c,a1,TEAL,6,ramp(t,87.8,89.4),1-.6*g); stroke(c,a2,YEL,8,ramp(t,89.8,91.6))
    if t>89.8: glow(c,*at(a2,ramp(t,89.8,91.6)),60,YEL); text(c,'؟',x0+800,y0+215,120,YEL,ramp(t,91,91.5),'Black')

SRC=[('Brunel & van Rossum 2007 · Biol. Cybernetics','doi 10.1007/s00422-007-0190-0','لاپیک ۱۹۰۷',PINK),
('McCulloch & Pitts 1943 · Bull. Math. Biophysics','reprint 1990 · Bull. Math. Biol. 52, 99–115','مدل ۱۹۴۳',CYAN),
('Bi & Poo 1998 · J. Neuroscience','doi 10.1523/JNEUROSCI.18-24-10464.1998','STDP',VIO),
('Roy, Jaiswal & Panda 2019 · Nature','doi 10.1038/s41586-019-1677-2','شبکه‌های اسپایکی',TEAL)]
def s_src(c,t):
    title(c,'منابع',t,94,YEL,y=300)
    for i,(a,b,n,cl) in enumerate(SRC):
        y=400+i*255; k=ramp(t,94.1+.2*i,94.7+.2*i); panel(c,70,y,940,225,cl,k)
        text(c,n,970,y+50,42,cl,k,'Black',anchor='r'); text(c,a,110,y+115,35,WHITE,k,'Bold',anchor='l'); text(c,b,110,y+172,32,(.75,.83,1),k,'Medium',anchor='l')
def s_end(c,t):
    brain(c,W/2,640,300,ramp(t,98.8,99.8),t,half=True)
    text(c,'کپی مغز یا جلو زدن از آن؟',W/2,1060,72,YEL,clamp(pop(t,99.1)),'Black'); text(c,'نظرت را بنویس',W/2,1165,56,WHITE,ramp(t,99.4,99.9),'Bold')
    for i,(s,cl) in enumerate((('فالو',GREEN),('ارسال',CYAN),('لایک',PINK))):
        k=pop(t,99.5+.18*i); x=W/2+(1-i)*300; 
        if k<=0: continue
        k2=k*(1+.03*math.sin(t*5+i)); q=(rrect(-130,-115,260,230,40))*k2+(x,1400); fill(c,q,cl,.16); stroke(c,q,cl,7)
        o=np.array((x,1370))
        if i==0: stroke(c,np.array([(-34,0),(34,0)])+o,cl,12); stroke(c,np.array([(0,-34),(0,34)])+o,cl,12)
        elif i==1: stroke(c,np.array([(-42,2),(42,-38),(10,40),(-6,10),(-42,2)])+o,cl,8); stroke(c,np.array([(-6,10),(42,-38)])+o,cl,6)
        else:
            th=np.linspace(0,2*math.pi,60); stroke(c,np.c_[16*np.sin(th)**3,-(13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th))]*2.5+o,cl,8)
        text(c,s,x,1465,48,WHITE,clamp(k),'Black')

SC=[(0,7,s_hook),(7,15,s_pair),(15,29,s_bio),(29,42,s_lif),(42,56,s_ann),(56,65,s_diff),(65,76,s_stdp),(76,86,s_hist),(86,94,s_quest),(94,98.6,s_src),(98.6,103,s_end)]
DUR=103
PUNCH=[(0,.35),(.3,.1),(3.3,.13),(25.2,.09),(41.0,.0),(52.4,.06),(56.1,.08),(69.3,.05),(72.8,.05),(89.7,.07)]+[(s,.07) for s in SPK]
