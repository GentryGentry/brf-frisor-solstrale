import bpy,math,sys
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(n,c,r,m=1):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return M
st=mat('s',(.78,.78,.8),.16);sl=mat('sl',(.7,.7,.72),.3);gu=mat('g',(.85,.6,.3),.2)
def mesh(n,v,f,m,sm=True,sub=0):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(m)
    for p in me.polygons:p.use_smooth=sm
    if sub:x=o.modifiers.new('s','SUBSURF');x.levels=x.render_levels=sub
    return o
def rör(P,R,m,n=20,flat=.55):
    v=[];f=[]
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();s=V((t.y,-t.x,0))
        for k in range(n):
            a=2*math.pi*k/n;v.append(p+s*math.cos(a)*R[i]+V((0,0,math.sin(a)*R[i]*flat)))
    for i in range(len(P)-1):
        for k in range(n):f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+=[tuple(range(n))[::-1],tuple((len(P)-1)*n+k for k in range(n))]
    return mesh('r',v,f,m)
def bez(a,b,c,d,n=40):
    return [a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3 for t in [i/n for i in range(n+1)]]
def halva(s,z):  # s=1: blad till vänster, grepp till höger
    N=70;L=5.6;v=[];f=[]
    for i in range(N+1):
        t=i/N;y=-.35+t*(L+.35);w=.46*(1-t**2.6)**.8+.015;c=.1*(1-t)+.0
        xs=[c, c-w*.16, c-w*.62, c-w];h=.13*(1-t*.75)
        zs=[.0,h*.45,h,h*.25]
        for x,zz in zip(xs,zs): v.append((s*x,y,z+zz))
        v.append((s*(c-w),y,z-.03));v.append((s*c,y,z-.03))
    for i in range(N):
        for k in range(6):f.append((i*6+k,i*6+(k+1)%6,i*6+6+(k+1)%6,i*6+6+k))
    o=mesh('b',v,f,st,False)
    P=bez(V((-s*.14,.35,z+.04)),V((-s*.1,-.9,z+.06)),V((s*.42,-1.4,z+.06)),V((s*.5,-3.2,z+.06)))
    D=[rör([V((-s*.17,1.5,z+.02)),V((-s*.17,1.1,z+.03)),V((-s*.16,.7,z+.04))]+P,[.02,.16,.27]+[.34-.15*min(1,i/22) for i in range(41)],st,flat=.42)]
    R=[V((s*(1.02+.74*math.cos(a)),-4.05+.98*math.sin(a),z+.06)) for a in [2*math.pi*k/96 for k in range(97)]]
    D.append(rör(R[:-1]+R[:3],[.155+.03*math.cos(2*math.pi*k/96) for k in range(99)],st,flat=.85))
    hop=D
    if s>0:
        D.append(rör(bez(V((1.35,-4.95,z+.06)),V((1.5,-5.5,z+.06)),V((1.9,-5.75,z+.06)),V((2.2,-5.7,z+.06)),24),[.13-.06*i/24 for i in range(25)],st,flat=.9))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.1,location=(2.2,-5.7,z+.06));bpy.context.object.data.materials.append(st);D.append(bpy.context.object)
        for r,h,m in((.25,.12,gu),(.17,.17,gu)):
            bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(0,0,z+.17+h/2),vertices=64);q=bpy.context.object;q.data.materials.append(m);b=q.modifiers.new('b','BEVEL');b.width=.03;b.segments=4
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,z+.35),rotation=(0,0,.6));q=bpy.context.object;q.scale=(.28,.035,.03);q.data.materials.append(mat('m',(.05,.03,.02),.5))
    bpy.ops.object.select_all(action='DESELECT')
    for o in D:o.select_set(True)
    bpy.context.view_layer.objects.active=D[0];bpy.ops.object.join();o=D[0]
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.016;r.use_smooth_shade=True
    x=o.modifiers.new('m','SMOOTH');x.iterations=14;x.factor=.5

halva(1 if sys.argv[1]=='1' else -1,0)
def slut():pass
def yta(loc,rot,sx,sy,e,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;S.collection.objects.link(o)
yta((-5,2,7),(0,-.62,0),2.2,12,900);yta((6,-2,6),(0,.8,0),1.2,11,420,(1,.93,.86));yta((0,9,6),(-1,0,0),8,1.5,500);yta((.6,-1,9),(0,.06,0),.5,14,200)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.1,.1,.115,1)
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=12;co=bpy.data.objects.new('c',c);co.location=(0,0,12);S.collection.objects.link(co);S.camera=co
S.render.engine='CYCLES';S.cycles.samples=96;S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.resolution_x=840;S.render.resolution_y=1800;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.filepath=f'/root/ide/ut/s{sys.argv[1]}.png';bpy.ops.render.render(write_still=True)
