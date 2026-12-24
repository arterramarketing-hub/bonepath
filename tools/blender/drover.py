#!/usr/bin/env python3
"""THE DROVER, modelled in Blender: a tall man in a wide hat, his crook, his hook, and the dead he drives.

    python drover.py [--index ../../index.html] [--dry]

A part is a rigid piece, y up, facing +z, in metres; the mesh class, the shade and the packing are bones.py's,
the colours are its own (`PAL`, hung on the end of the host's by the game). `DROVE_BLOCK` is GENERATED. The frames:
  drHip             the hip: the skirts of a long coat, a belt
  drTrunk           the hip again, upright: shoulders at (.42, 1.06, 0), the neck at (0, 1.24, .04)
  drHead            the root of the neck: a skull in a scarf, under a hat as wide as a wheel
  drArmU, drArmF    shoulder to elbow (UA), elbow to fist (FA), along +z
  drThigh, drShin   hip to knee (TH), knee to sole (SH), hanging down -y, in boots
  drStaff           where his left hand holds it: the crook's head is out along +z (2.7), the butt behind (-1.3)
  drHook            the ring, the point out along +z
  dvBody            one of the drove, from the hip: bent, hands roped before it, a sack for a head
  dvThigh, dvShin   its legs, .43 and .45
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bones as B
from bones import M,V
from mathutils import Matrix
B.HI=True;T=math.tau
PAL=dict(bone='#857960',boneL='#a0947a',boneD='#5d523f',ink='#0a0808',tooth='#a0947a',sinew='#40261f',coat='#2f2a25',coatD='#1f1b18',coatL='#443b32',leather='#4a3524',strap='#6b4a2c',scarf='#5d1f18',scarfD='#3d1410',hat='#191512',hatL='#2b241e',iron='#4c4d50',ironD='#2b2c2f',rust='#5a3f2d',wood='#6a5236',woodD='#45341f',horn='#8a7a5a',rope='#7d6a48',ropeD='#57482f',sack='#75684e',sackD='#564b37',rag='#4d463a')
B.PAL.clear();B.PAL.update(PAL);B.KEYS[:]=list(PAL)
TH,SH,UA,FA=.92,.95,.70,.68
def put(m,o,X):return m.join(o.move(lambda p:X@p))
def skirt(m,a,b,l,o,seed,c0='coat',c1='coatD',n=5):
    R=random.Random(seed);a,b,o=V(a),V(b),V(o);vs=[];c=(a+b)/2
    for i in range(n+1):
        p=a.lerp(b,i/n);f=.025*(1 if i&1 else -1);vs+=[p,c+(p-c)*1.12+o*(.06+f)+V((0,-l*.5,0)),c+(p-c)*1.30+o*(.13+f)+V((0,-l*R.uniform(.86,1.06),0))]
    fs=[[i*3+k,i*3+k+1,i*3+k+4,i*3+k+3] for i in range(n) for k in range(2)];N=len(fs);m.add(vs,fs+[f[::-1] for f in fs],lambda k,f:c0 if ((k%N)//2)%2 else c1)
def hip():
    m=M()
    for k,(a,b,o,l) in enumerate((((-.28,0,-.18),(.28,0,-.18),(0,0,-1),1.22),((.30,0,-.17),(.32,0,.12),(1,0,0),1.12),((-.32,0,.12),(-.30,0,-.17),(-1,0,0),1.12),((.30,0,.16),(.05,0,.21),(.2,0,1),1.05),((-.05,0,.21),(-.30,0,.16),(-.2,0,1),1.05))):skirt(m,a,b,l,o,k+4)
    m.sweep([(0,-.10,0,.32,.25),(0,.04,0,.35,.28),(0,.14,0,.34,.27)],10,'coat',up=(1,0,0));m.sweep([(0,.05,0,.365,.295),(0,.13,0,.365,.295)],10,'strap',up=(1,0,0));m.sweep([(-.07,.09,.30,.055),(.07,.09,.30,.055)],4,'iron')
    m.sweep([(-.36,.04,.06,.05),(-.40,-.20,.08,.075),(-.39,-.34,.08,.06)],6,'leather');return m               # a horn cup at his belt
def trunk():
    m=M();c=lambda k,f:'coat' if (k%10)%3 else 'coatD'
    m.sweep([(0,0,0,.33,.26),(0,.40,.02,.34,.26),(0,.80,.02,.44,.29),(0,1.06,0,.47,.26),(0,1.20,.02,.25,.20)],10,c,up=(1,0,0))
    for sd in(1,-1):
        m.sweep([(sd*.30,1.12,0,.15),(sd*.46,1.06,0,.17),(sd*.52,.94,0,.14)],7,'coatL')
        P=[(sd*.02,1.16,.22),(sd*.20,1.14,.22),(sd*.26,.80,.30),(sd*.10,.42,.29),(sd*.03,.40,.29)];m.plate(P if sd<0 else P[::-1],.03,'coatL',dish=.0)                                       # the lapels
        m.sweep([(sd*.10,1.22,-.10,.10,.04),(sd*.24,1.18,-.02,.10,.04),(sd*.20,1.16,.16,.08,.035)],5,'coatL')
    m.lathe([(.60,0),(.60,.0001)],3,'rope') if 0 else None
    for i in range(3):                                    # the rope they all came on, over one shoulder and under the other arm
        R=[];o=.035*i
        for k in range(13):t=k/12*T;R.append((-.05+(.50+o)*math.cos(t)*.95,.70+(.52+o)*math.sin(t)*.92+.0*k,.0+.34*math.sin(t+.6)*(1.0+o)*(1 if True else 0),.030))
        m.sweep(R,5,'rope' if i%2 else 'ropeD',cap=(0,0),up=(0,0,1))
    return m
SK=Matrix.Translation((0,.10,.06))@Matrix.Scale(1.62,4)@Matrix.Translation((0,-.10,-.02))
def head():
    m=M();put(m,B.skull(300,True),SK);put(m,B.jaw(True),SK@Matrix.Translation((0,.10,.03))@Matrix.Rotation(.20,4,'X'))
    m.sweep([(0,-.08,-.02,.20,.18),(0,.04,.02,.235,.215),(0,.13,.03,.20,.19)],9,lambda k,f:'scarf' if k%3 else 'scarfD',up=(1,0,0));m.rag(((-.02,.02,.22),(.16,.03,.20)),.62,3,'scarf','scarfD',5,1.2,(0,0,1))
    y=.50                                                 # the hat: the brim turned down behind and before, and a bite out of it
    R=random.Random(2);n=18;vs=[];r0,r1,r2=.235,.52,.80
    for i in range(n):
        t=(i+.5)/n*T;s,c=math.sin(t),math.cos(t);b=r2*(1+R.uniform(-.03,.03))*(.80 if i in(4,5) else 1);vs+=[(s*r0,y,.04+c*r0),(s*r1,y-.02-.05*c*c+.04*s*s,.04+c*r1),(s*b,y-.10*c*c+.06*s*s-.02,.04+c*b)]
    fs=[[i*3+k,i*3+k+1,((i+1)%n)*3+k+1,((i+1)%n)*3+k] for i in range(n) for k in range(2)];N=len(fs);m.add(vs,fs+[f[::-1] for f in fs],lambda k,f:'hat' if k<N else 'hatL')
    m.sweep([(0,y-.02,.04,.245,.245),(0,y+.18,.04,.225,.215),(0,y+.27,.03,.17,.14),(0,y+.25,.02,.05,.10)],10,lambda k,f:'hat' if (k%10)%4 else 'hatL',up=(1,0,0));m.sweep([(0,y+.01,.04,.252,.252),(0,y+.07,.04,.246,.246)],10,'strap',up=(1,0,0));return m
def armU():m=M();m.sweep([(0,0,-.05,.150),(0,.0,UA*.5,.125),(0,0,UA,.110)],7,'coat');return m
def armF():
    m=M();m.sweep([(0,0,-.02,.112),(0,0,FA*.6,.125),(0,0,FA*.84,.145)],7,'coat',cap=(1,1));m.sweep([(0,0,FA*.80,.070),(0,0,FA*.94,.066)],6,'leather');m.sweep([(0,0,FA*.90,.060,.055),(0,.01,FA*1.03,.090,.065),(0,0,FA*1.12,.080,.055)],6,'leather')
    for i in range(4):x=-.066+i*.044;m.sweep([(x,.045,FA*1.06,.028),(x,.035,FA*1.21,.026),(x,-.055,FA*1.22,.024),(x,-.09,FA*1.10,.016)],4,'boneL' if i%2 else 'bone')
    m.sweep([(.075,-.01,FA*1.0,.028),(.085,-.085,FA*1.10,.022),(.03,-.10,FA*1.15,.013)],4,'bone');return m
def thigh():m=M();m.sweep([(0,.04,0,.165),(0,-TH*.5,.02,.125),(0,-TH,0,.105)],7,'coatD');return m
def shin():
    m=M();f=-SH;m.sweep([(0,.03,0,.110),(0,-SH*.18,0,.125),(0,-SH*.24,0,.140),(0,-SH*.6,-.01,.105),(0,f+.12,0,.090)],7,lambda k,q:'coatD' if k<7 else 'leather');m.sweep([(0,f+.10,-.13,.085),(0,f+.095,.10,.100,.075),(0,f+.05,.32,.095,.045)],6,'leather')
    m.sweep([(0,f+.012,-.15,.09,.014),(0,f+.012,.34,.10,.014)],4,'hat',up=(1,0,0));return m
def staff():                                              # ash, taller than he is, and the crook of it is a ram's horn
    m=M();m.sweep([(0,0,-1.30,.034),(0,.012,-.4,.042),(0,-.008,.9,.040),(0,.0,2.15,.036)],6,lambda k,f:'wood' if (k//6+k)%3 else 'woodD',up=(0,1,0));m.sweep([(0,0,-1.42,.010),(0,0,-1.28,.044),(0,0,-1.12,.044)],6,'iron',up=(0,1,0))
    P=[]
    for i in range(12):t=i/11;a=-.5*math.pi+t*4.15;r=.36-.13*t;P.append((0,.36+r*math.sin(a)+(-.0),2.18+.30*min(1,t*2)*.6+r*math.cos(a),.062-.040*t))
    m.sweep([(0,0,2.08,.050),(0,.0,2.22,.060)]+P,6,lambda k,f:'horn' if (k//6)%2 else 'boneD',up=(1,0,0));m.sweep([(0,0,2.02,.058),(0,0,2.14,.058)],6,'rust',up=(0,1,0));return m
def hook():
    m=M();R=[(0,.085*math.cos(k/8*T),-.09+.085*math.sin(k/8*T),.022) for k in range(9)];m.sweep(R,5,'iron',cap=(0,0),up=(1,0,0));m.sweep([(0,0,0,.034),(0,0,.34,.040)],6,'ironD',up=(0,1,0))
    for q in range(3):
        a=q/3*T;u=V((math.sin(a),math.cos(a),0));P=[(0,.34,.040),(.14,.52,.036),(.33,.46,.030),(.40,.26,.022),(.36,.14,.004)];m.sweep([(*(u*r+V((0,0,z))),w) for r,z,w in P],5,'iron' if q else 'rust',up=(0,0,1))
    return m
def dvbody():
    m=M();c=lambda k,f:'sack' if (k%8)%3 else 'sackD'
    m.sweep([(0,-.05,0,.17,.14),(0,.22,.05,.17,.14),(0,.44,.14,.21,.16),(0,.56,.22,.13,.12)],8,c,up=(1,0,0))
    for k,(a,b,o) in enumerate((((-.15,0,-.10),(.15,0,-.10),(0,0,-1)),((.17,0,-.08),(.17,0,.08),(1,0,0)),((-.17,0,.08),(-.17,0,-.08),(-1,0,0)),((.14,0,.12),(-.14,0,.12),(0,0,1)))):skirt(m,a,b,.40,o,k+40,'sack','sackD',3)
    h=V((0,.62,.36));m.sweep([(0,.52,.24,.085),(*(h+V((0,-.02,-.02))),.135,.13),(*(h+V((0,.10,.03))),.120,.12),(*(h+V((0,.19,.02))),.05,.05)],8,lambda k,f:'sackD' if (k%8)%3 else 'sack',up=(1,0,0));m.sweep([(0,.50,.225,.112,.105),(0,.545,.255,.112,.105)],8,'ropeD',up=(1,0,0))
    for x in(1,-1):m.ball((x*.050,.635,.485),.026,'ink',1);m.sweep([(x*.20,.44,.14,.052),(x*.21,.17,.22,.040),(x*.05,.20,.44,.034)],5,'bone')
    m.sweep([(-.07,.20,.45,.040),(.07,.20,.45,.040)],5,'rope');m.sweep([(-.045,.18,.50,.03),(-.05,.13,.58,.012)],4,'boneL');m.sweep([(.045,.18,.50,.03),(.05,.14,.58,.012)],4,'boneL');return m
def dvthigh():m=M();m.sweep([(0,.02,0,.070),(0,-.43,0,.052)],5,'rag');return m
def dvshin():m=M();m.sweep([(0,.02,0,.050),(0,-.38,0,.034)],5,'boneD');m.sweep([(0,-.415,-.05,.036),(0,-.425,.16,.040,.020)],4,'bone');return m
PARTS=dict(drHip=hip,drTrunk=trunk,drHead=head,drArmU=armU,drArmF=armF,drThigh=thigh,drShin=shin,drStaff=staff,drHook=hook,dvBody=dvbody,dvThigh=dvthigh,dvShin=dvshin)
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== DROVE BLOCK: GENERATED by tools/blender/drover.py. Never edit it: change the script and run it. ==== */',"const DROVE_BLOCK={pal:["+','.join("'"+c+"'" for c in PAL.values())+"],parts:{"];tot=0;tt={}
    for name,fn in PARTS.items():
        bx,n,t,b=B.pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in bx)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the DROVE BLOCK ==== */'];txt='\n'.join(out)
    k=dict(drArmU=2,drArmF=2,drThigh=2,drShin=2,dvBody=5,dvThigh=10,dvShin=10);print(tt);print('text',tot,'| all',sum(t*k.get(q,1) for q,t in tt.items()))
    if '--dry' in sys.argv:return
    s=open(ix).read();e='/* ==== end of the DROVE BLOCK ==== */'
    if e in s:a=s.index('/* ==== DROVE BLOCK:');z=s.index(e)+len(e);s=s[:a]+txt+s[z:]
    else:h='/* ==== end of the ANCHOR BLOCK ==== */';assert s.count(h)==1;s=s.replace(h,h+'\n'+txt)
    open(ix,'w').write(s)
if __name__=='__main__':main()
