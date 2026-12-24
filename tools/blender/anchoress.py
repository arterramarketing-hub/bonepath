#!/usr/bin/env python3
"""THE ANCHORESS, modelled in Blender: a long thin woman who was walled up, and the cell she wears.

    python anchoress.py [--index ../../index.html] [--dry]

A part is a rigid piece, y up, facing +z, in metres; the mesh class, the shade and the packing are bones.py's,
the colours are its own (`PAL`, hung on the end of the host's by the game). `ANCHOR_BLOCK` is GENERATED. The frames:
  anHip             the hip: what is left of a habit
  anTrunk           the hip again, standing UPRIGHT (the game lays it down): shoulders at (.36, 1.42, 0), the neck's root at (0, 1.56, .05)
  anNeck            along +z, one metre long: stretched from the trunk to the skull
  anSkull           the middle of the skull, in a torn veil, and her hair
  anArmU, anArmF    shoulder to elbow (UA), elbow to wrist (FA), along +z
  anHand            the wrist, the fingers out along +z, palm down
  anThigh, anShin   hip to knee (TH), knee to sole (SH), hanging down -y
  anFloor, anRoof   the slab the cell stands on (its top is y 0), and its roof (its eaves are y 0)
  anBlock           one stone, a metre each way about its middle: the sixteen of the wall are this, stretched, in one mesh
  anBar             a bar out of the window's grille, from its foot out along +z
"""
import sys,os,math,random,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bones as B
from bones import M,V
from mathutils import Matrix
B.HI=True;T=math.tau
PAL=dict(bone='#9a8f7c',boneL='#bcb09a',boneD='#6b6152',ink='#0a0808',tooth='#bcb09a',sinew='#4a2c26',skin='#a89c8a',skinD='#7d7263',habit='#3a3634',habitD='#262322',veil='#8d8778',veilD='#676253',hair='#1c1512',stone='#63655f',stoneL='#7b7d73',stoneD='#3f423e',moss='#46543a',iron='#3c3d40',rust='#5a3f2d',wood='#4a3827',slate='#3c4145',slateD='#2c3033',wax='#c9b98a')
B.PAL.clear();B.PAL.update(PAL);B.KEYS[:]=list(PAL)
TH,SH,UA,FA=1.02,1.06,.98,1.04
def box(m,c,d,col,rot=None):
    c=V(c);R=rot or Matrix.Identity(3);vs=[c+R@V((a*d[0]/2,b*d[1]/2,e*d[2]/2)) for a in(-1,1) for b in(-1,1) for e in(-1,1)]
    return m.add(vs,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],col)
