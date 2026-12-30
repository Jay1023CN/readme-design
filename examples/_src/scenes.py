"""样例头图背景。blender -b -P scenes.py -- out.png 宽 高 采样 plants|voxel|truss"""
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
    g=[mat(c,.32,.35,sss=.12) for c in('#2f7a45','#3f8f4c','#226339')]; g2=[mat(c,.35,.3,sss=.15) for c in('#5fae55','#74bb5a','#4d9c50')]; g3=[mat(c,.4,.2) for c in('#2c6650','#3b7d5c','#79a86a')]
    bark=mat('#6d4a34',.8); soil=mat('#33211a',1,bump=1,scale=30)
    def pot(x,y,r,h,m):
        lathe([(0,0),(r*.74,0),(r*.78,.03),(r*.98,h-.05),(r,h),(r*.95,h+.02),(r*.9,h-.03),(r*.86,h-.16)],m,(x,y,0)); lathe([(0,h-.13),(r*.88,h-.15)],soil,(x,y,0))
    on=lambda k: V in('',k)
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
        for i in range(11): leaf((x+R.uniform(-.3,.3),y+R.uniform(-.28,.28),.75),i*2.4,1.5-R.uniform(.02,.2),R.uniform(1.7,3.3),.17,g3[i%3],bl,.1,.35,R.uniform(-1.4,1.4),nu=26)
    if on('can'):
        can=mat('#ffd23e',.25,.8); lathe([(0,0),(.42,0),(.45,.03),(.4,.85),(.34,.9),(.3,.86)],can,(.95,-1.1,0)); tube([(1.3,-1.1,.25),(1.75,-1.12,.55),(2.0,-1.15,1.12)],.06,can); tube([(.6,-1.1,.2),(.05,-1.1,.5),(.6,-1.1,.86)],.045,can)
    light('SUN',(-7,-9,8.5),(4,2,1.5),6.5,'#ffe2b8',angle=.012); world('#ffc6b8',.42)
    bk=mat('#000000',1); o=Vector((-7,-9,8.5)); d=(Vector((4,2,1.5))-o).normalized(); rt=d.cross(Vector((0,0,1))).normalized(); up=rt.cross(d); c=Vector((3.4,3,3.1))-d*13
    def slab(u0,u1,v0,v1): 
        p=lambda u,v:c+rt*u+up*v; plane(p(u0,v0),p(u1,v0),p(u1,v1),p(u0,v1),bk).visible_camera=False
    slab(-30,-4.6,-20,20); slab(5.4,30,-20,20); slab(-5,6,3.5,20)
    for u in(-1.4,2.0): slab(u-.07,u+.07,-20,4)
    slab(-5,6,.6,.76)
    cx,cz,ln={'':(3.0,2.85,56),'fig':(5.35,2.95,104),'pilea':(2.75,1.35,190),'snake':(7.7,2.0,138),'can':(1.9,1.0,150)}[V]; camera((cx,-19,cz+.45),(cx,0,cz),ln)
