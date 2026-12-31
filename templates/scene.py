"""三维风格的场景：still 阳光静物，device 掌机，paper 红笔批改，model 实体模型。

由 scripts/hero.py 调用，参数全在配置里，一般不用直接改这里。
单独运行：blender -b -P scene.py -- 配置.json 输出.png
"""
import bpy, json, math, os, random, sys
from mathutils import Vector, Matrix
CFG,out=sys.argv[sys.argv.index('--')+1:][:2]; C=json.load(open(CFG,encoding='utf-8'))
MODE=C['style']; V=C.get('shot',''); RW,RH=C['size']; SPP=C['samples']; D=C['work']
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=random.Random(5)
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
def tube(pts,r,m):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True
    s=c.splines.new('POLY' if len(pts)==2 else 'BEZIER'); 
    if len(pts)==2:
        s.points.add(1)
        for p,q in zip(s.points,pts): p.co=(*q,1)
    else:
        s.bezier_points.add(len(pts)-1)
        for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',c); o.data.materials.append(m); S.collection.objects.link(o); return o
def lathe(prof,m,loc,n=96):
    v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    o=mesh(v,f,m); o.location=loc; return o
def leaf(base,az,pitch,L,wd,m,prof,droop=.5,fold=.25,twist=0,nu=20,nv=8,wave=0):
    """从 base 出发，沿 az 方位、pitch 仰角长出，越往后越垂"""
    v=[];f=[];p=Vector(base);a=pitch;st=L/nu
    side=Vector((-math.sin(az),math.cos(az),0))
    for i in range(nu+1):
        t=i/nu; d=Vector((math.cos(az)*math.cos(a),math.sin(az)*math.cos(a),math.sin(a))); up=d.cross(side)*-1
        rot=Matrix.Rotation(twist*t,3,d); s=rot@side; u=rot@up; w=wd*prof(t)
        for j in range(nv+1):
            k=2*j/nv-1; v.append(p+s*(k*w)+u*(abs(k)*w*fold+wave*w*math.sin(t*16+j)*abs(k)))
        p=p+d*st; a-=droop/nu*(.4+1.2*t)
    for i in range(nu):
        for j in range(nv): q=i*(nv+1)+j; f.append((q,q+1,q+nv+2,q+nv+1))
    o=mesh(v,f,m); l=o.data.uv_layers.new()
    for q in o.data.loops: l.data[q.index].uv=(q.vertex_index//(nv+1)/nu,q.vertex_index%(nv+1)/nv)
    o.modifiers.new('s','SOLIDIFY').thickness=.012; o.modifiers.new('b','SUBSURF').render_levels=1; return o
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
def plane(a,b,c,d,m): return mesh([a,b,c,d],[(0,1,2,3)],m,False)
_c={}
def box(loc,sz,m,bev=.04):
    k=(tuple(sz),m.name,bev)
    if k not in _c:
        x,y,z=[s/2 for s in sz]; v=[(i*x,j*y,l*z) for i in(-1,1) for j in(-1,1) for l in(-1,1)]
        o=mesh(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; _c[k]=o; o.location=loc; return o
    s=_c[k]; o=bpy.data.objects.new('b',s.data); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; o.location=loc; S.collection.objects.link(o); return o


def leafmat(a,b,n=9,rough=.38,rad=False):
    """a 叶肉，b 叶脉；n 对侧脉"""
    m=mat(a,rough,.12,sss=.1); t=m.node_tree; N=t.nodes; uv=N.new('ShaderNodeUVMap'); x=N.new('ShaderNodeSeparateXYZ'); t.links.new(uv.outputs[0],x.inputs[0])
    def M(op,p,q=None,c=None):
        k=N.new('ShaderNodeMath'); k.operation=op
        for i,z in enumerate((p,q,c)):
            if z is None: continue
            if isinstance(z,(int,float)): k.inputs[i].default_value=z
            else: t.links.new(z,k.inputs[i])
        return k.outputs[0]
    k=M('ABSOLUTE',M('SUBTRACT',x.outputs[1],.5)); mid=M('LESS_THAN',k,.018)
    side=M('PINGPONG',M('SUBTRACT',M('MULTIPLY',x.outputs[0],n),M('MULTIPLY',k,3.2)),.5); vein=M('MULTIPLY',M('LESS_THAN',side,.05),.55); f=M('MAXIMUM',mid,vein)
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin(a); mx.inputs[7].default_value=lin(b); t.links.new(M('MAXIMUM',M('MULTIPLY',f,.6),M('MULTIPLY',no.outputs[0],.22)),mx.inputs[0]); I=N['Principled BSDF'].inputs; t.links.new(mx.outputs[2],I['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.03; bp.invert=True; t.links.new(f,bp.inputs['Height']); t.links.new(bp.outputs[0],I['Normal'])
    return m
if MODE=='still':
    wall=mat(C['wall'],.95,bump=.5,scale=9); plane((-30,3,-1),(30,3,-1),(30,3,30),(-30,3,30),wall); plane((-30,-30,0),(30,-30,0),(30,3,0),(-30,3,0),wall)
    ov=lambda t: math.sin(math.pi*min(1,t*.97+.03))**.55*(.62+.5*t)
    rd=lambda t: math.sqrt(max(0,1-(2*t-1)**2)); bl=lambda t:(.55+.9*t if t<.4 else .91*(1-((t-.4)/.6)**2.2))
    g=[leafmat(c,d,11) for c,d in(('#1f4d36','#8fb08a'),('#2b5a3c','#9dbb90'),('#18402f','#7fa380'))]; g2=[leafmat(c,d,5,.42) for c,d in(('#4c7d4e','#b6cc9a'),('#5a8a52','#c3d6a4'),('#416f48','#a5c08e'))]; g3=[mat(c,.42,.2,sss=.1) for c in('#4c9a6c','#5fae78','#a5cc7c')]
    def striped():
        m=mat('#3f8a5f',.45,.15); t=m.node_tree; g=t.nodes.new('ShaderNodeNewGeometry'); w=t.nodes.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=1.7; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=2.5
        c=t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=lin('#27513f'); c.color_ramp.elements[1].color=lin('#a9b99a'); c.color_ramp.elements[0].position=.35; c.color_ramp.elements[1].position=.8
        t.links.new(g.outputs['Position'],w.inputs['Vector']); t.links.new(w.outputs['Fac'],c.inputs[0]); t.links.new(c.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); return m
    sm=striped(); ye=mat('#cfc48a',.5,.05)
    bark=mat('#6d4a34',.8); soil=mat('#33211a',1,bump=1,scale=30)
    def pot(x,y,r,h,m):
        lathe([(0,0),(r*.74,0),(r*.78,.03),(r*.98,h-.05),(r,h),(r*.95,h+.02),(r*.9,h-.03),(r*.86,h-.16)],m,(x,y,0)); lathe([(0,h-.13),(r*.88,h-.15)],soil,(x,y,0))
    T_={(t if isinstance(t,str) else t.get('kind','glb')):t for t in C['things']}; on=lambda k: k in T_
    at=lambda k,x: T_[k].get('x',x) if isinstance(T_[k],dict) else x
    if on('fig'):
        x,y=at('fig',5.2),.6; pot(x,y,.85,1.25,mat('#a8705c',.9,bump=.35,scale=26)); tube([(x,y,1),(x+.08,y,2.4),(x-.08,y,3.9),(x+.05,y,5.3)],.06,bark)
        for i in range(17):
            z=1.9+i*.215; leaf((x+.03*math.sin(z*2),y,z),i*2.4,.95-.02*i+R.uniform(-.1,.15),1.45-.028*i,.47-.008*i,g[i%3],ov,1.5,.18,wave=.05)
    if on('pilea'):
        x,y=at('pilea',2.75),-.7; pot(x,y,.62,.78,mat('#ece9e3',.6,bump=.1,scale=40))
        for i in range(30):
            a=i*2.4; q=(i/30)**.6; h=.75+1.25*(1-q*.75)+R.uniform(-.1,.1); rr=.18+q*1.0; e=(x+rr*math.cos(a),y+rr*math.sin(a),.7+h*.75)
            tube([(x,y,.7),(x+rr*.45*math.cos(a),y+rr*.45*math.sin(a),.7+h*.6),e],.014,g2[1]); r=R.uniform(.24,.34)
            leaf((e[0]-r*.5*math.cos(a)*math.cos(.35-q*.7),e[1]-r*.5*math.sin(a)*math.cos(.35-q*.7),e[2]-r*.5*math.sin(.35-q*.7)),a,.35-q*.7,r*2,r,g2[i%3],rd,.35,-.08,nu=14)
    if on('snake'):
        x,y=at('snake',7.7),-.2; pot(x,y,.72,.95,mat('#3b4046',.7,bump=.2,scale=30))
        for i in range(12):
            l=leaf((x+R.uniform(-.3,.3),y+R.uniform(-.28,.28),.75),-1.57+R.uniform(-1.3,1.3),1.52-R.uniform(.0,.2),R.uniform(1.8,3.4),.23,sm,bl,.08,.22,R.uniform(-.7,.7),nu=26,nv=12)
            l.data.materials.append(ye)
            for k,p in enumerate(l.data.polygons): p.material_index=1 if k%12 in(0,11) else 0
    if on('can'):
        k=at('can',.95)-.95; j=.9 if k>.5 else 0; can=mat('#c9a25e',.28,0,1); lathe([(0,0),(.42,0),(.45,.03),(.4,.85),(.34,.9),(.3,.86)],can,(.95+k,-1.1-j,0)); tube([(1.3+k,-1.1-j,.25),(1.75+k,-1.12-j,.55),(2.0+k,-1.15-j,1.12)],.06,can); tube([(.6+k,-1.1-j,.2),(.05+k,-1.1-j,.5),(.6+k,-1.1-j,.86)],.045,can)
    light('SUN',(-7,-9,8.5),(4,2,1.5),5.2,'#ffe6c4',angle=.012); world('#cfdcea',.5); light('AREA',(9,-9,4),(7.7,0,1.8),120,'#fff4e6',4)
    bk=mat('#000000',1); o=Vector((-7,-9,8.5)); d=(Vector((4,2,1.5))-o).normalized(); rt=d.cross(Vector((0,0,1))).normalized(); up=rt.cross(d); c=Vector((3.4,3,3.1))-d*13
    def slab(u0,u1,v0,v1): 
        p=lambda u,v:c+rt*u+up*v; plane(p(u0,v0),p(u1,v0),p(u1,v1),p(u0,v1),bk).visible_camera=False
    slab(-30,-4.6,-20,20); slab(5.4,30,-20,20); slab(-5,6,3.5,20)
    for u in(-1.4,2.0): slab(u-.07,u+.07,-20,4)
    slab(-5,6,.6,.76)
    for t in C['things']:
        if not isinstance(t,dict) or 'glb' not in t: continue
        old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=t['glb']); new=[o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update()
        P_=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]; lo=Vector([min(p[i] for p in P_) for i in range(3)]); hi=Vector([max(p[i] for p in P_) for i in range(3)])
        k=t.get('height',2.2)/max(hi.z-lo.z,1e-6); e=bpy.data.objects.new('g',None); S.collection.objects.link(e)
        for o in new:
            if o.parent is None: o.parent=e
        e.scale=(k,k,k); e.rotation_euler[2]=math.radians(t.get('turn',0)); q=Matrix.Rotation(e.rotation_euler[2],3,'Z')@Vector(((lo.x+hi.x)/2*k,(lo.y+hi.y)/2*k,0)); e.location=(t.get('x',4)-q.x,t.get('y',-.4)-q.y,-lo.z*k)
    cx,cz,ln=C['camera']; camera((cx,-19,cz+.45),(cx,0,cz),ln)
elif MODE=='device':
    bg=mat(C['background'],.95); n=20; prof=[(-60,0)]+[(9+8*math.sin(a),8-8*math.cos(a)) for a in [i*math.pi/2/n for i in range(n+1)]]+[(17,90)]; v=[]
    for y,z in prof: v+=[(-120,y,z),(120,y,z)]
    mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],bg)
    sh=mat(C['body'],.55,bump=.03,scale=220); dk=mat('#22252b',.42); key=mat('#c8bfb2',.5); red=mat(C['accent'],.42,.2)
    root=bpy.data.objects.new('r',None); S.collection.objects.link(root)
    def rbox(c,sz,bv,m,seg=12,cor=None):
        """cor 是正面圆角半径，bv 是边缘倒角"""
        w,h,d=sz[0]/2,sz[2]/2,sz[1]; r=cor or bv; q=[]
        for cx,cz,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
            for i in range(17): a=math.radians(a0+90*i/16); q.append((cx+r*math.cos(a),cz+r*math.sin(a)))
        k=len(q); o=mesh([(x,-d/2,z) for x,z in q]+[(x,d/2,z) for x,z in q],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[((i+1)%k,i,k+i,k+(i+1)%k) for i in range(k)],m); o.location=c
        b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); o.modifiers.new('w','WEIGHTED_NORMAL').weight=100; o.parent=root; return o
    def cyl(c,r,d,m,bv=.05,flat=True):
        bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=d,location=c,rotation=(math.pi/2,0,0)); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=5; b.limit_method='ANGLE'; o.modifiers.new('w','WEIGHTED_NORMAL'); [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.data.materials.append(m); o.parent=root; return o
    def cut(o,k): k.hide_render=True; k.hide_viewport=True; q=o.modifiers.new('h','BOOLEAN'); q.object=k; q.operation='DIFFERENCE'; q.solver='EXACT'; o.modifiers.move(len(o.modifiers)-1,0)
    # 机身 26×14.6，中缝一条
    B1=rbox((0,-.55,0),(26,1.5,14.6),.28,sh,8,2.0); B2=rbox((0,1.0,0),(26,1.5,14.6),.28,sh,8,2.0); rbox((0,.22,0),(25.7,.5,14.3),.02,dk,1,1.9)
    rbox((0,-1.27,.35),(15.4,.14,10.0),.05,dk,4,.7)
    im=bpy.data.images.load(C['screen']); sc=bpy.data.materials.new('sc'); sc.use_nodes=True; t=sc.node_tree; e=t.nodes.new('ShaderNodeTexImage'); e.image=im; e.interpolation='Closest' if C['pixel'] else 'Cubic'; I=t.nodes['Principled BSDF'].inputs; t.links.new(e.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=.95; I['Base Color'].default_value=(0,0,0,1); I['Roughness'].default_value=.25
    w,h=6.9,4.14; pl=mesh([(-w,-1.36,.35-h),(w,-1.36,.35-h),(w,-1.36,.35+h),(-w,-1.36,.35+h)],[(0,1,2,3)],sc,False); l=pl.data.uv_layers.new(); pl.parent=root
    k=im.size[0]/max(im.size[1],1)/(w/h); a,b=(min(1,1/k)/2,min(1,k)/2)  # 按 5:3 居中裁切
    for i,q in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): l.data[i].uv=(.5+q[0]*a,.5+q[1]*b)
    # 按键
    for c,sz in(((-10.3,-1.42,1.1),(2.7,.5,.9)),((-10.3,-1.42,1.1),(.9,.5,2.7))): rbox(c,sz,.1,dk,4,.16)
    cyl((-10.3,-1.28,1.1),1.85,.06,key,.02)
    for c,m in(((11.1,-1.42,2.0),red),((9.4,-1.42,.4),dk)): cyl((c[0],-1.29,c[2]),.98,.06,key,.02); cyl(c,.78,.5,m,.12)
    for i in range(5):
        for j in range(3): cyl((9.5+i*.42,-1.31,-4.2-j*.42),.1,.05,dk,.01)
    for i in range(2): rbox((-10.9+i*1.3,-1.36,-4.6),(.9,.2,.3),.05,key,3,.14)
    cyl((9.0,-1.32,5.9),.12,.05,mat('#e8a33d',.4,emit=3),.01)
    for x in(-11.9,11.9):
        for z in(-6.2,6.2): cyl((x,-1.31,z),.2,.04,key,.01)
    root.rotation_euler=(math.radians(-9),0,math.radians(-20)); root.location=(7.4,0,8.3)
    light('AREA',(-22,-26,34),(6,0,7),21000,'#fff3e4',9); light('AREA',(34,-14,16),(6,0,8),2500,'#cfe0ff',12); world('#c3d0dc',.55)
    camera((0,-66,14),(0,0,8.0),50)
elif MODE=='model':
    fl=mat(C['background'],.9); 
    v=[];n=24
    prof=[(-40,0)]+[(9+5*math.sin(a),5-5*math.cos(a)) for a in [i*math.pi/2/n for i in range(n+1)]]+[(14,60)]
    for y,z in prof: v+=[(-80,y,z),(80,y,z)]
    mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],fl)
    dk=mat('#e6e2da',.8); st=mat('#8f969d',.9,bump=.5,scale=30); wh=mat(C['bar'],.32,.2,.75); br=mat(C['joint'],.22,0,1); rd=mat(C['accent'],.35,.3); N=10; X=lambda i:(i-5)*1.75; T=lambda i:1.2+2.9*math.sin(math.pi*i/N); D_=1.15; b0=.95
    if C.get('nodes'):  # 自定义结构：nodes 是三维坐标，bars 是节点编号对，red 是要标红的杆件序号
        N_=[Vector((*p,0)[:3]) for p in C['nodes']]; lo=[min(p[i] for p in N_) for i in range(3)]; hi=[max(p[i] for p in N_) for i in range(3)]; k=min(16/max(hi[0]-lo[0],1e-6),(4.6 if hi[0]-lo[0]>2*(hi[2]-lo[2]) else 7.2)/max(hi[2]-lo[2],1e-6))
        N_=[Vector(((p.x-(lo[0]+hi[0])/2)*k,(p.y-(lo[1]+hi[1])/2)*k,(p.z-lo[2])*k+.12)) for p in N_]
        for i,(a,b) in enumerate(C['bars']): tube([N_[a],N_[b]],.085 if i in C.get('red',[]) else .055,rd if i in C.get('red',[]) else wh)
        for p in N_:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.12,location=p); o=bpy.context.object; o.data.materials.append(br); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    else:
        for y in(-D_,D_):
            B=[Vector((X(i),y,b0)) for i in range(N+1)]; P=[Vector((X(i),y,b0+T(i)-0.35)) for i in range(N+1)]
            for i in range(N): tube([B[i],B[i+1]],.05,wh)
            ch=[B[0]]+P[1:N]+[B[N]]
            for i,(a,b) in enumerate(zip(ch,ch[1:])):
                if i==5 and y<0:
                    m=(a+b)/2; tube([a,a*.8+b*.2+Vector((0,-.03,.1)),m+Vector((0,-.06,.2)),a*.2+b*.8+Vector((0,-.03,.1)),b],.062,rd)
                else: tube([a,b],.062,wh)
            for i in range(1,N): tube([P[i],B[i]],.026,wh)
            for i in range(1,N-1):
                a,b=(P[i],B[i+1]) if i<5 else (B[i],P[i+1]); bad=False
                if bad: m=(a+b)/2; tube([a,(a*3+b)/4+Vector((.2,-.1,.05)),m+Vector((.42,-.3,.12)),(a+b*3)/4+Vector((.2,-.1,.05)),b],.085,rd)
                else: tube([a,b],.03,wh)
            for p in ch+B[1:N]:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.095,location=p); o=bpy.context.object; o.data.materials.append(br); [setattr(q,'use_smooth',True) for q in o.data.polygons]
        for i in range(N+1): tube([(X(i),-D_,b0),(X(i),D_,b0)],.034,wh)
        for i in range(1,N): tube([(X(i),-D_,b0+T(i)-.35),(X(i),D_,b0+T(i)-.35)],.026,wh)
        for i in range(N): box(((X(i)+X(i+1))/2,0,b0+.1),(1.70,1.9,.04),dk,.01)
        for x in(X(0),X(N)): box((x,0,.39),(.9,3.0,.78),st,.03)
        lathe([(0,0),(.52,0),(.56,.04),(.56,.62),(.52,.68),(.2,.72),(.12,.8),(.12,.95),(.24,1.02),(.24,1.12),(.18,1.18),(0,1.2)],br,(X(5),0,b0+.13))
    light('AREA',(-9,-8,13),(0,0,1),2100,'#fff3e2',3); light('AREA',(12,-4,7),(0,0,1),300,'#dbe6ff',6); world('#dfe7f2',.62)
    camera((11.5,-23,9.2),(.5,0,2.2),39,shift=(-.075,.06)) if V!='close' else camera((4.6,-12.6,7.4),(.8,-1,3.72),46)
