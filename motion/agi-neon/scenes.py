"""Ten neon scenes; every beat time is in seconds on the original narration."""
from shapes import *

# (start, end, text)  *word* = highlighted, | = line break  — verbatim narration
SUBS = [
 (0.05,2.7,'فکر می‌کنی هوش مصنوعی|*خطرناک* است؟'), (2.75,5.75,'صبر کن تا بدانی|*هوش* *عمومی* *مصنوعی* چیست'),
 (5.85,9.5,'و بخش آخر حقیقتی است|که *هیچ‌کس* به تو نمی‌گوید'),
 (10.2,12.75,'هوش مصنوعی امروز|فقط یک *ابزار* است'), (12.8,15.2,'تو می‌پرسی، جواب می‌دهد|و *متوقف* می‌شود'),
 (15.3,16.95,'هیچ *خواسته‌ای* ندارد'), (17.0,20.1,'و بیرون از آموزش خود|کاملاً *ناتوان* است'),
 (20.35,23.4,'اما هوش عمومی مصنوعی|کاملاً *فرق* دارد'), (23.5,26.0,'سیستمی کاملاً *مستقل*'),
 (26.05,29.4,'که در بیشتر کارهای ارزشمند اقتصادی|از انسان *پیشی* می‌گیرد'), (29.5,31.7,'نه فقط یک کار|بلکه *شغل* *تو*'),
 (31.75,32.95,'شغل *وکیلت*'), (33.0,34.8,'و حتی شغل *داکترت*'),
 (35.4,37.1,'خیال می‌کنی هنوز *دور* است؟'), (37.15,39.3,'اینجاست که ماجرا|*ترسناک* می‌شود'),
 (39.4,42.8,'رهبران بزرگ‌ترین شرکت‌های|هوش مصنوعی *پیش‌بینی* کردند'), (42.85,45.8,'که این سیستم تا *یکی* *دو* *سال*|آینده از راه می‌رسد'),
 (45.95,49.7,'چیزی شبیه *کشوری* *از* *نوابغ*|در یک مرکز داده'),
 (50.1,52.3,'اما این *عدد* را|هرگز فراموش نکن'), (52.4,55.9,'پژوهش‌های جدید نشان می‌دهد|مدت کاری که هوش مصنوعی'),
 (55.95,59.55,'به تنهایی انجام می‌دهد، از چند ثانیه|به بیش از *یک* *روز* *کامل* رسیده'), (59.65,62.0,'و هر *چهار* *ماه*|دو برابر می‌شود'),
 (62.1,63.8,'یک روز می‌شود *یک* *هفته*'), (63.85,68.0,'و یک هفته می‌شود *یک* *ماه* کار کامل|تنها در یک شب'),
 (68.15,70.6,'و خطر واقعی|نه در *ربات‌های* فلزی'), (70.65,72.95,'بلکه در یک کار *خاص* است'), (73.0,75.5,'ساخت هوش مصنوعی *بهتر*'),
 (75.65,79.4,'لحظه‌ای که هوش مصنوعی خودش|نسخهٔ *هوشمندتر* خود را بسازد'), (79.45,81.4,'دیگر منتظر انسان *نمی‌ماند*'),
 (81.5,84.0,'دانشمندان از سال *۱۹۶۵*'), (84.0,86.8,'به این پدیده|*انفجار* *هوش* می‌گویند'),
 (87.1,89.1,'این برای تو|*دو* پیامد دارد'), (89.2,90.2,'اول: *پولت*'), (90.25,93.2,'وقتی ماشین کارهای ارزشمند را|انجام دهد'),
 (93.25,97.2,'ارزش کار انسانی *کمتر*|و ارزش مالکیت ماشین‌ها *بیشتر* می‌شود'),
 (97.35,98.5,'دوم: *کنترل*'), (98.55,101.9,'در نظرسنجی از نزدیک به *۲۸۰۰*|پژوهشگر هوش مصنوعی'),
 (101.95,106.1,'میانگین احتمال *انقراض* *بشر*|یا فاجعهٔ هم‌سطح آن'), (106.15,107.7,'*۵* *درصد* برآورد شد'),
 (107.75,111.2,'آیا سوار هواپیمایی می‌شوی که|*۵* *درصد* احتمال سقوط دارد؟'),
 (111.45,114.0,'جالب اینجاست که خود|*سازندگان* این فناوری'), (114.05,116.9,'در سال ۲۰۲۳ بیانیه‌ای|*امضا* کردند که می‌گوید'),
 (116.95,119.7,'کاهش خطر *انقراض*|ناشی از هوش مصنوعی'), (119.75,122.7,'باید در کنار *همه‌گیری‌ها*|و جنگ *هسته‌ای*'), (122.75,124.6,'اولویت *جهانی* باشد'),
 (124.7,128.35,'پس خطر اصلی آن ربات گفت‌وگوی ساده|در موبایل تو *نیست*'), (128.4,130.0,'آن فقط *گرم‌کردن* است'),
 (130.05,133.4,'خطر واقعی|*هوش* *عمومی* *مصنوعی* است'), (133.6,135.0,'تشکر از همراهی شما'),
 (135.05,137.5,'به نظر شما، آینده با|هوش عمومی مصنوعی'), (137.55,139.65,'*روشن‌تر* می‌شود|یا *خطرناک‌تر*؟'),
 (139.75,143.3,'دیدگاه کوتاه‌تان را|در بخش *نظرات* بنویسید')]

