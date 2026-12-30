import sys; sys.path.insert(0,'.')
from pl import *
mode,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); FW=28; AR=2.2
S=reset(W,round(W/AR),SPP); S.render.image_settings.color_depth='16'
A=mode=='amb'; SG=mode=='sign'; MQ=mode=='marq'; PO=mode=='post'; BM=mode=='bulb'
if A: sky([(-1,(.05,.04,.06)),(-.02,(.30,.14,.12)),(.03,(.95,.42,.26)),(.10,(.62,.30,.42)),(.22,(.17,.20,.52)),(.45,(.05,.09,.36)),(1,(.02,.04,.22))],.62)
E_=lambda on,c,s:(c,s if on else 0)
W1=(1,.62,.28); WW=(1,.80,.55)
stucco=mat('stucco',(.80,.70,.56),.85,bump=(28,.35),mottle=.9); trimc=mat('trimc',(.86,.78,.64),.7,bump=(40,.2)); navyt=mat('navyt',(.022,.04,.20),.16,coat=.7,bump=(5,.12)); brass=mat('brass',(.86,.56,.22),.22,1); dark=mat('dark',(.015,.016,.03),.6); tile=mat('tile',(.13,.13,.19),.22,bump=(60,.08)); glass=mat('glass',(.02,.02,.03),.04,coat=1)
ivory=mat('ivory',(.86,.80,.68),.4); red=mat('red',(.42,.012,.02),.7,sheen=(1,(1,.3,.3)),bump=(80,.2)); steel=mat('steel',(.4,.42,.48),.35,1)
bulbS=mat('bulbS',(1,.9,.7),.2,emit=E_(SG,W1,16),only_seen=True); bulbM=[mat(f'bulbM{i}',(1,.9,.7),.2,emit=E_(MQ,W1,15),only_seen=True) for i in range(3)]; bulbC=mat('bulbC',(1,.9,.7),.2,emit=E_(MQ,W1,9),only_seen=True)
face=mat('face',(.92,.84,.66),.4,emit=E_(SG,(1,.60,.24),1.25)); panel=mat('panel',(.9,.88,.82),.4,emit=E_(MQ,(1,.86,.62),1.05)); pface=mat('pface',(.5,.5,.55),.3,emit=E_(PO,(.75,.80,1),.55)); door=mat('door',(.3,.2,.1),.3,emit=E_(PO,(1,.52,.20),1.5)); win=mat('win',(.02,.025,.05),.08,coat=1,emit=E_(PO,(1,.50,.20),.42)); winoff=mat('winoff',(.03,.04,.09),.06,coat=1,emit=E_(PO,(1,.50,.20),.05)); lampm=mat('lampm',(1,.9,.75),.3,emit=E_(PO,(1,.66,.34),7)); halo=mat('halo',(1,1,1),.5,emit=E_(SG,(.30,.42,1),5))
# ---- building
box(-6.6,6.6,0,6,0,7.5,stucco,.04); box(-4.9,4.9,-.12,6,0,8.55,stucco,.04); 
for x0,x1,z in((-6.72,6.72,7.5),(-5.0,5.0,8.55)): box(x0,x1,-.22,6,z,z+.16,trimc,.03); box(x0+.1,x1-.1,-.26,-.2,z+.05,z+.10,brass)
for s in(-1,1): box(*sorted((6.6*s,15*s)),.25,6,0,6.1,stucco,.04); box(*sorted((6.5*s,15.1*s)),.05,6,6.1,6.26,trimc,.03); box(*sorted((6.5*s,15.1*s)),.10,.24,5.62,5.68,brass); box(*sorted((6.5*s,15.1*s)),.10,.24,3.42,3.52,navyt,.01)
box(-15,15,-.16,.3,0,.62,navyt,.02); box(-15,15,-.19,.3,.62,.68,brass)
# fluted panel behind the name
N=150
v=[];f=[]
for i in range(N*8+1):
    u=i/(N*8); x=-4.72+9.44*u; y=-.18-.045*abs(math.sin(math.pi*N/2*u)); v+=[(x,y,4.6),(x,y,8.32)]
f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N*8)]; mesh('fl',v,f,navyt)
for x in(-4.78,4.78): box(x-.06,x+.06,-.30,0,4.6,8.42,brass,.01)
box(-4.84,4.84,-.30,0,8.32,8.42,brass,.01)
# pilasters between the posters
for x in(-6.35,-3.35,3.35,6.35):
    for k in(-.16,0,.16): lathe([(0,.68),(.085,.68),(.085,3.55),(0,3.55)],trimc,'Z',(x+k,-.13,0),20)
