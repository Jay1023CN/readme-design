"""一排 #，从毛坯到成品。blender -b -P hash.py -- out.png 宽 高 采样 [desktop|mobile]"""
import bpy, math, random, sys
from mathutils import Vector
out, RW, RH, SPP = sys.argv[sys.argv.index('--')+1:][:4]
MODE = sys.argv[-1]
RW, RH, SPP = int(RW), int(RH), int(SPP)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)

def mat(name, color, rough=.5, coat=0, trans=0, sheen=0, bump=0, ior=1.45, sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(color); I['Roughness'].default_value=rough
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.04
    I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior
    I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.3,.12,.06)
    if bump:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=9
        k=m.node_tree.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.12
        m.node_tree.links.new(n.outputs[0],k.inputs['Height']); m.node_tree.links.new(k.outputs[0],I['Normal'])
    return m

def sweep(path, r, material, parent, seg=48):
    """沿路径扫出两端是半球的胶囊"""
    P=[Vector(p) for p in path]; rings=[]
    t0=(P[1]-P[0]).normalized(); t1=(P[-1]-P[-2]).normalized(); C=28
    for i in range(1,C): a=math.pi/2*i/C; rings.append((P[0]-t0*r*math.cos(a), t0, r*math.sin(a)))
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); rings.append((p,t,r))
    for i in range(C-1,0,-1): a=math.pi/2*i/C; rings.append((P[-1]+t1*r*math.cos(a), t1, r*math.sin(a)))
    V=[];F=[]; up=Vector((0,1,0))
    for p,t,q in rings:
        n=(up-t*up.dot(t)).normalized(); b=t.cross(n)
        V+= [p+(n*math.cos(2*math.pi*j/seg)+b*math.sin(2*math.pi*j/seg))*q for j in range(seg)]
    for i in range(len(rings)-1):
        for j in range(seg): F.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    V.append(P[0]-t0*r); V.append(P[-1]+t1*r); a,b=len(V)-2,len(V)-1; L=(len(rings)-1)*seg
    for j in range(seg): F.append((a,(j+1)%seg,j)); F.append((b,L+j,L+(j+1)%seg))
    me=bpy.data.meshes.new('s'); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    me.materials.append(material); o=bpy.data.objects.new('s',me); S.collection.objects.link(o); o.parent=parent
    return o

def bar(c, size, rot, material, parent, bev):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=size; o.location=c; o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=8
        for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(material); o.parent=parent; return o

LEAN=.17
def blocks(x, s, material, jitter=0, bev=.02, th=.42, yaw=0, mat2=None):
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e); R=random.Random(5); j=lambda a:R.uniform(-a,a)*jitter
    for sx in (-1,1): bar((sx*.55+j(.12),0,0),(th*(1+j(.3)),.5,2.6+j(.35)),(j(.05),LEAN+j(.16),0),material,e,bev)
    for sz in (-1,1): bar((j(.1),.012*sz,sz*.5+j(.12)),(2.6+j(.4),.54,th*(1+j(.3))),(0,j(.16),0),mat2 or material,e,bev)
    e.scale=(s,)*3; e.location=(x[0],x[1],s*1.36); e.rotation_euler=(0,0,yaw); return e

def woven(x, s, mats, r=.235, yaw=0, amp=.25):
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e); N=90; H=1.2; g=.56
    k=math.pi/(2*g)
    for i,sx in enumerate((-1,1)):
        sweep([(sx*g+math.tan(LEAN)*z, -sx*amp*math.sin(k*z) if abs(z)<g*2 else 0, z) for z in [H*(2*n/N-1) for n in range(N+1)]],r,mats[i],e)
    for i,sz in enumerate((-1,1)):
        sweep([(u, sz*amp*math.sin(k*(u-math.tan(LEAN)*sz*g)) if abs(u-math.tan(LEAN)*sz*g)<g*2 else 0, sz*g) for u in [H*(2*n/N-1) for n in range(N+1)]],r,mats[2+i],e)
    e.scale=(s,)*3; e.location=(x[0],x[1],s*(H+r)*1.0); e.rotation_euler=(0,0,yaw); return e

clay=mat('clay','#8f8d8a',.95,bump=.9)
plaster=mat('plaster','#d9d5cf',.8,bump=.08)
satin=mat('satin','#ff8f6b',.45,sss=.1)
lac=[mat('l%d'%i,c,.25,coat=1) for i,c in enumerate(('#ff5a3c','#ff5a3c','#ffb31f','#ffb31f'))]
glass=[mat('g%d'%i,c,.02,coat=.6,trans=.86,ior=1.42) for i,c in enumerate(('#ff3b2f','#ff4f8b','#ffa51f','#ff7a1a'))]