elif MODE=='voxel':
    bg=mat('#3a22a8',1); plane((-90,-90,-6.5),(90,-90,-6.5),(90,90,-6.5),(-90,90,-6.5),bg)
    M={k:mat(c,.75) for k,c in dict(g='#7ccf5b',G='#64b94f',d='#9a5f44',D='#85503c',s='#6a5a78',S='#5a4b69',r='#443856',t='#8b5a3a',l='#4faf62',L='#68c56a',w='#ffffff',b='#2f6bff',k='#22203a',f='#ffcaa0',y='#ffc91f',m='#c9d3e6',p='#ff7a4d').items()}
    E={'c':mat('#12c9f5',.15,emit=1.1),'q':mat('#ff2476',.15,emit=1.1),'o':mat('#ffc02e',.2,emit=2.5)}
    def gem(p,k):
        x,y,z=p; free=[d for d in((0,-1,0),(-1,0,0),(0,0,1),(1,0,0),(0,1,0)) if not inside(x+d[0],y+d[1],z+d[2])]
        if not free: return
        n=Vector(free[0])
        for i in range(4):
            d=(n+Vector((R.uniform(-.55,.55),R.uniform(-.55,.55),R.uniform(-.55,.55)))).normalized(); h=R.uniform(.55,1.05) if i else 1.15; w=.2 if i else .27
            u=d.orthogonal().normalized(); v=d.cross(u); b=Vector(p)+n*.42
            ring=[b+(u*math.cos(a)+v*math.sin(a))*w for a in [j*math.pi/3 for j in range(6)]]; r2=[q+d*h*.68 for q in ring]
            mesh([*ring,*r2,b+d*h],[(j,(j+1)%6,6+(j+1)%6,6+j) for j in range(6)]+[(6+j,6+(j+1)%6,12) for j in range(6)],E[k],False)
    X,Y,Z=17,11,10; cave=lambda x,y,z:(((x-9.5)/6.0)**2+((y+.5)/7.6)**2+((z-3.6)/3.3)**2<1) or (((x-3.2)/2.6)**2+((y)/4.6)**2+((z-5.4)/1.7)**2<1)
    top=lambda x,y:Z-1+(1 if x>11 and y>5 else 0)+(1 if x>13 and y>7 else 0)-(1 if x<3 and y<4 else 0)
    inside=lambda x,y,z:0<=x<X and 0<=y<Y and 0<=z<=top(x,y) and not cave(x,y,z)
    for x in range(X):
        for y in range(Y):
            for z in range(top(x,y)+1):
                if not inside(x,y,z) or all(inside(x+a,y+b,z+c) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))): continue
                t=top(x,y); r=R.random(); k=('g' if r<.6 else 'G') if z==t else ('d' if r<.55 else 'D') if z>t-3 else ('s' if r<.5 else 'S' if r<.85 else 'r')
                exposed=any(cave(x+a,y+b,z+c) and 0<=y+b for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,0,1),(0,0,-1)))
                if z<=t-3 and R.random()<(.13 if exposed else .03): box((x,y,z),(1,1,1),M['s']); gem((x,y,z),'c' if R.random()<.55 else 'q'); continue
                box((x,y,z),(1,1,1),M[k])
    def fig(ox,oy,oz,u,L):
        for x,y,z,a,b,c,k in L: box((ox+x*u,oy+y*u,oz+z*u),(a*u,b*u,c*u),M[k] if k in M else E[k],.02)
    fz=min(z for z in range(9) if cave(9,2,z)) -.5
    fig(9,1.6,fz,.46,[(-.55,0,.5,.8,1,1,'k'),(.55,0,.5,.8,1,1,'k'),(0,0,1.9,2,1.2,1.8,'b'),(0,0,3.7,1.9,1.7,1.8,'f'),(-.4,-.88,3.7,.3,.1,.45,'k'),(.4,-.88,3.7,.3,.1,.45,'k'),(0,0,4.85,2.2,2,.6,'y'),(0,-.3,5.3,1.4,1.4,.5,'y'),(0,-1.15,5.0,.6,.4,.5,'o'),(-1.3,-.3,2.2,.6,.7,1.4,'b'),(1.3,-.6,2.5,.6,1.2,.7,'b'),(1.4,-1.5,3.0,.35,.35,4.2,'t'),(1.4,-1.5,5.1,2.8,.4,.5,'m'),(0,-1.5,4.75,.5,.4,.5,'m'),(2.8,-1.5,4.75,.5,.4,.5,'m')])
    fig(13,1.6,fz,.46,[(0,0,.9,2.6,1.8,1.4,'t'),(0,0,1.9,1.9,1.2,.7,'c'),(.5,-.2,2.3,.8,.8,.7,'q'),(-.8,-1,.35,.7,.3,.7,'k'),(.8,-1,.35,.7,.3,.7,'k')])
    box((6,3.4,fz+.45),(.16,.16,.9),M['t'],.02); box((6,3.4,fz+1.0),(.3,.3,.3),E['o'],.04)
    def tree(x,y,h):
        z=top(x,y)+.5; box((x,y,z+h/2),(.7,.7,h),M['t'])
        for a in range(-1,2):
            for b in range(-1,2):
                for c in range(3):
                    if abs(a)+abs(b)+(c==2)<3 and not(c==2 and abs(a)+abs(b)>1): box((x+a,y+b,z+h+c*.98),(1,1,1),M['l' if R.random()<.5 else 'L'],.06)
    tree(14,8,1.4); tree(3.5,8,1.5); z=top(8,7)+.5
    for i in range(3): box((8.5,7,z+.4+i*.0),(3,2.6,1.6),M['w'],.03) if i==0 else None
    for i in range(3): box((8.5,7,z+1.4+i*.42),(3.6-i*1.1,3,.44),M['p'],.03)
    box((8.5,5.66,z+.45),(.6,.1,.95),M['t'],.02); box((9.4,5.66,z+.7),(.45,.1,.45),E['o'],.02)
    light('SUN',(-6,-9,14),(6,4,0),4.6,'#ffe3bd',angle=.05); light('AREA',(26,-6,8),(9,4,3),1500,'#ff5fa8',8); world('#8f86ff',.75)
    for p,c,e in(((9,2.5,5.6),'#ff9d3c',420),((4,1,5.6),'#28c8ff',160)): light('POINT',p,(9,4,0),e,c)
    d=Vector((-.62,-1,.52)).normalized(); t=Vector((8.2,4,5.0)); camera(t+d*60,t,ortho=46 if not V else 17,shift=(-.2,.052) if not V else (0,0)) if not V else camera(Vector((9.3,3,3.4))+d*60,(9.3,3,3.4),ortho=17)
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
    camera((11.5,-23,9.2),(.5,0,2.2),43,shift=(-.06,.085)) if not V else camera((4.6,-12,7.4),(.7,-1,3.75),50)
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=8
P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); [setattr(d,'use',True) for d in P.devices]; S.cycles.device='GPU'
S.view_settings.view_transform='Standard' if MODE=='voxel' else 'AgX'; S.view_settings.look='None' if MODE=='voxel' else 'AgX - Medium High Contrast'; S.view_settings.exposure=-.1 if MODE=='voxel' else .25
S.render.resolution_x,S.render.resolution_y=RW,RH; S.render.filepath=out; bpy.ops.render.render(write_still=True)
