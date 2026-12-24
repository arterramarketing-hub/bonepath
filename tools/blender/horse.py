#!/usr/bin/env python3
"""THE RIDER'S HORSE, modelled in Blender: a dead warhorse, bone by bone.

    python horse.py [--index ../../index.html] [--dry]

Measured off public-domain pictures in the Metropolitan Museum. The bones: the first skeleton
table of George Stubbs, `The Anatomy of the Horse`, 1766 (359031, image DP353983): every joint
below was read off it at 1300 pixels to the ground and 990 to the withers (`S`). What death
leaves on a horse, the hide, the mane and the cloth thrown over it: Stefano della Bella, `Death
on the Battlefield` (363470). The gait that plays it (GAIT in index.html) is off Eadweard
Muybridge's `Animal Locomotion`: the gallop is 266441, the trot 266439, and the folded forelegs
of the rear are the leaping horse kept with 266439.

A part is a rigid piece in its JOINT's frame, y up, facing +z, in the units of the rig's `g`
group; the mesh class, the shade and the packing are bones.py's, the colours are its own (`PAL`,
which the game hangs on the end of the host's). `HORSE_BLOCK` is GENERATED.
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bones as B
from bones import M,V
B.HI=True                                                 # (one horse, not a crowd: a bone keeps the sides it asks for)
PAL=dict(bone='#857960',boneL='#9c9075',boneD='#5d523f',ink='#0b0908',tooth='#a99e80',sinew='#40261f',flesh='#2a1a17',hide='#33241b',mane='#1d1713',cloth='#481512',clothD='#39100e',hem='#270b0a',leather='#3d2b1d',iron='#454443',ironD='#2b2a2b',rust='#50392b',horn='#3a3028')
B.PAL.clear();B.PAL.update(PAL);B.KEYS[:]=list(PAL)          # (`pack` counts a colour in this list)
S=lambda px,py,x=0:(x,1.091-.00197*py,(px-671)*.00209)     # Stubbs's table to the barrel's frame, whose origin is 1.47 off the ground
def quads(m,rows,col,two=False,flip=False):              # a sheet of quads between rows of points
    vs=[p for r in rows for p in r];n=len(rows[0]);fs=[]
    for i in range(len(rows)-1):
        for k in range(n-1):q=[i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k];fs.append(q[::-1] if flip else q)
    c=len(fs);fs+=[f[::-1] for f in fs] if two else [];return m.add(vs,fs,lambda k,f:col(k%c,f) if callable(col) else col)

# ---------------- the barrel: spine, ribs over a dry core, shoulder blades, pelvis, the root of the neck
SPINE=[S(1010,430),S(900,415),S(760,402),S(620,400),S(500,398),S(400,385),S(290,372)]
def barrel():
    m=M();m.sweep([(*p,r,r*1.15) for p,r in zip(SPINE[::2],(.052,.046,.048,.034))],4,'boneD',cap=(0,0),a=B.T/8)
    # the knuckles of the back: tall and raked at the withers, short over the loin
    for px,top,rake in((945,362,-34),(870,312,-46),(780,318,-36),(480,352,0),(405,344,8)):
        y0=S(px,404);m.sweep([(0,y0[1],y0[2],.018,.042),(*S(px+rake,top),.013,.030)],3,'bone',cap=(0,1),up=(1,0,0))
    # ribs: six pairs of the eighteen, each a wedge that hangs back as it falls
    n=7
    for i in range(1,n):
        u=i/(n-1);px=940-u*430;w=.180+.120*math.sin(min(1,u*1.5+.12)*math.pi/2)-.05*max(0,u-.6);low=(742,750,748,738,700,636,560)[i];hang=-10-46*u
        for s in(1,-1):
            br=(i,s) in((4,1),(2,-1));lo=470+.45*(low-470) if br else low                     # two are broken off
            top=S(px,402);a=S(px+hang*.25,450);b=S(px+hang*.7,455+.55*(lo-455));c=S(px+hang,lo)
            P=[(s*.045,top[1],top[2],.034,.018),(s*w*.84,a[1]+.02,a[2],.034,.019),(s*w,b[1],b[2],.032,.017),(s*w*(.95 if br else .42),c[1],c[2],.024,.011)]
            m.sweep(P if i>1 else P[:1]+P[2:],3,'boneL' if i%2 else 'bone',up=(0,0,1),cap=(0,0))                # (the first is behind the shoulder)
    # the core: what dried in there
    m.sweep([(*S(950,560),.09,.17),(*S(830,570),.180,.225),(*S(620,560),.215,.230),(*S(440,480),.12,.10)],5,lambda k,f:'sinew' if k%5==1 else 'flesh',up=(1,0,0))
    m.sweep([(*S(1118,556),.024,.032),(*S(1080,650),.032,.062),(*S(980,724),.034,.044),(*S(760,748),.020,.014)],4,'boneD',up=(1,0,0),cap=(1,0))       # the breastbone, a keel at the front
    for s in(1,-1):
        P=[S(768,392,.120*s),S(812,318,.085*s),S(884,310,.090*s),S(972,392,.160*s),S(1046,548,.262*s),S(985,556,.268*s),S(850,432,.190*s)]
        leaf(m,P if s<0 else P[::-1],'bone','boneD',-.012);m.sweep([(*S(842,322,.125*s),.012,.018),(*S(945,440,.240*s),.014,.032),(*S(1022,540,.290*s),.022,.024)],3,'boneL',cap=(0,1))       # the blade and its spine
        # the pelvis: a wing out to the point of the hip, a waist, the socket, the seat bone behind
        P=[S(398,346,.060*s),S(432,372,.120*s),S(412,452,.305*s),S(360,444,.265*s),S(292,474,.215*s),S(320,390,.100*s)];leaf(m,P if s>0 else P[::-1],'bone','boneD',-.012)
        m.sweep([(*S(320,455,.215*s),.042,.036),(*S(240,495,.200*s),.066,.056),(*S(152,470,.150*s),.050,.032)],4,lambda k,f:'boneL' if k>3 else 'bone',cap=(0,1));m.sweep([(*S(262,512,.185*s),.032),(*S(300,548,0),.028)],3,'boneD',cap=(0,0))
    m.sweep([(*S(300,374),.050,.034),(0,.330,-1.22,.028,.026)],4,'bone',cap=(0,1));return m                         # the bones between the croup and the tail's first joint
def vert(m,a,b,r,up,wing=1.5,col='bone'):                 # a neck bone: waisted, knuckled at both ends, with its wings and a crest
    d=(b-a);x=V((1,0,0));m.sweep([(*(a+d*.02),r*1.05,r),(*(a+d*.5),r*.70,r*.64),(*(a+d*.96),r*1.18,r*1.08)],4,col,up=tuple(up),cap=(0,0),a=B.T/8)
    for s in(1,-1):q=a+d*.55;m.add([q-d*.42+x*s*r*.5,q+d*.40+x*s*r*.7,q+d*.24+x*s*r*wing-up*r*.55,q-d*.30+x*s*r*wing*.9-up*r*.5],[[0,1,2,3][::1 if (d.cross(x)).dot(up)*s>0 else -1]],'boneL')
    m.add([a+d*.12+up*r*.6,a+d*.86+up*r*.9,a+d*.62+up*r*1.65,a+d*.30+up*r*1.35],[[0,1,2,3],[3,2,1,0]],'boneL')

# ---------------- what is on him: hide, a trapper torn in two, a war saddle
def drape(m,s,cols,hem,seed,hole=()):                     # one side of a half of the trapper: over the spine, out over the bone, down to a hem in rags
    r=random.Random(seed);n=len(cols)-1;top=[V((0,c[1],c[0])) for c in cols];brk=[V((s*c[2]*.80,c[1]-.10,c[0])) for c in cols];mid=[V((s*(c[2]+.02+.022*(i&1)),c[3],c[0])) for i,c in enumerate(cols)]
    k=len(m.f);quads(m,[top,brk,mid],lambda k,f:'clothD' if (k%n)%2 else 'cloth',flip=s>0)
    for i in sorted(hole,reverse=True):del m.f[k+n+i],m.c[k+n+i]                       # (a hole: the bone shows through)
    for i in range(n):                                    # each breadth hangs by itself, split from the next, and no two are as long
        for u0,u1 in((0,.48),(.52,1)) if r.random()<.6 else ((0,1),):
            a,b=mid[i].lerp(mid[i+1],u0),mid[i].lerp(mid[i+1],u1);L=hem*r.choice((.35,.7,1,1.25));o=V((s*r.uniform(.0,.06),0,r.uniform(-.03,.03)));c,d=a.lerp(b,.12)+o+V((0,-L*r.uniform(.6,1),0)),a.lerp(b,.8)+o*.6+V((0,-L,0))
            m.add([a,b,d,c],[[0,1,2,3][::-1 if s>0 else 1]],'clothD' if i%2 else 'cloth');m.add([a,b,d,c],[[0,1,2,3][::1 if s>0 else -1]],'hem')
    return m
def leaf(m,P,col,back=None,dish=.012):                    # a flat bone nobody sees the edge of: two skins, a middle pushed out
    P=[V(p) for p in P];c=sum(P,V())/len(P);n=V()
    for i in range(len(P)):n+=(P[i]-c).cross(P[(i+1)%len(P)]-c)
    n.normalize();k=len(P);return m.add(P+[c+n*dish,c-n*dish*.5],[[i,(i+1)%k,k] for i in range(k)]+[[(i+1)%k,i,k+1] for i in range(k)],lambda j,f:col if j<k else back or col)
def tack():
    m=M()
    for s in(1,-1):
        drape(m,s,[(-.34,.455,.32,.20),(-.56,.485,.350,.10),(-.80,.475,.350,.08),(-1.10,.410,.285,.10)],.42,3+s,(1,) if s<0 else ());drape(m,s,[(.84,.45,.250,.24),(.62,.530,.290,.20),(.42,.560,.300,.24)],.30,8+s)
        # the saddle: a leather skirt, torn short, and hide still hanging from the last ribs
        P=[V(p) for p in((s*.10,.50,-.10),(s*.10,.50,.36),(s*.325,.27,.34),(s*.350,.10,.20),(s*.325,.22,-.08))];leaf(m,P if s<0 else P[::-1],'leather')
        m.rag(((s*.325,.06,-.20),(s*.245,.10,-.38)),.26,2,'hide','flesh',40+s,.7,(s,0,0),two=False);k=len(m.f)-4
        if s>0:m.f[k:]=[f[::-1] for f in m.f[k:]]
    m.lathe([(.205,.500),(.200,.575),(.0,.595)],7,'leather',sq=1.25,z=.12)                    # the seat
    for z,h,w in((.40,.80,.17),(-.17,.82,.215)):         # bow and cantle: high plates, the leather gone from their backs
        P=[V((-w*1.15,.44,z)),V((-w*1.1,.62,z)),V((-w*.55,h,z*1.06)),V((w*.55,h,z*1.06)),V((w*1.1,.62,z)),V((w*1.15,.44,z))];leaf(m,P if z<0 else P[::-1],'leather','rust',.02)
    G=[(math.sin(t)*.335,-.055+math.cos(t)*.350,.14) for t in[math.radians(a) for a in(78,120,160,200,240,282)]];quads(m,[[V(p)+V((0,0,.035)) for p in G],[V(p)-V((0,0,.035)) for p in G]],'leather')         # the girth
    return m

# ---------------- the neck: five bones on an arch, the cord that held it up, a mane
NK=[(0,-.08,.01),(0,.14,.060),(0,.36,.055),(0,.57,-.005),(0,.77,-.060),(0,.95,-.015)]                        # (up the neck; +z is the throat)
def neck():
    m=M()
    for i in range(5):vert(m,V(NK[i]),V(NK[i+1]),(.090,.084,.078,.072,.066)[i],V((0,0,-1)),(1.5,1.5,1.5,1.5,2.3)[i],'bone' if i%2 else 'boneL')
    # the great cord from the poll to the withers, dried to a sheet, and the mane along it
    cr=[(0,-.16,-.36),(0,.10,-.270),(0,.36,-.225),(0,.62,-.215),(0,.84,-.200),(0,.97,-.080)];lo=[(0,-.16,-.06),(0,.10,-.02),(0,.34,-.015),(0,.54,-.05),(0,.72,-.12),(0,.92,-.05)];gap=lambda k:'hide' if k%5!=2 else 'sinew'
    for s in(1,-1):quads(m,[[V(p)+V((s*.012,0,0)) for p in cr],[V(p)+V((s*.030,0,0)) for p in lo]],lambda k,f:gap(k),flip=s>0)
    r=random.Random(4)
    for i in range(7):                                    # locks: over the crest, most of them to his left, blown back
        u=.04+i/6.7;j=min(4,int(u*5));a=V(cr[j]).lerp(V(cr[j+1]),u*5-j);s=1 if i%4 else -1;L=.26+.12*r.random();t=(V(cr[j+1])-V(cr[j])).normalized();p=a+V((s*.02,0,-.018));q=p+V((s*.075,-.02,.02))-t*L*.45;e=p+V((s*(.10+.03*r.random()),0,.10+.05*r.random()))-t*L
        m.add([p+t*.065,p-t*.045,q-t*.04,e,q+t*.05],[[0,1,2,3,4],[4,3,2,1,0]],'mane' if i%3 else 'horn')
    return m

# ---------------- the skull. z runs down the face from the joint at the poll; Stubbs's own profile
def skull():
    m=M();F=[  # z, ridge, (upper x,y), (widest x,y), (lower x,y), underside
      (-.105,.052,(.030,.045),(.045,.000),(.030,-.040),-.045),(.090,.132,(.070,.118),(.084,.050),(.050,-.050),-.060),(.185,.140,(.098,.122),(.112,.050),(.056,-.075),-.080),
      (.300,.135,(.062,.118),(.090,.010),(.060,-.095),-.085),(.440,.124,(.044,.104),(.066,.000),(.054,-.108),-.090),(.545,.112,(.030,.092),(.046,.020),(.040,-.060),-.050)]
    vs=[];fs=[]
    for z,t,u,w,l,b in F:vs+=[(0,t,z),(u[0],u[1],z),(w[0],w[1],z),(l[0],l[1],z),(0,b,z),(-l[0],l[1],z),(-w[0],w[1],z),(-u[0],u[1],z)]
    for i in range(len(F)-1):
        for k in range(8):fs.append([i*8+k,(i+1)*8+k,(i+1)*8+(k+1)%8,i*8+(k+1)%8])
    fs+=[list(range(8)),[40+k for k in range(8)][::-1]]
    def col(k,f):
        i,q=divmod(k,8)
        if k==41:return 'ink'                              # (the nose, open)
        return 'boneD' if q in(3,4) or (i<1 and q in(1,2,5,6)) else 'boneL' if q in(0,7) else 'bone'
    m.add(vs,fs,col)
    m.sweep([(0,.112,.530,.034,.020),(0,.098,.690,.004,.004)],4,'boneL',up=(1,0,0),cap=(0,1))                                    # the nasal bones run to a spike over nothing
    for s in(1,-1):
        m.sweep([(s*.046,-.030,.500,.040,.018),(s*.022,.010,.770,.022,.022)],4,'bone',up=(0,1,0),cap=(0,1))       # the beak of the upper jaw
        E=V((s*.1175,.066,.190));ring=[E+V((s*(-.004 if math.sin(t)>0 else .002),math.sin(t)*.046,math.cos(t)*.052)) for t in[math.radians(a) for a in range(0,360,60)]];m.add([E-V((s*.012,0,0))]+ring,[[0,1+k,1+(k+1)%6][::s and (1 if s<0 else -1)] for k in range(6)],'ink')
        m.sweep([(s*.092,.128,.118,.012),(s*.128,.124,.190,.014),(s*.108,.082,.262,.012)],3,'boneL',cap=(0,0));m.sweep([(s*.100,.028,.262,.016),(s*.128,.012,.170,.014),(s*.092,-.010,.030,.016)],3,'boneL',cap=(0,0))   # brow, cheekbone and the arch to the ear
        m.add([V((s*.072,.080,.028)),V((s*.090,.084,.110)),V((s*.098,.030,.110)),V((s*.076,.022,.028))],[[0,1,2,3][::1 if s<0 else -1]],'ink')                                          # the hollow of the temple
        teeth(m,s,[(.300,.062),(.350,.062),(.400,.058),(.450,.054),(.500,.048)],-.092,-.138)
        m.sweep([(s*.066,.090,-.045,.032,.014),(s*.098,.245,-.040,.003,.003)],3,'hide',up=(1,0,0),cap=(0,0))                                # a leather ear
        q=((s*.078,-.092,.330),(s*.094,.010,.330),(s*.055,.125,.330));quads(m,[[V(p)+V((s*.012,.004,w)) for p in q] for w in(.017,-.017)],'leather',flip=s>0)                # what is left of the bridle
    m.add([V((x,.004+.006*(abs(x)<.02),.788)) for x in(-.032,-.011,.011,.032)]+[V((x,-.036,.782)) for x in(-.028,-.010,.010,.028)],[[0,4,5,1],[1,5,6,2],[2,6,7,3]],lambda k,f:'tooth')
    # half a chanfron: the plate over the brow, split down one side, and its spike
    P=[V((-.082,.152,.060)),V((.0,.160,-.02)),V((.088,.152,.060)),V((.078,.160,.225)),V((.026,.166,.390)),V((-.070,.158,.215))];m.plate(P[::-1],.012,'iron',dish=-.012,back='ironD')
    m.sweep([(0,.155,.110,.034),(0,.400,.190,.002)],4,lambda k,f:'rust' if k%4==1 else 'iron',cap=(0,0));return m
def teeth(m,s,P,y0,y1):                                  # a row of grinders: a face each, a dark line between
    for (za,xa),(zb,xb) in zip(P,P[1:]):
        g=.007;m.add([V((s*xa,y0,za)),V((s*xb,y0,zb)),V((s*xb,y1,zb-g)),V((s*xa,y1,za+g))],[[0,1,2,3][::1 if s<0 else -1]],'tooth')
    a,b=P[0],P[-1];k=s*.006;m.add([V((s*a[1]-k,y0,a[0])),V((s*b[1]-k,y0,b[0])),V((s*b[1]-k,y1,b[0])),V((s*a[1]-k,y1,a[0]))],[[0,1,2,3],[3,2,1,0]],'ink')
def jaw():                                                # the round cheek and the long bar, two sides to a chin. Its joint is (0,-.13,.05) of the head
    m=M();O=V((0,.13,-.05))
    # (lower edge, upper edge, how far out) down the bone, in the head's frame
    L=[((-.090,.012),(-.012,.040),.078),((-.205,.034),(.012,.110),.084),((-.290,.142),(-.070,.196),.082),((-.268,.272),(-.146,.280),.070),((-.180,.430),(-.142,.440),.050),((-.104,.610),(-.060,.600),.032),((-.056,.762),(-.022,.752),.020)]
    for s in(1,-1):
        out=[[V((s*x,a[0],a[1]))+O for a,b,x in L],[V((s*x*1.10,(a[0]+b[0])/2,(a[1]+b[1])/2))+O for a,b,x in L[:4]]+[V((s*x,(a[0]+b[0])/2,(a[1]+b[1])/2))+O for a,b,x in L[4:]],[V((s*x*.96,b[0],b[1]))+O for a,b,x in L]]
        quads(m,out,lambda k,f:'boneL' if k in(6,7,8) else 'bone',flip=s>0);quads(m,[out[0],out[2]],'boneD',flip=s<0)
        n=M();teeth(n,s,[(.285,.066),(.340,.060),(.395,.056),(.450,.050)],-.142,-.112);n.f=[f[::-1] for f in n.f];m.join(n.move(lambda p:p+O))
    m.sweep([(0,-.080+.13,.690-.05,.034,.022),(0,-.044+.13,.770-.05,.026,.018)],4,'bone',up=(1,0,0));m.add([V((x,-.026,.785))+O for x in(-.026,0,.026)]+[V((x,.004,.790))+O for x in(-.024,0,.024)],[[0,1,4,3],[1,2,5,4]],'tooth')
    m.rag(((-.034,.030,.56),(-.034,.050,.50)),.30,1,'leather','leather',7,.8,(-1,0,0));return m                              # a rein, chewed through

# ---------------- the legs, authored for +x. A horse stands on one finger: the visible knee is his wrist, and the hock is a heel
def foreU():                                             # from the point of the shoulder to the wrist, (0,-.886,-.188)
    m=M();m.sweep([(-.01,.050,.010,.050),(-.002,.0,.0,.084,.076),(.0,-.14,-.070,.052),(-.005,-.345,-.176,.076,.062)],4,'bone',cap=(1,1),a=B.T/8)
    m.sweep([(-.005,-.370,-.172,.074,.060),(0,-.47,-.164,.050,.044),(0,-.74,-.172,.042,.038),(0,-.868,-.186,.066,.056)],4,'boneL',cap=(0,0),a=B.T/8)
    return m.sweep([(-.004,-.285,-.310,.034,.026),(-.004,-.520,-.200,.030,.012)],3,'bone')                     # the elbow's own spur
def cannon(m,y,back,hz):                                 # wrist or heel down: the cannon, the fetlock, the pastern's slope, the hoof. `y` is the sole
    f=y+.212;m.sweep([(0,.028,.002,.066,.058),(0,-.090,.0,.052,.048),(0,f+.080,back*.7,.038,.036),(0,f,back,.056,.050),(0,y+.140,back+.052,.034,.034),(0,y+.085,hz-.022,.046,.042)],4,lambda k,f:'boneD' if k//4 in(0,3) else 'bone' if k//4<3 else 'boneL',cap=(1,0),a=B.T/8)
    r=[];n=6                                              # the hoof: a wedge, longer at the toe, a shoe under it
    for h,a,b,z in((.110,.058,.052,hz-.022),(.0,.086,.094,hz+.008)):r+=[V((a*math.sin(t),y+h-(.034 if h>.1 and math.cos(t)<0 else 0),z+b*math.cos(t))) for t in[math.radians(30+60*k) for k in range(n)]]
    m.add(r,[[k,n+k,n+(k+1)%n,(k+1)%n] for k in range(n)]+[[n+k for k in range(n)][::-1]],lambda k,f:'horn' if k<n else 'ironD')
    return m.rag(((-.056,f+.03,back-.030),(.056,f+.03,back-.030)),.125,2,'mane','hide',9,1.1,(0,0,-1),two=False)                         # feather, what the crows left
def foreL():m=M();m.sweep([(0,.012,-.040,.030,.020),(0,-.030,-.098,.026,.016)],3,'bone',cap=(0,1));return cannon(m,-.584,-.030,.082)
def hindU():                                             # from the hip to the hock, (0,-.880,-.220): out to the stifle and back again
    m=M();m.sweep([(-.085,.012,.0,.056),(.0,-.005,-.018,.074,.070),(.014,-.20,.042,.054),(.012,-.420,.100,.080,.072)],4,'bone',a=B.T/8)
    m.sweep([(.0,.090,-.062,.028),(.006,-.02,-.052,.040)],3,'bone',cap=(1,0));m.sweep([(.012,-.345,.160,.020),(.012,-.450,.178,.042,.034)],3,'boneL',up=(1,0,0),cap=(0,1))
    m.sweep([(.010,-.448,.088,.078,.068),(.008,-.54,.045,.054,.052),(.002,-.74,-.112,.040,.038),(0,-.866,-.214,.060,.052)],4,'boneL',cap=(0,0),a=B.T/8)
    m.sweep([(.006,-.44,.0,.040,.018),(.0,-.800,-.284,.018,.013)],3,'sinew',cap=(0,0));k=len(m.f)               # the cord to the point of the hock
    m.rag(((.062,.02,-.090),(.074,-.02,.085)),.36,2,'hide','flesh',23,.55,(1,0,-.4),two=False);m.f[k:]=[f[::-1] for f in m.f[k:]];return m                                  # hide on the thigh
def hindL():m=M();m.sweep([(0,.092,-.076,.030,.026),(0,-.020,-.044,.040,.032)],4,'bone',cap=(1,0));return cannon(m,-.695,.004,.100)
# ---------------- the tail: a bone to a joint, and the hair along it
def tail(last=False):
    m=M();m.sweep([(0,0,.012,.028),(0,0,-.178,.024 if not last else .006)],3,'bone' if not last else 'boneD',cap=(0,1));L=-.36 if not last else -.52
    for s,w,c in((1,.050,'mane'),(-1,.050,'hide')):m.add([V((s*.014,.016,.0)),V((s*.018,-.018,-.10)),V((s*(w+.012),-.10,L*.72)),V((s*w*.4,-.055,L)),V((s*w,.012,L*.52))],[[0,1,2,3,4],[4,3,2,1,0]],c)
    return m
PARTS=dict(hBarrel=barrel,hTack=tack,hNeck=neck,hSkull=skull,hJaw=jaw,hForeU=foreU,hForeL=foreL,hHindU=hindU,hHindL=hindL,hTail=tail,hTailEnd=lambda:tail(True))
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== HORSE BLOCK: GENERATED by tools/blender/horse.py. Never edit it: change the script and run it. ==== */',"const HORSE_BLOCK={pal:["+','.join("'"+c+"'" for c in PAL.values())+"],parts:{"];tot=0;tt={}
    for name,fn in PARTS.items():
        box,n,t,b=B.pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in box)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the HORSE BLOCK ==== */'];txt='\n'.join(out)
    print(tt);print('text',tot,'| the horse',sum(tt.values())+sum(tt[k] for k in('hForeU','hForeL','hHindU','hHindL'))+3*tt['hTail'])
    if '--dry' in sys.argv:return
    s=open(ix).read();a=s.index('/* ==== HORSE BLOCK:');e='/* ==== end of the HORSE BLOCK ==== */';z=s.index(e)+len(e);open(ix,'w').write(s[:a]+txt+s[z:])
if __name__=='__main__':main()
