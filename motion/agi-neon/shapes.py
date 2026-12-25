from engine import *

def brain_pts(R):
    a = np.linspace(-math.pi/2, 1.5*math.pi, 220)
    r = R*(1+.055*np.abs(np.sin(a*6+.4)))
    r = r*(1-.13*np.exp(-((np.cos(a))/.16)**2))          # notch at both poles
    return np.c_[r*np.cos(a)*1.02, r*np.sin(a)*.9]
_B = brain_pts(200)
_S = [smooth(p) for p in (
    [(34,-150),(70,-118),(52,-84),(96,-66),(140,-96)], [(166,-46),(122,-24),(150,14),(186,22)],
    [(80,-30),(112,2),(92,42),(134,62),(160,96)], [(36,96),(70,76),(86,112),(60,146)], [(100,142),(118,116),(112,96)])]
_T = [np.array(p, float) for p in ([(44,-24),(84,-24),(84,-66)],[(44,0),(96,0)],[(44,24),(78,24),(78,62),(104,62)],
    [(20,-44),(20,-96),(44,-120)],[(20,44),(20,104)])]
def brain(n, x, y, k, col, t, p=1, chip=GD, a=1, r=0):
    with n.at(x, y, k, r, a):
        w = 5/max(k, .55)**.6
        n.fill(_B, col, .07*p)
        n.line(_B, col, w*1.25, p)
        n.line([(0,-172),(0,-46)], col, w*.7, p*2-1); n.line([(0,46),(0,172)], col, w*.7, p*2-1)
        for sx in (1, -1):
            f = np.array([sx, 1])
            for q in _S: n.line(q*f, col, w*.8, p*1.8-.6)
            for i, q in enumerate(_T):
                n.line(q*f, chip, w*.6, p*2-1); n.dot(*(q[-1]*f), 6, chip, p)
                if p > .9 and k > .3: n.flow(q*f, t+i*.37, chip, 1, .9, 6)
        n.line(rect(-42,-42,84,84,12), chip, w, p*1.5-.5); n.line(rect(-20,-20,40,40,4), chip, w*.8, p*1.5-.5, .6+.4*math.sin(t*6))

_HEAD = smooth(mirror([(0,-250),(80,-240),(140,-190),(162,-110),(158,-30),(146,50),(118,130),(66,190),(0,206)]), True, 8)
_EYE = smooth([(34,-6),(62,-34),(118,-42),(104,-10),(66,4)], True, 8)
_NECK = smooth([(84,176),(86,240),(130,280),(250,316),(360,372),(410,470)], False, 10)
def head(n, x, y, k, col, t, p=1, eye=1., a=1):
    with n.at(x, y, k, 0, a):
        body = np.r_[_NECK, (_NECK*[-1, 1])[::-1]]
        n.black(body); n.black(_HEAD); n.fill(_HEAD, col, .05)
        for sx in (1, -1):
            f = np.array([sx, 1]); n.line(_NECK*f, col, 7, p)
            n.line(np.array([(160,-70),(182,-60),(184,30),(152,34)])*f, col, 5, p*1.5-.5)
            for q in ([(60,-120),(60,-170),(92,-200)],[(90,-100),(128,-130)],[(130,20),(96,48),(96,96)],[(30,-140),(30,-216)],[(118,70),(76,122),(40,122)]):
                q = np.array(q, float)*f; n.line(q, col, 3.5, p*2-1, .8); n.dot(*q[-1], 6, col, p)
                if p > .9: n.flow(q, t, GD, 1, .7, 5)
            e = _EYE*f; n.fill(e, col, .9*eye); n.line(e, mix(col, (1,1,1), .3), 4, 1, eye)
            n.spot(sx*76, -20, 95, col, .5*eye)
        n.line(_HEAD, col, 8, p)
        n.line([(-14,64),(0,74),(14,64)], col, 4, p*2-1); n.line([(-46,128),(0,120),(46,128)], col, 4, p*2-1)
        n.line(circ(0,-150,16), GD, 4, p*2-1)

_MAN = smooth(mirror([(0,-150),(26,-142),(34,-112),(24,-84),(16,-72),(24,-62),(62,-50),(76,-20),(84,40),(92,96),(78,100),(64,50),
    (54,4),(50,60),(48,120),(46,190),(40,250),(16,250),(12,180),(4,90),(0,84)]), True, 6)
def man(n, x, y, k, col, p=1, a=1):
    with n.at(x, y, k, 0, a): n.black(_MAN, .8); n.fill(_MAN, col, .1*p); n.line(_MAN, col, 5/max(k,.5)**.5, p)

