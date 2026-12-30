import bpy,math,random,bmesh,json,sys
from mathutils import Vector,noise
def reset(W,H,spp,transparent=False,bounces=7,look='Standard',adapt=.02):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.samples=spp; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_quality='BALANCED'; C.denoising_prefilter='FAST'; C.use_adaptive_sampling=True; C.adaptive_threshold=adapt; C.max_bounces=bounces; C.diffuse_bounces=4; C.caustics_reflective=False; C.caustics_refractive=False; C.sample_clamp_indirect=5
    S.render.resolution_x,S.render.resolution_y=W,H; S.render.image_settings.file_format='PNG'; S.view_settings.view_transform=look; S.render.film_transparent=transparent; S.render.use_persistent_data=True
    if transparent: S.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    return S
def link(o): bpy.context.scene.collection.objects.link(o); return o
def sky(stops,strength=1,sat=1):   # stops: [(z -1..1, colour)]
    nt=bpy.context.scene.world.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0])
    e=rp.color_ramp.elements; e[0].position=(stops[0][0]+1)/2; e[0].color=(*stops[0][1],1); e[1].position=(stops[-1][0]+1)/2; e[1].color=(*stops[-1][1],1)
    for z,c in stops[1:-1]: n=e.new((z+1)/2); n.color=(*c,1)
    nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
def mat(n,col,rough=.5,metal=0,coat=0,sheen=None,emit=None,bump=None,wood=None,spec=None,trans=0,ior=1.45,sss=0,only_seen=False,mottle=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['IOR'].default_value=ior
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06
    if sheen: I['Sheen Weight'].default_value=sheen[0]; I['Sheen Tint'].default_value=(*sheen[1],1); I['Sheen Roughness'].default_value=.35
    if spec is not None: I['Specular IOR Level'].default_value=spec
    if trans: I['Transmission Weight'].default_value=trans
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.1,.06,.04)
    if emit: I['Emission Color'].default_value=(*emit[0],1); I['Emission Strength'].default_value=emit[1]
    if only_seen and emit:   # seen by the eye and in reflections, casts no diffuse light (cheap bulbs)
        lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'; nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(lp.outputs['Is Glossy Ray'],mx.inputs[1]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=emit[1]; nt.links.new(mx.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],I['Emission Strength']); m.cycles.emission_sampling='NONE'
    tc=nt.nodes.new('ShaderNodeTexCoord')
    def ntex(scale,detail,mapping=None):
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail
        if mapping: mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=mapping; nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0])
        else: nt.links.new(tc.outputs['Object'],t.inputs[0])
        return t
    def ramp(t,a,b_,p0=.35,p1=.68): r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=p0; e[1].position=p1; e[0].color=(*a,1); e[1].color=(*b_,1); nt.links.new(t.outputs[0],r.inputs[0]); return r
    if wood: r=ramp(ntex(3,8,wood),[c*.45 for c in col],[min(1,c*1.5) for c in col]); nt.links.new(r.outputs[0],I['Base Color'])
    if mottle: r=ramp(ntex(mottle,4),[c*.8 for c in col],[min(1,c*1.12) for c in col]); nt.links.new(r.outputs[0],I['Base Color'])
    if bump: t=ntex(bump[0],4); p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump[1]; p.inputs['Distance'].default_value=.01; nt.links.new(t.outputs[0],p.inputs['Height']); nt.links.new(p.outputs[0],I['Normal'])
    return m
def mesh(n,v,f,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); return link(bpy.data.objects.new(n,me))
def box(x0,x1,y0,y1,z0,z1,m,bev=0,seg=4):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; o=mesh('b',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.harden_normals=False; [p.__setattr__('use_smooth',True) for p in o.data.polygons]
    return o
def lathe(prof,m,axis='Z',loc=(0,0,0),seg=96,sharp=38,teeth=0,parent=None):
    v=[];f=[]; n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,h in prof: rr=r*(1-.035*(i%2)) if teeth else r; p=(rr*math.cos(a),rr*math.sin(a),h); v.append({'Z':p,'X':(p[2],p[0],p[1]),'Y':(p[0],p[2],p[1])}[axis])
    for i in range(seg):
        j=(i+1)%seg; f+=[(i*n+k,j*n+k,j*n+k+1,i*n+k+1) for k in range(n-1)]
    o=mesh('l',v,f,m); o.location=loc; e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(sharp); return o
def ball(loc,r,m,seg=24,sc=(1,1,1)):
    n=max(6,seg//2); o=lathe([(r*math.sin(math.pi*i/n),-r*math.cos(math.pi*i/n)) for i in range(n+1)],m,'Z',loc,seg,180); o.scale=sc; return o
def tube(path,r,m,cyc=False,res=4,flat=None,taper=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    if flat: cu.extrude=flat
    s=cu.splines.new('POLY'); s.points.add(len(path)-1); s.use_cyclic_u=cyc
    for i,(p,q) in enumerate(zip(s.points,path)): p.co=(*q,1); p.radius=taper(i/(len(path)-1)) if taper else 1
    cu.materials.append(m); s.use_smooth=True; return link(bpy.data.objects.new('t',cu))
def spl(P,n=12,cyc=False):   # catmull-rom through 2D/3D points
    o=[]; N=len(P); D=len(P[0]); R=range(N if cyc else N-1)
    g=(lambda i:P[i%N]) if cyc else (lambda i:P[min(N-1,max(0,i))])
    for i in R:
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n): t=k/n; o.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(D)))
    return o if cyc else o+[tuple(P[-1])]
