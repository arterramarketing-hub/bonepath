#!/usr/bin/env python3
"""THE PLOUGHMAN, modelled in Blender: a dead giant under a yoke cut for two oxen, and the plough he drags.

    python plough.py [--index ../../index.html] [--dry]

A part is a rigid piece, y up, facing +z, in metres; the mesh class, the shade and the packing are bones.py's,
the colours are its own (`PAL`, hung on the end of the host's by the game). `PLOUGH_BLOCK` is GENERATED. The frames:
  plHip             the hip: smock, belt, and the seed bag at his left side
  plTrunk           the hip again, standing UPRIGHT: the game bends it into the pull (0, 1.70, -.07) is where the yoke lies,
                    (0, 1.83, .22) the root of the neck, (.60, 1.52, .0) the shoulder
  plThigh, plShin   hip to knee (TH), knee to sole (SH), hanging down -y
  plNeck            along +z, one metre long: the game stretches it from the trunk to the skull
  plSkull, plBlind  the middle of the skull; the blinkers and their bridle, which come off with the yoke
  plYoke            half of the beam, from its middle out along +x, with an empty bow and half of his own. '-' is the other half
  plArmU, plArmF    shoulder to elbow (UA), elbow to fist (FA), along +z
  plPlough          the foot of the share, on the ground; the beam runs out to +z and ends at (0, 1.40, 3.48)
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bones as B
from bones import M,V
from mathutils import Matrix
B.HI=True;T=math.tau
PAL=dict(bone='#857960',boneL='#a89b7d',boneD='#5d523f',ink='#0b0908',tooth='#a89b7d',sinew='#40261f',smock='#59503f',smockD='#3b352b',hide='#6a5647',hideD='#483a30',leather='#35261b',cloth='#6f6753',rust='#5a3f2d',iron='#4c4d50',ironD='#2b2c2f',wood='#5b452e',woodD='#39291c',woodL='#76603f')
B.PAL.clear();B.PAL.update(PAL);B.KEYS[:]=list(PAL)
TH,SH,UA,FA,TILT,KP=1.0,1.0,.92,.90,.80,1.42
def put(m,o,X):o=o.move(lambda p:X@p);return m.join(o)
def skirt(m,a,b,l,o,seed):
    R=random.Random(seed);n=4;vs=[]
    for i in range(n+1):
        u=i/n;p=a.lerp(b,u);c=(a+b)/2;f=.03*(1 if i&1 else -1);vs+=[p,c+(p-c)*1.15+o*(.10+f)+V((0,-l*.5,0)),c+(p-c)*1.25+o*(.14+f)+V((0,-l*R.uniform(.60,1.1),0))]
    fs=[[i*3+k,i*3+k+1,i*3+k+4,i*3+k+3] for i in range(n) for k in range(2)];N=len(fs);m.add(vs,fs+[f[::-1] for f in fs],lambda k,f:'smock' if ((k%N)//2)%2 else 'smockD')
def hip():
    m=M()
    for k,(a,b,o,l) in enumerate((((-.36,0,-.24),(.36,0,-.24),(0,0,-1),.95),((.40,0,-.22),(.42,0,.18),(1,0,0),.72),((-.42,0,.18),(-.40,0,-.22),(-1,0,0),.80),((.34,0,.26),(-.34,0,.26),(0,0,.6),.62))):skirt(m,V(a),V(b),l,V(o),k+3)
    m.sweep([(0,-.12,0,.42,.34),(0,.02,0,.49,.41),(0,.12,.03,.47,.40)],9,'leather',up=(1,0,0));m.sweep([(-.08,.02,.40,.06),(.08,.02,.40,.06)],4,'iron')
    b=V((.62,-.06,.20));m.sweep([(b.x,b.y+.30,b.z,.15),(b.x+.02,b.y+.10,b.z,.25),(b.x+.02,b.y-.22,b.z,.27),(b.x,b.y-.40,b.z,.13)],7,'cloth');m.sweep([(b.x,b.y+.28,b.z,.155),(b.x,b.y+.33,b.z,.12)],7,'ink')
    R=random.Random(4)
    for i in range(5):m.sweep([(b.x+R.uniform(-.09,.09),b.y+.30,b.z+R.uniform(-.09,.09),.030),(b.x+R.uniform(-.10,.10),b.y+.40,b.z+R.uniform(-.1,.1),.008)],3,'boneL')
    return m
def trunk():                                              # a hide over ribs, and the smock rotted open down the spine
    m=M();c=lambda k,f:'smock' if (k%9)%3 else 'smockD'
    m.sweep([(0,-.06,0,.44,.35),(0,.44,.03,.44,.36),(0,1.00,.06,.60,.42),(0,1.45,.0,.76,.42),(0,1.72,.06,.46,.34)],9,c,up=(1,0,0))
    for i in range(7):y=.10+i*.25;m.sweep([(0,y-.10,-.30-.05*math.sin(i*.5),.10),(0,y+.02,-.53-.09*math.sin(i*.5),.012)],4,'boneL')
    for sd in(1,-1):
        for i in range(5):y=.62+i*.17;w=.52+.05*i;m.sweep([(sd*.20,y+.16,-.36,.045),(sd*w,y+.06,-.16,.050),(sd*(w-.02),y-.06,.16,.045),(sd*.30,y-.18,.42,.028)],4,'bone' if i%2 else 'boneL')
        m.sweep([(sd*.30,1.60,.10,.20),(sd*.62,1.56,.02,.25),(sd*.70,1.44,.0,.20)],7,'hide')
    m.sweep([(.52,-.02,.30,.040),(.30,.80,.46,.036),(-.30,1.52,.40,.036),(-.42,1.62,-.10,.036),(.10,.95,-.44,.036),(.52,.05,-.10,.036)],4,'leather')
    return m
def thigh():m=M();m.sweep([(0,.05,0,.27),(0,-TH*.45,.03,.215),(0,-TH,0,.165)],7,'hide');return m
def shin():
    m=M();m.sweep([(0,.02,0,.172),(0,-SH*.32,-.045,.160),(0,-SH+.17,0,.092)],7,'hideD');f=-SH
    m.sweep([(0,f+.13,-.17,.10),(0,f+.10,.12,.135,.085),(.0,f+.05,.44,.12,.045)],6,'hide');m.sweep([(0,f+.42,-.02,.150),(0,f+.16,.0,.125)],7,'smockD')
    for i in range(3):m.sweep([(-.07+i*.07,f+.06,.40,.035),(-.075+i*.075,f+.03,.55,.012)],4,'boneL')
    return m
def neck():
    m=M();m.sweep([(0,0,-.12,.26),(0,.03,.35,.17),(0,0,.80,.125),(0,0,1.0,.12)],7,'hideD',up=(0,1,0))
    for i in range(4):m.sweep([(0,.12-.02*i,.10+.24*i,.06),(0,.30-.045*i,.02+.24*i,.01)],4,'boneL')
    return m
SK=Matrix.Scale(2.45,4)@Matrix.Translation((0,-.20,-.02))
def skull():
    m=M();put(m,B.skull(320,True),SK);put(m,B.jaw(True),SK@Matrix.Translation((0,.10,.03))@Matrix.Rotation(.34,4,'X'));return m
def blind():
    m=M()
    for x in(1,-1):
        P=[(x*.098,.300,.030),(x*.112,.170,.030),(x*.165,.165,.190),(x*.170,.300,.190)];m.plate(P if x<0 else P[::-1],.012,'leather',dish=0);m.sweep([(x*.100,.30,.0,.010),(x*.106,.16,.02,.010),(x*.075,.10,.10,.010)],4,'ironD')
    m.sweep([(-.108,.305,.02,.013),(-.06,.335,.075,.013),(.06,.335,.075,.013),(.108,.305,.02,.013)],4,'leather');m.sweep([(-.10,.105,.085,.014),(.10,.105,.085,.014)],5,'rust');return m.move(lambda p:SK@p)
def yoke():
    m=M();P=[(0,-.01,.02,.185),(.50,.05,0,.175),(1.05,.20,0,.165),(1.55,.17,0,.150),(1.95,.02,-.05,.105)]
    m.sweep(P,8,lambda k,f:'wood' if (k//8+k)%3 else 'woodD',up=(0,1,0));R=[]
    for i in range(9):a=(i/8-.5)*2;R.append((1.15+.36*math.sin(a*1.57),.12-1.12*math.cos(a*1.57)**.8 if abs(a)<1 else .42,.06,.055))
    m.sweep(R,5,'woodL',up=(0,0,1));R=[]
    for i in range(4,9):a=(i/8-.5)*2;R.append((.44*math.sin(a*1.57),-.02-1.02*math.cos(a*1.57)**.8 if abs(a)<1 else .30,.30-.10*math.cos(a*1.57),.055))
    m.sweep(R,5,'woodL',up=(0,0,1));m.sweep([(1.72,.27,0,.03),(1.72,-.17,0,.03)],4,'rust');m.sweep([(1.69,.02,0,.20),(1.79,.02,0,.20)],7,'ironD',up=(0,1,0))
    m.sweep([(.84,.10,0,.225),(.96,.13,0,.225)],8,'leather',up=(0,1,0));return m
def armU():m=M();m.sweep([(0,0,-.06,.25),(0,.02,UA*.5,.185),(0,0,UA,.140)],7,'hide');return m
def armF():
    m=M();m.sweep([(0,0,-.02,.148),(0,-.01,FA*.4,.135),(0,0,FA*.86,.090)],7,'hideD');m.sweep([(0,0,FA*.66,.125),(0,0,FA*.80,.115)],7,'leather')
    m.sweep([(0,0,FA*.84,.10,.09),(0,.02,FA*1.0,.15,.10),(0,.0,FA*1.10,.13,.09)],6,'boneD')
    for i in range(4):x=-.12+i*.08;m.sweep([(x,.07,FA*1.04,.045),(x,.06,FA*1.24,.042),(x,-.08,FA*1.27,.038),(x,-.15,FA*1.12,.022)],4,'bone' if i%2 else 'boneL')
    m.sweep([(.12,-.02,FA*.98,.045),(.13,-.14,FA*1.10,.036),(.05,-.18,FA*1.16,.02)],4,'bone');return m
def plough():                                             # a heavy wheel-less plough: beam, coulter, share, mouldboard, and two stilts with nobody at them
    m=M();m.sweep([(0,.95,2.45,.10),(0,1.00,1.4,.135),(0,.92,.2,.150),(0,.62,-.75,.130)],7,lambda k,f:'wood' if (k//7+k)%3 else 'woodD',up=(0,1,0))
    m.sweep([(0,.78,-.55,.12),(0,.10,.30,.13)],5,'woodD');m.sweep([(-.13,1.0,2.40,.05),(.13,1.0,2.40,.05)],5,'rust')
    for z in(1.0,1.75):m.sweep([(0,.98,z,.165),(0,.98,z+.12,.165)],7,'ironD',up=(0,1,0))
    m.sweep([(0,1.34,1.02,.045,.075),(0,.55,1.20,.035,.085),(0,-.12,1.45,.010,.060)],4,'iron',up=(1,0,0))
    m.add([(0,-.10,1.35),(-.42,-.02,.05),(.10,-.02,.05),(0,.40,.35)],[[0,1,2],[0,2,3],[0,3,1],[1,3,2]],lambda k,f:'iron' if k!=1 else 'ironD');G=[]
    for i in range(6):u=i/5;G+=[(-.04-.62*u**1.3,.02+.10*u,.75-1.55*u),(-.10-.80*u**1.5,.45+.16*u,.62-1.60*u),(-.12-.62*u**2,.82+.14*u,.50-1.50*u)]
    fs=[[i*3+k,(i+1)*3+k,(i+1)*3+k+1,i*3+k+1] for i in range(5) for k in range(2)];N=len(fs);m.add(G,fs+[f[::-1] for f in fs],lambda k,f:'rust' if (k%N) in(3,8) else 'iron')
    for x in(.34,-.40):m.sweep([(x*.15,.50,-.45,.075),(x*.8,1.10,-1.15,.070),(x*1.5,1.86,-1.75,.060),(x*1.7,1.98,-2.10,.050)],5,'woodL')
    m.sweep([(-.34,1.16,-1.20,.045),(.30,1.16,-1.20,.045)],5,'woodD')
    for i in range(3):a=-.6+i*.55;m.sweep([(-.75-.05*i,.10,-.9-.4*i,.03),(-.95+.1*a,.42-.05*i,-1.1-.45*i,.035),(-.80+.15*a,.60,-1.0-.42*i,.012)],4,'bone')
    return m.move(lambda p:p*KP)
PARTS=dict(plHip=hip,plTrunk=trunk,plThigh=thigh,plShin=shin,plNeck=neck,plSkull=skull,plBlind=blind,plYoke=yoke,plArmU=armU,plArmF=armF,plPlough=plough)
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== PLOUGH BLOCK: GENERATED by tools/blender/plough.py. Never edit it: change the script and run it. ==== */',"const PLOUGH_BLOCK={pal:["+','.join("'"+c+"'" for c in PAL.values())+"],parts:{"];tot=0;tt={}
    for name,fn in PARTS.items():
        bx,n,t,b=B.pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in bx)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the PLOUGH BLOCK ==== */'];txt='\n'.join(out)
    two={'plThigh','plShin','plYoke','plArmU','plArmF'};print(tt);print('text',tot,'| all',sum(t*(2 if k in two else 1) for k,t in tt.items()))
    if '--dry' in sys.argv:return
    s=open(ix).read();e='/* ==== end of the PLOUGH BLOCK ==== */'
    if e in s:a=s.index('/* ==== PLOUGH BLOCK:');z=s.index(e)+len(e);s=s[:a]+txt+s[z:]
    else:h='/* ==== end of the BURIAL BLOCK ==== */';assert s.count(h)==1;s=s.replace(h,h+'\n'+txt)
    open(ix,'w').write(s)
if __name__=='__main__':main()
