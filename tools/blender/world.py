#!/usr/bin/env python3
"""THE WORLD'S PIECES, modelled in Blender (docs/blender/WORLD_AUDIT.md).

    python world.py [--index ../../index.html] [--dry]

needs bpy (pip install bpy: Blender as a module; see README.md). Every piece is made from
a seed, brought down to the game's budget, given a shade a vertex by casting rays, packed
(positions 16 bit in the piece's own box, one byte of shade, 16 bit indices) and written
between the WORLD BLOCK markers of index.html. The block is GENERATED: change this file.
Frame: metres, y up, the foot at 0, facing +z (Blender's -y).
"""
import bpy,bmesh,math,random,struct,base64,sys,os,re
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
T=math.tau
def clear():bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(me):
    o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;return o
def bake(o):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me;return o
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def decimate(o,n):
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/max(1,tris(o)));m.use_collapse_triangulate=True;return bake(o)
def rough(o,amp,sc,seed):
    for v in o.data.vertices:v.co+=noise.noise_vector(v.co*sc+Vector((seed,seed*2,0)))*amp
def weld(L,voxel):                                   # many closed solids into one skin
    bm=bmesh.new()
    for o in L:o.data.transform(o.matrix_world);bm.from_mesh(o.data)
    me=bpy.data.meshes.new('w');bm.to_mesh(me);bm.free()
    for o in L:bpy.data.objects.remove(o)
    o=obj(me);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=voxel;return bake(o)
def join(L):
    bm=bmesh.new()
    for o in L:bm.from_mesh(o.data)
    me=bpy.data.meshes.new('j');bm.to_mesh(me);bm.free()
    for o in L:bpy.data.objects.remove(o)
    return obj(me)
def cube(x,y,z,sx,sy,sz,rx=0,ry=0,rz=0):
    from mathutils import Matrix,Euler
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bm.transform(Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()@Matrix.Diagonal((sx,sy,sz,1)));me=bpy.data.meshes.new('c');bm.to_mesh(me);bm.free();return obj(me)
def slab(P,d,tilt=0):                                # an outline (x,z), d thick
    bm=bmesh.new();a=[bm.verts.new((x,-d/2,z)) for x,z in P];b=[bm.verts.new((x,d/2,z)) for x,z in P];n=len(P);bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();return obj(me)
def lathe(prof,n,x=0,y=0,sq=1,fold=0,seed=0):
    bm=bmesh.new();R=[]
    for r,z in prof:R.append([bm.verts.new((r*(1+fold*math.sin(i/n*T*5+seed)*(1 if z<1.0 else .3))*math.cos(i/n*T)+x,r*(1+fold*math.sin(i/n*T*5+seed)*(1 if z<1.0 else .3))*math.sin(i/n*T)*sq+y,z)) for i in range(n)])
    for a,b in zip(R,R[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(R[0][::-1]);bm.faces.new(R[-1]);me=bpy.data.meshes.new('l');bm.to_mesh(me);bm.free();return obj(me)
def tube(pts,r,res=0):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts):q.co=(p[0],p[1],p[2],1);q.radius=p[3] if len(p)>3 else 1
    cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;o=bpy.data.objects.new('c',cu);bpy.context.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);return obj(me)
def ball(x,y,z,r,sx=1,sy=1,sz=1):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in bm.verts:v.co=Vector((v.co.x*sx+x,v.co.y*sy+y,v.co.z*sz+z))
    me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();return obj(me)

# ---------------- wood: a skeleton with thicknesses, skinned
def skinned(V,E,rad):
    me=bpy.data.meshes.new('t');me.from_pydata(V,E,[]);o=obj(me);m=o.modifiers.new('s','SKIN');m.branch_smoothing=.4
    for i,sv in enumerate(o.data.skin_vertices[0].data):sv.radius=(rad[i],rad[i]);sv.use_root=(i==0)
    return bake(o)
