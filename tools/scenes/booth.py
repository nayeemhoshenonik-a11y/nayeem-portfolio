import bpy,math,sys,random,bmesh
from mathutils import Vector
part,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.samples=SPP; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.015; C.max_bounces=6
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Standard'; S.render.film_transparent=True
def link(o): S.collection.objects.link(o); return o
def mat(n,col,rough=.4,metal=0,coat=0,emit=None,bump=None,aniso=0,rings=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    tc=nt.nodes.new('ShaderNodeTexCoord')
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bump[0]; t.inputs['Detail'].default_value=3; p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump[1]; p.inputs['Distance'].default_value=.01; nt.links.new(tc.outputs['Object'],t.inputs[0]); nt.links.new(t.outputs[0],p.inputs['Height']); nt.links.new(p.outputs[0],b.inputs['Normal'])
    if rings:
        sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); cx=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sx.outputs[0],cx.inputs[0]); nt.links.new(sx.outputs[2],cx.inputs[1]); L=nt.nodes.new('ShaderNodeVectorMath'); L.operation='LENGTH'; nt.links.new(cx.outputs[0],L.inputs[0]); n1=nt.nodes.new('ShaderNodeTexNoise'); n1.noise_dimensions='1D'; n1.inputs['Scale'].default_value=rings; n1.inputs['Detail'].default_value=2; nt.links.new(L.outputs['Value'],n1.inputs['W']); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=(*[c*.55 for c in col],1); r.color_ramp.elements[1].color=(*[c*1.7 for c in col],1); nt.links.new(n1.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
blue=mat('blue',(.030,.075,.62),.32,0,.8,bump=(220,.05)); navy=mat('navy',(.012,.018,.085),.35,0,.6,bump=(220,.05)); alu=mat('alu',(.80,.81,.83),.28,1); steel=mat('steel',(.42,.43,.46),.3,1); brass=mat('brass',(.86,.58,.24),.22,1); blk=mat('blk',(.012,.012,.016),.38,0,.4); rub=mat('rub',(.02,.02,.022),.7); filmm=mat('film',(.05,.030,.022),.35,0,.3,rings=46); ivory=mat('ivory',(.86,.80,.68),.35,0,.5); glass=mat('glass',(1,.9,.7),.05,0,1,emit=((1,.86,.60),7)); red=mat('red',(.75,.07,.03),.3,0,.8); lamp=mat('lampg',(1,.6,.2),.2,0,0,emit=((1,.55,.16),5))
def rbox(x0,x1,y0,y1,z0,z1,m,r=.08,seg=8):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=seg,profile=.5,affect='EDGES'); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return link(bpy.data.objects.new('b',me))
def lathe(prof,m,axis='Z',loc=(0,0,0),seg=128,teeth=0):
    v=[];f=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,h in prof:
            rr=r*(1-.035*(i%2)) if teeth else r
            p=(rr*math.cos(a),rr*math.sin(a),h); p={'Z':p,'X':(p[2],p[0],p[1]),'Y':(p[0],p[2],p[1])}[axis]; v.append(p)
    n=len(prof)
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    o=link(bpy.data.objects.new('l',me)); o.location=loc; e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(38); return o
def tube(path,r,m,flat=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'
    if flat: cu.extrude=flat; cu.bevel_depth=.004
    else: cu.bevel_depth=r; cu.bevel_resolution=4
    s=cu.splines.new('POLY'); s.points.add(len(path)-1)
    for p,q in zip(s.points,path): p.co=(*q,1)
    cu.materials.append(m); return link(bpy.data.objects.new('t',cu))
def plate(R,holes,th,m,loc,bev=.008):   # flat disc in the XZ plane with holes: [(x,z,r)]
    cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2; cu.bevel_depth=bev; cu.bevel_resolution=3
    for cx,cy,r,n in [(0,0,R,160)]+[(*h,64) for h in holes]:
        s=cu.splines.new('POLY'); s.points.add(n-1); s.use_cyclic_u=True
        for i,p in enumerate(s.points): a=2*math.pi*i/n; p.co=(cx+r*math.cos(a),cy+r*math.sin(a),0,1)
    cu.materials.append(m); o=link(bpy.data.objects.new('p',cu)); o.rotation_euler=(math.pi/2,0,0); o.location=loc; return o
def screw(x,z,y,r=.045):
    lathe([(0,-.03),(r*.8,-.03),(r,-.015),(r,.02)],steel,'Y',(x,y,z),32); a=random.random()*3; o=rbox(-r*.75,r*.75,-.004,.004,-r*.12,r*.12,blk,.001,1); o.location=(x,y-.031,z); o.rotation_euler=(0,a,0)
def text(t,size,m,loc,font='bric.ttf',ex=.006):
    cu=bpy.data.curves.new('x','FONT'); cu.body=t; cu.size=size; cu.extrude=ex; cu.align_x='CENTER'; cu.align_y='CENTER'
    try: cu.font=bpy.data.fonts.load(font)
    except Exception as e: print('font',e)
    cu.materials.append(m); o=link(bpy.data.objects.new('x',cu)); o.rotation_euler=(math.pi/2,0,0); o.location=loc; return o
random.seed(5)
RR=1.42
def reel(cx,cz,y):
    hs=[(.83*math.cos(a),.83*math.sin(a),.36) for a in[math.pi/2+2*math.pi*k/5 for k in range(5)]]+[(.30*math.cos(a),.30*math.sin(a),.045) for a in[math.pi/2+math.pi/5+2*math.pi*k/5 for k in range(5)]]
    plate(RR,hs,.03,alu,(cx,y-.16,cz)); lathe([(0,.0),(1.2,.0),(1.2,.18),(0,.18)],filmm,'Y',(cx,y-.10,cz),160); plate(RR,hs,.03,alu,(cx,y+.12,cz))
    lathe([(RR-.02,-.03),(RR+.02,-.025),(RR+.03,0),(RR+.02,.025),(RR-.02,.03)],alu,'Y',(cx,y-.16,cz),160)
    lathe([(0,-.09),(.16,-.09),(.19,-.07),(.20,-.02),(.20,.05)],brass,'Y',(cx,y-.19,cz),64); lathe([(0,-.05),(.05,-.05),(.06,-.03),(.06,.02)],steel,'Y',(cx,y-.27,cz),32)
    for k in range(3): a=2*math.pi*k/3+.5; screw(cx+.125*math.cos(a),cz+.125*math.sin(a),y-.275,.022)
if part=='body':
    # case
    rbox(-1.55,2.25,-.75,.75,0,2.35,blue,.24); rbox(-1.60,2.30,-.80,.80,-.02,.34,navy,.12); rbox(-1.57,2.27,-.77,.77,.335,.375,brass,.012,3)
    for x in(-1.2,1.9):
        for y in(-.5,.5): lathe([(0,-.2),(.17,-.2),(.20,-.16),(.17,0),(0,0)],rub,'Z',(x,y,0),48)
    # lens side: housing, rings, glass
    rbox(-2.0,-1.45,-.52,.52,1.02,2.06,navy,.10); L=[(-1.95,.40,steel),(-2.12,.36,blk)]
    lathe([(0,0),(.44,0),(.46,.02),(.46,.16),(.42,.18),(0,.18)],steel,'X',(-2.16,0,1.54)); lathe([(0,0),(.40,0),(.41,.02),(.41,.34),(.38,.36),(0,.36)],blk,'X',(-2.50,0,1.54)); lathe([(0,0),(.43,0),(.43,.10),(0,.10)],brass,'X',(-2.36,0,1.54),120,1)
    lathe([(.30,0),(.36,-.01),(.38,.02),(.38,.30),(0,.30)],steel,'X',(-2.78,0,1.54)); lathe([(0,-.03),(.2,-.015),(.31,.03)],glass,'X',(-2.74,0,1.54))
    # door plate, gate, sprockets
    rbox(-1.28,.42,-.80,-.70,.56,2.16,ivory,.05); 
    for x,z in((-1.18,.66),(.32,.66),(-1.18,2.06),(.32,2.06)): screw(x,z,-.80)
    rbox(-1.02,-.78,-.95,-.75,.98,1.92,steel,.03); rbox(-.97,-.83,-.98,-.9,1.38,1.62,blk,.015)
    for x,z,r in((-.42,1.80,.17),(-.42,.94,.17)):
        lathe([(0,-.34),(r*.55,-.34),(r*.6,-.31),(r*.6,-.24),(r,-.23),(r,-.18),(r*.8,-.17),(r*.8,-.02),(r,-.01),(r,.04),(0,.04)],alu,'Y',(x,-.80,z),96)
    lathe([(0,-.30),(.05,-.30),(.055,-.28),(.055,0)],brass,'Y',(-.64,-.78,1.94),32); lathe([(0,-.30),(.05,-.30),(.055,-.28),(.055,0)],brass,'Y',(-.64,-.78,.80),32)
    lathe([(0,-.26),(.21,-.26),(.235,-.24),(.235,-.10),(.20,-.08),(.20,0)],blk,'Y',(.08,-.80,1.37),64,1); lathe([(0,-.275),(.15,-.275),(.16,-.26)],brass,'Y',(.08,-.80,1.37),64)
    # film threaded through the gate
    F=[(-1.45+.0,-.92,3.2)]
    pth=[(-2.05,3.62),(-1.62,3.05),(-1.18,2.44),(-.80,2.08),(-.64,1.995),(-.50,1.96),(-.34,1.96),(-.25,1.82),(-.32,1.66),(-.60,1.76),(-.90,1.86),(-.905,1.5),(-.90,1.08),(-.62,.99),(-.34,1.08),(-.25,.94),(-.32,.78),(-.50,.77),(-.28,.62),(.18,.60),(.46,.84),(.53,1.5),(.57,2.2),(.74,2.95),(.96,3.7)]
    # smooth it
    def cr(P,n=10):
        o=[]
        for i in range(len(P)-1):
            p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for k in range(n):
                t=k/n; o.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in(0,1)))
        return o+[P[-1]]
    cu=[(x,-1.0,z) for x,z in cr(pth)]
    v=[];f=[]
    for x,y,z in cu: v+=[(x,y-.07,z),(x,y+.07,z)]
    for i in range(len(cu)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('fm'); me.from_pydata(v,[],f); me.materials.append(filmm); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=link(bpy.data.objects.new('fm',me)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.034
    # arms
    for (x0,z0),(x1,z1) in(((-.95,2.15),(-1.55,4.05)),((1.55,2.15),(2.10,4.05))):
        d=Vector((x1-x0,0,z1-z0)); L=d.length; o=rbox(-.13,.13,-.10,.10,-.15,L+.18,blue,.09); o.location=(x0,-.30,z0); o.rotation_euler=(0,math.atan2(d.x,d.z),0)
        lathe([(0,-.16),(.20,-.16),(.23,-.13),(.23,.05)],brass,'Y',(x0,-.42,z0+.02),64)
    # vents, dials, plate, pilot lamp, handle, lamp house
    for i in range(9): rbox(.74+i*.145,.81+i*.145,-.765,-.70,1.62,2.08,blk,.03)
    rbox(.64,2.04,-.77,-.70,1.00,1.42,brass,.05); rbox(.66,2.02,-.785,-.70,1.02,1.40,navy,.04); text('Nayeem',.29,ivory,(1.34,-.795,1.205))
    for i,x in enumerate((.86,1.26,1.66)): 
        lathe([(0,-.20),(.095,-.20),(.11,-.185),(.12,-.02),(.15,-.01),(.15,.02)],(ivory,ivory,red)[i],'Y',(x,-.745,.70),64); o=rbox(-.012,.012,-.01,.01,0,.09,blk,.004,2); o.location=(x,-.95,.70); o.rotation_euler=(0,(-.6,.4,1.1)[i],0)
    lathe([(0,-.09),(.05,-.08),(.065,-.04),(.07,0)],lamp,'Y',(1.98,-.76,.70),32); lathe([(.07,-.03),(.095,-.03),(.1,0)],brass,'Y',(1.98,-.76,.70),32)
    rbox(.75,2.05,-.42,.42,2.28,2.62,navy,.10)
    for i in range(7): rbox(.92+i*.15,.99+i*.15,-.43,-.40,2.40,2.54,blk,.02)
    x0,x1,z0,z1=-3.45,3.75,-.42,5.65
elif part=='reel':
    reel(0,0,0); x0,x1,z0,z1=-1.5,1.5,-1.5,1.5
elif part.startswith('can'):
    m={'0':alu,'1':blue,'2':ivory,'3':navy}[part[3]]; e={'0':steel,'1':navy,'2':ivory,'3':navy}[part[3]]
    lathe([(0,0),(1.60,0),(1.64,.015),(1.645,.04),(1.62,.055),(1.62,.33),(0,.33)],m,'Z',(0,0,0),256)
    lathe([(1.655,.13),(1.668,.12),(1.675,.135),(1.67,.15),(1.668,.36),(1.655,.385),(1.62,.395),(1.55,.39),(1.52,.37),(0,.37)],m,'Z',(0,0,0),256)
    x0,x1,z0,z1=-1.72,1.72,-.03,.43
cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); S.camera=co; cam.type='ORTHO'; asp=(x1-x0)/(z1-z0); cam.ortho_scale=max(x1-x0,z1-z0); cam.clip_end=100
co.location=((x0+x1)/2,-20,(z0+z1)/2); co.rotation_euler=(math.pi/2,0,0); S.render.resolution_x=W; S.render.resolution_y=round(W/asp)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0])
rp.color_ramp.elements[0].color=(.16,.14,.12,1); rp.color_ramp.elements[1].color=(.80,.83,.90,1); em=rp.color_ramp.elements.new(.5); em.color=(.74,.72,.69,1); nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
def area(loc,to,sx,sy,e,c=(1,1,1)):
    a=bpy.data.lights.new('a','AREA'); a.shape='RECTANGLE'; a.size=sx; a.size_y=sy; a.energy=e; a.color=c; o=link(bpy.data.objects.new('a',a)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
cz=(z0+z1)/2; k=1 if part=='body' else .45 if part=='reel' else .35
area((-6*k,-7*k,cz+6*k),(0,0,cz),4*k,4*k,900*k*k,(1,.97,.92)); area((7*k,-6*k,cz+2*k),(0,0,cz),2.2*k,6*k,330*k*k,(.86,.91,1)); area((0,2*k,cz+7*k),(0,0,cz),6*k,2*k,420*k*k)
S.render.filepath=f'r/{part}.png'; bpy.ops.render.render(write_still=True); print('OK',part,flush=True)
