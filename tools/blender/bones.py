#!/usr/bin/env python3
"""THE DEAD, modelled in Blender: the host's skeleton and the Warden's.

    python bones.py [--index ../../index.html] [--dry]

Drawn after two public-domain prints in the Metropolitan Museum: the skeletons, front and
back, of `Two Flayed Men and Their Skeletons` (358117, about 1540) and the skull of Duerer's
coat of arms (336220, 1503). A part is a rigid piece in its JOINT's frame (tools/blender/
README.md), the joint at the origin, y up, facing +z, for a body of scale 1; the game sizes
the mesh. Colour is a face's, shade and stain a corner's. `BONE_BLOCK` is GENERATED.
"""
import sys,os,math,random,struct,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Vector as V,noise
from mathutils.bvhtree import BVHTree
import world as W
T=math.tau
PAL=dict(bone='#857960',boneL='#9c9075',boneD='#5d523f',ink='#0b0908',sinew='#40261f',flesh='#2a1a17',rag='#463a2d',ragD='#382e24',shroud='#6f6753',shroudD='#5a5242',rust='#50392b',iron='#454443',ironD='#2b2a2b',leather='#3d2b1d',tooth='#a99e80',horn='#3a3028',hornL='#564a3a',cloth='#4a1f1c',clothD='#26100f',gold='#8a6a34')
KEYS=list(PAL)
HI=False                                                  # the Warden is made finer than the host, who come in dozens
class M:                                                  # a mesh being put together: corners, faces, a colour a face
    def __init__(s):s.v=[];s.f=[];s.c=[]
    def add(s,vs,fs,col):
        o=len(s.v);s.v+=[V(p) for p in vs]
        for k,f in enumerate(fs):s.f.append([o+i for i in f]);s.c.append(col(k,f) if callable(col) else col)
        return s
    # a bone: rings strung along points (x,y,z,r[,r2]); n sides; `a` turns the section
    def sweep(s,P,n,col,cap=(1,1),a=0,up=None):
        if not HI and n>3:                                 # (a host's bone: a side fewer, and a flat one is a wedge)
            if a:a=T/4
            n=3 if a else 4
        P=[tuple(p)+(p[3],) if len(p)==4 else tuple(p) for p in P];vs=[];q=[V(p[:3]) for p in P];N=None
        for i,p in enumerate(P):
            d=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized()
            if N is None:N=(V(up) if up else (V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))))
            N=(N-d*N.dot(d)).normalized();B=d.cross(N)
            for k in range(n):t=a+k/n*T;vs.append(q[i]+N*math.cos(t)*p[3]+B*math.sin(t)*p[4])
        fs=[]
        for i in range(len(P)-1):
            for k in range(n):fs.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k])
        if cap[0]:fs.append(list(range(n))[::-1])
        if cap[1]:fs.append([(len(P)-1)*n+k for k in range(n)])
        return s.add(vs,fs,col)
    def plate(s,pts,th,col,dish=0,back=None):             # a thin bone: an outline, a middle pushed in, two faces
        P=[V(p) for p in pts];c=sum(P,V())/len(P);n=V()
        for i in range(len(P)):n+=(P[i]-c).cross(P[(i+1)%len(P)]-c)
        n.normalize();k=len(P);vs=[p+n*th/2 for p in P]+[c+n*(th/2-dish)]+[p-n*th/2 for p in P]+[c-n*(th/2+dish)]
        fs=[[i,(i+1)%k,k] for i in range(k)]+[[k+1+(i+1)%k,k+1+i,2*k+1] for i in range(k)]+[[i,k+1+i,k+1+(i+1)%k,(i+1)%k] for i in range(k)]
        b=back or col;return s.add(vs,fs,lambda j,f:col if j<k else b)
    def rag(s,top,length,n,col,colB,seed,flare=1.2,out=(0,0,1),two=True): # a strip of cloth that hangs, torn at the foot: top edge a..b
        R=random.Random(seed);a,b=V(top[0]),V(top[1]);o=V(out);vs=[];fs=[]
        for r in range(3):
            for i in range(n+1):
                u=i/n;p=a.lerp(b,u);mid=(a+b)/2;p=mid+(p-mid)*(1+(flare-1)*r/2);l=length*(r/2)*(1 if r<2 else R.uniform(.62,1.12));vs.append(p+V((0,-l,0))+o*(.018*(1 if i&1 else -1)*(r>0)+.03*r))
        for r in range(2):
            for i in range(n):j=r*(n+1)+i;fs.append([j,j+n+1,j+n+2,j+1])
        m=len(fs);fs+=[f[::-1] for f in fs] if two else [];return s.add(vs,fs,lambda k,f:(col if (k%m)%2==0 else colB))
    def lathe(s,prof,n,col,a0=0,a1=360,sq=1,z=0,two=False,wob=0,seed=0,x=0): # (r,y[,z]) turned about y; an arc if asked. 0 is the front
        R=random.Random(seed);full=a1-a0>=360;m=n if full else n+1;vs=[];fs=[]
        for p in prof:
            r,y=p[0],p[1];dz=p[2] if len(p)>2 else 0
            for i in range(m):
                t=math.radians(a0+(a1-a0)*i/n);w=1+R.uniform(-wob,wob);vs.append((x+r*w*math.sin(t),y+(R.uniform(-wob,wob)*.25),z+dz+r*w*math.cos(t)*sq))
        for j in range(len(prof)-1):
            for i in range(n):k=(i+1)%m;fs.append([j*m+i,j*m+k,(j+1)*m+k,(j+1)*m+i])
        if prof[-1][1]<prof[0][1]:fs=[f[::-1] for f in fs]
        c=len(fs);fs+=[f[::-1] for f in fs] if two else [];return s.add(vs,fs,lambda k,f:col(k%c,f) if callable(col) else col)
    def ball(s,c,r,col,sub=1,sx=1,sy=1,sz=1):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);vs=[(v.co.x*sx+c[0],v.co.y*sy+c[1],v.co.z*sz+c[2]) for v in bm.verts];fs=[[v.index for v in f.verts] for f in bm.faces];bm.free();return s.add(vs,fs,col)
    def mirror(s):o=M();o.v=[V((-p.x,p.y,p.z)) for p in s.v];o.f=[f[::-1] for f in s.f];o.c=list(s.c);return o
    def join(s,o):k=len(s.v);s.v+=o.v;s.f+=[[i+k for i in f] for f in o.f];s.c+=o.c;return s
    def move(s,f):s.v=[V(f(p)) for p in s.v];return s

