"""首页头图：一桌打印出来的样例。

blender -b -P hero.py -- 页面目录 输出.png 宽 高 采样 d|m
页面目录里放 名字.png，每张 1248 × 1560，是样例 README 的上半截。
"""
import bpy, math, random, sys
from mathutils import Vector
PAGES,out,RW,RH,SPP,MODE=sys.argv[sys.argv.index('--')+1:][:6]; RW,RH,SPP=int(RW),int(RH),int(SPP)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=random.Random(7)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(c,rough=.5,coat=0,metal=0,emit=0,sss=0,bump=0,scale=8,trans=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; I=t.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Metallic'].default_value=metal; I['Transmission Weight'].default_value=trans
    I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.2,.2,.08)
    if emit: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=emit
    if bump:
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8
        k=t.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.05
        t.links.new(n.outputs[0],k.inputs['Height']); t.links.new(k.outputs[0],I['Normal'])
    return m
def mesh(v,f,m,smooth=True,name='o'):
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); d.materials.append(m)
    if smooth:
        for p in d.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,d); S.collection.objects.link(o); return o
def light(kind,loc,tgt,e,c='#ffffff',size=1,angle=.01):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=lin(c)[:3]
    if kind=='AREA': l.size=size
    if kind=='SUN': l.angle=angle
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
def camera(loc,tgt,lens=60,ortho=0,shift=(0,0)):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x,c.shift_y=shift
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
def world(c,e):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(c); b.inputs[1].default_value=e

def sheet(name,x,y,rz,curl):
    m=mat('#ffffff',.8,bump=.08,scale=70); t=m.node_tree; e=t.nodes.new('ShaderNodeTexImage'); e.image=bpy.data.images.load(f'{PAGES}/{name}.png'); t.links.new(e.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    w,h,nu,nv=4.0,5.0,40,50; v=[];uv=[]; c0=R.random()<.5
    for j in range(nv+1):
        for i in range(nu+1):
            a,b=i/nu,j/nv; q=max(0,((a if c0 else 1-a)*.7+(1-b)*.7)-.95); v.append(((a-.5)*w,(b-.5)*h,.03+curl*q*q*10+.012*math.sin(a*4+b*3+x))); uv.append((a,b))
    o=mesh(v,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],m); l=o.data.uv_layers.new()
    for q in o.data.loops: l.data[q.index].uv=uv[q.vertex_index]
    o.modifiers.new('s','SOLIDIFY').thickness=.014; o.location=(x,y,0); o.rotation_euler=(0,0,math.radians(rz))
mesh([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],mat('#46525d',.85,bump=.12,scale=50),False)
COLS=[['stitch','manzhuan','huozi','comma'],['dieyin','jiaojiao','yizhan','pocket-mine'],['sql-nights','depths','tide','beamline'],['grumble','huancheng','lianxing','yehang']]
A=math.radians(-13)
for c,col in enumerate(COLS):
    for r,n in enumerate(col):
        u=(c-1.5)*4.42; w=(1.5-r)*5.42+(c%2)*2.3-1.0
        ox,oy=(6.75,0) if MODE=='d' else (.3,-9.1)
        sheet(n,ox+u*math.cos(A)-w*math.sin(A),oy+u*math.sin(A)+w*math.cos(A),math.degrees(A)+R.uniform(-.7,.7),R.uniform(.15,.6))
if MODE=='d': camera((0,-3.2,22),(0,0,0),45)
else: camera((0,-3.2,24),(0,-.2,0),56)
light('AREA',(-13,11,12),(2,0,0),2700,'#fff1df',2.6); world('#c9d4e0',.6)
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=8
P=bpy.context.preferences.addons['cycles'].preferences; 
for k in('METAL','OPTIX','CUDA','HIP','ONEAPI'):  # 有显卡就用，没有就用处理器
    try: P.compute_device_type=k
    except TypeError: continue
    P.get_devices(); G=[d for d in P.devices if d.type==k]
    if G: [setattr(d,'use',True) for d in G]; S.cycles.device='GPU'; break

S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.92
S.render.resolution_x,S.render.resolution_y=RW,RH; S.render.filepath=out; bpy.ops.render.render(write_still=True)