elif MODE=='paper':
    # 桌面上的纸：贴图来自 paper-*.png
    def tex(f,rough=.85):
        m=mat('#ffffff',rough); t=m.node_tree; e=t.nodes.new('ShaderNodeTexImage'); e.image=bpy.data.images.load(D+'/'+f); t.links.new(e.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; n.inputs['Detail'].default_value=6; k=t.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=.12; k.inputs['Distance'].default_value=.02; t.links.new(n.outputs[0],k.inputs['Height']); t.links.new(k.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']); return m
    def sheet(f,w,h,x,y,rz,curl=.5,z=.01):
        """右下角微微翘起"""
        nu,nv=80,60; v=[];uv=[]
        for j in range(nv+1):
            for i in range(nu+1):
                a,b=i/nu,j/nv; q=max(0,(a*.8+(1-b)*.6)-.86); v.append(((a-.5)*w,(b-.5)*h,z+curl*q*q*14+.03+.02*math.sin(a*5+b*3))); uv.append((a,b))
        o=mesh(v,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],tex(f)); l=o.data.uv_layers.new()
        for q in o.data.loops: l.data[q.index].uv=uv[q.vertex_index]
        o.modifiers.new('s','SOLIDIFY').thickness=.012; o.location=(x,y,0); o.rotation_euler=(0,0,math.radians(rz)); return o
    desk=mat(C['desk'],.8,bump=.12,scale=60); plane((-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0),desk)
    def pen(x,y,rz):
        root=bpy.data.objects.new('p',None); S.collection.objects.link(root); rd=mat(C['pen'],.22,.8); mt=mat('#c9cdd2',.2,0,1); k=mat('#1d1f24',.4)
        for pr,m in(([(0,0),(.03,.02),(.05,.12),(.17,.62),(.19,.66)],mt),([(.19,.66),(.225,.7),(.235,1.4),(.235,5.2),(.225,5.24)],rd),([(.225,5.24),(.245,5.26),(.245,5.42),(.225,5.44)],mt),([(.225,5.44),(.235,5.46),(.225,7.9),(.18,8.05),(0,8.08)],rd)):
            o=lathe(pr,m,(0,0,0)); o.parent=root
        c=tube([(.27,0,7.7),(.33,0,7.2),(.3,0,5.9)],.045,mt); c.parent=root
        root.rotation_euler=(math.radians(90),0,math.radians(rz)); root.location=(x,y,.25)
    if V=='': sheet('sheet-0.png',15.4,11,-1.2,-1.35,3.5); pen(7.6,-.6,14); camera((.1,-6.5,21),(.1,-.35,0),41)
    if V=='notes':
        for i in range(3): sheet(f'sheet-{i}.png',5.1,4.6,-5.75+i*5.75,.05*(i-1),(2.6,-1.8,1.4)[i],.22)
        camera((0,-4,21),(0,0,0),43)
    if V=='detail': sheet('sheet-0.png',15.4,8,0,-1.2,-2,.4); camera((0,-5.5,21),(0,-.75,0),43)
    light('AREA',(-13,11,13),(0,0,0),2300,'#fff1df',3.2); world('#c4d2e2',.5)
    bk=mat('#000000',1); [plane((-9+x,6,8),(-8.4+x,6,8),(-6+x,12,8),(-6.6+x,12,8),bk).__setattr__('visible_camera',False) for x in(0,2.2)]
elif MODE=='contour':
    # 一层层剪纸：每层是一张大纸，挖掉低于这一层的部分
    cols=C['colors']; NL=len(cols); W_,H_=28,17; GX,GY=280,170; R=random.Random(C['seed'])
    wells=[(R.uniform(1,8),R.uniform(-3.6,3.6),R.uniform(1.6,3.4),R.uniform(.5,1)) for _ in range(6)]+[(5.2,-.3,3.1,1.25)]; ph=[R.uniform(0,6.28) for _ in range(8)]
    def f(x,y):
        u=x+.5*math.sin(y*.9+ph[0])+.22*math.sin(y*2.3+ph[1]); v=y+.45*math.sin(x*.8+ph[2])+.2*math.sin(x*2.1+ph[3])
        d=sum(a*math.exp(-((u-p)**2+(v-q)**2)/(w*w)) for p,q,w,a in wells); d-=.62*math.exp(-((u-4.1)**2+(v-.9)**2)/.9)
        return max(0,d*(1/(1+math.exp(-(x+2.4)*1.7)))*max(0,min(1,(13.5-x)/2))*max(0,min(1,(8-abs(y))/1.5)))
    F=[[f((i/GX-.5)*W_,(j/GY-.5)*H_) for i in range(GX+1)] for j in range(GY+1)]; top=max(map(max,F)); TH=[(k+.45)/(NL-.4)*top*.86 for k in range(NL-1)]; dz=.17
    def loops(t):
        """沿等高线走一圈，返回闭合折线"""
        nx={}
        def cut(a,b):
            (i,j),(p,q)=min(a,b),max(a,b); va,vb=F[j][i],F[q][p]; k=(t-va)/(vb-va); return ((i,j),(p,q)),((i+(p-i)*k)/GX*W_-W_/2,(j+(q-j)*k)/GY*H_-H_/2)
        pos={}
        for j in range(GY):
            for i in range(GX):
                c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; b=[F[y][x]>t for x,y in c]
                if all(b) or not any(b): continue
                e=[]
                for k in range(4):
                    if b[k]!=b[(k+1)%4]: key,p=cut(c[k],c[(k+1)%4]); pos[key]=p; e.append((key,b[k]))
                outs=[k for k,s_ in e if s_]; ins=[k for k,s_ in e if not s_]
                for a_,b_ in zip(outs,ins): nx[a_]=b_
        L=[]
        while nx:
            a0,b0=nx.popitem(); q=[a0,b0]
            while q[-1] in nx: q.append(nx.pop(q[-1]))
            if len(q)>14: L.append([pos[k] for k in q[:-1]])
        return L
    for k in range(NL):
        z=-k*dz; cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.028; cu.bevel_depth=.006
        for pts in [[(-W_/2,-H_/2),(W_/2,-H_/2),(W_/2,H_/2),(-W_/2,H_/2)]]+(loops(TH[k]) if k<NL-1 else []):
            for _ in range(3 if len(pts)>4 else 0): pts=[((pts[i-1][0]+2*pts[i][0]+pts[(i+1)%len(pts)][0])/4,(pts[i-1][1]+2*pts[i][1]+pts[(i+1)%len(pts)][1])/4) for i in range(len(pts))]
            sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
            for q,p in zip(sp.points,pts): q.co=(*p,0,1)
        o=bpy.data.objects.new('c',cu); S.collection.objects.link(o); o.location=(0,0,z); cu.materials.append(mat(cols[k],.95,bump=.25,scale=14))
    if C['route']:
        P0=C['route']; pts=[]
        for a,b in zip(P0,P0[1:]):
            n=max(2,int(math.dist(a,b)/.12)); pts+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
        pts.append(tuple(P0[-1]))
        for _ in range(60): pts=[pts[0]]+[tuple((pts[i-1][m]+2*pts[i][m]+pts[i+1][m])/4 for m in(0,1)) for i in range(1,len(pts)-1)]+[pts[-1]]
        lv=lambda p:-sum(f(*p)>t for t in TH)*dz+.075
        hs=[lv(p) for p in pts]; hs=[max(hs[max(0,i-9):i+10]) for i in range(len(hs))]; hs=[sum(hs[max(0,i-7):i+8])/len(hs[max(0,i-7):i+8]) for i in range(len(hs))]
        rd=mat(C['accent'],.55); d=0; dash=[]
        for i,p in enumerate(pts):
            dash.append((*p,hs[i]))
            if len(dash)==4:
                if d%2==0: tube(dash,.035,rd)
                dash=[dash[-1]]; d+=1
        if d%2==0 and len(dash)>1: tube(dash,.035,rd)
        for p,h,c in((pts[0],hs[0],'#17323e'),(pts[-1],hs[-1],C['accent'])):  # 深的是起点，重点色是现在
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.15,location=(p[0],p[1],h+.09)); o=bpy.context.object; o.data.materials.append(mat(c,.25,.6)); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    if V=='close': camera((5.2,-8.6,8.2),(5.0,.1,-.5),58)
    else: camera((0,-2.6,21),(0,0,0),42)
    light('AREA',(-11,9,8),(1,0,0),2300,'#fff0dc',2.2); world('#c9d6e4',.55)