_PLANE = mirror([(0,-200),(14,-184),(20,-140),(20,-60),(190,50),(190,78),(22,30),(18,120),(72,164),(72,184),(0,164)])
_PLANE = np.r_[_PLANE, _PLANE[:1]]
def plane(n, x, y, k, r, col, p=1, a=1, w=5):
    with n.at(x, y, k, r, a):
        n.black(_PLANE, .8); n.fill(_PLANE, col, .14*p); n.line(_PLANE, col, w, p)
        if k > .4:
            n.line([(0,-160),(0,120)], col, 3, p*2-1, .6)
            for s in (1, -1): n.line(rect(s*82-12, -14, 24, 44, 8), col, 4, p*2-1)

def icon(n, name, x, y, k, col, p=1, a=1, t=0):
    with n.at(x, y, k, 0, a):
        L = lambda P, w=6, c=col: n.line(np.array(P, float), c, w, p)
        if name == 'bag':
            L(rect(-60,-34,120,86,12)); L([(-24,-34),(-24,-58),(24,-58),(24,-34)]); L([(-60,4),(60,4)]); L(rect(-10,-6,20,20,3))
        elif name == 'law':
            q = 8*math.sin(t*2); L([(0,-62),(0,52)]); L([(-34,56),(34,56)]); L([(-58,-44+q),(0,-52),(58,-44-q)])
            for s, d in ((-1, q), (1, -q)):
                L([(s*58,-44+d),(s*82,10+d)], 4); L([(s*58,-44+d),(s*34,10+d)], 4); L(circ(s*58,10+d,24,0,180,16)); L([(s*82,10+d),(s*34,10+d)])
        elif name == 'med':
            L(smooth([(-44,-60),(-50,-20),(-22,8),(6,-20),(0,-60)])); L(smooth([(-22,8),(-20,46),(16,60),(44,40),(46,10)])); L(circ(46,-6,16)); L(circ(46,-6,5), 4)
        elif name == 'code':
            L([(-34,-34),(-66,0),(-34,34)]); L([(34,-34),(66,0),(34,34)]); L([(14,-48),(-14,48)])
        elif name == 'chart':
            L([(-56,-52),(-56,50),(60,50)]); L([(-40,30),(-12,2),(14,16),(54,-42)]); L([(28,-42),(54,-42),(54,-16)])
        elif name == 'atom':
            for q in (0, 60, 120):
                c, s = math.cos(math.radians(q)), math.sin(math.radians(q)); b = circ(0,0,1)*[64,22]; L(b@np.array([[c,s],[-s,c]]), 4)
            n.dot(0, 0, 10, col, p)
        elif name == 'robot':
            L(rect(-90,-100,180,130,24)); L(circ(-38,-40,18)); L(circ(38,-40,18)); L([(-40,4),(40,4)]); L([(0,-100),(0,-136)]); L(circ(0,-146,10))
            L(rect(-66,48,132,112,16)); L([(-66,70),(-112,100),(-112,140)]); L([(66,70),(112,100),(112,140)])
        elif name == 'nuke':
            for q in (-90, 30, 150):
                o = np.r_[circ(0,0,84,q-30,q+30,14), circ(0,0,26,q+30,q-30,8)]; o = np.r_[o, o[:1]]; n.fill(o, col, .3*p); L(o, 5)
            L(circ(0,0,12), 5); L(circ(0,0,104), 5)
        elif name == 'virus':
            L(circ(0,0,56))
            for i in range(10):
                q = i*TAU/10+t*.4; c, s = math.cos(q), math.sin(q); L([(56*c,56*s),(88*c,88*s)], 5); n.dot(92*c, 92*s, 9, col, p)
            for q, w in (((-18,-14),13),((20,8),16),((-12,26),9)): L(circ(*q, w), 4)
        elif name == 'heart':
            q = np.linspace(0, TAU, 50); L(np.c_[62*np.sin(q)**3, -(50*np.cos(q)-19*np.cos(2*q)-8*np.cos(3*q)-4*np.cos(4*q))])
        elif name == 'share':
            L([(-34,0),(36,-40)]); L([(-34,0),(36,40)]); [L(circ(*q, 16)) for q in ((-40,0),(42,-42),(42,42))]
        elif name == 'plus':
            L(circ(-14,-26,24)); L(circ(-14,60,52,190,350,20)); L([(44,-8),(44,40)]); L([(20,16),(68,16)])
        elif name == 'phone':
            L(rect(-90,-170,180,340,28)); L([(-22,-146),(22,-146)], 4); L(circ(0,146,9), 4)