SOURCES = [
 (52.6,68.0,'منبع: METR، افق زمانی کار هوش مصنوعی (با ۵۰٪ موفقیت)'),
 (81.6,86.8,'منبع: I._J._Good، سال ۱۹۶۵، نظریهٔ انفجار هوش'),
 (98.6,111.2,'منبع: Grace و همکاران، ۲۷۷۸ پژوهشگر، ۲۰۲۳؛ میانه: ۵٪'),
 (113.8,124.5,'منبع: بیانیهٔ مرکز ایمنی هوش مصنوعی (CAIS)، ۲۰۲۳')]
BEATS = [0.05,1.7,20.4,29.6,31.8,33.1,37.2,45.95,50.2,57.8,59.7,62.3,65.2,70.6,73.0,79.5,84.95,89.3,97.4,106.2,109.6,116,124.8,130.05,137.6]
CUTS = [0,9.95,20.25,34.95,49.95,68.05,86.95,97.3,111.35,124.65,143.4]
TINT = [RD,CY,VI,CY,GD,RD,GD,RD,BL,VI]
X, Y = 540, 700

def s0(n,t,e):
    for i in range(9):
        r = 300+((i*110+t*70)%990); n.ring(X,Y,r,RD,4,.75*(1-(r-300)/990)*(.6+.8*e))
    p = ez(t,-.25,1.1)
    k = 1.22+.03*math.sin(t*1.3)+.05*e+.05*ez(t,5.8,3)
    if t > 2.8:                                    # skull opens: the AGI brain inside
        q = ez(t,2.8,.9); brain(n,X,Y-120-190*q,.35+.5*q,GD,t,q,CY)
        for i in range(-3,4): n.flow([(X+i*30,Y-90),(X+i*70,Y-300)],t+i*.13,GD,2,.8,5,q)
    with n.at(0,60*ez(t,2.8)): head(n,X,Y+70*ez(t,2.8),k*(1-.2*ez(t,2.8)),RD,t,p,.55+.45*math.sin(t*9)**2+.3*e)
    n.shock(X,Y,t,.05,RD,1000,1.1); n.shock(X,Y,t,1.7,RD,1000); n.burst(X,Y,t,1.7,RD,60,900)
    if 1.55 < t < 2.9: n.text('!',X+370,330,300,GD,1-ez(t,2.6,.3),back(t,1.6)); n.text('؟',X-370,330,260,GD,1-ez(t,2.6,.3),back(t,1.75))
    if t > 5.9:
        a=.5+.5*math.sin(t*14); n.line(rect(130,215,820,960,30),RD,5,ez(t,5.9,1.4),.6+.4*a)

def s1(n,t,e):
    a=1-ez(t,15.0,.35)
    if a>0.01:
        with n.at(X,Y,1,0,a):
            n.line(rect(-420,-430,840,800,36),CY,7,ez(t,9.9,1)); n.line([(-420,-340),(420,-340)],CY,4,ez(t,10.3))
            for i,c in enumerate((RD,GD,GR)): n.dot(-370+i*46,-385,12,c,ez(t,10.4+i*.1))
            icon(n,'atom',0,-60,2.1-ez(t,12.6,.4)*1.1,CY,ez(t,10.4,.8),1-ez(t,12.6,.4),t)
            if t>12.7:
                q=ez(t,12.75,.4); n.line(rect(-20,-270,380,130,30),VI,5,q); n.text('سؤال؟',170,-205,76,VI,q)
                q=ez(t,13.5,.4); n.line(rect(-360,-90,440,130,30),TQ,5,q); n.text('جواب',-140,-25,76,TQ,q)
            if t>14.2:
                k=back(t,14.25); n.line(circ(0,190,84*k,-67.5,292.5,9),RD,8,1); n.text('توقف',0,186,58,RD,1,k)
    if t>14.9:                                      # brain locked inside its training dome
        q=ez(t,15.0,1); R=330+8*e*10
        brain(n,X,Y,1.05,CY,t,q)
        for i in range(12): n.line(circ(X,Y,R,i*30+t*14,i*30+22+t*14,10),BL,9,1,q)
        n.ring(X,Y,R+26,BL,3,.6*q)
        n.text('محدودهٔ آموزش',X,Y+R+82,60,BL,q)
        for i in range(8):                           # signals bounce back off the dome
            an=i*TAU/8+.3; u=(t*.9+i*.29)%1; r=230+95*math.sin(math.pi*min(u*1.0,1)); n.dot(X+r*math.cos(an),Y+r*math.sin(an),9,GD,q)
            if t>17.1 and math.sin(an+.35)<.75:
                rr=470-70*abs(math.sin(t*2+i)); an+=.35; c,s=math.cos(an),math.sin(an); x,y=X+rr*c,Y+rr*s*.98
                n.line([(x-18,y-18),(x+18,y+18)],RD,6,1,q*.9); n.line([(x+18,y-18),(x-18,y+18)],RD,6,1,q*.9)
        if t>18.6: n.ring(X,Y,R,RD,14*pulse(t,18.6,1)+2,pulse(t,18.6,1))