def put(m,o,X):return m.join(o.move(lambda p:X@p))
def skirt(m,a,b,l,o,seed,n=5):
    R=random.Random(seed);a,b,o=V(a),V(b),V(o);vs=[];c=(a+b)/2
    for i in range(n+1):
        p=a.lerp(b,i/n);f=.03*(1 if i&1 else -1);vs+=[p,c+(p-c)*1.1+o*(.05+f)+V((0,-l*.5,0)),c+(p-c)*1.2+o*(.09+f)+V((0,-l*R.uniform(.45,1.12),0))]
    fs=[[i*3+k,i*3+k+1,i*3+k+4,i*3+k+3] for i in range(n) for k in range(2)];N=len(fs);m.add(vs,fs+[f[::-1] for f in fs],lambda k,f:'habit' if ((k%N)//2)%2 else 'habitD')
def hip():
    m=M()
    for k,(a,b,o,l) in enumerate((((-.22,0,-.15),(.22,0,-.15),(0,0,-1),.95),((.24,0,-.14),(.25,0,.12),(1,0,0),.78),((-.25,0,.12),(-.24,0,-.14),(-1,0,0),.88),((.20,0,.16),(-.20,0,.16),(0,0,1),.70))):skirt(m,a,b,l,o,k+11)
    m.sweep([(0,-.10,0,.21,.17),(0,.04,0,.25,.20),(0,.14,.01,.22,.18)],9,'habitD',up=(1,0,0));m.sweep([(0,.06,0,.262,.212),(0,.10,0,.262,.212)],9,'wood',up=(1,0,0))
    m.sweep([(.16,.08,.20,.020),(.20,-.20,.25,.018),(.18,-.52,.24,.022)],4,'wood');box(m,(.18,-.62,.245),(.05,.22,.04),'wood');box(m,(.18,-.58,.245),(.15,.05,.04),'wood')      # her beads, and the cross on the end of them
    return m
def trunk():                                              # a habit gone at the back, and every bone of her showing through it
    m=M();c=lambda k,f:'habit' if (k%9)%3 else 'habitD'
    m.sweep([(0,-.04,0,.21,.17),(0,.40,.01,.18,.14),(0,.86,.03,.26,.18),(0,1.24,.02,.31,.20),(0,1.46,.02,.24,.16),(0,1.58,.04,.13,.12)],9,c,up=(1,0,0))
    for i in range(10):y=.02+i*.155;m.sweep([(0,y-.05,-.15-.05*math.sin(i*.35),.045),(0,y+.03,-.255-.06*math.sin(i*.35),.010)],4,'boneL')
    for sd in(1,-1):
        for i in range(6):y=.70+i*.115;w=.235+.018*i;m.sweep([(sd*.06,y+.07,-.215,.022),(sd*w,y+.02,-.09,.026),(sd*(w+.005),y-.05,.08,.024),(sd*.12,y-.12,.215,.016)],4,'bone' if i%2 else 'boneL')
        m.sweep([(sd*.05,1.46,.17,.030),(sd*.22,1.50,.10,.028),(sd*.37,1.45,.0,.045)],5,'boneL')
        P=[(sd*.34,1.46,-.06),(sd*.14,1.44,-.20),(sd*.10,1.20,-.235),(sd*.20,1.10,-.21),(sd*.30,1.30,-.13)];m.plate(P if sd<0 else P[::-1],.025,'bone',dish=.010)
        m.sweep([(sd*.30,.10,-.18,.030),(sd*.36,.80,-.26,.030),(sd*.32,1.40,-.24,.030)],4,'rust')       # the irons the slab was hung on
    return m
def neck():
    m=M();m.sweep([(0,0,-.06,.105),(0,.0,.30,.070),(0,0,.75,.062),(0,0,1.0,.070)],7,'skinD',up=(0,1,0))
    for i in range(5):m.sweep([(0,.05,.06+.19*i,.030),(0,.115,.02+.19*i,.006)],4,'boneL')
    for sd in(1,-1):m.sweep([(sd*.05,-.04,0,.022),(sd*.035,-.05,1.0,.018)],4,'sinew')
    return m
SK=Matrix.Scale(1.95,4)@Matrix.Translation((0,-.20,-.02))
def skull():
    m=M();put(m,B.skull(300),SK);put(m,B.jaw(),SK@Matrix.Translation((0,.085,.035))@Matrix.Rotation(.52,4,'X'))      # it hangs: she has not stopped
    m.lathe([(.300,-.16),(.285,.02),(.262,.20),(.200,.335),(.0,.395)],11,lambda k,f:'veil' if (k%11)%3 else 'veilD',a0=48,a1=312,two=True,wob=.03,z=-.03,seed=3)
    R=random.Random(5)
    for i in range(8):
        t=math.radians(70+i*220/7);x,z=.285*math.sin(t),-.03+.285*math.cos(t);l=R.uniform(.35,.85);m.rag(((x-.06*math.cos(t),-.12,z+.06*math.sin(t)),(x+.06*math.cos(t),-.12,z-.06*math.sin(t))),l,2,'veilD','veil',i+20,.8,(math.sin(t),0,math.cos(t)))
    for i in range(9):                                    # her hair, that nobody cut
        t=math.radians(-62+i*15.5);x,z=.215*math.sin(t),.02+.20*math.cos(t);l=R.uniform(.55,1.25);w=.030
        if abs(i-4)<2:continue
        m.add([(x-w,.12,z),(x+w,.12,z),(x*1.10+w*.8,-l*.5,z*1.12),(x*1.10-w*.8,-l*.5,z*1.12),(x*1.15,-l,z*1.05)],[[0,1,2,3],[3,2,4],[3,2,1,0],[4,2,3]],'hair')
    return m
def armU():m=M();m.sweep([(0,0,-.05,.085),(0,.012,UA*.35,.062),(0,.0,UA*.7,.050),(0,0,UA,.068)],6,'skin');m.rag(((-.075,.0,.0),(.075,.0,.38)),.42,3,'habit','habitD',4,1.1,(0,-1,.2));return m
def armF():m=M();m.sweep([(0,0,-.02,.068),(0,-.005,FA*.3,.054),(0,0,FA*.8,.038),(0,0,FA,.046)],6,'skin');m.sweep([(0,-.03,.06,.022),(0,-.035,FA*.7,.014)],3,'sinew');return m
def hand():                                               # as long as her forearm was
    m=M();m.sweep([(0,0,-.03,.046,.036),(0,.015,.12,.085,.034),(0,.0,.25,.105,.030)],6,'skin',up=(1,0,0))
    for i in range(4):
        x=-.078+i*.052;L=(.86,1.0,.96,.78)[i];sp=(x*1.9);m.sweep([(x,.0,.23,.022),(x+sp*.35,.065,.23+.17*L,.021),(x+sp*.7,.02,.23+.33*L,.017),(x+sp*.85,-.045,.23+.43*L,.006)],4,'skin' if i%2 else 'boneL')
    m.sweep([(.075,-.005,.08,.022),(.17,.01,.20,.020),(.20,-.045,.31,.006)],4,'skin');return m
def thigh():m=M();m.sweep([(0,.04,0,.115),(0,-TH*.4,.02,.078),(0,-TH*.8,.01,.058),(0,-TH,0,.078)],6,'skin');return m
def shin():
    m=M();f=-SH;m.sweep([(0,.02,0,.078),(0,-SH*.3,-.03,.066),(0,f+.14,0,.042)],6,'skin');m.sweep([(0,f+.09,-.09,.050),(0,f+.075,.05,.055,.045),(0,f+.03,.27,.070,.022)],5,'skinD')
    for i in range(4):m.sweep([(-.05+i*.033,f+.035,.25,.017),(-.055+i*.037,f+.015,.35,.006)],3,'boneL')
    return m
def floor():                                              # the slab: it came up with the cell when she stood
    m=M();R=random.Random(8);n=14;vs=[]
    for y,s in((0,1),(-.20,.96)):
        for i in range(n):
            t=(i+.5)/n*T;c,k=math.cos(t),math.sin(t);q=1/max(abs(c),abs(k));vs.append((c*q*1.42*s*R.uniform(.95,1.03),y,k*q*1.46*s*R.uniform(.95,1.03)))
    m.add(vs,[list(range(n))[::-1],[n+i for i in range(n)]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],lambda k,f:'stoneD' if k!=0 else 'stone')
    for x in(.45,-.45):box(m,(x,-.27,0),(.14,.14,2.5),'wood')
    for z in(.9,-.9):box(m,(0,-.33,z),(1.5,.06,.10),'rust')
    for i in range(7):t=i*.9+.3;m.rag(((1.25*math.sin(t)-.12,-.12,1.30*math.cos(t)),(1.25*math.sin(t)+.12,-.12,1.30*math.cos(t))),R.uniform(.25,.6),2,'moss','stoneD',i,.7,(math.sin(t),0,math.cos(t)))
    m.sweep([(-.72,.0,.72,.07),(-.72,.16,.72,.06)],6,'wax');return m                                 # the stump of her light
def roof():                                               # a saddle of stone slates, one corner gone, and a cross on the end of it
    m=M();R=random.Random(6);H=.86;W=1.52;L=1.62
    for sd in(1,-1):
        for r in range(4):
            for i in range(6):
                if sd>0 and r<2 and i>3:continue
                u0,u1=r/4,(r+1)/4+.05;z0=-L+i*2*L/6;z1=z0+2*L/6-.03;j=R.uniform(-.02,.03);y=lambda u:H*u+.02
                a=[(sd*W*(1-u0),y(u0)+.05+j,z0),(sd*W*(1-u0),y(u0)+.05+j,z1),(sd*W*(1-u1),y(u1)+.03,z1),(sd*W*(1-u1),y(u1)+.03,z0)];o=[(p[0]*.985,p[1]-.06,p[2]) for p in a];q=[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[3,7,4,0]]
                m.add(a+o,q if sd>0 else [f[::-1] for f in q],lambda k,f,c=('slate' if (i+r)%3 else 'slateD'):c)
    for z in(L-.12,-L+.12):m.add([(-W*.92,0,z),(W*.92,0,z),(0,H*.94,z),(-W*.92,0,z-.22*(1 if z>0 else -1)),(W*.92,0,z-.22*(1 if z>0 else -1)),(0,H*.94,z-.22*(1 if z>0 else -1))],[[0,1,2],[5,4,3]] if z>0 else [[2,1,0],[3,4,5]],'stone')
    m.sweep([(0,H+.03,-L,.07),(0,H+.03,L,.07)],4,'slateD',a=T/8);box(m,(0,H+.38,L-.14),(.13,.70,.13),'stoneL');box(m,(0,H+.48,L-.14),(.44,.12,.12),'stoneL');return m
def block():
    m=M();R=random.Random(3);n=3;vs=[];idx={}
    def at(i,j,k):
        if (i,j,k) not in idx:
            e=sum(q in(0,n-1) for q in(i,j,k));s=1-(.045 if e==3 else .018 if e==2 else 0);idx[i,j,k]=len(vs);vs.append(((i/(n-1)-.5)*s+R.uniform(-.016,.016),(j/(n-1)-.5)*s+R.uniform(-.016,.016),(k/(n-1)-.5)*s+R.uniform(-.03,.03)*(e<2)))
        return idx[i,j,k]
    f=[]
    for a in range(n-1):
        for b in range(n-1):
            for s in(0,n-1):
                q=[(a,b),(a+1,b),(a+1,b+1),(a,b+1)];q=q if s else q[::-1];f.append([at(x,y,s) for x,y in q]);f.append([at(s,x,y) for x,y in q]);f.append([at(y,s,x) for x,y in q])
    m.add(vs,f,lambda k,g:'stoneD' if k in(5,14) else 'stone');return m
def bar():m=M();m.sweep([(0,0,-.4,.040),(0,0,1.4,.036),(0,0,2.35,.034),(0,0,2.62,.004)],6,lambda k,f:'iron' if (k//6)%2 else 'rust',up=(0,1,0));return m
PARTS=dict(anHip=hip,anTrunk=trunk,anNeck=neck,anSkull=skull,anArmU=armU,anArmF=armF,anHand=hand,anThigh=thigh,anShin=shin,anFloor=floor,anRoof=roof,anBlock=block,anBar=bar)
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== ANCHOR BLOCK: GENERATED by tools/blender/anchoress.py. Never edit it: change the script and run it. ==== */',"const ANCHOR_BLOCK={pal:["+','.join("'"+c+"'" for c in PAL.values())+"],parts:{"];tot=0;tt={}
    for name,fn in PARTS.items():
        bx,n,t,b=B.pack(fn(),name);d=base64.b64encode(b).decode();tot+=len(d);tt[name]=t;L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in bx)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},')
    out+=['}};','/* ==== end of the ANCHOR BLOCK ==== */'];txt='\n'.join(out)
    two=dict(anThigh=2,anShin=2,anArmU=2,anArmF=2,anHand=2,anBlock=16);print(tt);print('text',tot,'| all',sum(t*two.get(k,1) for k,t in tt.items()))
    if '--dry' in sys.argv:return
    s=open(ix).read();e='/* ==== end of the ANCHOR BLOCK ==== */'
    if e in s:a=s.index('/* ==== ANCHOR BLOCK:');z=s.index(e)+len(e);s=s[:a]+txt+s[z:]
    else:h='/* ==== end of the PLOUGH BLOCK ==== */';assert s.count(h)==1;s=s.replace(h,h+'\n'+txt)
    open(ix,'w').write(s)
if __name__=='__main__':main()