# ---------------- the skull, carved: solids welded, sockets bored, cut down
def skull(n,big=False):
    W.clear();L=[]
    E=lambda x,y,z,r,sx=1,sy=1,sz=1:L.append(W.ball(x,y,z,r,sx,sy,sz))
    E(0,.268,-.022,.115,.93,.98,1.16)                      # the vault
    E(0,.185,.058,.075,.90,1.0,.86);E(0,.137,.086,.046,1.02,.78,.86)                # the face, the upper jaw
    for x in(1,-1):E(.046*x,.250,.092,.032,1.25,.55,.8);E(.076*x,.176,.062,.030,.75,.72,1.15);E(.088*x,.185,.012,.022,.5,.6,2.2)     # brow, cheekbone, its arch
    E(0,.222,.112,.017,.8,1.4,.8)
    if big:E(0,.262,.098,.034,2.0,.55,.8);E(0,.118,.100,.044,1.0,.9,.9);E(0,.35,-.03,.035,.35,.7,2.4)                                  # a heavier brow, a longer muzzle, a crest
    o=W.weld(L,.0085);bo=[(.043,.211,.118,.0335,1.05,.95,1.1),(-.043,.211,.118,.0335,1.05,.95,1.1),(0,.166,.135,.0175,.95,1.55,1.5),(.098,.225,.040,.034,.45,1.05,1.15),(-.098,.225,.040,.034,.45,1.05,1.15)]
    for b in bo:                                           # (pushed in, not cut out: every corner near a hollow goes to its floor)
        c=V(b[:3])
        for v in o.data.vertices:
            d=V(((v.co.x-c.x)/b[4],(v.co.y-c.y)/b[5],(v.co.z-c.z)/b[6]));k=d.length/b[3]
            if k<1:
                w=(1-k*k)
                if abs(c.x)>.09:v.co.x-=math.copysign(.016,c.x)*w
                else:v.co.z-=(.042 if c.x else .030)*w**.6
    o=W.decimate(o,n);m=M();me=o.data
    hole=lambda p:any((V(((p.x-b[0])/b[4],(p.y-b[1])/b[5],0)).length<b[3]*.86 and p.z>.045) for b in bo[:3])
    m.add([v.co for v in me.vertices],[list(f.vertices) for f in me.polygons],lambda k,f:'ink' if hole(sum((me.vertices[i].co for i in f),V())/len(f)) else 'bone')
    return m
def arc(y,r,z,a,n,h,sq=.9):                              # a row of teeth on a curve
    m=M();P=[(r*math.sin(math.radians(t)),y,z+r*math.cos(math.radians(t))*sq,h,.006) for t in[-a+2*a*i/n for i in range(n+1)]];m.sweep(P,4,'tooth',up=(0,1,0),a=T/8)
    for i in range(1,n):p=P[i];t=math.radians(-a+2*a*i/n);d=V((math.sin(t),0,math.cos(t)));c=V(p[:3])+d*.0078;s=V((math.cos(t),0,-math.sin(t)))*.0028;m.add([c-s+V((0,-h*.8,0)),c+s+V((0,-h*.8,0)),c+s+V((0,h*.8,0)),c-s+V((0,h*.8,0))],[[0,1,2,3]],'ink')
    return m
