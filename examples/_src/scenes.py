"""样例头图背景。blender -b -P scenes.py -- out.png 宽 高 采样 plants|console|truss"""
import bpy, math, random, sys
from mathutils import Vector, Matrix
out,RW,RH,SPP,MODE=sys.argv[sys.argv.index('--')+1:][:5]; RW,RH,SPP=int(RW),int(RH),int(SPP); MODE,_,V=MODE.partition(':')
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
    o=mesh(v,f,m); o.modifiers.new('s','SOLIDIFY').thickness=.012; o.modifiers.new('b','SUBSURF').render_levels=1; return o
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

if MODE=='plants':
    wall=mat('#e8896b',.9,bump=.25,scale=5); plane((-30,3,-1),(30,3,-1),(30,3,30),(-30,3,30),wall); plane((-30,-30,0),(30,-30,0),(30,3,0),(-30,3,0),wall)
    ov=lambda t: math.sin(math.pi*min(1,t*.97+.03))**.55*(.62+.5*t)
    rd=lambda t: math.sqrt(max(0,1-(2*t-1)**2)); bl=lambda t:(.55+.9*t if t<.4 else .91*(1-((t-.4)/.6)**2.2))
    g=[mat(c,.32,.35,sss=.12) for c in('#2f7a45','#3f8f4c','#226339')]; g2=[mat(c,.35,.3,sss=.15) for c in('#5fae55','#74bb5a','#4d9c50')]; g3=[mat(c,.42,.2,sss=.1) for c in('#4c9a6c','#5fae78','#a5cc7c')]
    def striped():
        m=mat('#3f8a5f',.45,.15); t=m.node_tree; g=t.nodes.new('ShaderNodeNewGeometry'); w=t.nodes.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=1.7; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=2.5
        c=t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=lin('#2f7a55'); c.color_ramp.elements[1].color=lin('#a9d6a0'); c.color_ramp.elements[0].position=.35; c.color_ramp.elements[1].position=.8
        t.links.new(g.outputs['Position'],w.inputs['Vector']); t.links.new(w.outputs['Fac'],c.inputs[0]); t.links.new(c.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); return m
    sm=striped(); ye=mat('#f0d566',.45,.15)
    bark=mat('#6d4a34',.8); soil=mat('#33211a',1,bump=1,scale=30)
    def pot(x,y,r,h,m):
        lathe([(0,0),(r*.74,0),(r*.78,.03),(r*.98,h-.05),(r,h),(r*.95,h+.02),(r*.9,h-.03),(r*.86,h-.16)],m,(x,y,0)); lathe([(0,h-.13),(r*.88,h-.15)],soil,(x,y,0))
    on=lambda k: V in('',k) or (V=='today' and k in('fig','can'))
    if on('fig'):
        x,y=5.2,.6; pot(x,y,.85,1.25,mat('#1d3fae',.18,1)); tube([(x,y,1),(x+.08,y,2.4),(x-.08,y,3.9),(x+.05,y,5.3)],.06,bark)
        for i in range(17):
            z=1.9+i*.215; leaf((x+.03*math.sin(z*2),y,z),i*2.4,.95-.02*i+R.uniform(-.1,.15),1.45-.028*i,.47-.008*i,g[i%3],ov,1.5,.18,wave=.05)
    if on('pilea'):
        x,y=2.75,-.7; pot(x,y,.62,.78,mat('#f6f1ee',.35,.5))
        for i in range(30):
            a=i*2.4; q=(i/30)**.6; h=.75+1.25*(1-q*.75)+R.uniform(-.1,.1); rr=.18+q*1.0; e=(x+rr*math.cos(a),y+rr*math.sin(a),.7+h*.75)
            tube([(x,y,.7),(x+rr*.45*math.cos(a),y+rr*.45*math.sin(a),.7+h*.6),e],.014,g2[1]); r=R.uniform(.24,.34)
            leaf((e[0]-r*.7*math.cos(a),e[1]-r*.7*math.sin(a),e[2]+.03),a,.35-q*.7,r*2,r,g2[i%3],rd,.35,-.08,nu=14)
    if on('snake'):
        x,y=7.7,-.2; pot(x,y,.72,.95,mat('#ffc9d6',.4,.4))
        for i in range(12):
            l=leaf((x+R.uniform(-.3,.3),y+R.uniform(-.28,.28),.75),-1.57+R.uniform(-1.3,1.3),1.52-R.uniform(.0,.2),R.uniform(1.8,3.4),.23,sm,bl,.08,.22,R.uniform(-.7,.7),nu=26,nv=12)
            l.data.materials.append(ye)
            for k,p in enumerate(l.data.polygons): p.material_index=1 if k%12 in(0,11) else 0
    if on('can'):
        k=1.3 if V=='today' else 0; j=.9 if V=='today' else 0; can=mat('#ffd23e',.25,.8); lathe([(0,0),(.42,0),(.45,.03),(.4,.85),(.34,.9),(.3,.86)],can,(.95+k,-1.1-j,0)); tube([(1.3+k,-1.1-j,.25),(1.75+k,-1.12-j,.55),(2.0+k,-1.15-j,1.12)],.06,can); tube([(.6+k,-1.1-j,.2),(.05+k,-1.1-j,.5),(.6+k,-1.1-j,.86)],.045,can)
    light('SUN',(-7,-9,8.5),(4,2,1.5),6.5,'#ffe2b8',angle=.012); world('#ffc6b8',.42); light('AREA',(9,-9,4),(7.7,0,1.8),260,'#fff0d8',3)
    bk=mat('#000000',1); o=Vector((-7,-9,8.5)); d=(Vector((4,2,1.5))-o).normalized(); rt=d.cross(Vector((0,0,1))).normalized(); up=rt.cross(d); c=Vector((3.4,3,3.1))-d*13
    def slab(u0,u1,v0,v1): 
        p=lambda u,v:c+rt*u+up*v; plane(p(u0,v0),p(u1,v0),p(u1,v1),p(u0,v1),bk).visible_camera=False
    slab(-30,-4.6,-20,20); slab(5.4,30,-20,20); slab(-5,6,3.5,20)
    for u in(-1.4,2.0): slab(u-.07,u+.07,-20,4)
    slab(-5,6,.6,.76)
    cx,cz,ln={'':(3.0,2.68,54),'fig':(5.35,2.95,104),'pilea':(2.75,1.35,190),'snake':(7.7,2.0,138),'today':(2.35,1.62,58)}[V]; camera((cx,-19,cz+.45),(cx,0,cz),ln)