# ---- the name
J=json.load(open('name.json')); b=J['b']; K=11.0/(b[2]-b[0]); bx=-(b[0]+b[2])/2*K; bz=5.98; ny=-1.55
bulb0=None
for L in J['L']:
    for poly in L['o']:
        shape([[ (p[0]*K,p[1]*K) for p in r] for r in poly],.34,navyt,(bx,ny,bz),1,.006)
        shape([[ (p[0]*K,p[1]*K) for p in r] for r in poly],.03,brass,(bx,ny-.19,bz),1,.012)
        shape([[ (p[0]*K,p[1]*K) for p in r] for r in poly],.02,halo,(bx,ny+.20,bz),1,0)
    for poly in L['i']: shape([[ (p[0]*K,p[1]*K) for p in r] for r in poly],.02,face,(bx,ny-.232,bz),1,0)
    for p in L['p']:
        if bulb0 is None: bulb0=ball((bx+p[0]*K,ny-.27,bz+p[1]*K),.042,bulbS,14)
        else: inst(bulb0,(bx+p[0]*K,ny-.27,bz+p[1]*K))
for x in(-5.0,-3.2,-1.2,.9,2.6,4.6): box(x-.04,x+.04,ny-.02,ny+.06,5.0,6.05,steel); 
for z in(5.35,): box(-5.3,5.3,ny+.02,ny+.10,z,z+.07,steel)
for x in(-4.4,-1.8,1.4,4.0): tube([(x,ny+.1,7.0),(x,-.2,7.35)],.025,steel)
# ---- marquee
def rr(x0,x1,y0,y1,r,n=10):  # plan outline, front corners rounded
    P=[(x0,y1),(x1,y1)]
    P+=[(x1-r+r*math.cos(a),y0+r+r*math.sin(a)) for a in[-math.pi/2*i/n for i in range(n+1)]]; P+=[(x0+r+r*math.cos(a),y0+r+r*math.sin(a)) for a in[-math.pi/2-math.pi/2*i/n for i in range(n+1)]]; return P
mx,my0,mz0,mz1=5.6,-3.2,3.6,5.02
for z0,z1,g,m_ in((mz0,mz1,.06,navyt),(mz0-.03,mz0+.05,0,brass),(mz1-.05,mz1+.03,0,brass),(mz0+.17,mz0+.21,.02,brass),(mz1-.21,mz1-.17,.02,brass)):
    o=shape([rr(-mx+g,mx-g,my0+g,-.1,.5)],z1-z0,m_,(0,0,(z0+z1)/2),1,0,(0,0,0))
box(-5.02,5.02,my0-.02,my0+.1,mz0+.25,mz1-.25,panel); 
for z in(mz0+.25,(mz0+mz1)/2,mz1-.25): box(-5.06,5.06,my0-.05,my0,z-.012,z+.012,steel)
for x in(-5.05,5.05): box(x-.03,x+.03,my0-.05,my0+.05,mz0+.22,mz1-.22,brass)
def along(P,step):
    d=0;o=[];nxt=step/2
    for (ax,ay),(bx_,by) in zip(P,P[1:]):
        L=math.hypot(bx_-ax,by-ay)
        while L and nxt<=d+L: t=(nxt-d)/L; o.append((ax+(bx_-ax)*t,ay+(by-ay)*t)); nxt+=step
        d+=L
    return o
P=rr(-mx,mx,my0,-.1,.5); path=P[1:]; B=along(path,.215); cache={}
for z,o_ in((mz0+.11,0),(mz1-.11,1)):
    for i,(x,y) in enumerate(B):
        k=(i+o_)%3
        if k in cache: inst(cache[k],(x,y-.0,z))
        else: cache[k]=ball((x,y,z),.052,bulbM[k],14)
soff=mat('soff',(.82,.70,.50),.35,.2); shape([rr(-mx+.1,mx-.1,my0+.1,-.1,.45)],.01,soff,(0,0,mz0-.035),1,0,(0,0,0)); c0=None
for i in range(17):
    for j in range(5):
        p=(-5.05+i*.631,my0+.38+j*.6,mz0-.06)
        if c0 is None: c0=ball(p,.055,bulbC,14)
        else: inst(c0,p)
# ---- entrance
box(-3.1,3.1,-.35,.2,3.3,3.62,trimc,.02); lw=mat('lw',(.62,.36,.17),.6); lr=mat('lr',(.36,.02,.03),.8); lg=mat('lg',(1,.85,.6),.3,emit=E_(PO,(1,.62,.28),9))
box(-4.5,4.5,6.05,6.25,0,3.6,lw); box(-4.6,-4.4,1.3,6.4,0,3.6,lw); box(4.4,4.6,1.3,6.4,0,3.6,lw); box(-4.6,4.6,1.3,6.4,3.42,3.6,lw); box(-4.6,4.6,1.0,6.4,-.02,.004,lr)
for x in(-2.4,2.4): lathe([(0,0),(.24,0),(.24,.2),(.17,.26),(.17,3.0),(.26,3.2),(0,3.2)],trimc,'Z',(x,4.6,0),32)
for x,y,z in((-1.5,3.4,2.65),(0,3.4,2.45),(1.5,3.4,2.65)): ball((x,y,z),.19,lg,28); tube([(x,y,z+.18),(x,y,3.42)],.015,brass)
box(-1.5,1.5,5.0,5.7,0,1.05,navyt,.03); box(-1.58,1.58,4.92,5.78,1.05,1.12,brass,.01)
for k in range(5): box(-1.3+k*.55,-.95+k*.55,5.97,6.05,1.7,2.35,lg if k%2==0 else win)
S_=bpy.data.objects
for o in list(S_):  # cut the entrance out of the two front blocks
    pass