def ball(c,r,m,e=None,sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=c); o=bpy.context.object; o.scale.z=sz
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
if MODE=='dango':
    pk,wh,gr,wd=mat('pk','#ff8fb3',.42,coat=.35,sss=.15),mat('wh','#fff6ea',.42,coat=.35,sss=.15),mat('gr','#86c96a',.42,coat=.35,sss=.15),mat('wd','#d9a566',.7)
    R=random.Random(3)
    for i,x in enumerate((1.15,2.9,4.65,6.4)):
        y=-.25*i; e=bpy.data.objects.new('e',None); S.collection.objects.link(e)
        sweep([(0,0,-.55),(0,0,1.5),(0,0,4.35)],.065,wd,e,24)
        for k,m in enumerate((gr,wh,pk)):
            if i==0 and k==2: continue
            o=ball((0,0,.75+k*1.22),.7,m,sz=.93); o.parent=e
        e.location=(x,y,.62); e.rotation_euler=(0,R.uniform(-.05,.12),0)
    o=ball((-.75,-1.3,.66),.7,pk,sz=.93)
elif MODE=='glass':
    R=random.Random(11)
    for i,(x,y,r,c) in enumerate(((3.2,.2,1.75,'#8fe9ff'),(5.75,-.5,1.1,'#ffb3d9'),(.95,-.9,.82,'#c9b3ff'),(6.9,1.2,1.5,'#9fffe0'),(4.6,-2.1,.55,'#ffd9a0'),(-.4,.6,.5,'#8fe9ff'),(2.3,-2.4,.32,'#ffb3d9'),(-1.4,-.6,.28,'#9fffe0'))):
        ball((x,y,r*.98),r,mat('b%d'%i,c,.0,coat=.3,trans=1,ior=1.33))
    for i in range(9):
        r=R.uniform(.06,.2); ball((R.uniform(-.5,7),R.uniform(-2,1),R.uniform(2.6,5.4)),r,mat('s%d'%i,'#e8fbff',0,trans=1,ior=1.2))
elif MODE=='mobile':
    blocks((-2.75,.5),.5,clay,jitter=1,bev=0,yaw=.2); blocks((-1.35,.2),.6,plaster,yaw=.12)
    woven((.35,0),.74,lac,yaw=.1); woven((2.75,-.5),1.12,glass,yaw=-.22)
else:
    blocks((-6.35,.5),.62,clay,jitter=1,bev=0,yaw=.25)
    blocks((-4.25,.35),.74,plaster,yaw=.16)
    blocks((-1.8,.2),.88,satin,bev=.17,yaw=.1)
    woven((1.05,0),1.06,lac,yaw=.05)
    woven((4.75,-.5),1.6,glass,yaw=-.24)

# 无缝背景
sky={'dango':'#ffd873','glass':'#5b3fd6'}.get(MODE,'#b4d2ff')
V=[];F=[];n=40
prof=[(-30,0),(4,0)]+[(4+5*math.sin(a),5-5*math.cos(a)) for a in [math.pi/2*i/n for i in range(1,n+1)]]+[(9,40)]
for y,z in prof: V+=[(-60,y,z),(60,y,z)]
for i in range(len(prof)-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
me=bpy.data.meshes.new('bg'); me.from_pydata(V,[],F)
for p in me.polygons: p.use_smooth=True
me.materials.append(mat('bg',sky,.9)); S.collection.objects.link(bpy.data.objects.new('bg',me))

def area(loc, target, size, power, color='#ffffff'):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=lin(color)[:3]
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
area((-7,-8,9),(0,0,1),2.6,2300,'#fff3e6')
area((9,-3,7),(3,0,1.5),3,900,'#ffe3d0')
area((4,3.4,5.5),(4.5,-.5,1.6),3,500)
if MODE=='glass':
    area((8,4,1.5),(3,2,0),3,2600,'#ff6fb0'); area((-4,5,3),(1,2,0),3,1500,'#28d7ff')
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#dbe8ff'); w.node_tree.nodes['Background'].inputs[1].default_value=.42

cam=bpy.data.cameras.new('c'); cam.lens=70; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
if MODE=='mobile': co.location=(.62,-22,3.4); tgt=Vector((.62,0,2.6)); cam.lens=84
else: co.location=(0,-25,3.6); tgt=Vector((0,0,3.0)); cam.lens=56
co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()

S.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=True
S.cycles.device='GPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.transmission_bounces=12; S.cycles.max_bounces=14
S.view_settings.view_transform='Khronos PBR Neutral'
S.render.resolution_x=RW; S.render.resolution_y=RH; S.render.filepath=out
bpy.ops.render.render(write_still=True)