elif MODE=='console':
    bg=mat('#5a35e0',.9)
    n=20; prof=[(-60,-.0)]+[(9+8*math.sin(a),8-8*math.cos(a)) for a in [i*math.pi/2/n for i in range(n+1)]]+[(17,90)]; v=[]
    for y,z in prof: v+=[(-120,y,z),(120,y,z)]
    mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],bg)
    M={k:mat(c,.7) for k,c in dict(g='#8bdc58',G='#6fc74c',d='#b0683f',D='#9a5836',s='#7b6a96',S='#6a5a86',r='#594a75',t='#8b5a3a',l='#46b765',L='#62cc74',w='#fff4e2',b='#2f6bff',k='#22203a',f='#ffcaa0',y='#ffc91f',m='#dfe7f5',p='#ff6a4a',c='#ffffff').items()}
    E={'c':mat('#19cdf7',.12,.5,emit=.35),'q':mat('#ff2f7e',.12,.5,emit=.35),'o':mat('#ffc638',.2,emit=3)}
    sh=mat('#ffd02a',.38,.5); bz=mat('#241a4d',.35,.6)
    X0,X1,Z0,Z1=0,16,4.2,14.2
    def rbox(c,sz,bv,m,seg=10):
        bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=seg; o.data.materials.append(m); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
    def hole(o,c,sz,bv):
        k=rbox(c,sz,bv,bz); k.hide_render=True; k.hide_viewport=True; q=o.modifiers.new('h','BOOLEAN'); q.object=k; q.operation='DIFFERENCE'; q.solver='EXACT'
    B=rbox((8,2.6,9.1),(28.4,7.4,15.2),1.7,sh); hole(B,(8,0.4,9.2),(18.2,3.2,12.2),.55)
    F=rbox((8,1.2,9.2),(18.1,2.2,12.1),.5,bz); hole(F,(8,0,9.2),(16.0,9.4,10.0),.35); hole(B,(8,2.4,9.2),(16.0,6.6,10.0),.3)
    for o_ in(B,F): o_.modifiers.new('w','WEIGHTED_NORMAL').weight=100
    for a,b in(((2.9,.5,.95),0),((.95,.5,2.9),0)): rbox((-3.4,-1.25,10.6),a,.16,bz,4)
    for p,m in(((18.7,-1.2,9.7),E['q']),((20.3,-1.2,11.5),E['c'])):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.95,depth=.7,location=p,rotation=(math.pi/2,0,0)); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=.16; b.segments=5; o.data.materials.append(mat('#ff2f7e' if p[0]<19 else '#19cdf7',.25,.7)); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    for i in range(4): rbox((18.4+i*.75,-1.12,5.0),(.26,.3,1.7),.12,bz,4)
    # 屏幕里的世界
    plane((X0-.5,5.4,3),(X1+.5,5.4,3),(X1+.5,5.4,16),(X0-.5,5.4,16),mat('#7fd6ff',1,emit=.75))
    if V=='s1': H0=11
    plane((X0-.5,5.1,3),(X1+.5,5.1,3),(X1+.5,5.1,11.3),(X0-.5,5.1,11.3),mat('#594a75',1))
    H=[11,11,11,11,11,11,11,11,11,11,11,11,12,12,12,12] if V!='s1' else [11]*16
    cave=lambda x,y,z: ((x+.5-8.1)/6.3)**2+((z-7.45)/2.55)**2<1 and y<4 and z>=5 and V not in('s1','s2')
    solid=lambda x,y,z: 0<=x<16 and 0<=y<6 and 4<=z<=H[x]+(1 if y>3 and x>10 and V!='s1' else 0) and not cave(x,y,z)
    for x in range(16):
        for y in range(6):
            for z in range(4,14):
                if not solid(x,y,z) or all(solid(x+a,y+b,z+c) for a,b,c in((0,-1,0),(0,0,1),(0,0,-1),(1,0,0),(-1,0,0))): continue
                t=H[x]+(1 if y>3 and x>10 and V!='s1' else 0); q=R.random()
                box((x+.5,y+.1,z+.5),(1.0,1.0,1.0),M[('g' if q<.6 else 'G') if z==t else ('d' if q<.6 else 'D') if z>t-2 else ('s' if q<.5 else 'S' if q<.85 else 'r')],.035)
    def crystals(x,y,z,up,k,n=5,s=1.0):
        for i in range(n):
            d=Vector((R.uniform(-.5,.5)*(i>0),R.uniform(-.35,.2)*(i>0),up)).normalized(); h=s*(1.35 if i==0 else R.uniform(.6,1.05)); w=s*(.24 if i==0 else .17)
            u=d.orthogonal().normalized(); v=d.cross(u); b=Vector((x+(R.uniform(-.4,.4) if i else 0)*s,y+(R.uniform(-.25,.25) if i else 0),z))-d*.3
            q=[b+(u*math.cos(a)+v*math.sin(a))*w for a in [j*math.pi/3 for j in range(6)]]; q2=[p+d*(h*.72+.3) for p in q]
            mesh([*q,*q2,b+d*(h+.3)],[(j,(j+1)%6,6+(j+1)%6,6+j) for j in range(6)]+[(6+j,6+(j+1)%6,12) for j in range(6)],E[k],False)
    fl=lambda x: next(z for z in range(4,9) if cave(int(x),0,z)); ce=lambda x: next(z for z in range(11,4,-1) if cave(int(x),0,z))+1
    if V not in('s1','s2'):
     for x,k,s_,y in((3.6,'c',1.1,1.0),(5.0,'q',.75,2.8),(10.9,'q',1.25,1.8),(12.4,'c',.95,1.0)): crystals(x,y,fl(x),1,k,6,s_)
     for x,k,s_,y in((6.3,'q',.7,1.8),(9.6,'c',.8,2.4),(11.6,'q',.6,1.4)): crystals(x,y,ce(x),-1,k,5,s_)
    def bx(o,p,sz,m,ry=0):
        b=box((o[0]+p[0],o[1]+p[1],o[2]+p[2]),sz,M[m] if m in M else E[m],.03); b.rotation_euler=(0,ry,0); return b
    o=(7.6,.9,fl(7)) if V not in('s1','s2') else (11.4 if V=='s2' else 8.0,1.2,12); u=.5 if V not in('s1','s2') else .33
    for x,y,z,a,b,c,k in [(-.5,0,.45,.8,1,.9,'k'),(.5,0,.45,.8,1,.9,'k'),(0,0,1.7,2,1.2,1.7,'b'),(0,0,3.5,2.1,1.8,1.9,'f'),(-.45,-.93,3.5,.32,.1,.5,'k'),(.45,-.93,3.5,.32,.1,.5,'k'),(0,0,4.7,2.5,2.2,.6,'y'),(0,0,5.2,1.7,1.6,.6,'y'),(0,-1.1,5.0,.7,.4,.6,'o'),(-1.3,-.1,1.6,.55,.8,1.5,'b'),(-1.3,-.1,.75,.55,.8,.4,'f')]: bx(o,(x*u,y*u,z*u),(a*u,b*u,c*u),k)
    bx(o,(1.45*u,-.5*u,2.5*u),(1.2*u,.7*u,.6*u),'b',-.5); bx(o,(2.05*u,-.6*u,2.85*u),(.55*u,.75*u,.55*u),'f')
    a=.5; hx,hz=2.05,2.85; dx,dz=math.sin(a),math.cos(a); bx(o,((hx+dx*.9)*u,-.6*u,(hz+dz*.9)*u),(.3*u,.32*u,4.4*u),'t',a)
    tx,tz=hx+dx*3.1,hz+dz*3.1
    P0=lambda q: Vector((o[0]+(tx+math.cos(a)*q)*u,o[1]-.6*u,o[2]+(tz-math.sin(a)*q-q*q*.2)*u)); tube([P0(q) for q in(-1.6,-.8,0,.8,1.6)],.21*u,M['m'])
    zt=12
    if V!='s1': 
        box((7.4,1.8,zt+.5),(2.6,2.2,1.0),M['w'],.03); [box((7.4,1.8,zt+1.2+i*.32),(3.2-i*.95,2.6,.34),M['p'],.03) for i in range(3)]; box((7.0,.68,zt+.42),(.55,.1,.84),M['t'],.02); box((8.2,.68,zt+.65),(.45,.1,.45),E['o'],.02)
    for x,y,zb in(((2.6,1.6,12),) if V!='s1' else ()):
        box((x,y,zb+.4),(.4,.4,.9),M['t'],.02); [box((x+a_*.62,y+b_*.62,zb+.85+c_*.5),(.64,.64,.64),M['l' if R.random()<.5 else 'L'],.04) for a_ in(-1,0,1) for b_ in(-1,0,1) for c_ in range(2) if abs(a_)+abs(b_)+c_<3]
    # 掉到桌上的东西
    if not V:
        for x,y,rz,k in((2.2,-6.5,.4,'d'),(4.2,-7.6,-.3,'g'),(17.4,-6.6,.7,'s')): q=box((x,y,.72),(1.4,1.4,1.4),M[k],.06); q.rotation_euler=(0,0,rz)
        crystals(6.6,-6.4,0,1,'c',6,1.3); crystals(15,-6.8,0,1,'q',6,1.2)
    light('AREA',(-14,-24,30),(8,0,8),11500,'#fff4e6',10); light('AREA',(34,-10,14),(10,0,8),2600,'#ff7ab8',9); world('#9a86ff',.6)
    light('POINT',(8.2,-.4,7.6),(8,2,6),190,'#ffc070'); light('POINT',(4.6,.2,6.6),(4,2,6),50,'#28c8ff'); light('POINT',(11.4,.2,6.6),(11,2,6),50,'#ff4f90')
    if V: camera((8,-60,9.6),(8,0,9.2),141)
    else: camera((-4,-52,17),(8,0,8.3),41,shift=(-.187,.0))