def tree(seed,H,n,lean=.10,twist=.16,fork=False,snag=False):
    R=random.Random(seed);V=[];E=[];rad=[]
    def add(p,r,par=None):
        V.append(tuple(p));rad.append(r)
        if par is not None:E.append((par,len(V)-1))
        return len(V)-1
    L=Vector((R.uniform(-lean,lean),R.uniform(-lean,lean),0));prev=add((0,0,.06),.34);trunk=[prev];N=8;top=H*(.62 if snag else 1)
    for i in range(1,N+1):
        t=i/N;z=.06+t*top;k=z/H;prev=add((L.x*k*H+twist*math.sin(k*5+seed)*min(1,k*3),L.y*k*H+twist*.8*math.cos(k*4.3+seed*2)*min(1,k*3),z),(.27*max(0,1-k)**.7+.035),prev);trunk.append(prev)
    m=5 if n>300 else 4
    for k in range(m):                                # the roots, out and down
        a=k/m*T+R.uniform(-.3,.3);l=R.uniform(.5,.85);q=trunk[0]
        for d,z,r in((.45,.03,.15),(1.05,-.14,.05)):q=add((math.cos(a+d*.2)*l*d,math.sin(a+d*.2)*l*d,z),r,q)
    def limb(frm,ang,up,length,r,depth):
        q=frm;p=Vector(V[frm]);d=Vector((math.cos(ang),math.sin(ang),up)).normalized();c=4 if depth==0 else 2
        for j in range(1,c+1):
            d=(d+Vector((R.uniform(-.40,.40),R.uniform(-.40,.40),R.uniform(-.10,.34)))).normalized();p=p+d*length/c;q=add(p,max(.013,r*(1-j/c)**.8+.012),q)
            if depth<1 and j in(1,2,3) and R.random()<.8:limb(q,ang+R.choice((-1,1))*R.uniform(.5,1.2),R.uniform(.1,.9),length*.48,r*.5,1)
    a=R.uniform(0,T)
    for i in range(3,N):a+=R.uniform(1.7,2.9);limb(trunk[i],a,R.uniform(.3,.85),R.uniform(1.3,2.1)*(1.25-i/N*.7)*H/5.6,.105*(1.2-i/N),0)
    if fork:limb(trunk[4],a+2,1.7,H*.42,.17,0)
    if not snag:limb(trunk[-1],a+1.3,1.4,.8,.05,1);limb(trunk[-1],a+4,1.2,.7,.045,1)
    o=skinned(V,E,rad);rough(o,.045,1.7,seed);return decimate(o,n)
def tall(seed,H,n):                                   # the ravine's: a long clean trunk that swells at the foot and wanders a little
    R=random.Random(seed);V=[];E=[];rad=[]
    def add(p,r,par=None):
        V.append(tuple(p));rad.append(r)
        if par is not None:E.append((par,len(V)-1))
        return len(V)-1
    prev=add((0,0,-.1),.36);tr=[prev]
    for z,r in((.35,.27),(1.6,.235),(3.6,.22),(5.8,.19),(7.8,.16),(9.6,.125),(11.4,.085),(H,.03)):
        prev=add((.20*math.sin(z*.55+seed)*min(1,z/3),.18*math.cos(z*.48+seed*2)*min(1,z/3),z),r,prev);tr.append(prev)
    for k in range(4):
        a=k/4*T+R.uniform(-.4,.4);l=R.uniform(.45,.7);add((math.cos(a)*l,math.sin(a)*l,-.12),.05,tr[0])
    a=R.uniform(0,T)
    for i in(4,5,5,6,6,7,7):
        a+=R.uniform(1.6,3);l=R.uniform(1.1,2.2)*(1.3-i*.1);up=R.uniform(.35,.9);b=Vector(V[tr[i]]);d=Vector((math.cos(a),math.sin(a),up)).normalized();m=add(b+d*l*.5,.045,tr[i]);d=(d+Vector((R.uniform(-.4,.4),R.uniform(-.4,.4),.25))).normalized();add(b+d*l,.014,m)
        if R.random()<.5:add(Vector(V[m])+Vector((R.uniform(-.6,.6),R.uniform(-.6,.6),.45)),.013,m)
    o=skinned(V,E,rad);rough(o,.03,1.1,seed);return decimate(o,n)
def crown(seed,n):                                    # a mass of leaves: lobes, torn at the edge, hollow under
    R=random.Random(seed);L=[ball(0,0,0,.62,1,1,.95)]
    for i in range(9):
        a=i*2.4;z=R.uniform(-.35,.45);k=math.sqrt(max(0,1-z*z))*.62;L.append(ball(math.cos(a)*k,math.sin(a)*k,z*1.15,R.uniform(.26,.40)))
    o=weld(L,.09);o=decimate(o,n)
    for v in o.data.vertices:
        d=v.co.normalized();v.co+=d*R.uniform(-.12,.20)
        if v.co.z<-.25:v.co.z=-.25+(v.co.z+.25)*.4
    return o

