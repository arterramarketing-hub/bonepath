#!/usr/bin/env python3
"""THE PROPS, modelled in Blender: what lies about the ruins, the nave and the Mire's house
(docs/blender/WORLD_AUDIT.md, 6 and 7).

    python props.py [--index ../../index.html] [--dry]

After things in the Metropolitan Museum's open collection: the boulders of a study of rocks
(10383) and of two photographs, Fontainebleau (283626) and the Auvergne (265967); the
double-lancet window (471133) for the arch; the column of the temple of Artemis at Sardis
(252453); the marble statue of a woman, headless, a mantle rolled across her hip (246994);
the oak bench with linenfold (471240) and the bench with raised ends (467989) for the pews;
`Two Flayed Men and Their Skeletons` (358117) for the bones; the trestle table with a pegged
stretcher (208966), the stone fireplace with a hood on corbels (471241) and a scrolled strap
hinge (3364) for the house. Laid by hand, corner by corner, with cathedral.py's `K` and its
`pack`. Frame: GAME axes, metres, y up, facing +z. Written between the PROP BLOCK markers of
index.html in WORLD_BLOCK's own form (`wp` opens it). The block is GENERATED: change this file.
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from world import clear,T
from cathedral import K,V,Matrix,circ,turned,arch,rod,skull,pack
from mathutils import Euler
from mathutils.geometry import tessellate_polygon

def at(x,y,z,rx=0,ry=0,rz=0,s=1):return Matrix.Translation((x,y,z))@Euler((rx,ry,rz),'YXZ').to_matrix().to_4x4()@Matrix.Scale(s,4)
def solid(bm):                                          # a closed solid out of bmesh (already in game axes)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.verts.index_update();k=K().add([v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces]);bm.free();return k
def beam(a,b,w,h,up=(0,1,0),dk=0,bow=0,ends=True):       # a squared timber from a to b, w across and h deep; `bow` bends it the way `up` points
    a,b,u=V(a),V(b),V(up);d=(b-a).normalized();s=d.cross(u).normalized();u=s.cross(d);R=[];n=3 if bow else 1
    for i in range(n+1):
        t=i/n;p=a.lerp(b,t)+u*bow*4*t*(1-t);R.append([p-s*w/2-u*h/2,p+s*w/2-u*h/2,p+s*w/2+u*h/2,p-s*w/2+u*h/2])
    k=K().add([p for r in R for p in r],[[i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j] for i in range(n) for j in range(4)]+([[3,2,1,0],[n*4+j for j in range(4)]] if ends else []),dk)
    return k if (k.v[1]-k.v[0]).cross(k.v[5]-k.v[0]).dot(k.v[0]-(R[0][0]+R[0][2])/2)>0 else flip(k)
def flip(k):k.f=[f[::-1] for f in k.f];return k
def face(vs,L):                                         # an outline with a hollow in it, cut into triangles that keep its way round
    P=[V(vs[i]) for i in L];n=sum((P[i].cross(P[(i+1)%len(P)]) for i in range(len(P))),V((0,0,0)));O=[]
    for t in tessellate_polygon([P]):
        a,b,c=(P[i] for i in t);O.append([L[i] for i in (t if (b-a).cross(c-a).dot(n)>0 else t[::-1])])
    return O
def limb(P,r,n=5):                                      # `rod`, shut at both ends and the right way out
    k=rod(P,r,n);m=len(k.v)-n;k.f+=[list(range(n))[::-1],[m+i for i in range(n)]];return k if volume(k)>0 else flip(k)
def plank(P,x0,x1,dk=0):                                # an outline in (z,y), from x0 to x1
    n=len(P);A=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));P=P if A>0 else P[::-1]
    vs=[(x0,y,z) for z,y in P]+[(x1,y,z) for z,y in P];k=K().add(vs,face(vs,[i+n for i in range(n)][::-1])+face(vs,list(range(n)))+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)],dk);return k if volume(k)>0 else flip(k)
def twisted(k):                                         # edges two faces walk the same way: a face is inside out
    n={}
    for f in k.f:
        for a,b in zip(f,f[1:]+f[:1]):n[a,b]=n.get((a,b),0)+1
    return sum(1 for c in n.values() if c>1)
def volume(k):
    s=0
    for f in k.f:
        for i in range(1,len(f)-1):s+=k.v[f[0]].dot(k.v[f[i]].cross(k.v[f[i+1]]))
    return s/6

# ---------------- rock: a lump cut by planes, the way it broke. About one metre from its middle
def lump(cuts,sx=1,sy=1,sz=1,seed=0,chip=.10,beds=0):
    R=random.Random(seed);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.12)
    for v in bm.verts:v.co*=1+R.uniform(-.13,.06)
    for n,d in cuts:
        n=V(n).normalized();r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=n*d,plane_no=n,clear_outer=True);e=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
        if e:bmesh.ops.contextual_create(bm,geom=e)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.10);bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts:
        v.co+=V((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))*chip*.5         # (not Blender's noise: it is another every time it is run)
        if beds:                                        # the beds: it is broken back a step at each
            t=(v.co.y*beds+seed*.3)%1;v.co.x*=1-.13*(t>.5);v.co.z*=1-.13*(t>.5)
        v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    return solid(bm)
def rock(i):
    if i==0:return lump([((.3,1,.2),.74),((1,.2,.3),.80),((-.7,.35,.8),.84),((-.6,.1,-1),.80),((0,-1,0),.62)],1,.92,.94,3)                        # worn round
    if i==1:                                            # split clean down the middle, and one half gone over (10383)
        a=lump([((1,.12,.1),.06),((-.4,1,.1),.78),((-1,.1,-.2),.84),((0,-1,0),.66),((-.1,.3,1),.78),((0,.1,-1),.80)],1,1.08,.95,5);b=lump([((-1,.05,-.08),.03),((.35,1,-.2),.52),((1,.2,.2),.78),((0,-1,0),.60),((.1,.1,1),.74)],1,.95,.88,9)
        k=K().put(a,at(-.10,0,0,0,0,.05));return k.put(b,at(.12,-.10,.02,.06,.14,-.24))
    if i==2:return lump([((.05,1,.02),.46),((1,.1,.2),.86),((-.9,.1,.6),.88),((0,.1,-1),.84),((0,-1,0),.5)],1.18,.95,.95,7,.05,3.2)                    # bedded flat, in steps
    if i==3:return lump([((.55,.42,.2),.52),((-.6,.36,.25),.50),((.1,.38,-.9),.56),((-.1,.30,1),.60),((0,-1,0),.8)],.86,1.42,.80,11,.10)                  # a tooth (265967)
    if i==4:return lump([((.75,1,.05),.40),((-1,.18,.1),.62),((.1,.1,1),.70),((.15,.2,-1),.72),((0,-1,0),.62)],1.12,1.06,1,15,.07)                      # a wedge, its one great face to the sky
    k=K().put(lump([((.2,1,-.2),.70),((1,.3,.3),.72),((-1,.2,.4),.70),((0,.1,-1),.74),((0,-1,0),.6)],1,1,1,19),at(-.14,0,-.10,0,0,0,.84))                  # one, and what came off it
    k.put(lump([((.2,1,.1),.6),((-.5,.3,.8),.7),((0,-1,0),.6)],1,.8,.8,23,.10),at(.66,-.34,.34,.2,.5,.3,.40));return k.put(lump([((1,.6,.1),.5),((0,1,.6),.6)],1,.8,.9,27),at(.20,-.42,.78,.5,1.9,.1,.30))

# ---------------- a broken arch: one side stands to the point and a stone past it, the other to its springer
W,SP=1.15,2.35                                          # half the opening, and where the curve begins
SEC=[(-.02,-.20),(-.02,.20),(.12,.30),(.19,.22),(.44,.30),(.44,-.30),(.19,-.22),(.12,-.30)]     # (out from the opening, deep): a chamfer, a hollow, a roll; the same behind
def course(P,sec=SEC,seed=0,gap=.0):                    # the section carried along a line of (x,y,out x,out y)
    R=random.Random(seed);n=len(sec);k=K();rs=[]
    for x,y,ox,oy in P:rs.append([V((x+ox*r,y+oy*r,z)) for r,z in sec])
    vs=[p for r in rs for p in r];return k.add(vs,[[i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j] for i in range(len(rs)-1) for j in range(n)]+face(vs,list(range(n))[::-1])+face(vs,[(len(rs)-1)*n+j for j in range(n)]))
def lancet():
    k=K();n=6;A=arch(W,SP,n);L=[]
    for i,(x,y) in enumerate(A):
        a=A[max(0,i-1)];b=A[min(len(A)-1,i+1)];t=V((b[0]-a[0],b[1]-a[1])).normalized();q=1.0 if i!=n else 1.18;L.append((x,y,-t.y*q,t.x*q))
    R=random.Random(4);rough=lambda P:[(x+R.uniform(-.018,.018),y,ox,oy) for x,y,ox,oy in P]
    legs=lambda s,top:[(s*W,y,s,0) for y in top]
    def piece(P,s=1):
        c=course(rough(P),SEC);return c if volume(c)>0 else flip(c)
    k.put(piece(legs(-1,[.34,SP-.16])));k.put(piece(L[:4]));k.put(piece([L[3],L[4],L[5]]),at(-.012,.012,.02));k.put(piece([L[5],L[6]]),at(-.02,.0,-.015,0,.02,0));q=L[7]
    c=piece([L[6],((L[6][0]+q[0])/2,(L[6][1]+q[1])/2,q[2],q[3])]);k.put(c,at(.0,-.02,.03,0,.03,0))                                     # the stone past the point, hanging by its bed
    k.put(piece(legs(1,[.34,SP-.16])),at(.0,0,.0,0,0,0));c=piece(L[::-1][:2]);k.put(c,at(.01,.0,.02,0,.05,0))
    for s in(-1,1):
        k.box(s*(W+.21),.17,0,.72,.34,.84);k.box(s*(W+.21),SP-.08,0,.62,.16,.74)                                                           # a foot, and the block it springs from
        for z in(.32,-.32):k.put(turned([(.13,.34),(.085,.50),(.085,SP-.40),(.15,SP-.17)],5,T/10,s*(W+.10),z))             # a shaft to each face, its foot and its bell
    B=[(.44,.34,.62,.62),(.44,.96,.44,.50),(.44,1.46,.74,.42),(.44,1.88,.36,.38),(.44,2.26,.56,.34),(.44,2.60,.24,.30)]
    for i,(o,y,w,h) in enumerate(B):k.box(-(W+o+w/2-.02),y+h/2,R.uniform(-.03,.03),w,h-.015,.50+R.uniform(-.05,.03),faces='xYyzZ')                # the wall it was cut from, toothed where the rest came down
    for o,y,w,h in((.44,.34,.40,.50),(.44,.84,.66,.42),(.44,1.26,.22,.36)):k.box(W+o+w/2-.02,y+h/2,R.uniform(-.03,.03),w,h-.015,.48,faces='XYyzZ')
    k.put(piece([(0,0,0,1),(.42,.03,.05,1)]),at(.35,.02,.95,-1.45,.5,.1));return k                                                           # one of its stones, face up in the grass

# ---------------- a fluted column, gone over: its foot still standing, two drums, the last with its capital
def drum(L,r0,r1,seed,n=8,jag=(0,0)):                    # along +x, from 0 to L
    R=random.Random(seed);rs=[];ds=[]
    for x,r,j in((0,r0,jag[0]),(L,r1,jag[1])):
        rs.append([V((x+(j*R.uniform(-1,1)),r*q*math.sin((i+f)/n*T),r*q*math.cos((i+f)/n*T))) for i in range(n) for f,q in((0,1),(.5,.86))])
    m=n*2;k=K();k.add([p for r in rs for p in r],[[i*m+j,i*m+(j+1)%m,i*m+m+(j+1)%m,i*m+m+j] for j in range(m) for i in(0,)]);k.d=[.42 if i%2 else 0 for i in range(len(k.v))]
    k.add(rs[0]+[sum(rs[0],V((0,0,0)))/m],[[(i+1)%m,i,m] for i in range(m)]);k.add(rs[1]+[sum(rs[1],V((0,0,0)))/m],[[i,(i+1)%m,m] for i in range(m)]);return k if volume(k)>0 else flip(k)
def drums():
    k=K();r=.40
    k.box(-1.95,.09,0,1.12,.24,1.12,at(0,0,0,0,0,0));k.put(turned([(.54,.20),(.57,.28),(.46,.37),(.51,.46),(.43,.55)],10,0),at(-1.95,0,0))            # plinth, two rolls and a hollow
    k.put(drum(.52,.41,.40,3,jag=(0,.07)),at(-1.95,.53,0,0,0,math.pi/2))                                                                             # what still stands on it
    k.put(drum(1.10,.40,.385,5),at(-1.24,.34,.20,.1,.20,-.03));k.put(drum(1.18,.385,.37,7),at(.02,.31,-.12,.5,-.13,.02))
    c=drum(.62,.37,.36,9);c.put(turned([(.36,0),(.42,.06),(.52,.20)],10,0),at(.60,0,0,0,0,-math.pi/2));c.box(.90,0,0,.12,.98,.90)
    for s in(-1,1):                                      # the volutes: a scroll at each side, an eye in it
        c.put(turned([(.20,-.44),(.14,0),(.20,.44)],6,0),at(.76,s*.44,0,math.pi/2))
        for z in(-.45,.45):c.add([(.76+.07*math.sin(i/5*T),s*.44+.07*math.cos(i/5*T),z) for i in range(5)],[[0,1,2,3,4] if z<0 else [4,3,2,1,0]],.75)
        c.add([(.76+.20*math.sin(i/6*T),s*.44+.20*math.cos(i/6*T),-.44) for i in range(6)],[list(range(6))]);c.add([(.76+.20*math.sin(i/6*T),s*.44+.20*math.cos(i/6*T),.44) for i in range(6)],[list(range(6))[::-1]])
    k.put(c,at(1.36,.33,.22,.9,.46,-.02));return k

# ---------------- a woman of marble, her head gone (246994): the weight on one leg, a mantle rolled across the hip and over an arm
def statue():
    k=K();k.box(0,.10,0,1.06,.24,.96);k.box(0,.46,0,.82,.50,.72,faces='xXzZ');k.add([(-.41,.71,.36),(.41,.71,.36),(.41,.71,-.36),(-.41,.71,-.36),(-.49,.80,.43),(.49,.80,.43),(.49,.80,-.43),(-.49,.80,-.43)],[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]);k.box(0,.84,0,.98,.08,.86)
    k.box(0,.92,.02,.62,.08,.50)
    # height, half width, half depth, middle x, middle z, how deep the folds, how far they are swept round
    S=[(.95,.32,.26,.02,.02,.19,0),(1.12,.285,.225,.02,.02,.20,.1),(1.42,.275,.215,.03,.02,.16,.3),(1.74,.290,.215,.05,.01,.10,1.2),(2.00,.215,.165,.01,.0,.08,1.7),(2.18,.235,.180,-.01,.02,.05,1.8),(2.33,.245,.145,-.02,.0,.03,1.8),(2.40,.170,.105,-.02,-.01,0,1.8),(2.44,.085,.080,-.02,.0,0,1.8)]
    n=14;rs=[];dk=[]
    for y,a,b,x,z,f,tw in S:
        for i in range(n):
            t=i/n*T;q=1-(f if (i%2) else 0)*(1+.35*math.sin(i*2.6));w=.035*math.sin(t*1+tw*2)*(f>.05);rs.append(V((x+a*q*math.sin(t),y+w,z+b*q*math.cos(t))));dk.append(.50 if i%2 and f>.06 else 0)
    k.add(rs,[[r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i] for r in range(len(S)-1) for i in range(n)]);k.d[-len(rs):]=dk
    k.put(turned([(.080,2.42),(.066,2.50),(.072,2.55)],7,.3,-.02,.0));k.add([(-.02+.072*math.sin(.3+i/7*T),2.55+(.035 if i%3 else -.02),.072*math.cos(.3+i/7*T)) for i in range(7)]+[(-.02,2.53,0)],[[i,(i+1)%7,7] for i in range(7)],.12)          # the neck, and the break
    r=lambda P,rr,m=5:limb(P,rr,m)
    k.put(r([(-.27,2.00,-.06),(-.27,1.84,.12),(-.08,1.74,.235),(.14,1.79,.225),(.30,1.92,.08),(.27,1.98,-.10)],[.07,.088,.090,.085,.075,.06]))                                                                              # the roll across her
    k.put(r([(.20,2.35,.00),(.03,2.24,.165),(-.14,2.07,.160),(-.27,1.94,.03)],[.060,.066,.066,.060],4))                                                                                                                      # and down from the shoulder
    k.put(r([(.20,2.34,0),(.31,2.13,-.03),(.335,1.94,.05),(.28,1.88,.20)],[.085,.082,.070,.050]))                                                       # the arm that is left
    for j,(x,z,l) in enumerate(((.36,.06,1.06),(.38,.0,1.02),(.35,-.06,1.12))):k.put(limb([(x-.05,1.96,z),(x-.02,1.60,z),(x-.04,l,z)],[.055,.070,.040],4))                                                                         # what falls from it
    k.put(r([(-.20,2.34,0),(-.30,2.26,.0),(-.335,2.16,.01)],[.088,.080,.070]))                             # the arm that is not
    k.box(-.10,.975,.235,.10,.05,.12);k.box(.12,.975,.215,.10,.05,.10);return k

# ---------------- the pew: ends with a raised shoulder, a back of folded linen, a board to kneel on. The game's own 3.4 by .62 by 1.23
def end(x0,x1,seed,broken=False):
    P=[(-.31,0),(.29,0),(.25,.12),(.25,.52),(.31,.62),(.28,.80),(.02,.86),(-.10,.98),(-.13,1.22),(-.07,1.31),(-.20,1.43),(-.33,1.31),(-.28,1.20),(-.29,.10)]
    if broken:P=P[:8]+[(-.13,1.10),(-.21,1.16),(-.28,1.08)]+P[13:]
    return plank(P,x0,x1)
def pew(v):
    k=K();k.put(end(-1.74,-1.64,1,v==1));k.put(end(1.64,1.74,2))
    if v==0:k.box(0,.62,.01,3.29,.07,.50,faces='yYzZ')
    else:                                                # the seat has gone in the middle
        k.put(beam((-1.64,.62,.01),(.34,.60,.01),.50,.07));k.put(beam((.30,.36,.05),(1.64,.62,.01),.46,.06))
    k.box(0,.50,.21,3.29,.18,.05,faces='yzZ')
    n=4;w=3.29/n;top=1.16;z=-.20
    k.box(0,top+.03,-.225,3.29,.09,.11,faces='yYzZ');k.box(0,.68,-.225,3.29,.08,.09,faces='yYzZ')
    for i in range(n+1):
        if 0<i<n:k.box(-1.645+i*w,.92,-.222,.09,.42,.075,faces='xXZ')
    k.add([(-1.64,.70,-.245),(1.64,.70,-.245),(1.64,1.14,-.245),(-1.64,1.14,-.245)],[[3,2,1,0]],.12)
    for i in range(n):                                   # linen, folded: three ridges to a panel, the hem cut back at top and foot
        if v==1 and i==2:k.add([(-1.645+i*w,.70,-.24),(-1.645+i*w+w,.70,-.24),(-1.645+i*w+w,1.14,-.24),(-1.645+i*w,1.14,-.24)],[[0,1,2,3]],.62);continue
        x0=-1.645+i*w+.045;ww=w-.09;m=6;A=[(x0+ww*j/m,z-(.028 if j%2==0 else -.012)) for j in range(m+1)];b=len(k.v)
        k.add([(x,.715+(.035 if j%2 else 0),q) for j,(x,q) in enumerate(A)]+[(x,1.125-(.035 if j%2 else 0),q) for j,(x,q) in enumerate(A)],[[j,j+1,m+2+j,m+1+j] for j in range(m)])
        for j in range(m+1):
            if j%2==0:k.d[b+j]=k.d[b+m+1+j]=.45
    k.put(beam((-1.64,.20,.10),(1.64,.20,.10),.34,.05) if v==0 else beam((-1.64,.20,.10),(1.50,.045,.16),.34,.05));k.box(0,.12,-.05,3.29,.10,.06,faces='yYzZ');return k

# ---------------- bones in a heap: the long ones crossed, a basket of ribs, a hip, and who it was
def femur(L,r=.024):
    k=K();R=[]
    for x,w,h in((-.5,2.0,1.35),(-.34,.92,.95),(.36,.92,.95),(.5,1.9,1.3)):R.append([V((x*L+(.03*a if abs(x)==.5 else 0),r*h*b,r*w*a)) for a,b in((1,-.6),(0,1.05),(-1,-.6))])        # (knobbed at both ends, the hip's end longer on one side)
    k.add([p for q in R for p in q],[[i*3+j,i*3+(j+1)%3,i*3+3+(j+1)%3,i*3+3+j] for i in range(3) for j in range(3)]+[[2,1,0],[9,10,11]]);return k if volume(k)>0 else flip(k)
def rib(r,a0,a1,w=.016):return limb([(r*math.sin(a0+(a1-a0)*i/3),.16*r*math.sin(i/3*math.pi),r*.72*math.cos(a0+(a1-a0)*i/3)) for i in range(4)],[w,w*1.15,w*1.1,w*.6],3)
def hip():
    k=K()
    for s in(-1,1):
        P=[(.02,.0),(.07,.12),(.16,.11),(.13,-.02),(.05,-.07)];a=[V((s*x,y,.018)) for x,y in P];b=[V((s*x,y,-.018)) for x,y in P];n=len(P);c=K().add(a+b,[list(range(n)),[n+i for i in range(n)][::-1]]+[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)]);k.put(c if volume(c)>0 else flip(c),at(0,0,0,0,s*.45,0))
        k.add([(s*.115+.028*math.sin(i/5*T),.005+.028*math.cos(i/5*T),.075 if s>0 else .075) for i in range(5)],[[4,3,2,1,0]],.85)
    k.put(turned([(.03,-.09),(.05,.05),(0,.06)],3,0,0,-.01));return k
def heap(i):
    R=random.Random(40+i);k=K();N=(4,3,5)[i]
    for j in range(N):k.put(femur((.50,.42,.38,.46,.32,.42)[j],(.032,.028,.025,.030,.024,.028)[j]),at(R.uniform(-.24,.24),.030+.030*(j//2),R.uniform(-.24,.24),0,j*1.15+R.uniform(-.3,.3)+i,R.uniform(-.10,.10)))
    for j in range((2,3,3)[i]):k.put(rib((.17,.16,.15,.14,.13)[j],.2,2.9),at((.16,-.12,.20)[i]+j*.055,.05+.01*j,(-.14,.10,.02)[i],1.25,(.5,2.3,1.1)[i],.12*j))
    if i==0:k.put(skull(1.28,5),at(-.10,.215,.08,-.35,.5,.22));0
    elif i==1:k.put(skull(1.28,5),at(.16,.125,.10,.35,-.7,1.35));k.put(hip(),at(-.14,.11,-.12,-1.0,.6,.1,1.15))
    else:k.put(hip(),at(.02,.14,-.04,-.8,-.4,.1,1.2))
    return k

# ---------------- the Mire's house. The hearth: a raised bed, two splayed jambs, corbels, a lintel, and a hood that goes up into the chimney
def hearth():                                            # from the fire's own foot: the bed's top is .62, the chimney's foot at 3.9, .9 behind
    k=K();k.box(0,.12,.05,2.30,.24,1.80,faces='xXYzZ');k.box(0,.40,-.05,1.66,.44,1.00,faces='xXYzZ');k.box(0,1.25,-.92,1.96,2.30,.36,faces='xXYzZ')
    k.add([(-.46,.62,-.735),(.46,.62,-.735),(.30,1.72,-.735),(-.30,1.72,-.735)],[[0,1,2,3]],.80)                                         # soot up the back
    for s in(-1,1):
        c=K().rings([[V(p) for p in((-.17,y,.02+f),(.17,y,.10+f),(.20,y,-.62),(-.20,y,-.62))] for y,f in((.24,.06),(.40,.06),(.46,0),(1.50,0),(1.62,.12),(1.80,.34),(1.92,.44))])
        k.put(c,at(s*1.02,0,-.12,0,0,0));k.put(turned([(.10,.24),(.10,.34),(.065,.42),(.06,1.44),(.07,1.50),(.11,1.62)],6,0,s*.86,.02))
    k.box(0,2.06,-.25,2.62,.30,1.42);k.box(0,2.24,-.25,2.76,.09,1.54)
    q=lambda w,y,z0,z1:[V((-w,y,z1)),V((w,y,z1)),V((w,y,z0)),V((-w,y,z0))]
    k.rings([q(1.26,2.28,-1.02,.44),q(.98,2.80,-1.16,.14),q(.70,3.40,-1.32,-.22),q(.52,3.95,-1.42,-.38)])
    for i in range(6):                                   # little gables along the lintel, as the one from Alencon has
        x=-1.05+i*.42;k.add([(x-.19,1.95,.465),(x+.19,1.95,.465),(x,2.17,.485)],[[0,1,2]]);k.add([(x-.10,1.965,.480),(x+.10,1.965,.480),(x,2.09,.492)],[[0,1,2]],.7)
    return k
def board():                                             # a trestle table with a pegged stretcher, a bench along it and one gone over; what was being eaten. Long in z
    k=K()
    for i in range(3):k.put(beam((-.29+.29*i,.76+.004*i,-1.22+.03*i),(-.29+.29*i,.755,1.22-.04*(i%2)),.275,.055))
    for z in(-.82,.82):
        k.put(beam((-.36,.70,z),(.36,.70,z),.13,.08));k.box(0,.39,z,.17,.58,.11,faces='xXzZ');k.put(plank([(-.075,0),(.075,0),(.075,.12),(-.075,.12)],-.38,.38),at(0,0,z))
        k.box(.0,.36,z+math.copysign(.11,z),.24,.045,.035)
    k.put(beam((0,.36,-1.02),(0,.36,1.02),.05,.17))
    def form():
        f=K().put(beam((0,.45,-1.10),(0,.45,1.10),.27,.05))
        for z in(-.80,.80):f.put(plank([(-.035,0),(.035,0),(.03,.43),(-.03,.43)],-.12,.12),at(0,0,z))
        f.put(beam((0,.37,-.8),(0,.37,.8),.04,.09));return f
    k.put(form(),at(-.78,0,.05,0,.05,0));k.put(form(),at(.86,.135,-.12,0,-.16,-math.pi/2))
    bowl=lambda r:turned([(r*.45,0),(r,.06),(r*.92,.065),(r*.35,.02)],7,cap=True)
    k.put(bowl(.13),at(-.18,.785,.42));k.put(bowl(.12),at(-.24,.84,-.62,.0,.3,2.7));k.put(turned([(.045,0),(.05,.11),(.040,.105),(.035,.02)],6,cap=True),at(.12,.785,.62));k.put(turned([(.045,0),(.05,.11),(.03,.02)],6,cap=True),at(.02,.83,-.02,0,.7,1.57));return k
def door():                                              # hung at x 0, 1.34 wide and 2.6 high, five planks and three ledges; two straps end in a scroll. The strapped face is +z
    R=random.Random(6);k=K();w=1.34/5
    for i in range(5):
        h=2.60-R.uniform(0,.05);b=R.uniform(.0,.05)+(.16 if i==3 else 0);k.box((i+.5)*w,(h+b)/2+.03,R.uniform(-.006,.006),w-.014,h-b,.055)
    for y in(.42,1.32,2.22):k.box(.67,y,-.05,1.26,.17,.045,faces='xXyYz')
    k.put(beam((.12,.52,-.05),(1.22,1.22,-.05),.045,.13,up=(0,1,0)))
    for y in(.46,2.18):
        k.add([(0,y-.045,.040),(.92,y-.025,.040),(.92,y+.025,.040),(0,y+.045,.040)],[[0,1,2,3]],.82)
        for s in(-1,1):
            P=[(.90,y),(1.02,y+s*.05),(1.10,y+s*.14),(1.04,y+s*.22),(.95,y+s*.19),(.97,y+s*.12)]
            for (ax,ay),(bx,by) in zip(P,P[1:]):
                d=V((bx-ax,by-ay)).normalized()*.022;k.add([(ax+d.y,ay-d.x,.040),(bx+d.y,by-d.x,.040),(bx-d.y,by+d.x,.040),(ax-d.y,ay+d.x,.040)],[[0,1,2,3]],.82)
    for i in range(6):                                   # the ring to pull it by
        a,b=i/6*T,(i+1)/6*T;f=lambda t,r:(1.18+r*math.sin(t),1.22+r*math.cos(t),.052);k.add([f(a,.055),f(b,.055),f(b,.085),f(a,.085)],[[3,2,1,0]],.85)
    return k
def beams():                                             # one frame of the roof: rafters, a collar, a king post, and a braced arch up from the posts. 13.2 across, the wall 3 high, the ridge 5.4
    k=K();ry=lambda x:3.0+2.36*(1-abs(x)/6.6)
    for s in(-1,1):
        k.put(beam((s*6.55,ry(6.55)-.16,0),(s*.06,ry(.06)-.16,0),.22,.24));k.put(beam((s*6.42,1.55,0),(s*6.42,2.95,0),.20,.18,up=(1,0,0)))
        P=[(6.36,1.70),(6.10,2.30),(5.50,2.86),(4.55,3.36),(3.30,3.80)]
        for (ax,ay),(bx,by) in zip(P,P[1:]):k.put(beam((s*ax,ay,0),(s*bx,by,0),.16,.22))
        k.put(beam((s*.12,4.12,0),(s*1.35,ry(1.35)-.22,0),.12,.15))
    k.put(beam((-3.55,4.02,0),(3.55,4.02,0),.20,.24,bow=.10));k.put(beam((0,4.10,0),(0,5.22,0),.20,.22,up=(1,0,0)));k.box(0,3.93,0,.30,.20,.26,faces='xXyzZ');return k

PIECES=[*[('rock%d'%i,lambda i=i:rock(i),.7,.62,-.55) for i in range(6)],('lancet',lancet,.6,.66,0),('drums',drums,.5,.66,0),('statue',statue,.35,.66,0),
  ('pew0',lambda:pew(0),.4,.62,0),('pew1',lambda:pew(1),.4,.62,0),('heap0',lambda:heap(0),.16,.70,0),('heap1',lambda:heap(1),.16,.70,0),('heap2',lambda:heap(2),.16,.70,0),
  ('kHearth',hearth,.7,.70,0),('board',board,.5,.62,0),('door',door,.2,.5,None),('beams',beams,.5,.55,None)]
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    A,Z='/* ==== PROP BLOCK:','/* ==== end of the PROP BLOCK ==== */';out=[A+' GENERATED by tools/blender/props.py. Never edit it: change the script and run it. ==== */','const PROP_BLOCK={'];tot=tt=0
    for name,fn,reach,cap,soil in PIECES:                 # (`soil`: how high the ground stands on it, which is what darkens its foot; None: it hangs)
        clear();k=fn();S=Matrix.Translation((0,-(soil or 0),0));k.v=[S@p for p in k.v];box,n,t,b=pack(k,reach,cap,soil is not None);box[1]+=soil or 0
        d=base64.b64encode(b).decode();tot+=len(d);tt+=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in box)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},');print(f'{name:8} tris {t:4} verts {n:4} text {len(d):6} twisted {twisted(k)}')
    out+=['};',Z];txt='\n'.join(out);print('all of it',tot,'tris',tt)
    if '--dry' in sys.argv:return
    s=open(ix).read()
    if A in s:a=s.index(A);z=s.index(Z)+len(Z)
    else:e='/* ==== end of the CARVED BLOCK ==== */';a=z=s.index(e)+len(e);txt='\n'+txt        # (the first time: after the carving)
    open(ix,'w').write(s[:a]+txt+s[z:])
if __name__=='__main__':main()