def head(big=False):
    m=skull(300 if big else 170,big);m.join(arc(.112 if not big else .098,.047,.052,72,5 if not big else 8,.0125 if not big else .017))
    m.sweep([(0,-.05,-.035,.026,.03),(0,.02,-.03,.030,.034),(0,.07,-.028,.025,.028),(0,.17,-.03,.030)][::1 if HI else 3],5,'boneD',cap=(0,0))
    return m
def jaw(big=False):                                      # its joint is at (0,.10,.03) of the head
    k=1.25 if big else 1;m=M();J=[(-.082,.082,-.018,.013,.007),(-.080,.018,-.012,.020,.008),(-.062,-.020*k,.022,.018*k,.009),(-.030,-.034*k,.064*k,.017*k,.010),(0,-.036*k,.074*k,.019*k,.011),(.030,-.034*k,.064*k,.017*k,.010),(.062,-.020*k,.022,.018*k,.009),(.080,.018,-.012,.020,.008),(.082,.082,-.018,.013,.007)];m.sweep(J if HI else [J[i] for i in(0,1,3,4,5,7,8)],4,'bone',up=(0,1,0),a=T/8)
    m.join(arc(-.012*k,.044,.024*k,66,4 if not big else 8,.0115*k))
    if big:
        for x in(1,-1):m.sweep([(.034*x,-.02,.062,.011),(.040*x,.035,.078,.007),(.036*x,.070,.074,.001)],4,'tooth')
    return m
def ribs(fat,pairs,front,broken=(),core=True,seed=1,tilt=0):
    R=random.Random(seed);m=M()
    m.sweep([(0,-.06,-.045,.030*fat),(0,.05,-.045,.024*fat),(0,.13,-.052,.030*fat),(0,.24,-.080,.024*fat),(0,.36,-.092,.028*fat),(0,.48,-.074,.024*fat),(0,.60,-.036,.026*fat)][::1 if HI else 2],5,'boneD',cap=(0,0))
    for i in range(8 if HI else 6):                       # the knuckles down the back
        y=-.03+i*(.072 if HI else .098);z=-.045-.052*math.sin(max(0,(y-.04)/.5)*math.pi*.9);m.sweep([(0,y+.012,z-.02,.013*fat),(0,y-.012,z-.055*fat,.004)],3,'bone',cap=(0,0))
    if core:m.lathe([(.05,.10),(.096,.20),(.090,.39),(.045,.485)],5,'sinew',sq=.66,z=-.012)
    wd=[.098,.130,.150,.163,.168,.160,.138];fd=[.086,.112,.128,.134,.130,.112,.070]
    for i in range(pairs):
        yb=.478-i*.054;dr=.050+.012*i
        for sd in(1,-1):
            f=front(i,sd)
            if (i,sd) in broken:f=95+R.uniform(-15,25)
            P=[];n=4 if HI else 3
            for j in range(n+1):
                a=172-(172-f)*j/n;t=math.radians(a);u=j/n;P.append((sd*wd[i]*math.sin(t)*fat**.4,yb-dr*u**1.3+tilt*sd,-.012+(fd[i] if math.cos(t)>0 else .082)*math.cos(t),(.0135 if HI else .0185)*fat*(1-.25*u),(.0058 if HI else .0085)*fat))
            m.sweep(P,4,'bone' if i%2 else 'boneL',up=(0,1,0),a=T/8)
    return m
def girdle(fat):                                         # collar bones and shoulder blades
    m=M()
    for x in(1,-1):
        m.sweep([(.018*x,.478,.086,.013*fat),(.13*x,.508,.066,.011*fat),(.285*x,.492,.0,.016*fat)],4,'boneL')
        P=[(.272*x,.500,-.022),(.115*x,.492,-.108),(.080*x,.405,-.128),(.112*x,.262,-.124),(.165*x,.345,-.112),(.232*x,.440,-.070)];P=P if x<0 else P[::-1];m.plate(P,.016*fat,'bone',dish=.006)
        if HI:m.sweep([(.09*x,.445,-.128,.010*fat),(.19*x,.470,-.105,.011*fat),(.285*x,.505,-.026,.014*fat)],3,'boneL')                    # the blade's spine
    return m
def torso(fat=1,seed=1):
    m=ribs(fat,7 if HI else 6,lambda i,sd:[16,13,12,13,22,46,70][i],{(3,-1),(5,1)} if seed==1 else {(2,1),(4,1),(4,-1)},seed=seed);m.sweep([(0,.470,.080,.021*fat,.009),(0,.40,.108,.015*fat,.008),(0,.255,.122,.013*fat,.007),(0,.215,.120,.004,.004)],4,'boneL',up=(1,0,0));return m.join(girdle(fat))