def s2(n,t,e):
    q=ez(t,20.2,1.1); up=ez(t,26.2,1.6); bx=ez(t,29.3,.5)
    y=Y-60-30*up; col=mix(VI,PK,.5+.5*math.sin(t*.8))
    for i in range(18):
        a=i*TAU/18+t*.12; r0,r1=290+20*e,420+260*((t*.5+i*.31)%1); n.line([(X+r0*math.cos(a),y+r0*math.sin(a)),(X+r1*math.cos(a),y+r1*math.sin(a))],VI,3,1,.35*q*(1-bx))
    brain(n,X,y-170*bx,(1.15+.12*e)*(1-.32*bx),col,t,q,GD)
    n.shock(X,Y,t,20.4,VI); n.burst(X,Y,t,20.4,PK,50,900)
    if 23.4<t<29.5:
        a=1-bx
        names=('code','chart','atom','bag','law','med')
        for i,m in enumerate(names):
            an=i*TAU/6+t*.45; ex,ey=X+405*math.cos(an),y+20+325*math.sin(an); p=ez(t,23.5+i*.18,.6)
            P=[(X+250*math.cos(an),y+225*math.sin(an)),(X+327*math.cos(an),y+20+250*math.sin(an))]
            n.line(P,TQ,4,p,a); n.flow(P,t+i*.2,GD,2,1.1,6,a*p); n.ring(ex,ey,78*p,TQ,5,a*p); icon(n,m,ex,ey,.72,WH,p,a,t)
    if 26.1<t<29.6:
        a=1-bx; n.line([(120,1190),(960,1190)],CY,5,ez(t,26.1),a)
        man(n,190,1090,.38,CY,1,a); n.line(rect(250,1120,250,46,10),CY,5,1,a); n.fill(rect(250,1120,250,46),CY,.25*a)
        w=60+400*ez(t,26.8,2); n.line(rect(X,1120,w,46,10),GD,5,1,a); n.fill(rect(X,1120,w,46),GD,.4*a); n.dot(X+w,1143,14,GD,a)
    if t>29.4:
        for i,(m,x,t0,c,lb) in enumerate((('bag',210,29.65,GD,'شغل تو'),('law',540,31.8,PK,'وکیل'),('med',870,33.1,TQ,'داکتر'))):
            k=back(t,t0); yy=930
            if k<=0: continue
            P=smooth([(X+(x-X)*.12,y-10),(x*.5+X*.5,y+140),(x,yy-150)]); n.line(P,c,5,ez(t,t0,.4)); n.flow(P,t,c,4,.7,7)
            n.ring(x,yy,140*k,c,7); n.ring(x,yy,140+14*math.sin(t*4+i),c,2,.4); icon(n,m,x,yy,1.35*k,c,1,1,t)
            n.text(lb,x,yy+200,62,c,1,k); n.shock(x,yy,t,t0,c,420,.7)

def rack(n,sx,z0,z1,col,t,i,g):
    pr=lambda x,y,z:(X+sx*x/z,Y-60+y/z)
    a=clamp(1.3-z0*.2)*clamp((z0-.42)*5)
    if a<=0: return
    F=[pr(520,-820,z0),pr(520,-820,z1),pr(520,620,z1),pr(520,620,z0)]; n.line(F+F[:1],col,clamp(6/z0,2,9),1,a)
    G=[pr(520,-820,z1),pr(900,-820,z1)]; n.line(G,col,3,1,a*.5)
    for j in range(7):
        y=-820+1440*(j+.5)/7; m=(z0+z1)/2; n.line([pr(520,y+103,z0),pr(520,y+103,z1)],col,clamp(3/z0,1.2,5),1,a*.7)
        on=(math.sin(t*5+i*7+j*3.1)>0); c=GD if (j+i)%3==0 else col
        n.line([pr(520,y,z0*.8+z1*.2),pr(520,y,m)],c,clamp(8/z0,2,12),1,a*(.9 if on else .35),core=False)
        x,yy=pr(520,y,m*.45+z1*.55)
        if g>0 and z0<4: brain(n,x,yy,.2/z0*g,GD,t,1,CY,a)
        else: n.dot(x,yy,clamp(9/z0,2,14),c,a if on else .3*a)