E2=box(-2.95,2.95,-.6,6.15,.0,3.3,trimc); E2.hide_render=True
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and o.name.startswith('b') and o is not E2 and o.data.materials and o.data.materials[0].name in('stucco','navyt','brass'):
        xs=[v.co.x for v in o.data.vertices]; zs=[v.co.z for v in o.data.vertices]; ys=[v.co.y for v in o.data.vertices]
        if min(xs)<-2.9 and max(xs)>2.9 and min(zs)<.65 and min(ys)>-.3: m_=o.modifiers.new('cut','BOOLEAN'); m_.object=E2; m_.operation='DIFFERENCE'
for i in range(4):
    x0=-2.8+i*1.4
    for a,b_ in((0,.09),(1.31,1.40)): box(x0+a,x0+b_,1.05,1.2,0,2.6,brass,.01)
    for z0,z1 in((0,.32),(1.12,1.2),(2.5,2.62),(3.1,3.3)): box(x0,x0+1.4,1.06,1.19,z0,z1,brass,.01)
    tube([(x0+(1.12 if i%2==0 else .28),.98,.95),(x0+(1.12 if i%2==0 else .28),.98,1.6)],.03,brass)
box(-2.95,2.95,1.2,1.3,0,3.3,glass) if False else None
if PO:
    area((0,3.8,3.38),(0,3.8,0),7,3.6,420,(1,.60,.30)); area((0,.9,3.1),(0,.2,0),5.4,.4,120,(1,.56,.24)); area((0,1.25,1.7),(0,-3,1.0),5.2,2.4,60,(1,.55,.24))
# ---- posters
PX=[(-4.86,2.0),(4.86,2.0),(-8.5,2.0),(8.5,2.0),(-11.9,2.0),(11.9,2.0)]; rects={}
for i,(x,w) in enumerate(PX):
    yb=-.12 if abs(x)<6 else .25; z0,z1=.98,3.18; box(x-w/2-.13,x+w/2+.13,yb-.16,yb,z0-.13,z1+.13,brass,.03); box(x-w/2-.05,x+w/2+.05,yb-.175,yb-.1,z0-.05,z1+.05,dark,.01); box(x-w/2,x+w/2,yb-.18,yb-.15,z0,z1,pface); rects[f'p{i}']=((x-w/2,yb-.18,z1),(x+w/2,yb-.18,z0))
# ---- sconces, upper windows
for x in(-6.95,6.95,-10.2,10.2,-13.5,13.5):
    lathe([(0,0),(.05,.03),(.12,.35),(.14,.40),(0,.40)],brass,'Z',(x,.02,2.55),32); lathe([(0,.40),(.12,.40),(.13,.62),(.08,.72),(0,.72)],lampm,'Z',(x,.02,2.55),32)
    if PO: spot((x,-.05,3.35),(x,.3,6),170,75,W1); spot((x,-.05,2.5),(x,.2,0),110,80,W1)
for s in(-1,1):
    for x in(8.0,10.0,12.0,14.0): box(*sorted(((x-.62)*s,(x+.62)*s)),.12,.24,3.86,5.36,brass,.01); box(*sorted(((x-.55)*s,(x+.55)*s)),.09,.2,3.93,5.29,win if (s,x) in((-1,8.0),(-1,12.0),(1,10.0),(1,14.0)) else winoff); [box(*sorted(((x+k-.02)*s,(x+k+.02)*s)),.07,.12,3.9,5.3,brass) for k in(-.18,.18)]; box(*sorted(((x-.6)*s,(x+.6)*s)),.07,.12,4.75,4.79,brass)
# ---- ropes
for s in(-1,1):
    st=[(2.9*s,-1.0),(3.05*s,-2.5),(3.2*s,-4.0)]
    for x,y in st: lathe([(0,0),(.17,0),(.17,.03),(.05,.07),(.028,.10),(.028,.92),(.05,.94),(.055,1.0),(.02,1.05),(0,1.05)],brass,'Z',(x,y,0),32)
    for (a,b1),(c,d) in zip(st,st[1:]): tube([(a+(c-a)*t,b1+(d-b1)*t,.88-.28*math.sin(math.pi*t)) for t in[i/16 for i in range(17)]],.035,red)