# ---------------- stone
def headstone(kind):
    if kind==0:P=[(-.33,-.25),(.33,-.25),(.34,.70)]+[(.34*math.cos(t),.72+.36*math.sin(t)) for t in[i/8*math.pi for i in range(1,8)]]+[(-.34,.70)]
    elif kind==1:P=[(-.35,-.25),(.35,-.25),(.35,.74),(.24,.76),(.22,.86),(.12,.98),(0,1.10),(-.12,.98),(-.22,.86),(-.24,.76),(-.35,.74)]
    else:P=[(-.36,-.25),(.36,-.25),(.36,.58),(.20,.66),(.10,.52),(-.08,.74),(-.22,.80),(-.36,.92)]
    L=[slab(P,.15),cube(0,0,.03,.86,.32,.16)]
    if kind==2:L.append(cube(.42,-.38,.05,.42,.15,.34,1.35,.2,.5))      # what came off it, lying by
    o=weld(L,.030);rough(o,.022,6,3+kind);rough(o,.010,16,kind);return decimate(o,120 if kind<2 else 150)
def cross(ring):
    L=[cube(0,0,.06,.62,.42,.22),cube(0,0,.20,.44,.30,.14),cube(0,0,.72,.17,.14,1.10),cube(0,0,.98 if ring else .92,.78 if ring else .62,.13,.15)]
    if ring:
        bpy.ops.mesh.primitive_torus_add(major_radius=.235,minor_radius=.036,major_segments=20,minor_segments=6,location=(0,0,.98),rotation=(math.pi/2,0,0));t=bpy.context.object;bpy.context.view_layer.update();L.append(t)
    o=weld(L,.018);rough(o,.012,5,3+ring);rough(o,.007,14,8)
    for v in o.data.vertices:
        if ring and v.co.x>.30 and v.co.z>.93:v.co.x-=(v.co.x-.30)*.7
        if not ring and v.co.x<-.2 and v.co.z>.8:v.co.z-=.05*(-.2-v.co.x)/.1
        v.co.x+=(.04 if ring else -.03)*v.co.z
    return decimate(o,340 if ring else 160)
def ledger():                                         # a slab over the grave, cracked across and sunk at one end
    a=slab([(-.42,-.02),(.42,-.02),(.42,.12),(-.42,.12)],.86);b=slab([(-.42,-.02),(.42,-.02),(.42,.12),(-.42,.12)],.74)
    from mathutils import Matrix
    a.data.transform(Matrix.Translation((0,.40,.03))@Matrix.Rotation(.035,4,'X'));b.data.transform(Matrix.Translation((.03,-.44,.02))@Matrix.Rotation(-.05,4,'X')@Matrix.Rotation(.05,4,'Z'))
    o=weld([a,b],.032);rough(o,.018,5,2);rough(o,.008,16,5);return decimate(o,110)
def mourner():                                        # a veiled figure bowed over its hands
    L=[cube(0,0,.08,.66,.56,.24),cube(0,0,.25,.54,.46,.12),
       lathe([(.25,.28),(.235,.42),(.19,.70),(.165,.90),(.185,1.06),(.165,1.18),(.09,1.26)],20,0,.01,.82,.07,1),
       ball(0,-.055,1.33,.125,.92,1.05,1.12),lathe([(.13,1.12),(.155,1.24),(.150,1.36),(.10,1.46),(.03,1.50)],16,0,.005,1.05,.03,2),
       tube([(-.17,.0,1.12),(-.205,-.10,.94),(-.05,-.20,.98)],.052,2),tube([(.17,.0,1.12),(.205,-.10,.94),(.05,-.20,.98)],.052,2),cube(0,-.215,1.03,.07,.05,.18,.25)]
    o=weld(L,.022)
    for v in o.data.vertices:                         # the face is a hollow under the veil, and the head hangs
        p=Vector((v.co.x*1.25,v.co.y+.19,(v.co.z-1.31)*.95));d=p.length
        if d<.10:v.co.y+=.075*(1-d/.10)
        if v.co.z>1.15:v.co.y-=(v.co.z-1.15)*.22
    rough(o,.010,9,4);return decimate(o,380)