def pelvis(fat=1):
    m=M();m.sweep([(0,.13,-.045,.030*fat),(0,.05,-.048,.034*fat),(0,-.02,-.062,.045*fat,.030),(0,-.10,-.050,.012)],5,'boneD')
    for x in(1,-1):
        P=[(.035*x,.040,-.085),(.095*x,.098,-.070),(.172*x,.100,-.012),(.196*x,.052,.050),(.150*x,.0,.052),(.128*x,-.045,.0),(.045*x,-.060,-.060)];m.plate(P[::-1] if x>0 else P,.020*fat,'bone',dish=.020,back='boneD')
        m.sweep([(.150*x,.010,.040,.017*fat),(.080*x,-.045,.074,.014*fat),(0,-.056,.084,.019*fat)],4,'boneL');m.sweep([(.130*x,-.030,-.005,.022*fat),(.098*x,-.118,-.012,.021*fat),(.040*x,-.082,.060,.012*fat)],4,'bone')
    return m
def humerus(f=1):Q=[(0,.030,0,.018*f),(0,.006,0,.036*f),(0,-.045,0,.023*f),(0,-.17,.004,.0165*f),(0,-.275,0,.022*f),(0,-.322,0,.036*f,.022*f),(0,-.350,0,.024*f,.018*f)];return M().sweep(Q if HI else [Q[i] for i in(0,1,2,4,5,6)],5,'bone',cap=(1,0))
def fore(f=1,grip=True,x=1):
    m=M();n=4 if HI else 3;Q=[(0,.030,-.022,.016*f),(-.012*x,-.02,-.008,.022*f),(-.020*x,-.14,0,.0105*f),(-.018*x,-.255,0,.0125*f),(-.012*x,-.285,0,.018*f)];m.sweep(Q if HI else [Q[i] for i in(0,1,2,4)],n,'bone',cap=(1,0));Q=[(.016*x,-.015,.008,.020*f),(.026*x,-.11,.006,.0112*f),(.020*x,-.20,.004,.012*f),(.012*x,-.285,.002,.021*f)];m.sweep(Q if HI else [Q[i] for i in(0,1,3)],n,'boneL',cap=(1,0))
    m.sweep([(0,-.278,0,.026*f,.016*f),(0,-.335,.006 if not grip else -.020,.034*f,.011*f)],5,'boneD',up=(1,0,0))
    if grip:                                             # closed on a haft that runs down the hand's own y
        for i,y in enumerate((-.300,-.326,-.352,-.376) if HI else (-.305,-.338,-.370)):
            r=.037*f;P=[(r*math.sin(t)*x,y-.004*k,r*math.cos(t),(.0105 if HI else .014)*f if k<3 else .007*f) for k,t in enumerate((3.6,2.2,.9,-.5) if HI else (3.3,1.6,-.2))];m.sweep(P,3,'boneL' if i%2 else 'bone',cap=(0,1))
        m.sweep([(-.026*x,-.300,.010,.011*f),(-.030*x,-.335,.036,.010*f),(-.004*x,-.348,.050,.006*f)],3,'bone')
    else:
        for i,u in enumerate((-1.3,-.45,.45,1.3)):m.sweep([(u*.020*f,-.332,.006,.0110*f),(u*.027*f,-.388+.008*abs(u),.020,.0098*f),(u*.030*f,-.446+.014*abs(u),.012+.03*(f>1.3),.0022)],3,'boneL' if i%2 else 'bone',cap=(0,0))
        m.sweep([(-.026*x,-.300,.010,.010*f),(-.052*x,-.342,.026,.008*f),(-.056*x,-.378,.026,.002)],3,'bone')
    return m
def femur(f=1,x=1):Q=[(-.012*x,.018,0,.022*f),(-.004*x,-.004,0,.033*f),(.030*x,-.030,-.004,.026*f),(.016*x,-.085,0,.0205*f),(.004*x,-.22,.008,.0175*f),(0,-.335,.002,.026*f),(0,-.378,0,.040*f,.030*f),(0,-.402,0,.030*f,.024*f)];return M().sweep(Q if HI else [Q[i] for i in(1,2,3,4,5,6)],5,'bone')
def shin(f=1,x=1):
    m=M();Q=[(0,-.004,0,.036*f,.028*f),(0,-.035,.002,.034*f,.026*f),(0,-.085,.006,.021*f),(0,-.24,.004,.0155*f),(0,-.350,0,.021*f),(0,-.385,0,.028*f,.022*f)];m.sweep(Q if HI else [Q[i] for i in(0,1,2,4,5)],5,'bone',cap=(1,0));m.sweep([(.030*x,-.045,-.012,.012*f),(.036*x,-.20,-.012,.0078*f),(.028*x,-.375,-.006,.013*f)],3,'boneD',cap=(0,0))
    m.sweep([(0,.034,.026,.006),(0,.008,.036*f,.024*f,.012),(0,-.020,.030,.006)],4,'boneL',up=(1,0,0),cap=(0,0));m.sweep([(0,-.380,.004,.026*f),(0,-.425,-.040,.024*f,.020*f),(0,-.447,-.052,.012*f)],4,'boneD')
    for i,u in enumerate((-1.2,-.4,.4,1.2) if HI else (-1.1,0,1.1)):m.sweep([(u*.014,-.392,.022,(.015 if HI else .019)*f),(u*.026*f,-.430,.095,(.0125 if HI else .016)*f),(u*.034*f,-.450,.165+.01*(i in(1,2)),.005*f)],3,'bone' if i%2 else 'boneL',cap=(0,1))
    return m
