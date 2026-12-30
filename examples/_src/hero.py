# 一张旧 README 被卷起来，露出新的那张。blender -b -P hero.py -- out.png 宽 高 采样 desktop|mobile
import bpy,sys,math,os
from mathutils import Vector
out,w,h,n,mode=sys.argv[-5:]; w,h,n=int(w),int(h),int(n); D=os.path.dirname(os.path.abspath(out))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=n; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.filepath=out
def lin(x): x=x.lstrip('#'); return [((int(x[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
def mat(col=None,img=None,back=None):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.8; b.inputs['Specular IOR Level'].default_value=.08
    if col: b.inputs['Base Color'].default_value=lin(col)
    if img:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); i.extension='EXTEND'; c=i.outputs[0]
        if back:
            g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'
            t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(c,x.inputs[6]); x.inputs[7].default_value=lin(back); c=x.outputs[2]
        t.links.new(c,b.inputs['Base Color'])
    return m
W,H=8.94,14.0
def sheet(m,f,nu,nv,rot,loc):
    v=[];uv=[]
    for j in range(nv+1):
        for i in range(nu+1):
            a,b=i/nu,j/nv; v.append(f((a-.5)*W,(b-.5)*H)); uv.append((a,b))
    F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me=bpy.data.meshes.new('s'); me.from_pydata(v,[],F); l=me.uv_layers.new()
    for q in me.loops: l.data[q.index].uv=uv[q.vertex_index]
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new('s',me); o.data.materials.append(m); sc.collection.objects.link(o); o.location=loc; o.rotation_euler[2]=rot
nx,ny=.42,.9075; C=-.1 if mode=='desktop' else .7; R0=.62
def roll(x,y):
    s=x*nx+y*ny-C
    if s<=0: return (x,y,.03)
    th=s/R0; r=max(.3,R0-.012*th); al=r*math.sin(th)-s
    return (x+al*nx,y+al*ny,.03+R0-r*math.cos(th))
rot=math.radians(-5); loc=(4.12,-2.8,0) if mode=='desktop' else (.3,-5.0,0)
sheet(mat(img=D+'/a/desktop-light.png'),lambda x,y:(x,y,.01),2,2,rot,loc)
sheet(mat(img=D+'/b/desktop-light.png',back='#f4f5f7'),roll,120,420,rot,loc)
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(mat('#1c46c8'))
def area(l,t,size,e):
    d=bpy.data.lights.new('l','AREA'); d.size=size; d.energy=e; o=bpy.data.objects.new('l',d); sc.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
area((-11,15,17),(3,0,0),4.5,4700)
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.42
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o
c.lens=70; dist=36 if mode=='desktop' else 25
T=Vector((0,0,0)); o.location=(0,-dist*.2,dist*.98); o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.render.render(write_still=True)
