#!/usr/bin/env python3
"""THE CARVING, modelled in Blender: what a mason cut for the cathedral (docs/blender/WORLD_AUDIT.md, 5).

    python cathedral.py [--index ../../index.html] [--dry]

After stones in the Metropolitan Museum: the double capital of curled leaves (471339), the
capital with four heads (470282), the doorway from Moutiers-Saint-Jean (470313), the Spanish
altar with an arcade across its face (470899), the predella of Dalmau de Mur (463192), a tall
iron pricket candlestick (471230). Architecture is laid by hand, corner by corner; figures are
welded from solids and cut down. Frame while modelling: GAME axes, metres, y up, facing +z.
Written between the CARVED BLOCK markers of index.html in WORLD_BLOCK's own form (`wp` opens it).
The block is GENERATED: change this file.
"""
import sys,os,math,random,struct,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world import clear,decimate,weld,rough,cube,lathe,tube,ball,T
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree

class K:                                                # a piece: corners, faces, and how dark a corner is held (ink)
    def __init__(s):s.v=[];s.f=[];s.d=[]
    def add(s,vs,fs,dk=0):
        b=len(s.v);s.v+=[V(p) for p in vs];s.d+=[dk]*len(vs);s.f+=[[b+i for i in f] for f in fs];return s
    def put(s,o,M=None,flip=False):
        b=len(s.v);s.v+=[(M@p if M else p.copy()) for p in o.v];s.d+=o.d;s.f+=[[b+i for i in (f[::-1] if flip else f)] for f in o.f];return s
    def rings(s,R,close=True,cap=False,dk=0):           # a skin over sections, foot to head; each section goes anticlockwise seen from above
        n=len(R[0]);vs=[p for r in R for p in r];fs=[]
        for i in range(len(R)-1):
            for k in range(n if close else n-1):a=i*n+k;b=i*n+(k+1)%n;fs.append([a,b,b+n,a+n])
        if cap:fs.append([(len(R)-1)*n+k for k in range(n)])
        return s.add(vs,fs,dk)
    def box(s,x,y,z,w,h,d,M=None,faces='xXyYzZ',dk=0):
        vs=[V((x+a*w/2,y+b*h/2,z+c*d/2)) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
        if M:vs=[M@p for p in vs]
        F=dict(x=[0,1,3,2],X=[4,6,7,5],y=[0,4,5,1],Y=[2,3,7,6],z=[0,2,6,4],Z=[1,5,7,3]);return s.add(vs,[F[k] for k in faces],dk)
    def blend(s,o):                                     # a solid out of Blender (z up, facing -y), into the game's axes
        me=o.data;return s.add([(p.co.x,p.co.z,-p.co.y) for p in me.vertices],[list(p.vertices) for p in me.polygons])
def circ(r,y,n,a0=0,sq=1,x=0,z=0):return [V((x+r*math.sin(a0+i/n*T),y,z+r*sq*math.cos(a0+i/n*T))) for i in range(n)]
def turned(P,n,a0=0,x=0,z=0,cap=False,sq=1):return K().rings([circ(r,y,n,a0,sq,x,z) for r,y in P],cap=cap)
def arch(w,y0,n,k=1.6):                                 # the game's own gArch
    R=w*k;cx=R-w;ta=math.acos(-cx/R);L=[(cx+R*math.cos(math.pi-(math.pi-ta)*i/n),y0+R*math.sin(math.pi-(math.pi-ta)*i/n)) for i in range(n+1)];return L+[(-x,y) for x,y in L[:-1][::-1]]

# ---------------- what is carved over and over
def leaf(P,W,ridge=.03):                                # a leaf that climbs the bell and curls over at the tip: (out, up) down its spine, half widths
    R=[]
    for (r,y),w in zip(P,W):R.append([V((-w,y,r-ridge*.6)),V((0,y,r+ridge)),V((w,y,r-ridge*.6))])
    k=K();n=len(R);k.add([p for r in R for p in r],[f for i in range(n-1) for f in([i*3,i*3+1,i*3+4,i*3+3],[i*3+1,i*3+2,i*3+5,i*3+4])]);return k
def skull(s=1,n=7):                                     # small, for a ledge ten metres off: the holes are what reads
    k=K().rings([circ(.050,-.105,n,0,.95,z=.030),circ(.074,-.040,n,0,.95,z=.022),circ(.092,.030,n,0,1.05),circ(.080,.090,n,0,1.1,z=-.008),circ(.040,.122,n,0,1.1,z=-.012)],cap=True)
    for sd in(-1,1):k.add([(sd*.036+dx,.012+dy,z) for dx,dy,z in((-.024,-.018,.112),(.024,-.018,.112),(.026,.016,.110),(-.020,.022,.112))],[[0,1,2,3]],.92)
    k.add([(-.012,-.040,.112),(.012,-.040,.112),(0,-.008,.118)],[[0,1,2]],.92);k.add([(-.038,-.088,.098),(.038,-.088,.098),(.038,-.074,.102),(-.038,-.074,.102)],[[0,1,2,3]],.8)
    o=K();o.put(k,Matrix.Scale(s,4));return o
def turn(o,a,at=(0,0,0),tip=0):return K().put(o,Matrix.Translation(at)@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(tip,4,'X'))

# ---------------- the arcade's piers: a core and four shafts; 7.75 to where the capital sits
def quat(r,y,k=1):                                      # the section: four shafts on a core
    L=[]
    for i in range(4):
        a=i*T/4;L+=[V((q*r*math.sin(a+d),y,q*r*math.cos(a+d))) for d,q in((-.24,1),(.24,1),(T/8,.66+.30*(1-k)))]
    return L
def pier():
    k=turned([(.80,0),(.80,.34),(.70,.44)],8,T/16)
    k.rings([quat(.70,.40,.2),quat(.735,.50,.2),quat(.69,.59,.4),quat(.60,.64,.7),quat(.635,.74,.8),quat(.55,.82)])
    k.rings([quat(.55,.82),quat(.54,2.5),quat(.535,4.10)]);k.rings([quat(.535,4.10),quat(.60,4.16,.9),quat(.60,4.24,.9),quat(.53,4.30)]);k.rings([quat(.53,4.30),quat(.525,6.0),quat(.52,7.75)]);return k
def bell(k):
    k.rings([quat(.52,0),quat(.60,.05,.6),quat(.60,.12,.6),quat(.50,.17,.4)]);k.rings([circ(.47,.15,8,T/16),circ(.50,.62,8,T/16),circ(.66,1.10,8,T/16)])
    q=lambda h,y:[V((-h,y,h)),V((h,y,h)),V((h,y,-h)),V((-h,y,-h))]
    k.rings([q(.60,1.08),q(.72,1.18),q(.72,1.28),q(.79,1.33),q(.79,1.46)],cap=False);k.add(q(.60,1.08),[[3,2,1,0]]);return k
def capital(heads):
    k=bell(K());low=leaf([(.47,.14),(.53,.44),(.62,.60),(.70,.57)],[.10,.15,.13,.045]);hi=leaf([(.48,.40),(.62,.80),(.80,1.04),(.93,1.00),(.90,.88)],[.09,.13,.15,.13,.04])
    for i in range(8):k.put(turn(low,i*T/8+(0 if heads else T/16)))
    for i in range(4):
        a=T/8+i*T/4
        if heads:k.put(turn(skull(2.35,6),a,(.66*math.sin(a),.86,.66*math.cos(a)),.16))
        else:k.put(turn(hi,a));k.put(turn(leaf([(.50,.62),(.64,.92),(.74,.94)],[.07,.10,.04]),a+T/8))
    return k

# ---------------- figures: a dead king with his sword, a veiled one with a book
def figure(kind,n):
    L=[cube(0,0,.05,.50,.40,.10),lathe([(.20,.08),(.215,.25),(.18,.60),(.165,.95),(.205,1.22),(.20,1.34),(.09,1.44)],22,0,.0,.78,.09,kind*2+1),ball(0,-.02,1.56,.115,.9,1.0,1.15)]
    if kind==0:
        L+=[lathe([(.11,1.62),(.125,1.76)],10,0,-.01)]+[cube(.115*math.cos(i/6*T),-.01+.115*math.sin(i/6*T),1.79,.05,.05,.11) for i in range(6)]
        L+=[cube(0,-.215,.62,.055,.04,1.02),cube(0,-.215,1.12,.26,.05,.05),tube([(-.20,0,1.28),(-.26,-.10,1.02),(-.03,-.22,1.14)],.052,2),tube([(.20,0,1.28),(.26,-.10,1.02),(.03,-.22,1.16)],.052,2),cube(0,.10,.72,.46,.06,1.18)]
    else:
        L+=[lathe([(.17,1.18),(.165,1.38),(.150,1.58),(.10,1.72),(.03,1.77)],16,0,.02,1.02,.05,2),cube(0,-.20,1.05,.24,.07,.30,-.35),tube([(-.20,0,1.28),(-.25,-.08,1.0),(-.08,-.19,.95)],.052,2),tube([(.20,0,1.28),(.25,-.08,1.0),(.08,-.19,.95)],.052,2)]
    o=weld(L,.024)
    for v in o.data.vertices:                           # the face is a hollow
        p=V((v.co.x*1.2,v.co.y+.14,(v.co.z-1.555)*.9));d=p.length
        if d<.095:v.co.y+=.085*(1-d/.095)
    rough(o,.008,9,4+kind);o=decimate(o,n);k=K().blend(o)
    k.add([(-.045,1.515,.075),(.045,1.515,.075),(.050,1.60,.080),(-.050,1.60,.080)],[[0,1,2,3]],.9) if kind==0 else None
    return k
def kneeler(n):
    L=[lathe([(.24,0),(.23,.16),(.17,.42),(.185,.62),(.15,.72),(.07,.78)],16,0,0,1.1,.06,3),cube(.0,.16,.10,.30,.40,.18),ball(0,-.07,.88,.095,.95,1.05,1.1),lathe([(.10,.76),(.125,.90),(.07,1.02)],12,0,-.03),tube([(-.15,0,.62),(-.12,-.22,.60),(0,-.30,.74)],.045,2),tube([(.15,0,.62),(.12,-.22,.60),(0,-.30,.74)],.045,2)]
    o=weld(L,.026)
    for v in o.data.vertices:
        if v.co.z>.55:v.co.y-=(v.co.z-.55)*.30
    return K().blend(decimate(o,n))

# ---------------- the doorway. The jamb's origin is the door's edge on the wall's face; an order is .5 out and .42 forward of the last
def jamb():
    k=K();H=6.65;O=[(.32,.12),(.82,.54),(1.32,.96)]
    k.add([(0,0,0),(0,0,.30),(.52,0,.72),(1.02,0,1.14),(1.02,0,1.36),(1.72,0,1.36),(1.72,0,0)]+[(0,.55,0),(0,.55,.30),(.52,.55,.72),(1.02,.55,1.14),(1.02,.55,1.36),(1.72,.55,1.36),(1.72,.55,0)],[[i,i+1,i+8,i+7] for i in range(6)]+[[7,8,9,10,11,12,13]])
    for x,z in O:
        k.put(turned([(.25,.55),(.25,.66),(.18,.74),(.215,.82),(.17,.90)],8,T/16,x,z));k.put(turned([(.165,.90),(.16,3.0),(.155,H-.72)],8,T/16,x,z));k.put(turned([(.205,H-.76),(.205,H-.68),(.15,H-.62),(.17,H-.30),(.25,H-.14)],8,T/16,x,z))
        for i in range(5):k.put(turn(leaf([(.15,H-.62),(.20,H-.36),(.30,H-.20),(.28,H-.30)],[.05,.075,.075,.02],.02),-T/4-.35+i*T/8*.95,(x,0,z)))
        k.box(x,H-.07,z,.54,.14,.54)
    for (x0,z0),(x1,z1) in zip(O,O[1:]):                 # the splay behind them
        k.add([(x0,.55,z0+.02),(x1-.02,.55,z1-.10),(x1-.02,H,z1-.10),(x0,H,z0+.02)],[[0,1,2,3]])
    k.add([(0,.55,0),(O[0][0],.55,O[0][1]-.05),(O[0][0],H,O[0][1]-.05),(0,H,0)],[[0,1,2,3]])
    k.add([(O[2][0]+.10,.55,.96),(1.62,.55,.96),(1.62,H,.96),(O[2][0]+.10,H,.96)],[[0,1,2,3]]);k.add([(1.62,.55,.96),(1.62,.55,0),(1.62,H,0),(1.62,H,.96)],[[0,1,2,3]])
    a=-.70;fx,fz=.50,.66                                 # a corbel and a canopy between the first two, for whoever stands there
    c=turned([(.03,1.22),(.10,1.42),(.22,1.66),(.27,1.72),(.27,1.82)],8,T/16,cap=True);k.put(turn(c,0,(fx,0,fz)))
    c=turned([(.27,3.98),(.30,4.05),(.30,4.24),(.20,4.36),(.05,4.86)],6,0);c.add([p for p in circ(.27,3.98,6)],[[5,4,3,2,1,0]],.7)
    for i in range(6):q=turned([(.055,0),(0,.30)],4);c.put(q,Matrix.Translation((.28*math.sin(i/6*T),4.20,.28*math.cos(i/6*T))))
    k.put(turn(c,0,(fx,0,fz)));return k
def archivolt():                                         # three orders, a roll and a hollow to each; leaves up the middle one. From the springing, on the wall's face
    k=K();S=[(-.23,-.25),(-.23,.05),(-.15,.19),(-.03,.22),(.03,.10),(.10,.24),(.21,.20),(.23,.06),(.23,-.25)]
    for o in range(3):
        w=1.9+.32+o*.5;z0=.12+o*.42;P=arch(w,0,7);R=[]
        for i,(x,y) in enumerate(P):
            a=P[max(0,i-1)];b=P[min(len(P)-1,i+1)];t=V((b[0]-a[0],b[1]-a[1])).normalized();nx,ny=-t.y,t.x                  # (left foot to right foot: the outside is on the left)
            q=1/max(.6,abs(V((P[i][0]-a[0],P[i][1]-a[1])).normalized().dot(t)) if i and i<len(P)-1 else 1)
            R.append([V((x+nx*r*q,y+ny*r*q,z0+z)) for r,z in S])
        n=len(S);k.add([p for r in R for p in r],[[i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1] for i in range(len(R)-1) for j in range(n-1)])
        if o==1:
            for i in range(1,len(P)-1):
                x,y=P[i]
                if abs(x)<.05:continue
                an=math.atan2(P[i+1][0]-P[i-1][0],P[i+1][1]-P[i-1][1]);l=leaf([(0,-.16),(.09,0),(.15,.12),(.07,.17)],[.05,.10,.08,.02],.02);k.put(l,Matrix.Translation((x,y,z0+.17))@Matrix.Rotation(-an,4,'Z'))
    return k
def tympanum():                                          # over the door: the horned one on his throne, his sword across him, and the dead on their knees. The lintel under it
    L=[cube(0,.02,.38,.92,.30,.76),cube(0,.10,1.05,.78,.14,1.5),lathe([(.34,.30),(.33,.62),(.20,.86),(.245,1.22),(.23,1.36),(.10,1.46)],20,0,-.10,.75,.05,1),
       cube(-.17,-.30,.52,.20,.34,.46),cube(.17,-.30,.52,.20,.34,.46),ball(0,-.17,1.62,.145,.92,1.05,1.15),cube(0,-.44,.80,1.36,.05,.10,0,.10),cube(-.44,-.44,.84,.05,.07,.30,0,.10),
       tube([(-.24,-.10,1.30),(-.36,-.26,1.02),(-.20,-.42,.84)],.06,2),tube([(.24,-.10,1.30),(.36,-.26,1.02),(.20,-.42,.80)],.06,2)]
    for s in(-1,1):L.append(tube([(s*.09,-.14,1.74,1.3),(s*.27,-.12,1.86,1.1),(s*.40,-.14,1.78,.8),(s*.42,-.18,1.62,.4)],.052,2))
    o=weld(L,.030);rough(o,.008,8,2);k=K();q=K().blend(decimate(o,330));k.put(q,Matrix.Translation((0,.10,.02))@Matrix.Scale(1.12,4))
    for sd in(-1,1):k.add([(sd*.062+dx,1.90+dy,.352) for dx,dy in((-.036,-.026),(.036,-.026),(.036,.026),(-.036,.026))],[[0,1,2,3]],.95)
    M=[]                                                 # the almond of light about him
    for i in range(17):
        a=i/16*T;x=.80*math.sin(a)*(1-.18*abs(math.cos(a)));y=1.26+1.30*math.cos(a);d=V((math.sin(a),math.cos(a)));M.append([V((x-d.x*.06,y-d.y*.06,0)),V((x,y,.15)),V((x+d.x*.07,y+d.y*.07,0))])
    k.add([p for r in M for p in r],[f for i in range(16) for f in([i*3,i*3+1,i*3+4,i*3+3],[i*3+1,i*3+2,i*3+5,i*3+4])])
    kn=kneeler(100)
    for x,s,a in((1.13,.98,-1.05),(1.62,.66,-1.05),(-1.13,.98,1.05),(-1.62,.66,1.05)):k.put(kn,Matrix.Translation((x,.10,.14))@Matrix.Rotation(a,4,'Y')@Matrix.Scale(s,4))
    k.box(0,-.10,.20,4.1,.40,.52);k.box(0,.12,.22,4.1,.07,.62)  # the lintel, its ledge, and a row of the dead along it
    for i in range(7):
        if i!=3:k.put(turn(skull(1.05,6),0,((i-3)*.52,-.10,.44)))
    for i in range(8):                                   # a wheel in the middle, whatever it meant
        a=i/8*T;b=(i+1)/8*T;p=lambda r,t,z:V((r*math.sin(t),-.10+r*math.cos(t),z));k.add([p(.19,a,.46),p(.19,b,.46),p(.14,b,.52),p(.14,a,.52)],[[3,2,1,0]]);k.add([p(.02,a-.5,.47),p(.02,a+.5,.47),p(.15,a+.08,.50),p(.15,a-.08,.50)],[[3,2,1,0]])
    k.add([V((.145*math.sin(i/8*T),-.10+.145*math.cos(i/8*T),.465)) for i in range(8)],[[7,6,5,4,3,2,1,0]],.85);return k
def gargoyle():                                          # a spout: he crouches on the wall, and leans out with his mouth open. Out along +z, the mouth at 1.42
    L=[tube([(0,.10,-.02,1.5),(0,-.35,.02,1.45),(0,-.75,.10,1.1),(0,-1.05,.20,.95)],.135,2),ball(0,-1.16,.25,.165,.85,1.15,.85),cube(0,-1.33,.24,.15,.22,.08,-.10),cube(0,-1.30,.10,.13,.20,.05,.28),
       tube([(-.12,-.40,.02),(-.24,-.52,-.10),(-.20,-.74,-.16)],.055,2),tube([(.12,-.40,.02),(.24,-.52,-.10),(.20,-.74,-.16)],.055,2)]
    for s in(-1,1):L+=[tube([(s*.09,-1.10,.34,1.2),(s*.17,-1.02,.50,.8),(s*.15,-.90,.58,.3)],.045,2),cube(s*.17,-.42,.26,.05,.60,.34,.45,s*.35)]
    o=weld(L,.030);k=K().blend(decimate(o,170));k.add([(-.055,.13,1.36),(.055,.13,1.36),(.055,.20,1.40),(-.055,.20,1.40)],[[0,1,2,3]],.95);return k

# ---------------- the altar and what stands behind it
def altar():                                             # 3 x 1.12 x 1.2, on the dais: four round arches on five little columns, and who is in them
    k=K();k.box(0,.07,0,3.10,.14,1.26,faces='xXYzZ');k.box(0,.54,-.10,2.86,.80,.80,faces='xXzZ');k.box(0,1.04,0,3.20,.16,1.34);k.add([(-1.5,.90,.58),(1.5,.90,.58),(1.60,.96,.67),(-1.60,.96,.67)],[[0,1,2,3]])
    for sd in(-1,1):k.box(sd*1.46,.52,0,.08,.76,1.12)
    n=6;z=.58;W=.70
    for b in range(4):
        cx=(b-1.5)*W;A=[(cx-.25*math.cos(i/n*math.pi),.56+.25*math.sin(i/n*math.pi)) for i in range(n+1)]
        x0,x1=cx-W/2-(.1 if b==0 else 0),cx+W/2+(.1 if b==3 else 0);top=[(x0+(x1-x0)*i/n,.92) for i in range(n+1)]
        k.add([(x,y,z) for x,y in A]+[(x,y,z) for x,y in top],[[i,i+1,n+2+i,n+1+i] for i in range(n)]);k.add([(x,y,z) for x,y in A]+[(x,y,.30) for x,y in A],[[i+1,i,n+1+i,n+2+i] for i in range(n)])
        for s,xx in((-1,x0),(1,x1)):e=cx+s*.25;q=[(e,.56,z),(xx,.56,z),(xx,.92,z)];k.add(q,[[0,1,2] if s>0 else [2,1,0]])
        k.put(turn(skull(1.9),(b-1.5)*.22,(cx,.355,.44),-.06))
    for b in range(5):
        x=(b-2)*W;k.box(x,.18,.50,.20,.08,.20,faces='xXYzZ');k.put(turned([(.095,.22),(.07,.27),(.066,.44),(.085,.46),(.115,.55)],6,0,x,.50));k.box(x,.565,.50,.24,.05,.22)
    return k
def cloth():                                             # a runner down the middle of the slab, long at the front and worn to threads
    R=random.Random(5);k=K();n=7;R0=[]
    for y,z in((1.135,-.66),(1.135,0),(1.140,.66),(1.05,.69),(.80,.70),(.55,.72),(.40,.73)):R0.append([V(((i/(n-1)-.5)*(1.16-.05*(1.13-y)),y+(0 if y>.5 else R.uniform(-.16,.16)),z+(.030*math.sin(i*2.1) if y<1.06 else 0))) for i in range(n)])
    k.rings(R0,close=False);k.f=[f[::-1] for f in k.f];b=[f[::-1] for f in k.f[12:]];k.f+=b;return k
def niche():                                             # a bay of the screen, a metre wide: two thin buttresses, a cusped arch under a gable, a foot to stand on. From its own foot up
    k=K();k.add([(-.5,0,.04),(.5,0,.04),(.5,2.75,.04),(-.5,2.75,.04)],[[0,1,2,3]],.45)
    for sd in(-1,1):
        x=sd*.46;k.box(x,1.02,.17,.13,2.04,.30,faces='xXzZ');k.box(x,2.10,.17,.17,.12,.34);k.box(x,2.45,.15,.10,.58,.20,faces='xXzZ');k.put(turned([(.10,2.72),(0,3.30)],4,T/8,x,.15))
    P=arch(.39,1.66,4,1.5);z=.30;G=[(-.44+.88*i/8,2.12+.62*(1-abs(i-4)/4)) for i in range(9)];n=9
    k.add([(x,y,z) for x,y in P]+[(x,y,z) for x,y in G],[[i,i+1,n+i+1,n+i] for i in range(n-1)]);k.add([(x,y,z) for x,y in P]+[(x,y,.06) for x,y in P],[[i+1,i,n+i,n+i+1] for i in range(n-1)])
    for sd in(-1,1):k.add([(sd*.39,1.66,z),(sd*.20,1.80,z-.02),(sd*.335,1.92,z)],[[0,1,2] if sd<0 else [2,1,0]])     # the cusps
    for i in(1,2,3,5,6,7):k.put(turned([(.055,-.05),(.075,.01),(0,.09)],4,0),Matrix.Translation((G[i][0],G[i][1]+.03,z)))
    k.put(turned([(.03,0),(.03,.10),(.09,.16),(0,.30)],4,0),Matrix.Translation((0,2.72,z)));k.put(turned([(.10,0),(.15,.09),(.24,.16),(.24,.22)],6,0,0,.20,cap=True));return k

# ---------------- iron: a tripod, a twisted stem, a hoop of five prickets. The flames are at .22 about 2.45, where the game puts its light
def rod(P,r,n=3):                                        # a thin bar along a path
    R=[];up=V((0,1,0))
    for i,p in enumerate(P):
        p=V(p);t=(V(P[min(len(P)-1,i+1)])-V(P[max(0,i-1)])).normalized();a=t.cross(up);a=a.normalized() if a.length>.1 else V((1,0,0));b=a.cross(t);rr=r[i] if isinstance(r,(list,tuple)) else r;R.append([p+(a*math.cos(j/n*T)+b*math.sin(j/n*T))*rr for j in range(n)])
    return K().rings(R)
def stand():
    k=K();N=9;k.rings([circ(.030 if 0<i<N else .024,.34+i*(1.82/N),4,i*T/8*.75) for i in range(N+1)])
    k.put(turned([(.028,.30),(.062,.35),(.062,.40),(.028,.45)],6));k.put(turned([(.028,1.18),(.055,1.22),(.055,1.27),(.028,1.31)],6));k.put(turned([(.028,2.10),(.060,2.15),(.028,2.20),(.028,2.30),(0,2.62)],6))
    for i in range(3):
        a=i/3*T;d=lambda r,y:(r*math.sin(a),y,r*math.cos(a));k.put(rod([d(.02,.40),d(.13,.37),d(.25,.22),d(.29,.04),d(.36,.015)],[.022,.024,.021,.019,.014],4))
    m=10;H=[circ(r,y,m) for r,y in((.215,2.24),(.235,2.24),(.235,2.285),(.215,2.285))];k.rings(H+[H[0]])
    for i in range(5):
        a=i/5*T;d=lambda r,y,q=0:(r*math.sin(a+q),y,r*math.cos(a+q));k.put(rod([d(.02,2.12),d(.12,2.06),d(.21,2.14),d(.225,2.25)],[.012,.012,.012,.010]));k.put(turned([(.02,2.27),(.055,2.31),(.055,2.325)],6,0,*[d(.22,0)[0],d(.22,0)[2]],cap=True))
    return k
def wax():
    R=random.Random(8);k=K()
    for i in range(5):
        a=i/5*T;x,z=.22*math.sin(a),.22*math.cos(a);h=(2.55,2.46,2.52,2.42,2.50)[i];k.put(turned([(.044,2.325),(.034,2.35),(.031,h-.02),(.024,h)],5,R.random(),x,z,cap=True))
        b=R.uniform(0,T);k.put(turned([(.016,2.25+R.uniform(0,.05)),(.013,2.34),(0,2.40)],3,0,x+.05*math.sin(b),z+.05*math.cos(b)))
    return k

PIECES=[('kPier',pier,.35),('kCap0',lambda:capital(0),.5),('kCap1',lambda:capital(1),.5),('kJamb',jamb,.8),('kArch',archivolt,.5),('kTymp',tympanum,.6),('kFig0',lambda:figure(0,230),.4),('kFig1',lambda:figure(1,190),.4),
  ('kGarg',gargoyle,.4),('kAltar',altar,.5),('kNiche',niche,.6),('cloth',cloth,.3),('stand',stand,.15),('wax',wax,.15)]
def pack(k,reach,cap=.66,ground=False):                     # (`ground`: the piece stands on soil at 0, and what is under it is dark)
    F=[]
    for f in k.f:
        for i in range(1,len(f)-1):
            t=(f[0],f[i],f[i+1]);a,b,c=(k.v[j] for j in t)
            if (b-a).cross(c-a).length>1e-7:F.append(t)
    at={};vs=[];dk=[];ix=[]                                  # corners that coincide are one, unless one of them is inked
    for i,p in enumerate(k.v):
        q=(round(p.x*2e3),round(p.y*2e3),round(p.z*2e3),round(k.d[i]*100))
        if q not in at:at[q]=len(vs);vs.append(p);dk.append(k.d[i])
        ix.append(at[q])
    F=[tuple(ix[j] for j in f) for f in F];F=[f for f in F if len(set(f))==3];used=sorted({j for f in F for j in f});m={j:i for i,j in enumerate(used)};vs=[vs[j] for j in used];dk=[dk[j] for j in used];F=[tuple(m[j] for j in f) for f in F]
    N=[V((0,0,0)) for _ in vs]
    for a,b,c in F:
        n=(vs[b]-vs[a]).cross(vs[c]-vs[a])
        for j in(a,b,c):N[j]+=n
    bvh=BVHTree.FromPolygons(vs,F);R=random.Random(1);A=[]
    for p,n,d in zip(vs,N,dk):
        n=n.normalized() if n.length>1e-9 else V((0,1,0));h=0;C=96
        for _ in range(C):
            r=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();r=r if r.dot(n)>=0 else -r;q=bvh.ray_cast(p+n*.008,r,reach)
            if q[0] is not None:h+=1-q[3]/reach*.7
            elif ground and r.y<-.05 and p.y<reach:h+=.7*(1-max(0,p.y)/reach)
        A.append(d if d else min(cap,1.05*h/C))
    lo=[min(p[a] for p in vs) for a in range(3)];sz=[max(1e-4,max(p[a] for p in vs)-lo[a]) for a in range(3)]
    b=b''.join(struct.pack('<3H',*[round((p[a]-lo[a])/sz[a]*65535) for a in range(3)]) for p in vs)+bytes(round(a*255) for a in A)
    return lo+sz,len(vs),len(F),b+struct.pack('<%dH'%(len(F)*3),*[j for f in F for j in f])
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== CARVED BLOCK: GENERATED by tools/blender/cathedral.py. Never edit it: change the script and run it. ==== */','const CARVED_BLOCK={'];tot=0
    for name,fn,reach in PIECES:
        clear();box,n,t,b=pack(fn(),reach);d=base64.b64encode(b).decode();tot+=len(d);L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in box)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},');print(f'{name:7} tris {t:4} verts {n:4} text {len(d)}')
    out+=['};','/* ==== end of the CARVED BLOCK ==== */'];txt='\n'.join(out);print('all of it',tot)
    if '--dry' in sys.argv:return
    s=open(ix).read();a=s.index('/* ==== CARVED BLOCK:');e='/* ==== end of the CARVED BLOCK ==== */';z=s.index(e)+len(e);open(ix,'w').write(s[:a]+txt+s[z:])
if __name__=='__main__':main()