elif MODE=='knit':
    # 每一针都是真的线圈：两股斜着的毛线，每股由三根细线拧成
    im=bpy.data.images.load(D+'/pattern.png'); iw,ih=im.size; px=list(im.pixels); NX,NY=C['grid']; pal=C['colors']; sw,shh=1.0,.82
    lin3=[lin(h)[:3] for h in pal]; import colorsys
    def key(cx,cy):
        i=int((cx+.5)/NX*iw); j=ih-1-int((cy+.5)/NY*ih); k=(j*iw+i)*4; q=px[k:k+3]; return min(range(len(pal)),key=lambda n:sum((a-b)**2 for a,b in zip(q,[int(pal[n][m:m+2],16)/255 for m in(1,3,5)])))
    def leg(sgn,m):
        v=[];fa=[];n=26;r=7
        for st in range(3):
            base=len(v)
            for i in range(n+1):
                t=i/n; c=Vector((sgn*(.05+.36*t**.85),(-.62+1.36*t),.17*math.sin(math.pi*min(1,t*1.05))-.12*t)); an=t*5.2*sgn+st*2.094; ta=Vector((sgn*.36,1.36,0)).normalized(); s1=Vector((ta.y,-ta.x,0)); rr=.098*(1-.25*abs(2*t-1)**3); c=c+s1*math.cos(an)*rr+Vector((0,0,1))*math.sin(an)*rr
                for j in range(r):
                    b=j/r*6.283; v.append(tuple(c+s1*math.cos(b)*.118+Vector((0,0,1))*math.sin(b)*.118))
            fa+=[(base+i*r+j,base+i*r+(j+1)%r,base+(i+1)*r+(j+1)%r,base+(i+1)*r+j) for i in range(n) for j in range(r)]
        return v,fa
    me=[]
    for h in pal:
        m=mat(h,.95,bump=.9,scale=26); b=m.node_tree.nodes['Principled BSDF']
        if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value=.5; b.inputs['Sheen Roughness'].default_value=.4
        v1,f1=leg(1,m); v2,f2=leg(-1,m); o=mesh(v1+v2,f1+[tuple(i+len(v1) for i in q) for q in f2],m); me.append(o.data); [setattr(q,'use_smooth',True) for q in o.data.polygons]; bpy.data.objects.remove(o)
    pre=C.get('_offset',(0,0))
    for y in range(-3,NY+3):
        for x in range(-3,NX+3):
            k=key(min(max(x,0),NX-1),min(max(y,0),NY-1)); o=bpy.data.objects.new('s',me[k]); S.collection.objects.link(o); X_=(x-NX/2+.5)*sw; Y_=(NY/2-y-.5)*shh
            o.location=(X_+R.uniform(-.02,.02),Y_+R.uniform(-.015,.015),.35*math.sin(X_*.09+1)*math.cos(Y_*.13)+R.uniform(-.015,.015)); o.rotation_euler=(0,0,R.uniform(-.03,.03))
    plane((-90,-90,-.35),(90,-90,-.35),(90,90,-.35),(-90,90,-.35),mat(pal[0],1))
    w=NX*sw; camera((0,-w*.05,w*1.35),(0,0,0),36*1.35*1.015); light('AREA',(-w*.7,w*.5,w*.42),(0,0,0),w*w*13,'#fff0de',w*.12); world('#cdd6e2',.45)