def shape(rings,depth,m,loc=(0,0,0),k=1,bev=0,rot=(math.pi/2,0,0),side=None):   # flat outline(s) extruded: rings=[outer,hole,...]
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bev; cu.bevel_resolution=3
    for r in rings:
        s=cu.splines.new('POLY'); s.points.add(len(r)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,r): p.co=(q[0]*k,q[1]*k,0,1)
    cu.materials.append(m); o=link(bpy.data.objects.new('s',cu)); o.rotation_euler=rot; o.location=loc; return o
def inst(o,loc,rot=None,sc=None): c=link(o.copy()); c.location=loc; c.rotation_euler=rot or o.rotation_euler; c.scale=sc or o.scale; return c
def area(loc,to,sx,sy,e,c=(1,1,1),vis=False,spread=None):
    a=bpy.data.lights.new('a','AREA'); a.shape='RECTANGLE'; a.size=sx; a.size_y=sy; a.energy=e; a.color=c
    if spread: a.spread=math.radians(spread)
    o=link(bpy.data.objects.new('a',a)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=vis; o.visible_glossy=True; return o
def spot(loc,to,e,deg,c=(1,1,1),soft=.05,blend=.8):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.color=c; l.spot_size=math.radians(deg); l.spot_blend=blend; l.shadow_soft_size=soft; o=link(bpy.data.objects.new('sp',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(loc,e,c,soft=.08): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=soft; o=link(bpy.data.objects.new('p',l)); o.location=loc; return o
def camera(loc,fw,dist,sx=0,sy=0,look=None,lens=None):   # looks along +y; fw = width seen at distance dist
    S=bpy.context.scene; c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); S.camera=o; o.location=loc; c.clip_end=400; c.sensor_width=36
    if look is None: o.rotation_euler=(math.pi/2,0,0); c.lens=36*dist/fw; c.shift_x=sx/fw; c.shift_y=sy/fw
    else: o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens or 50
    return o
def proj(p):   # to 0..1 of the frame, from the top left
    from bpy_extras.object_utils import world_to_camera_view as w; S=bpy.context.scene; bpy.context.view_layer.update(); v=w(S,S.camera,Vector(p)); return round(v.x,5),round(1-v.y,5)
def render(path): S=bpy.context.scene; S.render.filepath=path; bpy.ops.render.render(write_still=True); print('OK',path.split('/')[-1],flush=True)
def rpoly(P,r,n=7):   # round the corners of an outline
    o=[]; N=len(P)
    for i in range(N):
        a,b,c=Vector((*P[i-1],0)),Vector((*P[i],0)),Vector((*P[(i+1)%N],0)); u,v=(a-b),(c-b); k=min(r,u.length*.48,v.length*.48); p,q=b+u.normalized()*k,b+v.normalized()*k
        for j in range(n+1): t=j/n; w=p*(1-t)**2+b*2*t*(1-t)+q*t*t; o.append((w.x,w.y))
    return o
def thin(n,tint=(1,1,1),refl=.10,rough=.02,ior=1.5):   # clear thin plastic or water: lets light through, only its shine shows
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); ou=nt.nodes.new('ShaderNodeOutputMaterial'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=ior; ad=nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value=refl; nt.links.new(fr.outputs[0],ad.inputs[0]); lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nv=nt.nodes.new('ShaderNodeMath'); nv.operation='SUBTRACT'; nv.inputs[0].default_value=1; nt.links.new(lp.outputs['Is Shadow Ray'],nv.inputs[1]); nt.links.new(ad.outputs[0],mu.inputs[0]); nt.links.new(nv.outputs[0],mu.inputs[1]); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); return m
