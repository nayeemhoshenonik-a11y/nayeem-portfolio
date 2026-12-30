import bpy,math,sys,random
import numpy as np
from mathutils import Vector,noise
R=random.Random(4)
mode,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])   # amb | l0 l1 l2 | depth | drape
AR=.71; H=round(W*AR)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.samples=SPP; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.02; C.max_bounces=7; C.diffuse_bounces=5; C.caustics_reflective=False; C.caustics_refractive=False; C.sample_clamp_indirect=6
S.render.resolution_x,S.render.resolution_y=W,H; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='16'; S.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
def link(o): S.collection.objects.link(o); return o
def mat(n,col,rough=.5,metal=0,sheen=0,sheenc=(1,1,1),emit=None,bump=None,wood=False,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Tint'].default_value=(*sheenc,1); b.inputs['Sheen Roughness'].default_value=.35
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    tc=nt.nodes.new('ShaderNodeTexCoord')
    if wood:
        mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=wood; n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=3; n1.inputs['Detail'].default_value=8; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.33; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=(*[c*.45 for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*1.5) for c in col],1)
        nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n1.inputs[0]); nt.links.new(n1.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bump[0]; n2.inputs['Detail'].default_value=4; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump[1]; bp.inputs['Distance'].default_value=.01; nt.links.new(tc.outputs['Object'],n2.inputs[0]); nt.links.new(n2.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    if n=='carpet': b.inputs['Specular IOR Level'].default_value=.08
    return m
BLUE=(.020,.036,.21); SH=(.22,.34,1)
velvet=mat('velvet',BLUE,.7,0,.7,SH,bump=(60,.25)); seatv=mat('seatv',(.022,.036,.22),.65,0,.9,SH,bump=(90,.2)); brass=mat('brass',(.83,.55,.22),.24,1); walnut=mat('walnut',(.12,.052,.024),.42,wood=(1,1,.12),coat=.25)
floorw=mat('floorw',(.10,.045,.022),.2,wood=(.15,2.2,1),coat=.5); dark=mat('dark',(.012,.013,.022),.8); wall=mat('wall',(.022,.026,.07),.85,bump=(25,.3)); carpet=mat('carpet',(.012,.017,.075),.95,0,.22,SH,bump=(120,.6)); shell=mat('shell',(.05,.022,.012),.35,wood=(1,1,.2),coat=.4)
amb=mode in('amb','drape','mask')
def E(c,s): return (c,s if amb else 0)
lampm=mat('lamp',(1,.7,.4),.5,emit=E((1,.56,.22),26)); foot=mat('foot',(1,.7,.4),.5,emit=E((1,.55,.2),30)); step=mat('step',(1,.7,.4),.5,emit=E((1,.6,.28),9))
def mesh(n,v,f,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); return link(bpy.data.objects.new(n,me))
def box(x0,x1,y0,y1,z0,z1,m,bev=0,n='b'):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh(n,v,f,m,False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4
    return o
def grid(fn,nu,nv,m,n='g'):
    v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; return mesh(n,v,f,m)
def tube(path,r,m,seg=8):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(path)-1)
    for p,q in zip(s.points,path): p.co=(*q,1)
    cu.materials.append(m); return link(bpy.data.objects.new('t',cu))
# ---- camera
CX,CY,CZ=0,-7.2,2.6; SW,SH_,SY,SZ=8.6,5.375,10.0,4.0
cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); S.camera=co; co.location=(CX,CY,CZ); co.rotation_euler=(math.pi/2,0,0); FW=15.36; cam.sensor_width=36; cam.lens=36*(SY-CY)/FW; cam.shift_y=(7.82-FW*AR/2-CZ)/FW; cam.clip_end=100
# ---- drapes
def drape(x0,x1,z0,z1,y,folds,amp,seed,tie=None,m=velvet,nu=420,nv=90):
    def f(u,v):
        z=z1+(z0-z1)*v; k=1; 
        if tie:
            t=tie; a=(z-t)/(z1-t) if z>t else (t-z)/(t-z0); k=.40+.60*(a**1.35 if z>t else .55*a**.8)
        x=x1+(x0-x1)*k*u if tie else x0+(x1-x0)*u; u0=u
        ph=folds*2*math.pi*u+.9*noise.noise(Vector((u*5+seed,v*1.4,seed)))
        s=math.sin(ph); s=math.copysign(abs(s)**.8,s)+.16*math.sin(ph*2.7+seed+2*v)+.07*math.sin(ph*5.3+3*v); am=amp*(.55+.45*k)*(1+.35*noise.noise(Vector((u*9,seed,0))))*(.8+.35*v)
        cu=0; tp=min(1,max(0,(u-.86)/.14)) if tie else 0; am*=1-.82*tp*tp*(3-2*tp); return (x+.05*math.cos(ph)*math.copysign(1,x1-x0 or 1)+cu*.16*math.copysign(1,x1),y-am*s*(1 if not tie else .9)+cu*.45-.03*noise.noise(Vector((u*14,v*5,seed))),z)
    return grid(f,nu,nv,m)
if mode=='drape':
    for o in(-1,1): drape(0 if o>0 else -5.7,5.7 if o>0 else 0,.72,7.25,8.95,19,.16,3)
    S.render.film_transparent=True
else:
    for o in(-1,1):
        drape(4.36*o,6.35*o,.72,7.6,9.05,9,.25,5,tie=2.35)
        # tie-back
        tube([(o*(6.38-.92*t),8.72-.20*math.sin(math.pi*t),2.45-.20*math.sin(math.pi*t*.9)) for t in[i/20 for i in range(21)]],.035,brass)
    # valance with a scalloped edge and a brass fringe
    n=6
    def val(u,v):
        x=-6.5+13*u; e=6.98+.0*x-.34*abs(math.sin(math.pi*n*u))**.8; z=8.2+(e-8.2)*v; uu=abs(u-.5); ph=2*math.pi*62*uu+.8*noise.noise(Vector((uu*20,v,1))); return (x,8.75-.075*math.sin(ph)*(.5+.5*v),z)
    grid(val,1100,30,velvet,'VAL')
    fr=tube([(x:=-6.5+13*u,8.66,6.96-.34*abs(math.sin(math.pi*n*u))**.8) for u in[i/360 for i in range(361)]],.028,brass); fr.name='VALf'
    # proscenium
    for o in(-1,1):
        box(*sorted((6.4*o,7.05*o)),8.7,9.6,-1,9,walnut,.03); 
        for x in(6.44,7.01): box(*sorted(((x-.018)*o,(x+.018)*o)),8.66,8.72,-1,9,brass)
    box(-12,12,10.35,10.5,-1,9,dark)
    # stage
    box(-7.2,7.2,8.25,10.4,-1.2,.70,floorw,.02); box(-7.2,7.2,8.2,8.27,.60,.68,brass); 
    box(-6.2,6.2,8.30,8.36,.70,.79,brass,.012); box(-6.1,6.1,8.37,8.40,.71,.735,foot)
    # side walls: fluted walnut below a dark plaster frieze, brass rails, sconces
    for o in(-1,1):
        box(*sorted((8.35*o,8.6*o)),-9,9,-2,9,wall)
        def wp(u,v,o=o): y=8.7-17.5*u; return (o*(8.30-.075*abs(math.sin(math.pi*110*u))),y,-1.6+6.9*v)
        grid(wp,1800,4,walnut); box(*sorted((8.16*o,8.3*o)),-9,8.7,5.3,5.42,brass,.01); box(*sorted((8.16*o,8.3*o)),-9,8.7,.9,.98,brass,.01)
        for y in(7.0,3.9,.8,-2.3):
            box(*sorted((8.02*o,8.26*o)),y-.09,y+.09,2.9,4.1,brass,.03); box(*sorted((7.93*o,8.04*o)),y-.055,y+.055,3.0,4.0,lampm,.04)
            if amb:
                for z,rx,p in((4.25,math.pi,210),(2.75,0,130)):
                    l=bpy.data.lights.new('sp','SPOT'); l.energy=p; l.color=(1,.55,.22); l.spot_size=math.radians(74); l.spot_blend=.9; l.shadow_soft_size=.06; lo=link(bpy.data.objects.new('sp',l)); lo.location=(8.0*o,y,z); lo.rotation_euler=(rx,(-.16 if z<3 else .16)*o,0)
    # ceiling and back so light bounces
    box(-9,9,-9,10.5,9,9.2,dark); box(-9,9,-9.4,-9.2,-2,9,dark)
    # raked floor and aisle
    zt=lambda y:.30+(6.5-y)*.082; fl=lambda y: zt(y)-1.08
    mesh('fl',[(-9,8.3,-.95),(9,8.3,-.95),(9,6.9,fl(6.9)),(-9,6.9,fl(6.9)),(-9,-9,fl(-9)),(9,-9,fl(-9))],[(0,1,2,3),(3,2,5,4)],carpet,False)
    # seats
    def rbox(w,h,d,r,m,n,bow=0,top=.0):
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
        for v in bm.verts: v.co=Vector((v.co.x*w*(1-top*(v.co.z>0)),v.co.y*d,v.co.z*h))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=6,profile=.6,affect='EDGES'); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return me
    back=rbox(.56,.62,.15,.07,seatv,'bk',top=.08); sh=rbox(.545,.50,.05,.024,shell,'sh',top=.06); arm=rbox(.075,.055,.44,.02,shell,'ar'); base=rbox(.52,.14,.44,.05,seatv,'ba'); leg=rbox(.05,.62,.34,.02,dark,'lg'); trim=rbox(.40,.012,.012,.004,brass,'tr')
    rows=9
    for k in range(rows):
        y=6.6-k*1.12; z0=zt(y); d=y-CY; half=d*.447+1.0; n=int(half/.66)+1
        for o in(-1,1):
            for i in range(n):
                x=o*(.95+.33+i*.655); bend=-.018*x*x*.55; yy=y+bend; zz=zt(yy)+ (0); yaw=-x*.02
                if abs(x)>7.9: continue
                for me,dx,dy,dz,rx in((back,0,0,-.31,.17),(sh,0,-.105,-.36,.17),(base,0,.30,-.62,-.05),(trim,0,-.137,-.155,.17)):
                    ob=link(bpy.data.objects.new('s',me)); ob.location=(x+dx,yy+dy*1.0,zz+dz); ob.rotation_euler=(-rx,0,yaw)
                for a in((-1,1) if i==0 and o>0 or i==n-1 else((1,) if o>0 else(-1,1) if i==0 else(-1,))):
                    ob=link(bpy.data.objects.new('a',arm)); ob.location=(x+a*.327,yy+.16,zz-.43); ob.rotation_euler=(0,0,yaw); ob=link(bpy.data.objects.new('l',leg)); ob.location=(x+a*.327,yy+.14,zz-.76); ob.rotation_euler=(0,0,yaw)
        # aisle step lights
        for o in(-1,1): box(*sorted((o*.86,o*.90)),y-.03,y+.10,fl(y)+.16,fl(y)+.20,step)