def s3(n,t,e):
    v=(t-34.9)*.75+ez(t,45.9,2)*1.2; g=ez(t,46,1)
    for i in range(9,-1,-1):
        z=.45+((i-v)%10)*.72; idx=i
        for sx in (-1,1): rack(n,sx,z,z+.56,CY,t,idx+(5 if sx<0 else 0),g)
    for j in range(-4,5): n.line([(X+j*130/.5,Y-60+620/.5),(X+j*130/8,Y-60+620/8)],BL,3,1,.5)
    for i in range(9):
        z=.5+((i-v*1.4)%9)*.7; n.line([(X-520/z,Y-60+620/z),(X+520/z,Y-60+620/z)],BL,3,1,.6*clamp(1.4-z*.2))
    n.spot(X,Y-60,260+80*e,GD if t>45.9 else CY,.16)
    if 35.3<t<37.3:
        a=1-ez(t,37.1,.2); n.ring(X,Y-60,90+10*math.sin(t*5),VI,6,a); n.text('؟',X,Y-60,240,VI,a,back(t,35.5)*.7)
    n.shock(X,Y-60,t,37.2,RD,1100)
    if 37.2<t<39.4: n.spot(X,Y-60,900,RD,.5*pulse(t,37.2,1.6))
    if 39.4<t<45.9:                                  # clock running to "1–2 years"
        a=ez(t,39.4,.5)*(1-ez(t,45.6,.3)); R=270
        with n.at(X,Y-40,1,0,a):
            n.black(circ(0,0,R+40),.8); n.ring(0,0,R,GD,8); n.ring(0,0,R+34,GD,2,.5)
            for i in range(60):
                q=i*TAU/60; r=R-(34 if i%5==0 else 16); n.line([(R*math.cos(q)*.96,R*math.sin(q)*.96),(r*math.cos(q),r*math.sin(q))],GD,4 if i%5==0 else 2)
            sp=(t-39.4)*(1.2+1.2*ez(t,41,2)); back_in=ez(t,43.1,.4)
            for r,m,w in ((210,6,6),(140,.8,9)):
                q=sp*m-math.pi/2; n.line([(0,0),(r*math.cos(q),r*math.sin(q))],WH,w,1,1-back_in*.85)
            n.text('۱ تا ۲ سال',0,0,120,RD,1,back(t,43.2))
    if t>45.9:
        for i in range(26):
            u=(t*.35+i*.0385*7)%1; an=i*2.4; r=60+u*640; brain(n,X+r*math.cos(an),Y-60+r*math.sin(an)*.8,.1+.22*u,GD,t,1,CY,math.sin(math.pi*u)*g*.9) if i%2==0 else n.dot(X+r*math.cos(an),Y-60+r*math.sin(an),3+6*u,CY,1-u)

def s4(n,t,e):
    a=1-ez(t,61.9,.35)
    if 49.9<t<52.6:
        q=1-ez(t,52.3,.25); g=rng(int(t*14))
        for i in range(26):
            x=60+i*39; o=(t*(300+37*(i%7))+i*171)%1300
            for j in range(4): n.text('۰۱۲۳۴۵۶۷۸۹'[(i*3+j+int(t*9))%10],x,(o+j*46)%1300,40,TQ,.5*q*(1-j*.22))
        n.ring(X,Y,300+20*e,GD,8,q); n.ring(X,Y,340,GD,2,q*.6); n.shock(X,Y,t,50.2,GD)
        n.text(''.join('۰۱۲۳۴۵۶۷۸۹'[g.integers(10)] for _ in range(3)),X,Y,250,GD,q,back(t,50.0))
    if t>52.2 and a>.01:
        ox,oy=150,1130; f=lambda u:(ox+780*u,oy-22-760*(math.exp(4.2*u)-1)/(math.exp(4.2)-1))
        with n.at(0,0,1,0,a*ez(t,52.3)):
            n.line([(ox,300),(ox,oy),(960,oy)],CY,6,ez(t,52.3,.8))
            for i in range(1,9): n.line([(ox,oy-95*i),(960,oy-95*i)],BL,2,1,.35); n.line([(ox+95*i,oy),(ox+95*i,340)],BL,2,1,.35)
            u=.62*ez(t,53,2.6)+.38*ez(t,56.9,1.2); P=[f(v) for v in np.linspace(0,max(u,.01),90)]
            col=mix(TQ,RD,clamp((t-55)/3)); n.line(P,col,12); n.fill(P+[(P[-1][0],oy),(ox,oy)],col,.12)
            x,y=P[-1]; n.dot(x,y,18+8*e,GD); n.spot(x,y,170,GD,.6); n.flow(P,t,GD,6,.45,7)
            for i in range(3): r=30+((t*90+i*50)%150); n.ring(x,y,r,GD,3,1-r/180)
            lab,sz=('چند ثانیه',84) if t<57.6 else ('۱ روز کامل',124)
            if t>55.9: n.text(lab,430,460,sz,TQ if t<57.6 else GD,1,back(t,55.9 if t<57.6 else 57.7))
            n.shock(x,y,t,57.75,GD,700)
            if t>59.6:
                n.text('×۲',430,690,250,RD,1,back(t,60.6)*(1+.08*e)); n.text('هر ۴ ماه',430,860,84,PK,1,back(t,59.8))
                n.shock(430,690,t,60.6,RD,600)
    if t>61.9:                                       # 1 day -> 7 -> 30 work-day cells
        N=1 if t<62.9 else 7 if t<65.0 else 30; t0={1:62.0,7:62.9,30:65.0}[N]
        cols={1:1,7:7,30:6}[N]; s={1:330,7:112,30:116}[N]; g=s*1.13; rows=math.ceil(N/cols)
        c={1:TQ,7:VI,30:GD}[N]
        for i in range(N):
            r,cc=divmod(i,cols); x=X+(cc-(cols-1)/2)*g; y=Y+(25 if N==30 else -30)+(r-(rows-1)/2)*g; k=back(t,t0+i*.028,.35)
            if k<=0: continue
            with n.at(x,y,k):
                n.fill(rect(-s/2,-s/2,s,s,s*.14),c,.18+.25*max(0,math.sin(t*4-i*.3))); n.line(rect(-s/2,-s/2,s,s,s*.14),c,6)
                n.line([(-s*.2,s*.02),(-s*.04,s*.18),(s*.24,-s*.16)],WH,6,ez(t,t0+.15+i*.028,.3))
        n.text({1:'۱ روز',7:'۱ هفته',30:'۱ ماه'}[N],X,1165,120,c,1,back(t,t0)); n.shock(X,Y,t,t0,c)
        if t>66.2:
            q=ez(t,66.3,.7); m=np.r_[circ(720,290,58,-60,-300,40),circ(752,290,58,120,240,24)]; m=np.r_[m,m[:1]]; n.line(m,WH,6,q); n.text('یک شب',500,285,84,WH,q)