elif MODE=='truss':
    fl=mat('#1546c0',.55,bump=.08,scale=60); 
    v=[];n=24
    prof=[(-40,0)]+[(9+5*math.sin(a),5-5*math.cos(a)) for a in [i*math.pi/2/n for i in range(n+1)]]+[(14,60)]
    for y,z in prof: v+=[(-80,y,z),(80,y,z)]
    mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],fl)
    wh=mat('#f7f8ff',.38,.3); br=mat('#ffb21f',.22,1); rd=mat('#ff3a22',.3,.6); N=10; X=lambda i:(i-5)*1.75; T=lambda i:1.2+2.9*math.sin(math.pi*i/N); D=1.15; b0=.95
    for y in(-D,D):
        B=[Vector((X(i),y,b0)) for i in range(N+1)]; P=[Vector((X(i),y,b0+T(i)-0.35)) for i in range(N+1)]
        for i in range(N): tube([B[i],B[i+1]],.085,wh)
        ch=[B[0]]+P[1:N]+[B[N]]
        for i,(a,b) in enumerate(zip(ch,ch[1:])):
            if i==5 and y<0:
                m=(a+b)/2; tube([a,a*.8+b*.2+Vector((0,-.05,.2)),m+Vector((0,-.12,.46)),a*.2+b*.8+Vector((0,-.05,.2)),b],.125,rd)
            else: tube([a,b],.105,wh)
        for i in range(1,N): tube([P[i],B[i]],.05,wh)
        for i in range(1,N-1):
            a,b=(P[i],B[i+1]) if i<5 else (B[i],P[i+1]); bad=False
            if bad: m=(a+b)/2; tube([a,(a*3+b)/4+Vector((.2,-.1,.05)),m+Vector((.42,-.3,.12)),(a+b*3)/4+Vector((.2,-.1,.05)),b],.085,rd)
            else: tube([a,b],.06,wh)
        for p in ch+B[1:N]:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.17,location=p); o=bpy.context.object; o.data.materials.append(br); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    for i in range(N+1): tube([(X(i),-D,b0),(X(i),D,b0)],.06,wh)
    for i in range(1,N): tube([(X(i),-D,b0+T(i)-.35),(X(i),D,b0+T(i)-.35)],.05,wh)
    for i in range(N): box(((X(i)+X(i+1))/2,0,b0+.1),(1.62,1.9,.05),wh,.01)
    for x in(X(0),X(N)): box((x,0,.39),(.9,3.1,.78),wh,.05)
    lathe([(0,0),(.52,0),(.56,.04),(.56,.62),(.52,.68),(.2,.72),(.12,.8),(.12,.95),(.24,1.02),(.24,1.12),(.18,1.18),(0,1.2)],br,(X(5),0,b0+.13))
    light('AREA',(-9,-8,13),(0,0,1),2600,'#fff1dc',2.2); light('AREA',(12,-4,7),(0,0,1),500,'#8fb4ff',6); world('#5b86ff',.45)
    camera((11.5,-23,9.2),(.5,0,2.2),39,shift=(-.075,.06)) if not V else camera((4.6,-12,7.4),(.7,-1,3.75),50)
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=8
P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); [setattr(d,'use',True) for d in P.devices]; S.cycles.device='GPU'
S.view_settings.view_transform='Standard' if MODE=='console' else 'AgX'; S.view_settings.look='None' if MODE=='console' else 'AgX - Medium High Contrast'; S.view_settings.exposure=-.1 if MODE=='console' else .25
S.render.resolution_x,S.render.resolution_y=RW,RH; S.render.filepath=out; bpy.ops.render.render(write_still=True)
