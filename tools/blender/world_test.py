# world_test.py OUTDIR: a tree (two seeds), a ringed cross and a lantern post, modelled in Blender and brought down to the game's budget (docs/blender/WORLD_AUDIT.md).
# skin / boolean / remesh / decimate, then a shade per vertex. Writes plain JSON (p n u c), not yet the packed block of build_knight.py
import bpy,bmesh,math,random,json,sys,os
os.makedirs(sys.argv[1],exist_ok=True)
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
OUT=sys.argv[1]
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,me):
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;return o
def tris(o):
    return sum(len(p.vertices)-2 for p in o.data.polygons)
def decimate(o,n):
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/max(1,tris(o)));m.use_collapse_triangulate=True;return apply(o)
def rough(o,amp,sc,seed,zmin=-9):
    for v in o.data.vertices:
        d=noise.noise_vector(v.co*sc+Vector((seed,seed*2,0)));k=amp*(1 if v.co.z>zmin else .2);v.co+=d*k
def join(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();return L[0]
# --- the tree: a skeleton with thicknesses, skinned
def tree(seed,H=6.2):
    R=random.Random(seed);V=[];E=[];rad=[]
    def add(p,r,par=None):
        V.append(tuple(p));rad.append(r);i=len(V)-1
        if par is not None:E.append((par,i))
        return i
    lean=Vector((R.uniform(-.10,.10),R.uniform(-.10,.10),0));prev=add((0,0,.10),.36);trunk=[prev];p=Vector((0,0,.10));N=9
    for i in range(1,N+1):
        t=i/N;p=Vector((lean.x*t*H+.16*math.sin(t*5+seed),lean.y*t*H+.13*math.cos(t*4.3+seed*2),.1+t*H));prev=add(p,.30*(1-t)**.75+.045,prev);trunk.append(prev)
    for k in range(6):                                   # the roots, out and down
        a=k/6*6.283+R.uniform(-.35,.35);L=R.uniform(.55,1.0);q=trunk[0]
        for j,(d,z,r) in enumerate(((.30,.10,.17),(.62,-.02,.10),(1.0,-.16,.045))):q=add((math.cos(a+j*.12)*L*d*1.15,math.sin(a+j*.12)*L*d*1.15,z),r,q)
    def limb(frm,base,ang,up,length,r,depth):
        q=frm;p=Vector(base);d=Vector((math.cos(ang),math.sin(ang),up)).normalized();n=4 if depth==0 else 3
        for j in range(1,n+1):
            d=(d+Vector((R.uniform(-.42,.42),R.uniform(-.42,.42),R.uniform(-.12,.34)))).normalized();p=p+d*length/n;q=add(p,max(.014,r*(1-j/n)**.8+.012),q)
            if depth<2 and j in(1,2,3) and R.random()<.8:limb(q,p,ang+R.choice((-1,1))*R.uniform(.5,1.1),R.uniform(.2,.9),length*.5,r*.5,depth+1)
    for i in range(3,N):
        for _ in range(1 if i<7 else 2):
            if R.random()<.92:limb(trunk[i],V[trunk[i]],R.uniform(0,6.283),R.uniform(.25,.8),R.uniform(1.3,2.3)*(1.25-i/N*.7),.11*(1.2-i/N),0)
    me=bpy.data.meshes.new('t');me.from_pydata(V,E,[]);o=obj('tree',me);m=o.modifiers.new('s','SKIN');m.use_smooth_shade=False;m.branch_smoothing=.4
    for i,sv in enumerate(o.data.skin_vertices[0].data):sv.radius=(rad[i],rad[i]);sv.use_root=(i==0)
    apply(o);rough(o,.05,1.7,seed);return decimate(o,760)
def solid(parts,bev,cut,amp,seed,n):
    L=[]
    for (x,y,z),(sx,sy,sz),rot in parts:
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=obj('b',me);o.scale=(sx,sy,sz);o.rotation_euler=rot;o.location=(x,y,z);L.append(o)
    bpy.context.view_layer.update()
    for o in L:o.select_set(True)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    return L
# --- a ringed cross, weathered out of true
def cross():
    P=solid([((0,0,.10),(.62,.40,.22),(0,0,0)),((0,0,.25),(.44,.30,.14),(0,0,0)),((0,0,.86),(.19,.15,1.20),(0,0,0)),((0,0,1.16),(.72,.14,.18),(0,0,0))],0,0,0,0,0)
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_torus_add(major_radius=.255,minor_radius=.048,major_segments=16,minor_segments=5,location=(0,0,1.16),rotation=(math.pi/2,0,0));P.append(bpy.context.object)
    o=P[0]
    for q in P[1:]:
        m=o.modifiers.new('u','BOOLEAN');m.operation='UNION';m.object=q;m.solver='EXACT'
    apply(o)
    for q in P[1:]:bpy.data.objects.remove(q)
    m=o.modifiers.new('b','BEVEL');m.width=.022;m.segments=1;m.limit_method='ANGLE';apply(o)
    m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.022;apply(o);rough(o,.020,5,3);rough(o,.012,14,8)
    for v in o.data.vertices:                                # a bite out of one arm, and the lean of an old stone
        if v.co.x>.25 and v.co.z>1.12:v.co.x-=(v.co.x-.25)*.55;v.co.z-=.02
        v.co.x+=.045*v.co.z;v.co.y+=.02*v.co.z
    return decimate(o,380)
# --- the lantern post: forged, a scroll to hang from, a cage with a roof
def lathe(prof,n,loc=(0,0,0)):
    bm=bmesh.new();R=[[bm.verts.new((r*math.cos(i/n*6.2832)+loc[0],r*math.sin(i/n*6.2832)+loc[1],z+loc[2])) for i in range(n)] for r,z in prof]
    for a,b in zip(R,R[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(R[0][::-1]);bm.faces.new(R[-1]);me=bpy.data.meshes.new('l');bm.to_mesh(me);bm.free();return obj('l',me)
def tube(pts,r,n=4):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts):q.co=(*p,1)
    cu.bevel_depth=r;cu.bevel_resolution=0;o=bpy.data.objects.new('c',cu);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;return apply2(o)
def apply2(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);return obj('c',me)
def lantern():
    P=[lathe([(.17,-.1),(.17,.06),(.12,.10),(.10,.20),(.055,.26),(.050,.62),(.075,.66),(.075,.72),(.045,.76),(.036,2.35),(.058,2.40),(.058,2.46),(.032,2.50),(.014,2.68),(.002,2.74)],7)]
    a=[(0,0,2.30)]+[(.10+.50*t,0,2.34+.26*math.sin(t*2.7)) for t in(0,.25,.5,.75,1)]+[(.665,0,2.40),(.655,0,2.32),(.60,0,2.30),(.575,0,2.35)]
    P.append(tube(a,.022));P.append(tube([(.02,0,1.92),(.16,0,2.02),(.28,0,2.20),(.33,0,2.40),(.27,0,2.47),(.21,0,2.42)],.016))
    P.append(tube([(.60,0,2.31),(.60,0,2.17)],.010,3));c=(.60,0)
    P.append(lathe([(.012,2.20),(.05,2.15),(.150,2.05),(.158,2.02),(.120,2.015)],6,(c[0],c[1],0)));P.append(lathe([(.03,1.60),(.105,1.625),(.128,1.66),(.105,1.68)],6,(c[0],c[1],0)))
    for i in range(6):
        t=i/6*6.2832;P.append(tube([(c[0]+.108*math.cos(t),c[1]+.108*math.sin(t),1.66),(c[0]+.124*math.cos(t),c[1]+.124*math.sin(t),2.03)],.010,3))
    o=join(P);rough(o,.004,9,2);return decimate(o,430)
def export(o,name,uv):
    me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();bvh=BVHTree.FromBMesh(bm);R=random.Random(1);bm.verts.ensure_lookup_table()
    ao=[]
    for v in bm.verts:
        n=v.normal;h=0;K=72
        for _ in range(K):
            d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()
            if d.dot(n)<0:d=-d
            hit=bvh.ray_cast(v.co+n*.006,d,.9)
            if hit[0] is not None:h+=1-hit[3]/.9*.7
            elif d.z<-.05 and v.co.z<.6:h+=.75*(1-v.co.z/.6) if v.co.z>0 else .75
        ao.append(max(.28,1-1.15*h/K))
    p=[];nn=[];uvs=[];c=[]
    for f in bm.faces:
        for l in f.loops:
            v=l.vert;q=(f.normal*.55+v.normal*.45).normalized();p+=[round(v.co.x,3),round(v.co.z,3),round(-v.co.y,3)];nn+=[round(q.x,2),round(q.z,2),round(-q.y,2)];uvs+=[round(x,3) for x in uv(v.co,f.normal,f)];c.append(round(ao[v.index],2))
    json.dump(dict(p=p,n=nn,u=uvs,c=c),open(f'{OUT}/{name}.json','w'));print(name,'tris',len(bm.faces),'verts',len(bm.verts));bm.free()
def cyl(co,n,f):
    c=f.calc_center_median();a=math.atan2(co.y-c.y*.0,co.x-c.x*.0)/6.2832;ac=math.atan2(c.y,c.x)/6.2832
    if a-ac>.5:a-=1
    if ac-a>.5:a+=1
    return (a*2,co.z*.28)
def box(co,n,f):
    return (co.x*.9+co.y*.5,co.z*.9) if abs(n.y)>=abs(n.x) else (co.y*.9,co.z*.9)
for name,fn,uv in(('tree1',lambda:tree(3),cyl),('tree2',lambda:tree(11,5.2),cyl),('cross',cross,box),('lantern',lantern,box)):
    clear();export(fn(),name,uv)