# ---------------- iron: the lamp's middle is at (.42, 2.40), where the game hangs its light
def lantern():
    X=.42;P=[lathe([(.17,-.12),(.17,.06),(.115,.10),(.10,.20),(.055,.26),(.050,.66),(.076,.70),(.076,.76),(.045,.80),(.034,2.86),(.055,2.90),(.055,2.95),(.028,2.99),(.012,3.16)],6)]
    P.append(tube([(0,0,2.80),(.05,0,2.93),(.16,0,3.04),(.29,0,3.05),(.40,0,2.97),(.44,0,2.87),(X,0,2.80)],.019))
    P.append(tube([(.02,0,2.44),(.13,0,2.55),(.19,0,2.74),(.18,0,2.92),(.13,0,2.94)],.014))
    P.append(tube([(X,0,2.83),(X,0,2.70)],.009))
    P.append(lathe([(.014,2.74),(.05,2.69),(.150,2.60),(.156,2.57),(.115,2.565)],6,X));P.append(lathe([(.03,2.17),(.105,2.195),(.125,2.225),(.105,2.245)],6,X))
    for i in range(6):
        t=(i+.5)/6*T;P.append(tube([(X+.104*math.cos(t),.104*math.sin(t),2.23),(X+.120*math.cos(t),.120*math.sin(t),2.58)],.0085))
    o=join(P);return decimate(o,330)

PIECES=[('tree0',lambda:tree(3,5.6,350),1),('tree1',lambda:tree(11,5.2,350,.12,.24),1),('tree2',lambda:tree(23,5.8,350,.06,.12,True),1),('tree3',lambda:tree(8,5.4,230,.10,.14,False,True),1),
  ('tall0',lambda:tall(2,13.4,180),1),('tall1',lambda:tall(5,13.0,180),1),('tall2',lambda:tall(9,13.6,180),1),
  ('crown0',lambda:crown(1,64),1),('crown1',lambda:crown(4,64),1),
  ('stone0',lambda:headstone(0),.5),('stone1',lambda:headstone(1),.5),('stone2',lambda:headstone(2),.5),('ring',lambda:cross(1),.5),('cross',lambda:cross(0),.5),('ledger',ledger,.4),('mourner',mourner,.4),('lantern',lantern,.3)]
def pack(o,reach,cap=.68):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=bm.edges);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();bm.verts.ensure_lookup_table();bm.verts.index_update()
    bvh=BVHTree.FromBMesh(bm);R=random.Random(1);P=[];A=[]
    for v in bm.verts:
        h=0;K=96;n=v.normal
        for _ in range(K):
            d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();d=d if d.dot(n)>=0 else -d;q=bvh.ray_cast(v.co+n*.005,d,reach)
            if q[0] is not None:h+=1-q[3]/reach*.7
            elif d.z<-.05 and v.co.z<reach:h+=.7*(1-max(0,v.co.z)/reach)      # the ground is under it
        P.append((v.co.x,v.co.z,-v.co.y));A.append(min(cap,1.1*h/K))
    lo=[min(p[a] for p in P) for a in range(3)];sz=[max(1e-4,max(p[a] for p in P)-lo[a]) for a in range(3)]
    b=b''.join(struct.pack('<3H',*[round((p[a]-lo[a])/sz[a]*65535) for a in range(3)]) for p in P)+bytes(round(a*255) for a in A)
    I=[l.vert.index for f in bm.faces for l in f.loops];b+=struct.pack('<%dH'%len(I),*I);t=len(bm.faces);bm.free();return lo+sz,len(P),t,b
def main():
    ix=sys.argv[sys.argv.index('--index')+1] if '--index' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html')
    out=['/* ==== WORLD BLOCK: GENERATED by tools/blender/world.py. Never edit it: change the script and run it. ==== */','const WORLD_BLOCK={'];tot=0
    for name,fn,reach in PIECES:
        clear();box,n,t,b=pack(fn(),reach,.30 if name[:5]=='crown' else .68);d=base64.b64encode(b).decode();tot+=len(d);L=[d[i:i+3000] for i in range(0,len(d),3000)]
        out.append(f"  {name}:{{b:[{','.join('%.4g'%x for x in box)}],n:{n},t:{t},d:"+'\n    +'.join("'"+x+"'" for x in L)+'},');print(f'{name:9} tris {t:4} verts {n:4} text {len(d)}')
    out+=['};','/* ==== end of the WORLD BLOCK ==== */'];txt='\n'.join(out);print('all of it',tot)
    if '--dry' in sys.argv:return
    s=open(ix).read();a=s.index('/* ==== WORLD BLOCK:');e='/* ==== end of the WORLD BLOCK ==== */';z=s.index(e)+len(e);open(ix,'w').write(s[:a]+txt+s[z:])
if __name__=='__main__':main()