elif MODE=='shelf':
    # 一排书：书脊贴图来自 book-*.png，第一本印着项目名
    B_=C['books']; x=-8.45; wood=mat(C['shelf'],.55,bump=.35,scale=5); plane((-30,-6,0),(30,-6,0),(30,9,0),(-30,9,0),wood); plane((-30,3.2,0),(30,3.2,0),(30,3.2,20),(-30,3.2,20),mat(C['wall'],.95))
    pg=mat('#e9e2d2',.95,bump=.5,scale=30)
    def book(i,b,x,w,h,dp,tilt,out):
        root=bpy.data.objects.new('b',None); S.collection.objects.link(root); m=mat(b['color'],.62,bump=.35,scale=55); t=m.node_tree
        sp=mat('#ffffff',.6,bump=.35,scale=55); t=sp.node_tree; e=t.nodes.new('ShaderNodeTexImage'); e.image=bpy.data.images.load(f'{D}/book-{i}.png'); t.links.new(e.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
        n=24; v=[];uv=[];c=.13*min(1,w)
        for j,z in((0,0),(1,h)):
            for q in range(n+1):
                a=q/n; v.append((a*w,-c*math.sin(math.pi*a)**.55,z)); uv.append((a,j))
        o=mesh(v,[(q,q+1,n+2+q,n+1+q) for q in range(n)],sp); l=o.data.uv_layers.new(); [setattr(l.data[q.index],'uv',uv[q.vertex_index]) for q in o.data.loops]; [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.parent=root
        def box(x0,x1,y0,y1,z0,z1,m,bv=.02):
            bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); q=bpy.context.object; q.scale=(x1-x0,y1-y0,z1-z0); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); q.data.materials.append(m); k=q.modifiers.new('b','BEVEL'); k.width=bv; k.segments=3; q.parent=root
        box(0,.07,0,dp,0,h,m); box(w-.07,w,0,dp,0,h,m); box(.07,w-.07,.02,dp-.12,.1,h-.1,pg,.005)
        v=[];fa=[]
        for z in(.004,h-.004):
            k=len(v); v+=[(q/n*w,-c*math.sin(math.pi*q/n)**.55,z) for q in range(n+1)]; fa.append(tuple(range(k,k+n+1)))
        o=mesh(v,fa,m); o.parent=root
        root.location=(x,-out,.0); root.rotation_euler=(0,math.radians(tilt),0)
    for i,b in enumerate(B_):
        w,h=b['w'],b['h']; tl=b.get('tilt',0); 
        if tl: x+=.12
        book(i,b,x,w,h,4.4,tl,b.get('out',0)+R.uniform(0,.1)); x+=w*math.cos(math.radians(tl))+.035+(h*math.sin(math.radians(tl)) if tl else 0)
    if V=='close': camera((-9.5,-15.5,8.6),(-1.3,-.4,3.0),40)
    else: camera((-1.6,-24,5.0),(0,0,4.02),48)
    light('AREA',(-10,-11,13),(0,0,3),2700,'#ffe9cf',3); light('AREA',(12,-10,7),(2,0,3),900,'#dfe4ea',7); world('#c4ccd4',.62)
