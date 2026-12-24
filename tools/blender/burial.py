#!/usr/bin/env python3
"""THE LONG BURIAL, modelled in Blender: a stone coffin, the four who carry it, and what is in it.

    python burial.py [--index ../../index.html] [--dry]

A part is a rigid piece, y up, facing +z, for scale 1; the mesh class, the shade and the packing are
bones.py's, the colours are its own (`PAL`, hung on the end of the host's by the game). `BURIAL_BLOCK`
is GENERATED. The frames:
  buCoffin, buLid   the coffin's floor is y 0, its head is +z; the lid's own underside is y 0 (it goes on at H)
  buHigh, buLow     a bearer from the HIP: with the pole over his inner shoulder, and bent to it with both arms down.
                    Made for the one on the load's -x... the other is the same piece mirrored ('-')
  buThigh, buShin   hip to knee (TH), knee to sole (SH), hanging down -y
  buArmU/F, buPalm  shoulder to elbow (UA), elbow to wrist (FA), the hand, lying along +z
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bones as B
from bones import M,V
from mathutils import Matrix
B.HI=True;T=math.tau
PAL=dict(bone='#857960',boneL='#9c9075',boneD='#5d523f',ink='#0b0908',shroud='#6f6753',shroudD='#524a3b',cord='#3d2b1d',stone='#6d6f68',stoneL='#83857a',stoneD='#474a46',moss='#4a5638',wood='#54402c',woodD='#35281c',rust='#50392b',cloth='#481512',clothD='#33100d')
B.PAL.clear();B.PAL.update(PAL);B.KEYS[:]=list(PAL)
H,TH,SH,UA,FA=.78,.74,.76,1.15,1.05
SEC=[(-2.2,.46),(1.05,.80),(2.2,.62)]                     # the plan: foot, shoulder, head (z, half width)
wid=lambda z:.46+(z+2.2)/3.25*.34 if z<1.05 else .80-(z-1.05)/1.15*.18
def box(m,c,d,col):
    c=V(c);vs=[c+V((a*d[0]/2,b*d[1]/2,e*d[2]/2)) for a in(-1,1) for b in(-1,1) for e in(-1,1)]
    return m.add(vs,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],col)
def coffin():
    m=M();n=len(SEC);vs=[(sd*w,y,z) for z,w in SEC for y in(0,H) for sd in(-1,1)];f=[]
    for i in range(n-1):a=i*4;b=a+4;f+=[[a,a+2,b+2,b],[a+1,b+1,b+3,a+3],[a,b,b+1,a+1]]
    f+=[[0,1,3,2],[(n-1)*4,(n-1)*4+2,(n-1)*4+3,(n-1)*4+1]];m.add(vs,f,lambda k,q:'stoneD' if k%3==2 and k<6 else 'stone')
    # the hollow in it, seen when the lid is off: a black floor a hand below the lip, and the lip
    r=[(sd*(w-.10),H-.16,z*(.955)) for z,w in SEC for sd in(-1,1)];m.add(r,[[0,2,3,1],[2,4,5,3]],'ink')
    o=[(sd*w,H,z) for z,w in SEC for sd in(-1,1)]+[(sd*(w-.10),H,z*.955) for z,w in SEC for sd in(-1,1)]
    m.add(o,[[0,6,8,2],[2,8,10,4],[1,3,9,7],[3,5,11,9],[0,1,7,6],[4,10,11,5]],'stoneL')
    for i in range(6):                                    # an arcade cut down each side
        z=-1.7+i*.62;w=wid(z)
        for sd in(1,-1):
            P=[(sd*(w+.014),.16,z-.16),(sd*(w+.014),.16,z+.16),(sd*(w+.014),.46,z+.16),(sd*(w+.014),.60,z),(sd*(w+.014),.46,z-.16)];m.add(P,[[0,1,2,3,4]] if sd<0 else [[4,3,2,1,0]],'ink')
    for z,w in((-1.35,.56),(.55,.755)):                   # iron straps, for the poles
        for sd in(1,-1):box(m,(sd*(w+.02),.33,z),(.05,.84,.12),'rust')
        box(m,(0,-.04,z),(2*w+.1,.06,.12),'rust')
    for x in(1,-1):m.sweep([(.88*x,-.10,-3.15,.055),(.89*x,-.12,-2.2,.085),(.90*x,-.14,0,.090),(.89*x,-.12,2.2,.085),(.88*x,-.10,3.15,.055)],5,'wood')
    for z in(-1.95,1.85):box(m,(0,-.16,z),(1.95,.12,.14),'woodD')
    R=random.Random(9);n=13                               # the pall, caught under the lid and torn off at the hem
    for x in(1,-1):
        L=[]
        for i in range(n+1):
            z=-2.05+i*4.05/n;w=wid(z);f=.05*(1 if i&1 else -1);l=(1.25-.05*i)*R.uniform(.62,1.12)
            L.append([(x*(w+.03),H+.02,z),(x*(max(w,.92)+.10+f),.34,z),(x*(1.02+f),-.10,z),(x*(1.00+f*1.6),-.10-l*.75,z-.10)])
        vs=[p for q in L for p in q];fs=[]
        for i in range(n):
            if i in(4,9):continue
            for k in range(3):fs.append([i*4+k,i*4+k+1,(i+1)*4+k+1,(i+1)*4+k])
        k0=len(fs);cs=[(f[0]//4)%3>0 for f in fs];fs+=[f[::-1] for f in fs];m.add(vs,fs,lambda k,f:'cloth' if cs[k%k0] else 'clothD')
    return m
def lid():
    m=M();E=[(-2.32,.53),(1.05,.89),(2.32,.70)];vs=[]
    for z,w in E:vs+=[(-w,0,z),(-w,.12,z),(0,.44*(.75+.25*w),z),(w,.12,z),(w,0,z)]
    f=[]
    for i in range(2):
        for k in range(4):f.append([i*5+k,(i+1)*5+k,(i+1)*5+k+1,i*5+k+1])
        f.append([i*5+4,(i+1)*5+4,(i+1)*5,i*5])
    f+=[[0,1,2,3,4],[14,13,12,11,10]];m.add(vs,f,lambda k,q:('stone','stoneL','stoneL','stone')[k%5] if k<10 and k%5<4 else 'stoneD')
    m.sweep([(0,.40,-2.2,.07),(0,.47,1.0,.09),(0,.43,2.2,.08)],4,'stoneD',a=T/8);m.sweep([(-.62,.24,.95,.075),(0,.47,.95,.08),(.62,.24,.95,.075)],4,'stoneD',a=T/8)
    for z,x,r in((-1.3,.3,.26),(.2,-.45,.30),(1.5,.35,.22)):m.ball((x,.30-.2*abs(x),z),r,'moss',1,1,.25,1.3)
    return m
def trunk(m,ch,nk,hd,wear):                               # winding sheet from the hip to the cowl, and a face in it
    c=lambda k,f:'shroud' if (k%9)%3 else 'shroudD'
    m.sweep([(0,-.12,0,.27,.22),(0,ch.y*.5,ch.z*.36,.29,.25),(ch.x,ch.y,ch.z-.05,.40,.28),(nk.x,nk.y+.02,nk.z-.06,.22,.20)],8,c,up=(1,0,0))
    for ax,(a,b,o) in enumerate((((-.24,.0,-.10),(.24,.0,-.10),(0,0,-1)),((.26,0,-.12),(.27,0,.10),(1,0,0)),((-.27,0,.10),(-.26,0,-.12),(-1,0,0)),((.20,0,.14),(-.20,0,.14),(0,0,1)))):
        m.rag((V(a)+V((0,-.02,0)),V(b)+V((0,-.02,0))),(.92,.70,.74,.52)[ax]*wear,3,'shroud','shroudD',ax*5+2,1.25,o)
    m.sweep([(0,-.02,.02,.29,.24),(0,.08,.04,.29,.24)],8,'cord',up=(1,0,0))
    d=(hd-nk).normalized();m.sweep([(*(nk-d*.10),.21,.20),(*(nk.lerp(hd,.5)+V((0,.05,0))),.225,.215),(*(hd+V((0,.03,0))),.20,.19)],7,'shroudD',up=(1,0,0),cap=(1,0))
    m.sweep([(*(hd+V((0,.0,-.04))),.17,.16),(*(hd+V((0,-.01,-.02))),.17,.16)],7,'ink',up=(1,0,0))
    m.ball(hd+V((0,-.06,.035)),.105,'boneL',1,.85,1.1,.9)
    for x in(1,-1):m.ball(hd+V((x*.042,-.045,.118)),.030,'ink',1)
    return m
def high():                                               # the pole crosses at (.12, .80), from -z to +z
    m=M();s=-1;Y=.80;ch=V((0,Y-.12,.46));nk=V((s*.04,Y+.02,.70));hd=V((s*.16,Y-.02,1.0));trunk(m,ch,nk,hd,1)
    p=V((-s*.12,Y+.10,.84));q=V((-s*.12,Y+.10,.36));sh=ch+V((s*.36,.02,.02));sn=ch+V((-s*.30,.06,.04))
    el=V((s*.62,Y-.42,.68));m.sweep([(*sh,.10),(*sh.lerp(el,.5),.070),(*el,.075)],5,'bone');m.sweep([(*el,.070),(*el.lerp(p,.5),.050),(*p,.060)],5,'boneL')
    el=V((-s*.55,Y-.34,.22));m.sweep([(*sn,.09),(*el,.070)],5,'bone');m.sweep([(*el,.065),(*q,.055)],5,'boneL')
    for c0 in(p,q):
        for i in range(3):z=c0.z-.06+i*.06;m.sweep([(c0.x+s*.11,Y+.02,z,.022),(c0.x,Y+.125,z,.024),(c0.x-s*.11,Y+.01,z,.020)],4,'boneL')
    return m
def low():                                                # bent to it: the head down at blade height, both arms straight to the pole at (.12, -.55)
    m=M();s=-1;ch=V((0,.40,.56));nk=V((0,.44,.82));hd=V((s*.06,.34,1.08));trunk(m,ch,nk,hd,.75)
    for x,z,g in((s,.86,.80),(-s,.46,.42)):
        sh=ch+V((x*.33,.02,.04));p=V((-s*.12,-.47,g));el=sh.lerp(p,.5)+V((x*.10,.0,-.05))
        m.sweep([(*sh,.10),(*el,.070)],5,'bone');m.sweep([(*el,.072),(*el.lerp(p,.5),.050),(*p,.058)],5,'boneL')
        for i in range(3):zz=p.z-.06+i*.06;m.sweep([(p.x+.10,-.55,zz,.022),(p.x,-.635,zz,.024),(p.x-.10,-.55,zz,.020)],4,'boneL')
    return m
def thigh():m=M();m.sweep([(0,.03,0,.105),(0,-TH*.5,.015,.080),(0,-TH,0,.090)],5,'boneD');return m
def shin():
    m=M();m.sweep([(0,.02,.0,.088),(0,-SH*.45,-.02,.060),(0,-SH+.12,0,.064)],5,'bone');f=-SH
    m.sweep([(0,f+.09,-.10,.055),(0,f+.055,.10,.062,.038),(.012,f+.03,.32,.052,.020)],4,'boneD');return m
def armU():m=M();m.sweep([(0,0,-.05,.15),(0,.015,UA*.5,.095),(0,0,UA,.125)],6,'boneD');m.sweep([(.05,.02,.08,.03),(.07,0,UA*.8,.022)],3,'cord',cap=(0,0));return m
def armF():
    m=M()
    for x in(1,-1):m.sweep([(x*.055,0,0,.075),(x*.075,.01,FA*.5,.050),(x*.045,0,FA,.062)],5,'bone')
    m.rag(((-.10,.02,FA*.55),(.10,.02,FA*.30)),.42,3,'shroud','shroudD',4,1.2,(0,-1,0));return m
def palm():
    m=M();m.sweep([(0,0,-.04,.10,.07),(0,.02,.16,.17,.06),(0,.0,.30,.19,.055)],6,'boneD')
    for i in range(4):
        x=-.15+i*.10;L=(.86,1.0,.97,.80)[i];m.sweep([(x,.0,.29,.045),(x*1.25,.05,.29+.24*L,.038),(x*1.35,-.05,.29+.44*L,.034),(x*1.35,-.22,.29+.53*L,.010)],4,'boneL' if i%2 else 'bone')
    m.sweep([(.13,-.02,.10,.045),(.30,-.02,.26,.038),(.33,-.10,.42,.010)],4,'bone');return m
PARTS=dict(buCoffin=coffin,buLid=lid,buHigh=high,buLow=low,buThigh=thigh,buShin=shin,buArmU=armU,buArmF=armF,buPalm=palm)
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== BURIAL BLOCK: GENERATED by tools/blender/burial.py. Never edit it: change the script and run it. ==== */',"const BURIAL_BLOCK={pal:["+','.join("'"+c+"'" for c in PAL.values())+"],parts:{"];tot=0;tt={}
    for name,fn in PARTS.items():
        bx,n,t,b=B.pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in bx)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the BURIAL BLOCK ==== */'];txt='\n'.join(out)
    print(tt);print('text',tot,'| all',tt['buCoffin']+tt['buLid']+4*(tt['buHigh']+2*tt['buThigh']+2*tt['buShin'])+tt['buArmU']+tt['buArmF']+tt['buPalm'])
    if '--dry' in sys.argv:return
    s=open(ix).read();e='/* ==== end of the BURIAL BLOCK ==== */'
    if e in s:a=s.index('/* ==== BURIAL BLOCK:');z=s.index(e)+len(e);s=s[:a]+txt+s[z:]
    else:h='/* ==== end of the HORSE BLOCK ==== */';assert s.count(h)==1;s=s.replace(h,h+'\n'+txt)
    open(ix,'w').write(s)
if __name__=='__main__':main()