# ---------------- what they were buried in
def loin(seed,long=1,c=('rag','ragD')):
    m=M();m.lathe([(.180,.055),(.186,.010)],8,'leather',sq=.52,z=-.004,two=False)
    m.rag(((-.105,.02,.082),(.105,.02,.082)),.36*long,4,*c,seed,1.15,(0,0,1));m.rag(((.125,.02,-.088),(-.125,.02,-.088)),.44*long,4,*c,seed+1,1.2,(0,0,-1));m.rag(((.115,.02,.070),(.178,.02,-.02)),.24*long,2,*c,seed+2,1.2,(1,0,.3));return m
def helm():                                              # a kettle of rusted iron, split over one ear
    m=M();m.lathe([(.176,.262,.006),(.166,.272,.006),(.128,.288),(.126,.330),(.104,.378),(.058,.408),(.0,.418)],10,lambda k,f:'rust' if k%7 in(2,5) else 'iron',sq=1.12,z=-.010,wob=.035,seed=5);m.lathe([(.176,.262,.006),(.120,.276)],10,'ironD',sq=1.12,z=-.010)
    m.sweep([(0,.40,.075,.008),(0,.335,.128,.012),(0,.285,.140,.012)],4,'rust');return m
def spaul():
    m=M();m.lathe([(.088,-.030),(.084,.015),(.058,.046),(.0,.058)],8,lambda k,f:'rust' if k%5==1 else 'iron',wob=.04,seed=3,two=True);m.lathe([(.082,-.075),(.090,-.024)],8,'ironD',wob=.05,seed=4,two=True);m.lathe([(.074,-.118),(.083,-.068)],8,'iron',wob=.05,seed=6,two=True);return m.move(lambda p:(p.x*.92-.018,p.y,p.z*1.05))
def strap():m=M();m.sweep([(-.17,.13,.02,.018,.005),(-.10,.24,.128,.020,.005),(.02,.36,.142,.020,.005),(.14,.49,.092,.020,.005),(.17,.535,-.02,.018,.005),(.08,.42,-.150,.020,.005),(-.08,.22,-.135,.020,.005),(-.17,.13,-.03,.018,.005)],4,'leather',up=(0,1,0),a=T/8);return m
def shroud():                                            # the winding sheet: over one shoulder, across the chest, down behind
    m=M();c=lambda k,f:'shroud' if (k%9)%3 else 'shroudD'
    m.lathe([(.30,.36),(.285,.46),(.20,.54),(.105,.585),(.085,.62)],9,c,a0=60,a1=292,sq=.66,z=-.01,two=True,wob=.05,seed=8)
    m.rag(((.02,.53,.105),(.24,.50,.075)),.46,4,'shroud','shroudD',11,1.05,(0,0,1));m.rag(((.25,.44,-.125),(-.25,.44,-.125)),.60,5,'shroud','shroudD',12,1.0,(0,0,-1));return m
def veil():m=M();m.lathe([(.150,.03),(.140,.14),(.134,.25),(.120,.345),(.070,.400),(.0,.412)],9,lambda k,f:'shroud' if (k%9)%3 else 'shroudD',a0=52,a1=308,sq=1.22,z=-.012,two=True,wob=.04,seed=9);return m
def cowl():
    m=M();m.lathe([(.158,.0),(.150,.11),(.150,.24),(.136,.345),(.085,.420),(.020,.455,-.05)],10,lambda k,f:'rag' if (k%10)%3 else 'ragD',a0=46,a1=314,sq=1.24,z=-.004,two=True,wob=.035,seed=2);return m