def s5(n,t,e):
    a=1-ez(t,72.8,.35)
    if a>.01:
        icon(n,'robot',X,Y-60,2.5,CY if t<70.2 else mix(CY,RD,.4),ez(t,68,.9),a*(1-.65*ez(t,70.7,.4)),t)
        if t>69.9:
            p=ez(t,69.95,.22); n.line([(220,340),(860,1010)],RD,22,p,a); n.line([(860,340),(220,1010)],RD,22,ez(t,70.12,.22),a)
        n.shock(X,Y,t,70.2,RD)
        if t>70.7: n.ring(X,Y-20,210+30*math.sin(t*6),GD,8,a); n.text('؟',X,Y-20,320,GD,a,back(t,70.8))
    if t>72.8:
        if t<81.5: L=ez(t,73,.8)+ez(t,76,1)+ez(t,77.6,.9)+ez(t,79.4,.7)
        else: L=4
        b=ez(t,83.9,.9); zoom=1/(1+.16*max(L-1,0)); C=[TQ,VI,PK,RD,GD]
        pos=[(-330,400,.42),(-230,170,.62),(-20,-60,.86),(160,-330,1.12)]
        A=1-b
        with n.at(X,Y+40,1,0,A):
            f0=ez(t,75.5,.7); x,y,k=pos[0]; pos[0]=(x*f0,-60+(y+60)*f0,1.15+(k-1.15)*f0)
            for i,(x,y,k) in enumerate(pos):
                p=clamp(L-i) if i else ez(t,72.9,.8)
                if i==3 and t<79.3: p=0
                if p<=0: continue
                if i:
                    x0,y0,k0=pos[i-1]; P=smooth([(x0-150*k0,y0-190*k0),(x0-190*k0,y-40*k+60),(x-215*k,y-20*k)])
                    n.line(P,C[i],8,p); n.flow(P,t,GD,5,.8,8)
                    s=1+.5*(1-back(t,(0,75.9,77.5,79.4)[i],.6)); n.ring(x,y,260*k*s,C[i],4,.5*p)
                brain(n,x,y,k*(.6+.4*p)*(1+.05*e),C[i],t,p,GD,1)
        n.shock(X,Y,t,73,TQ)
        if 79.4<t<81.6: n.shock(X+160,Y-290,t,79.5,RD,1100)
        if 81.5<t<84.2: n.text('۱۹۶۵',800,1030,170,GD,1-b,back(t,82.3))
        if t>83.8:                                   # intelligence explosion
            q=ez(t,84.0,.9); k=q*(1.0+.1*e+.25*ez(t,84.95,1.6)); 
            for i in range(44):
                an=i*TAU/44+.1*math.sin(t+i); r0=250*k; r1=r0+(160+420*rng(i).random())*ez(t,84.95,.5)*(.8+.2*math.sin(t*13+i)); 
                n.line([(X+r0*math.cos(an),Y+r0*math.sin(an)),(X+r1*math.cos(an),Y+r1*math.sin(an))],GD if i%3 else RD,5,1,.9)
            brain(n,X,Y,1.15*k,RD,t,1,GD); n.spot(X,Y,700,RD,.55*pulse(t,84.95,1.5)+.15)
            for j in range(4): n.shock(X,Y,t,84.95+j*.4,(RD,GD,PK,GD)[j],1250,1.1)
            for j in range(3): n.burst(X,Y,t,84.95+j*.5,(GD,RD,PK)[j],60,1000,1.3,j)