# ---- street
v=[];f=[]
box(-30,30,-5,.0,-.3,0,tile); 
grout=mat('grout',(.03,.03,.05),.6)
for i in range(-22,23): box(i*.8-.008,i*.8+.008,-5,0,-.01,.002,grout)
for j in range(1,6): box(-18,18,-j*.8-.008,-j*.8+.008,-.01,.002,grout)
box(-30,30,-5.22,-5,-.3,.0,trimc,.03)
road=bpy.data.materials.new('road'); road.use_nodes=True; nt=road.node_tree; b_=nt.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(.018,.022,.045,1); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,.8,1); n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.1; n1.inputs['Detail'].default_value=5; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; r.color_ramp.elements[0].color=(.045,)*3+(1,); r.color_ramp.elements[1].color=(.30,)*3+(1,); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n1.inputs[0]); nt.links.new(n1.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b_.inputs['Roughness']); n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=34; n2.inputs['Detail'].default_value=3; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; nt.links.new(tc.outputs['Object'],n2.inputs[0]); nt.links.new(n2.outputs[0],bp.inputs['Height']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.62; mr.inputs[3].default_value=.06; mr.inputs[4].default_value=.75; nt.links.new(n1.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],bp.inputs['Strength']); nt.links.new(bp.outputs[0],b_.inputs['Normal']); b_.inputs['Specular IOR Level'].default_value=.7
mesh('road',[(-60,-5.2,-.13),(60,-5.2,-.13),(60,-30,-.13),(-60,-30,-.13)],[(0,3,2,1)],road,False)
# street lamp, far houses
for lx in(-11.6,):
    lathe([(0,0),(.22,0),(.22,.12),(.12,.2),(.09,.6),(.055,.8),(.045,4.1),(.09,4.2),(.05,4.3),(0,4.3)],dark,'Z',(lx,-4.5,0),32); tube([(lx-.55,-4.5,4.1),(lx-.4,-4.5,4.28),(lx,-4.5,4.22),(lx+.4,-4.5,4.28),(lx+.55,-4.5,4.1)],.03,dark)
    for d in(-.55,.55): ball((lx+d,-4.5,3.9),.2,lampm,28); (point((lx+d,-4.5,3.9),160,W1,.2) if PO else None)
rnd=random.Random(3); hb=mat('hb',(.05,.06,.14),.8)
for i in range(34):
    x=-46+i*2.8+rnd.random(); box(x,x+2.2+rnd.random()*1.5,24+rnd.random()*8,34,0,5+rnd.random()*9,hb)
    for k in range(4): zz=3+rnd.random()*8; xx=x+.3+rnd.random()*1.6; box(xx,xx+.35,23.9,24,zz,zz+.5,win)
# ---- lights for the passes
if SG: area((0,ny-.4,6.9),(0,-9,2.0),10.5,2.2,210,(1,.66,.32)); 
if MQ:
    area((0,-1.7,3.5),(0,-1.71,0),10.6,2.7,640,(1,.62,.30)); area((0,-1.8,5.1),(0,-1.4,9),10.4,1.6,130,(1,.64,.32)); area((0,-3.4,4.3),(0,-10,1.6),10,1.0,90,(1,.86,.62))
if PO:
    for i,(x,w) in enumerate(PX): area((x,-.5 if abs(x)<6 else -.1,2.1),(x,-6,.3),1.9,2.1,34,(.8,.86,1))
camera((1.2,-16,1.0),FW,16,2.25-1.2,2.19)
if mode=='geo':
    rects['board']=((-5.02,my0-.03,mz1-.25),(5.02,my0-.03,mz0+.25)); rects['name']=((-5.5,ny-.2,bz+b[3]*K),(5.5,ny-.2,bz+b[1]*K)); rects['ground']=((0,-5,0),(0,0,0)); print('GEO',json.dumps({k:[*proj(a),*proj(c)] for k,(a,c) in rects.items()})); sys.exit()
if BM:
    def em(c):
        m=bpy.data.materials.new('e'); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Specular IOR Level'].default_value=0; q.inputs['Emission Color'].default_value=(*c,1); q.inputs['Emission Strength'].default_value=1; return m
    mm={bulbM[0].name:em((1,0,0)),bulbM[1].name:em((0,1,0)),bulbM[2].name:em((0,0,1))}; Z=em((0,0,0))
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and o.data.materials: o.data.materials[0]=mm.get(o.data.materials[0].name,o.data.materials[0] if o.data.materials[0].name.startswith('e') else Z)
    S.view_settings.view_transform='Raw'; S.cycles.use_denoising=False; S.cycles.samples=24
render(f'r/f_{mode}.png')