def mantle():m=M();m.lathe([(.35,.27),(.335,.40),(.26,.52),(.15,.60),(.120,.64)],12,lambda k,f:'rag' if (k%12)%3 else 'ragD',sq=.64,two=True,wob=.06,seed=6);m.sweep([(-.07,.545,.115,.005),(0,.44,.165,.006),(.07,.545,.115,.005)],3,'leather');m.sweep([(0,.455,.170,.014),(.004,.36,.178,.010)],4,'boneL');m.sweep([(-.03,.475,.158,.010),(-.034,.41,.166,.007)],3,'bone');return m
def robe():m=loin(31,1.25);m.lathe([(.200,.05),(.235,-.14),(.285,-.36)],10,lambda k,f:'rag' if (k%10)%3 else 'ragD',a0=28,a1=332,sq=.66,two=True,wob=.07,seed=14);return m
# ---------------- the Warden
def horns():
    m=M()
    for x in(1,-1):
        P=[];n=9
        for i in range(n+1):
            u=i/n;t=u*3.6;r=.150+.03*u;P.append((x*(.085+.215*math.sin(min(t,1.9)*.82)+.035*u),.318+.150*math.sin(t*.92)-.05*u,-.035-.17*(1-math.cos(t*.62))+.27*max(0,u-.55),.046*(1-u)**.75*(1+.10*(i%2))+.004))
        m.sweep(P,6,lambda k,f:'horn' if (k//6)%2==0 else 'hornL')
    return m
def wtorso():
    m=ribs(1.42,7,lambda i,sd:[20,34,46,50,46,50,72][i],{(2,1),(5,-1)},core=False,seed=4);m.lathe([(.05,.09),(.090,.17),(.096,.28),(.085,.40),(.045,.485)],7,'flesh',sq=.50,z=-.045)
    m.sweep([(0,.475,.082,.030,.012),(0,.425,.108,.022,.010),(0,.395,.112,.006,.006)],4,'boneL',up=(1,0,0));m.join(girdle(1.45))
    for i in range(6):y=.06+i*.082;z=-.09-.045*math.sin(i/5*math.pi);m.sweep([(0,y,z,.020),(0,y+.045,z-.085-.03*math.sin(i/5*math.pi),.002)],4,'hornL')                              # the spine has grown through
    m.lathe([(.205,.505),(.215,.525),(.150,.585),(.118,.640),(.128,.650)],10,lambda k,f:'rust' if k%4==1 else 'iron',sq=.78,z=-.018,two=True,wob=.02,seed=2)                                                # the gorget of the order he kept
    for a in(-150,-110,110,150,180):t=math.radians(a);m.sweep([(.19*math.sin(t),.535,-.018+.15*math.cos(t),.016),(.26*math.sin(t),.60,-.018+.215*math.cos(t),.002)],4,'ironD')
    m.sweep([(-.20,.10,.03,.016,.012),(-.13,.24,.150,.016,.012),(.0,.355,.178,.016,.012),(.13,.45,.150,.016,.012),(.23,.52,.03,.016,.012)],4,lambda k,f:'ironD' if (k//4)%2 else 'iron',up=(0,1,0))       # a chain across him
    return m
def wpelvis():
    m=pelvis(1.4);m.lathe([(.205,.075),(.215,.05),(.210,.015)],10,'leather',sq=.62);m.lathe([(.05,-.03),(.055,.045),(.0,.055)],6,'gold',z=.125,sq=.4)
    for a,w in((38,.10),(-38,.10),(100,.12),(-100,.12)):
        t=math.radians(a);c=V((.205*math.sin(t),.04,.132*math.cos(t)));s=V((math.cos(t),0,-math.sin(t)*.7)).normalized()*w/1.6;o=V((math.sin(t),0,math.cos(t)))
        m.plate([c-s,c+s,c+s*1.15+V((0,-.16,0))+o*.05,c+V((0,-.235,0))+o*.06,c-s*1.15+V((0,-.16,0))+o*.05][::-1],.014,'iron' if abs(a)<50 else 'rust',dish=-.012)
    m.rag(((-.09,.01,.120),(.09,.01,.120)),.52,4,'cloth','clothD',21,1.2,(0,0,1));m.rag(((.16,.01,-.115),(-.16,.01,-.115)),.60,5,'cloth','clothD',22,1.25,(0,0,-1));return m
def wpaul(big):
    m=M()
    if not big:m.lathe([(.108,-.06),(.112,-.01),(.090,.05),(.0,.090)],8,lambda k,f:'rust' if k%3==1 else 'iron',wob=.03,seed=7,two=True);return m
    m.lathe([(.150,-.10),(.165,-.05),(.158,.03),(.112,.105),(.040,.140),(.0,.145)],9,lambda k,f:'rust' if k%5==2 else 'iron',wob=.02,seed=3,two=True);m.lathe([(.138,-.165),(.150,-.09)],9,'ironD',wob=.03,seed=8,two=True)
    for a,y in((90,.05),(35,.07),(145,.07),(90,-.04)):t=math.radians(a);d=V((math.sin(t),.45,math.cos(t))).normalized();c=V((.125*math.sin(t),y+.02,.125*math.cos(t)));m.sweep([(*c,.020),(*(c+d*.115),.002)],4,'ironD')
    return m
def warm():                                              # iron on the forearm of the hand that holds the sword
    m=M();m.lathe([(.048,-.27),(.060,-.17),(.072,-.05),(.066,-.045)],7,lambda k,f:'rust' if k%4==0 else 'iron',wob=.03,seed=5,two=True);return m
def wsword():                                            # as tall as a man, and nobody has whetted it since: a fullered slab, bitten all down one edge. It hangs from the palm, down the hand's -y
    R=random.Random(12);m=M();L=[];n=13
    for i in range(n+1):
        u=i/n;y=-.20-1.36*u;w=.082-.012*u;b=R.choice((0,0,.012,.022,.006)) if 0<i<n else 0;L.append((y,-w,w-b,.019-.006*u))
    vs=[];fs=[]
    for y,a,b,h in L:vs+=[(a,y,0),((a+b)/2-.018,y,h),((a+b)/2+.018,y,h),(b,y,0),((a+b)/2+.018,y,-h),((a+b)/2-.018,y,-h)]
    for i in range(n):
        for k in range(6):fs.append([i*6+k,(i+1)*6+k,(i+1)*6+(k+1)%6,i*6+(k+1)%6])
    vs.append((.004,-1.80,0));t=len(vs)-1
    for k in range(6):fs.append([n*6+k,t,n*6+(k+1)%6])
    m.add(vs,fs,lambda k,f:('ironD' if k%6 in(1,4) else 'rust' if (k*7)%23<3 else 'iron'))
    m.sweep([(-.24,-.235,0,.012),(-.20,-.185,0,.024),(-.06,-.165,0,.030),(.06,-.165,0,.030),(.20,-.185,0,.024),(.24,-.235,0,.012)],4,'ironD',a=T/8);m.sweep([(0,-.16,0,.024),(0,.0,0,.021),(0,.16,0,.024)],5,lambda k,f:'leather');m.sweep([(0,.155,0,.020),(0,.185,0,.044),(0,.225,0,.040),(0,.250,0,.012)],6,'rust');return m
def wgreave():m=M();m.lathe([(.050,-.36),(.066,-.20),(.078,-.06),(.060,.0)],7,lambda k,f:'rust' if k%4==2 else 'iron',a0=-120,a1=120,wob=.03,seed=6,two=True);m.sweep([(0,.02,.055,.028),(0,.05,.115,.002)],4,'ironD');return m
def rhelm():                                             # the Rider's: a flat-topped great helm, a brass cross on the face, a slit, and a rag of red
    m=M();m.lathe([(.128,.020,.012),(.142,.055,.010),(.140,.205),(.137,.300),(.118,.392),(.0,.402)],10,lambda k,f:'rust' if k%9==4 else 'iron',sq=1.14,z=.006,wob=.012,seed=3)
    for a in(-26,26):t=math.radians(a);c=V((.150*math.sin(t),.222,.006+.171*math.cos(t)));d=V((math.cos(t),0,-math.sin(t)))*.050;u=V((0,.0125,0));m.add([c-d-u,c+d-u,c+d+u,c-d+u],[[0,1,2,3]],'ink')
    m.sweep([(0,.055,.178,.012,.007),(0,.36,.158,.012,.007)],4,'gold',up=(1,0,0));m.sweep([(-.118,.258,.102,.010,.006),(0,.258,.176,.010,.006),(.118,.258,.102,.010,.006)],4,'gold',up=(0,1,0))
    for i in range(6):x=.035+.012*(i%3);y=.09+.028*i;m.add([(x,y,.176),(x+.012,y,.174),(x+.012,y+.013,.174),(x,y+.013,.176)],[[0,1,2,3]],'ink')
    m.rag(((.02,.40,.085),(.02,.40,-.12)),-.10,3,'cloth','clothD',5,1.2,(.2,0,0));m.rag(((.05,.42,-.10),(-.05,.42,-.10)),.42,3,'cloth','clothD',6,1.5,(0,0,-1.6));return m
def rplate():
    m=M();m.lathe([(.165,.075),(.172,.115),(.205,.260),(.215,.395),(.185,.490),(.135,.535)],12,lambda k,f:'rust' if k%11==3 else 'iron',sq=.74,z=-.012,wob=.012,seed=9,two=True);m.sweep([(0,.12,.122,.010,.006),(0,.30,.150,.012,.008),(0,.47,.126,.008,.005)],4,'ironD',up=(1,0,0));m.lathe([(.180,.060),(.200,-.02),(.212,-.10)],12,lambda k,f:'ironD' if k<12 else 'iron',sq=.72,wob=.02,seed=4,two=True);return m
def far():                                               # the whole body, for forty metres off: in the ROOT's frame, standing
    m=M();y=.92;m.lathe([(.075,y+.80),(.115,y+.92),(.05,y+1.03)],4,'bone');m.lathe([(.05,y+.14),(.160,y+.30),(.13,y+.52),(.05,y+.60)],5,lambda k,f:'sinew' if k<5 else 'bone',sq=.7);m.sweep([(-.30,y+.55,0,.030),(.30,y+.55,0,.030)],3,'bone');m.lathe([(.05,y-.12),(.175,y),(.05,y+.13)],5,lambda k,f:'boneD' if k<5 else 'rag',sq=.6)
    for x in(1,-1):m.sweep([(.30*x,y+.55,0,.03),(.30*x,y-.16,.06,.03)],3,'bone',cap=(0,0));m.sweep([(.14*x,y-.02,0,.040),(.14*x,y-.88,.02,.034)],3,'bone',cap=(0,1))
    return m
P=lambda a,b:a.join(b)
PARTS=dict(head=head,jaw=jaw,torso=lambda:torso(1,1),torso2=lambda:torso(1,2),body=pelvis,arm=lambda:humerus(1.16),foreR=lambda:fore(1.14,True,-1),foreL=lambda:fore(1.14,False,1),leg=lambda:femur(1.16,1),shin=lambda:shin(1.14,1),
  loin=lambda:loin(3),loin2=lambda:loin(17,.75),helm=helm,spaul=spaul,strap=strap,shroud=shroud,veil=veil,cowl=cowl,mantle=mantle,robe=robe,far=far,rhelm=rhelm,rplate=rplate,rpaul=lambda:wpaul(True).move(lambda p:p*.86),
  wHead=lambda:P(head(True),horns()),wJaw=lambda:jaw(True),wTorso=wtorso,wBody=wpelvis,wArmR=lambda:P(humerus(1.45),wpaul(False)),wArmL=lambda:P(humerus(1.45),wpaul(True)),wForeR=lambda:P(fore(1.4,True,1),warm()),wForeL=lambda:fore(1.4,False,-1),wLeg=lambda:femur(1.4,1),wShin=lambda:P(shin(1.35,1),wgreave()),wSword=wsword)
CLOTH={'rag','ragD','shroud','shroudD','cloth','clothD','iron','rust','ironD','leather','gold'}
def pack(m,name):
    # its own corners a colour, so a stain stops at an edge; the shade is cast over the whole part
    tr=[];tc=[]
    for f,c in zip(m.f,m.c):
        for i in range(1,len(f)-1):
            a,b,d=m.v[f[0]],m.v[f[i]],m.v[f[i+1]]
            if (b-a).cross(d-a).length>1e-7:tr.append((f[0],f[i],f[i+1]));tc.append(KEYS.index(c))
    bvh=BVHTree.FromPolygons([tuple(v) for v in m.v],tr);N=[V() for _ in m.v]
    for a,b,c in tr:
        n=(m.v[b]-m.v[a]).cross(m.v[c]-m.v[a])
        for i in(a,b,c):N[i]+=n
    R=random.Random(1);use=sorted({i for t in tr for i in t});ix={v:k for k,v in enumerate(use)};A=[]
    for i in use:
        p=m.v[i];n=N[i].normalized() if N[i].length>1e-9 else V((0,1,0));h=0;K=64
        for _ in range(K):
            d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();d=d if d.dot(n)>=0 else -d;q=bvh.ray_cast(p+n*.004,d,.22)
            if q[0] is not None:h+=1-q[3]/.22*.7
        st=.5+.5*noise.noise(p*23+V((len(name)*3.1,0,0)));A.append(min(.72,.95*h/K+.26*st*st))     # (the stain: soil, in blots)
    Q=[m.v[i] for i in use];lo=[min(p[a] for p in Q) for a in range(3)];sz=[max(1e-4,max(p[a] for p in Q)-lo[a]) for a in range(3)]
    b=b''.join(struct.pack('<3H',*[round((p[a]-lo[a])/sz[a]*65535) for a in range(3)]) for p in Q)+bytes(round(a*255) for a in A)+struct.pack('<%dH'%(3*len(tr)),*[ix[i] for t in tr for i in t])+bytes(tc)
    return lo+sz,len(Q),len(tr),b
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== BONE BLOCK: GENERATED by tools/blender/bones.py. Never edit it: change the script and run it. ==== */',"const BONE_BLOCK={pal:["+','.join("'"+PAL[k]+"'" for k in KEYS)+"],parts:{"];tot=0;tt={}
    global HI
    for name,fn in PARTS.items():
        HI=name[0]=='w';box,n,t,b=pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in box)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the BONE BLOCK ==== */'];txt='\n'.join(out);g=lambda *k:sum(tt[x] for x in k);b0=g('head','jaw','body','foreR','foreL')+2*g('arm','leg','shin')
    print(tt);print('text',tot,'| bare',b0+g('torso','loin'),'soldier',b0+g('torso2','loin2','helm','spaul','strap'),'shroud',b0+g('torso','shroud','veil'),'cowl',b0+g('torso','cowl','mantle','robe'),'warden',g('wHead','wJaw','wTorso','wBody','wArmR','wArmL','wForeR','wForeL')+2*g('wLeg','wShin'))
    if '--dry' in sys.argv:return
    s=open(ix).read();a=s.index('/* ==== BONE BLOCK:');e='/* ==== end of the BONE BLOCK ==== */';z=s.index(e)+len(e);open(ix,'w').write(s[:a]+txt+s[z:])
if __name__=='__main__':main()