if amb:
    a=bpy.data.lights.new('f','AREA'); a.size=9; a.energy=230 if mode=='amb' else 60; a.color=(.32,.42,1); ao=link(bpy.data.objects.new('f',a)); ao.location=(0,1,8.6)
    a=bpy.data.lights.new('g','AREA'); a.shape='RECTANGLE'; a.size=11; a.size_y=.12; a.energy=95; a.color=(1,.55,.22); ao=link(bpy.data.objects.new('g',a)); ao.location=(0,8.32,.80); ao.rotation_euler=(math.radians(152),0,0); ao.visible_camera=False
    if mode=='amb':
        for o in(-1,1):
            for (px,py,pz),(tx,ty,tz),en,cl,sz in(((4.6*o,7.9,.95),(5.7*o,9.0,4.2),150,(1,.62,.32),62),((2.0*o,4.5,8.2),(5.6*o,9,4.6),900,(.42,.55,1),46)):
                l=bpy.data.lights.new('cs','SPOT'); l.energy=en; l.color=cl; l.spot_size=math.radians(sz); l.spot_blend=1; l.shadow_soft_size=.12; lo=link(bpy.data.objects.new('cs',l)); lo.location=(px,py,pz); lo.rotation_euler=(Vector((tx,ty,tz))-Vector((px,py,pz))).to_track_quat('-Z','Y').to_euler()
    if mode=='drape':
        a=bpy.data.lights.new('k','AREA'); a.size=3; a.energy=420; a.color=(.62,.7,1); ao=link(bpy.data.objects.new('k',a)); ao.location=(0,-2,8); ao.rotation_euler=(Vector((0,9,3.6))-Vector((0,-2,8))).to_track_quat('-Z','Y').to_euler()