def coin(n,x,y,r,a=1,ph=0):
    w=abs(math.cos(ph))*.85+.15; P=circ(0,0,1)*[r*w,r]+[x,y]; n.fill(P,GD,.35*a); n.line(P,GD,5,1,a); n.line(circ(0,0,1)*[r*w*.6,r*.6]+[x,y],GD,3,1,a*.8)
def s6(n,t,e):
    a=1-ez(t,89.1,.25)
    if a>.01:
        for i,(x,c) in enumerate(((330,GD),(750,RD))): 
            k=back(t,87.9+i*.25); n.ring(x,Y,180*max(k,.01),c,9,a*(k>0)); n.text('۱۲'[i],x,Y,260,c,a,k)
    if 89.0<t<90.5:
        q=1-ez(t,90.2,.25); k=back(t,89.2); coin(n,X,Y,240*max(k,.01),q,(t-89.2)*3); n.burst(X,Y,t,89.3,GD,50,800); n.shock(X,Y,t,89.3,GD)
        for i in range(8): coin(n,120+i*120,(t*700+i*317)%1300,34,q*.7,t*6+i)
    if t>90.1:
        p=ez(t,90.2,.8); d=ez(t,93.3,2.6); by=1150
        n.line([(110,by),(970,by)],CY,6,p)
        hl=420-300*d; hr=420+290*d
        for x,h,c,lb in ((320,hl,mix(CY,RD,d),'کار انسان'),(760,hr,GD,'مالکیت ماشین')):
            R=rect(x-105,by-h*p,210,h*p); n.fill(R,c,.22); n.line(R,c,7,p)
            for j in range(int(h/50)): n.line([(x-85,by-25-j*50),(x+85,by-25-j*50)],c,3,1,.35*p)
            n.text(lb,x,by+62,56,c,p)
        man(n,320,by-hl*p-160,.6,mix(CY,RD,d),p)
        yb=by-hr*p-110; n.line(rect(760-80,yb-80,160,170,14),GD,6,p)
        for j in range(3): n.line([(700,yb-45+j*50),(790,yb-45+j*50)],GD,6,p); n.dot(812,yb-45+j*50,8,GR if math.sin(t*8+j)>0 else GD,p)
        P=smooth([(370,by-hl*p-190),(540,by-hl-330),(680,yb+30)])
        if t>92:
            for i in range(7):
                u=(t*.55+i/7)%1; j=u*(len(P)-1); x,y=P[int(j)]; coin(n,x,y,24,math.sin(math.pi*u),t*7+i)
        for x,yy,s,c in ((500,by-190,1,RD),(925,by-420,-1,GR)):
            q=ez(t,93.6 if s>0 else 95.2,.5); yy+=14*math.sin(t*6); n.line([(x,yy-90*s),(x,yy+90*s)],c,10,q); n.line([(x-40,yy+45*s),(x,yy+92*s),(x+40,yy+45*s)],c,10,q)