elif MODE=='type':
    # 活字：一盘小字里嵌着几个大字
    fo=bpy.data.fonts.load(C['fontfile']); nm=[c for c in C['name'] if not c.isspace()]; fill=[c for c in C['text'] if not c.isspace()] or nm; n=len(nm); big=3 if n<5 else 2; GW,GH=26,15
    metal=mat(C['metal'],.42,0,.85,bump=.25,scale=9); ink=mat('#23262b',.5,0,.4); hot=mat(C['accent'],.34,0,.9,bump=.2,scale=9); hotf=mat(C['nameInk'],.45,.1,.0)
    plane((-40,-40,-.35),(40,-40,-.35),(40,40,-.35),(-40,40,-.35),mat('#1b1d20',1))
    x0=-(n*big)//2; y0=-1; used={(x0+k*big+i,y0+j) for k in range(n) for i in range(big) for j in range(big)}; cache={}
    def block(x,y,s_,ch,m,mf,z):
        key=(s_,m.name); 
        if key not in cache:
            bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(s_*.97,s_*.97,2); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); k=o.modifiers.new('b','BEVEL'); k.width=.03*s_**.5; k.segments=3; bpy.ops.object.modifier_apply(modifier='b'); cache[key]=o.data; bpy.data.objects.remove(o)
        o=bpy.data.objects.new('b',cache[key]); S.collection.objects.link(o); o.location=(x+s_/2,y+s_/2,z-1)
        if (ch,s_) not in cache:
            t=bpy.data.curves.new('t','FONT'); t.font=fo; t.body=ch; t.size=s_*.84; t.extrude=.045*s_**.6; t.bevel_depth=.008*s_; t.bevel_resolution=2; cache[(ch,s_)]=t; q=bpy.data.objects.new('t',t); S.collection.objects.link(q); bpy.context.view_layer.update(); bb=[Vector(c) for c in q.bound_box]; cache[(ch,s_,'c')]=((bb[0].x+bb[6].x)/2,(bb[0].y+bb[6].y)/2 if ord(ch)>0x2e80 else s_*.22); t.materials.append(mf); bpy.data.objects.remove(q)
        cx,cy=cache[(ch,s_,'c')]; q=bpy.data.objects.new('t',cache[(ch,s_)]); S.collection.objects.link(q); q.location=(x+s_/2-cx,y+s_/2-cy,z+.045*s_**.6)
    i=0
    for y in range(GH//2,-GH//2-1,-1):
        for x in range(-GW//2,GW//2+1):
            if (x,y) in used: continue
            block(x,y,1,fill[i%len(fill)],metal,ink,R.choice((0,0,.0,.03,.06,-.05))); i+=1
    for k,ch in enumerate(nm): block(x0+k*big,y0,big,ch,hot,hotf,.42)
    if V=='close': camera((-7.5,-9.5,7.5),(-.2,.3,0),62)
    else: camera((0,-9.6,17.5),(0,.35,0),46)
    light('AREA',(-10,7,8),(0,0,0),1500,'#fff0dd',2.6); light('AREA',(9,-9,9),(0,0,0),900,'#cfdcec',9); world('#c3cedb',.6)
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=8
P=bpy.context.preferences.addons['cycles'].preferences; 
for k in('METAL','OPTIX','CUDA','HIP','ONEAPI'):  # 有显卡就用，没有就用处理器
    try: P.compute_device_type=k
    except TypeError: continue
    P.get_devices(); G=[d for d in P.devices if d.type==k]
    if G: [setattr(d,'use',True) for d in G]; S.cycles.device='GPU'; break

S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure={'still':.35,'model':.5,'device':.1,'paper':1.15,'contour':.45,'knit':.45,'shelf':.35,'type':.35}[MODE]
S.render.resolution_x,S.render.resolution_y=RW,RH; S.render.filepath=out; bpy.ops.render.render(write_still=True)