if mode in('l0','l1','l2'):
    k=int(mode[1]); a=bpy.data.lights.new('s','AREA'); a.shape='RECTANGLE'; a.size=SW/3; a.size_y=SH_; a.energy=900; a.color=(1,1,1); ao=link(bpy.data.objects.new('s',a)); ao.location=((k-1)*SW/3,SY-.02,SZ); ao.rotation_euler=(-math.pi/2,0,0); ao.visible_camera=False
if mode!='drape': box(-SW/2,SW/2,SY+.0,SY+.05,SZ-SH_/2,SZ+SH_/2,dark,n='SCR')
if mode=='mask':
    def em(c):
        m=bpy.data.materials.new('e'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Specular IOR Level'].default_value=0; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=1; return m
    K,Rr,Gg=em((0,0,0)),em((1,0,0)),em((0,1,0))
    for o in S.objects:
        if o.type in('MESH','CURVE'): o.data.materials[0]=Rr if o.name.startswith('VAL') else Gg if o.name.startswith('SCR') else K
    S.view_settings.view_transform='Raw'; C.use_denoising=False; C.samples=32
if mode=='depth':
    m=bpy.data.materials.new('dp'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); cd=nt.nodes.new('ShaderNodeCameraData'); mt=nt.nodes.new('ShaderNodeMath'); mt.operation='DIVIDE'; mt.inputs[0].default_value=2.0; nt.links.new(cd.outputs['View Z Depth'],mt.inputs[1]); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(mt.outputs[0],em.inputs[0]); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],ou.inputs[0]); S.view_layers[0].material_override=m; S.view_settings.view_transform='Raw'; C.use_denoising=False; C.samples=8

if mode in('amb','l1','mask') : S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x=0; S.render.border_max_x=.5; S.render.border_min_y=0; S.render.border_max_y=1
S.render.filepath=f'r/{mode}.png'; bpy.ops.render.render(write_still=True); print('OK',mode,flush=True)