_G=[(110+((i*17)%62)*14.1,300+(i//62)*15.5) for i in range(2778)]
def s7(n,t,e):
    if t<98.7:
        q=1-ez(t,98.4,.25)
        for r,a0 in ((330,0),(270,40),(210,80)): 
            for j in range(3): n.line(circ(X,Y,r,a0+j*120+t*60*(1 if r!=270 else -1),a0+j*120+80+t*60*(1 if r!=270 else -1),20),RD,9,1,q)
        L=rect(-95,-30,190,150,22); up=70*ez(t,97.75,.3)
        with n.at(X,Y,back(t,97.35)*1.1,0,q): n.line(L,GD,9); n.line([(-60,-30),(-60,-90)]+list(circ(0,-90,60,180,360,20))+[(60,-60)],GD,9,1) if up<1 else n.line([(-60,-30),(-60,-90-up)]+list(circ(0,-90-up,60,180,360,20))+[(60,-60-up)],GD,9,1); n.dot(0,38,16,GD); n.line([(0,38),(0,78)],GD,8)
        n.shock(X,Y,t,97.75,RD)
    elif t<106:
        q=1-ez(t,105.8,.2); m=int(2778*ez(t,98.7,2.2)); red=ez(t,102,2)
        n.dots(_G[:m],3.6,CY,.85*q)
        g=rng(5).permutation(2778)[:139]; n.dots([_G[i] for i in g[:int(139*red)]],8,RD,q)
        k=back(t,99.3); n.black(rect(X-330,Y-160,660,270,40),.86*(k>0)*q); n.line(rect(X-330,Y-160,660,270,40),CY if red<.1 else RD,6,ez(t,99.2),q)
        n.text(str(int(2778*ez(t,99.3,1.8))).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')),X,Y-55,170,GD,q*(k>0),1); n.text('پژوهشگر',X,Y+58,64,WH,q*(k>0))
    elif t<107.7:
        q=1-ez(t,107.5,.2); R=330
        n.ring(X,Y,R,BL,24,.4*q); n.line(circ(X,Y,R,-90,-90+18,20),RD,40,ez(t,106.2,.4),q)
        for i in range(20): an=i*TAU/20-math.pi/2; n.line([(X+(R+40)*math.cos(an),Y+(R+40)*math.sin(an)),(X+(R+66)*math.cos(an),Y+(R+66)*math.sin(an))],RD if i<2 else BL,6,1,q)
        n.text('۵٪',X,Y-10,340,RD,q,back(t,106.2)*(1+.1*e)); n.shock(X,Y,t,106.25,RD,1100); n.burst(X,Y,t,106.25,RD,60,900)
    else:
        dive=ez(t,109.9,1.3); a0=ez(t,107.7,.5); cy=560
        n.ring(X,cy,350,mix(CY,RD,dive),7,a0); n.ring(X,cy,235,CY,2,.4*a0); sw=t*2.4
        for j in range(14): n.line([(X,cy),(X+350*math.cos(sw-j*.045),cy+350*math.sin(sw-j*.045))],mix(TQ,RD,dive),5,1,.5*(1-j/14)*a0,core=False)
        for i in range(48): q=i*TAU/48; n.line([(X+350*math.cos(q),cy+350*math.sin(q)),(X+372*math.cos(q),cy+372*math.sin(q))],CY,3,1,a0)
        plane(n,X+30*math.sin(t*1.5),cy+40*dive,1.25,55+95*dive+4*math.sin(t*2),mix(CY,RD,dive),ez(t,107.7,.8),1,7)
        for i in range(20):
            r,c=divmod(i,10); x=X+(c-4.5)*92; y=1060+r*105; k=back(t,108.3+i*.05); hot=i==13 and t>109.6
            if k>0: plane(n,x,y+(18*dive if hot else 0),.2*k*(1.35 if hot else 1),0 if not hot else 150*dive,RD if hot else CY,1,1,20); 
            if hot: n.ring(x,y,54+8*math.sin(t*9),RD,6)
        n.shock(X,cy,t,109.6,RD)

_SIG=smooth([(-250,20),(-215,-60),(-190,40),(-150,-20),(-120,30),(-95,-10),(-60,24),(-20,-70),(0,36),(40,-8),(70,26),(110,-12),(150,20),(250,-6)])
def s8(n,t,e):
    a=1-ez(t,116.8,.4)
    if a>.01:
        with n.at(X,Y-20,1,0,a):
            n.line(rect(-340,-440,680,900,26),CY,7,ez(t,111.4,1)); n.fill(rect(-340,-440,680,900),BL,.05)
            icon(n,'atom',0,-330,1.1,GD,ez(t,111.8,.7),1,t)
            for i in range(6):
                y=-210+i*62; w=560-(i%3)*90; n.line([(280,y),(280-w,y)],BL,9,ez(t,112+i*.18,.5),.8,core=False)
            for i in range(3): 
                for j in (0,1): man(n,-210+i*210,0,.01,CY,0)
            n.line([(-270,350),(270,350)],GD,4,ez(t,113.6))
            p=ez(t,114.3,1.9); 
            if t>114.2:
                p=clamp((t-114.3)/1.6); n.line(_SIG*[1,1.3]+[0,285],GD,9,p); q=(_SIG*[1,1.3]+[0,285])[int(p*(len(_SIG)-1))]
                n.line([(q[0],q[1]),(q[0]+16,q[1]-42),(q[0]+120,q[1]-190),(q[0]+160,q[1]-160),(q[0]+52,q[1]-16),(q[0],q[1])],WH,6); n.spot(*q,90,GD,.7)
            n.text('۲۰۲۳',0,410,64,GD,ez(t,114.4),1)
            if t>115.9: k=back(t,115.95); n.ring(215,-330,88*k,RD,9); n.text('امضا',215,-332,56,RD,1,k); n.shock(215,-330,t,116,RD,500)
    if t>116.8:                                     # three global risks around a globe
        R=205+10*e; p=ez(t,116.9,1); gy=Y+30; col=mix(CY,RD,ez(t,119,2)*.4)
        n.ring(X,gy,R,col,8,p)
        for i in range(6):
            w=math.cos(i*math.pi/6+t*.5); P=circ(0,0,1)*[R*w,R]+[X,gy]; n.line(P[:33],col,3,p,.7)
        for i in (-.6,-.3,0,.3,.6): r=R*math.sqrt(1-i*i); n.line([(X-r,gy+R*i),(X+r,gy+R*i)],col,3,p,.6)
        T=((X,Y-330,117.1,RD,'هوش مصنوعی'),(210,1000,120.35,TQ,'همه‌گیری'),(870,1000,121.75,GD,'جنگ هسته‌ای'))
        for i,(x,y,t0,c,lb) in enumerate(T):
            k=back(t,t0)
            if k<=0: continue
            d=np.array([X-x,gy-y]); d=d/np.hypot(*d); P=[np.array([x,y])+d*135,np.array([X,gy])-d*(R+8)]; n.line(P,c,5,ez(t,t0,.4)); n.flow(P,t,c,3,1,8)
            if i==0: brain(n,x,y,.62*k,RD,t,1,GD)
            else: icon(n,('','virus','nuke')[i],x,y,1.12*k,c,1,1,t)
            n.text(lb,x+(0 if i else 300),y+(160 if i else 0),56 if i else 50,c,1,k); n.shock(x,y,t,t0,c,400,.7)
        if t>122.8: n.shock(X,gy,t,122.85,GD); n.line(circ(X,gy,R+44),GD,8,ez(t,122.85,.6)); 

def s9(n,t,e):
    if t<130.2:
        out=ez(t,129.75,.4); sh=ez(t,128.4,1.0); k=1.9*(1-.45*sh)*(1-out*.8)
        with n.at(X,Y+130*sh,k,4*math.sin(t*1.7),1-out):
            icon(n,'phone',0,0,1,CY,ez(t,124.7,.8),1,t)
            for i in range(4):
                p=back(t,125.2+i*.42)
                if p>0: s=1 if i%2 else -1; n.line(rect(-62 if s<0 else -22,-118+i*58,84,38,12),TQ if i%2 else VI,3,1); [n.dot((-62 if s<0 else -22)+22+j*20,-99+i*58,3.5,WH,.5+.5*math.sin(t*8+j)) for j in range(3)]
        if 127.2<t: n.line(circ(X,Y+130*sh,390*(1-.4*sh)),GR,7,ez(t,127.3,.5),1-out); n.line(np.array([(-60,0),(-15,45),(70,-55)])*1.3+[X+300,Y-300+260*sh],GR,14,ez(t,127.6,.35),1-out)
        if sh>0:                                     # the shadow of something bigger behind it
            brain(n,X,Y-140,1.9*sh,RD,t,1,RD,.35*sh*(1-out))
    if t>129.9:
        q=ez(t,130.0,1.1); sp=ez(t,137.4,1.1); k=(1.28+.06*e)*(.5+.5*q)*(1-.42*ez(t,135,1)); by=Y-190-60*ez(t,135,1)
        c=mix(RD,VI,ez(t,133.5,1.5))
        n.spot(X,by,600,c,.14+.1*e)
        for i in range(5):
            r=300*k/1.28+i*62+20*math.sin(t*1.3+i); n.ring(X,by,r,(c,GD,PK,c,GD)[i],3,.5*q); an=t*(.5+.13*i)*(-1)**i+i; n.dot(X+r*math.cos(an),by+r*math.sin(an),12,GD,q)
        for i in range(32):
            an=i*TAU/32+t*.05; r=560+90*math.sin(i*1.7+t*2); n.line([(X+310*math.cos(an),by+310*math.sin(an)),(X+r*math.cos(an),by+r*math.sin(an))],c,3,q,.35)
        brain(n,X,by,k,c,t,q,GD); n.shock(X,by,t,130.05,RD,1300,1.2); n.burst(X,by,t,130.05,RD,70,1100); n.shock(X,by,t,131.3,GD,1100)
        if t<139.7:
            f=1-ez(t,139.4,.3); man(n,X,1070,.62,CY,ez(t,130.4,.9),f)
            for i in (-1,0,1): n.flow([(X+i*130,by+260*k),(X+i*14,960)],t+i*.2,GD,4,.6,6,q*f)
        if 134.9<t<139.8:
            f=1-ez(t,139.4,.3)
            for s,cc,lb,t0 in ((1,TQ,'روشن‌تر',137.6),(-1,RD,'خطرناک‌تر',138.6)):
                P=smooth([(X+s*70,1130),(X+s*190,1040),(X+s*330,900),(X+s*370,790)]); n.line(P,cc,9,ez(t,135.1,1),f); n.flow(P,t,cc,6,.6,8,f)
                kk=max(back(t,t0),.0); n.text(lb,X+s*345,690,78,cc,f,.8*ez(t,135.8,.5)+.35*kk*(1 if kk else 0)*.6); n.shock(X+s*345,690,t,t0,cc,420,.7)
        if t>139.5:
            k=back(t,139.75); n.black(rect(150,770,780,180,44),.9*(k>0)); n.line(rect(150,770,780,180,44),GD,7,ez(t,139.7,.7))
            n.text('نظر تو چیست؟',X+30,856,84,GD,1,k); 
            if math.sin(t*9)>0: n.line([(215,815),(215,905)],WH,7,1)
            for i,(m,lb,c) in enumerate((('plus','فالو',GR),('share','اشتراک',CY),('heart','لایک',PK))):
                x=X+(1-i)*270; kk=back(t,140.2+i*.25)
                if kk>0: 
                    with n.at(x,1085,kk): n.black(rect(-115,-95,230,200,34),.9); n.line(rect(-115,-95,230,200,34),c,6); icon(n,m,0,-28,.85*(1+.12*e),c,1,1,t); n.text(lb,0,64,46,c,1)
SCENES=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9]
