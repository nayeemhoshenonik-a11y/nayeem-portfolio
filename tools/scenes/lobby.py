import sys; sys.path.insert(0,'.')
from pl import *
# The lobby: a round room with a revolving stage in the middle. amb = house lights, glow = light thrown by the project on the stage
mode,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); FW=16.73; AR=1.44
S=reset(W,round(W/AR),SPP); S.render.image_settings.color_depth='16'; A=mode=='amb'
if A: sky([(-1,(.2,.2,.3)),(1,(.3,.35,.6))],.05)
W1=(1,.66,.34); E_=lambda c,s:(c,s if A else 0)
cream=mat('cream',(.78,.68,.52),.7,bump=(30,.15)); navy=mat('navy',(.018,.034,.19),.3,coat=.5); navyf=mat('navyf',(.02,.038,.21),.75,sheen=(.7,(.25,.35,1)),bump=(60,.2)); brass=mat('brass',(.88,.58,.24),.2,1); walnut=mat('walnut',(.13,.055,.025),.38,wood=(1,1,.14),coat=.35); lampm=mat('lampm',(1,.9,.75),.3,emit=E_((1,.68,.36),9)); cove=mat('cove',(1,.9,.7),.4,emit=E_((1,.64,.30),7))
# terrazzo floor
fl=mat('fl',(.5,.45,.38),.10,coat=.4); nt=fl.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9; vo.inputs['Randomness'].default_value=1; rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation='CONSTANT'; nt.links.new(tc.outputs['Object'],vo.inputs[0]); sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'],sp.inputs[0]); nt.links.new(sp.outputs[0],rp.inputs[0]); e=rp.color_ramp.elements; e[0].color=(.56,.49,.38,1); e[0].position=0; e[1].position=.93; e[1].color=(.05,.07,.26,1); x=e.new(.62); x.color=(.66,.60,.50,1); y=e.new(.84); y.color=(.42,.20,.11,1); nt.links.new(rp.outputs[0],b.inputs['Base Color'])
R=12.0; n=220
def ring(r0,r1,z0,z1,m,a0=0,a1=180,seg=260):   # curved band around the room, open towards the camera
    v=[];f=[]
    for i in range(seg+1): a=math.radians(a0+(a1-a0)*i/seg); v+=[(r0*math.cos(a),r0*math.sin(a),z0),(r1*math.cos(a),r1*math.sin(a),z1)]
    return mesh('r',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)],m)
def band(r,z0,z1,d,m):  # solid rail on the wall
    ring(r-d,r-d,z0,z1,m); ring(r-d,r,z0,z0,m); ring(r-d,r,z1,z1,m)
mesh('floor',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],fl,False)
# inlaid brass rings and a sunburst in the floor
for r in(7.3,8.0,10.9): lathe([(r,.0015),(r+.035,.0015)],brass,'Z',(0,0,0),200)
lathe([(7.335,.001),(8.0,.001)],navy,'Z',(0,0,0),200)
for i in range(40): a=2*math.pi*i/40; o=box(8.035,10.9,-.011,.011,0,.0016,brass); o.rotation_euler=(0,0,a)
# wall: walnut flutes, a velvet band with poster niches, cornice with a light cove
N=340; v=[];f=[]
for i in range(N*6+1): a=math.radians(180*i/(N*6)); r=R-.05*abs(math.sin(math.pi*N*i/(N*6))); v+=[(r*math.cos(a),r*math.sin(a),0),(r*math.cos(a),r*math.sin(a),1.15)]
mesh('w',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N*6)],walnut); band(R,1.15,1.24,.10,brass); band(R,0,.22,.09,navy)
HZ=7.0
ring(R,R,1.2,HZ,navyf); band(R,HZ-.12,HZ,.12,brass); ring(R-.02,R-.5,HZ,HZ+.42,cream); band(R-.42,HZ+.40,HZ+.46,.08,brass); ring(R-.6,R-1.25,HZ+.62,HZ+.62,cove); ring(R-1.25,R-1.25,HZ+.40,HZ+1.0,cream)
ceil=mat('ceil',(.012,.022,.13),.8); lathe([(0,HZ+.66),(R-1.25,HZ+.66)],ceil,'Z',(0,0,0),200); mesh('c2',[(-30,0,HZ+.67),(30,0,HZ+.67),(30,-30,HZ+.67),(-30,-30,HZ+.67)],[(0,1,2,3)],ceil,False)
star=mat('star',(1,.95,.85),.3,emit=E_((1,.88,.70),10),only_seen=True); rs=random.Random(11); s0=None
for i in range(520):
    x,y=rs.uniform(-10.5,10.5),rs.uniform(-12,10); q=.010+.026*rs.random()**4
    if math.hypot(x,max(0,y))>R-1.4: continue
    if s0 is None: s0=ball((x,y,HZ+.64),1,star,8,(q,q,q))
    else: inst(s0,(x,y,HZ+.64),None,(q,q,q))
# columns
for d in(29,50,71,109,130,151):
    a=math.radians(d); x,y=(R-.75)*math.cos(a),(R-.75)*math.sin(a); pr=[]; seg=20*8
    vv=[];ff=[]; zs=[.42,HZ-.35]
    for z in zs:
        for i in range(seg): t=2*math.pi*i/seg; r=.30-.022*abs(math.sin(10*t)); vv.append((x+r*math.cos(t),y+r*math.sin(t),z))
    mesh('col',vv,[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)],cream); lathe([(0,0),(.44,0),(.44,.22),(.36,.28),(.36,.40),(.31,.44)],navy,'Z',(x,y,0),64); lathe([(.31,HZ-.39),(.36,HZ-.34),(.40,HZ-.22),(.50,HZ-.08),(.52,HZ),(0,HZ)],brass,'Z',(x,y,0),64); lathe([(.31,.42),(.335,.44),(.31,.47)],brass,'Z',(x,y,0),64)
# sconces between columns
for d in(39.5,60.5,119.5,140.5):
    a=math.radians(d); r=R-.16; x,y=r*math.cos(a),r*math.sin(a)
    lathe([(0,0),(.05,.02),(.10,.18),(.0,.18)],brass,'Z',(x,y,2.75),32); lathe([(0,.18),(.10,.18),(.12,.95),(.05,1.02),(0,1.02)],lampm,'Z',(x,y,2.75),32)
    if A: spot(((r-.05)*math.cos(a),(r-.05)*math.sin(a),3.85),(R*math.cos(a),R*math.sin(a),6.6),150,80,W1); spot(((r-.05)*math.cos(a),(r-.05)*math.sin(a),2.7),(R*math.cos(a),R*math.sin(a),.6),70,80,W1)
# doorway to the auditorium at the back, with a curtain and a light sign
cx=0; yb=R-.35
def curtain(x0,x1,z0,z1,y,k,m):
    nu,nv=260,30; vv=[]
    for j in range(nv+1):
        for i in range(nu+1): u=i/nu; w=j/nv; q=1-.42*math.exp(-((w-.62)/.22)**2); x=x0+(x1-x0)*u*q; vv.append((x,y-.10*math.sin(2*math.pi*k*u+.6*math.sin(5*u))-.02*math.sin(2*math.pi*k*2.7*u),z1+(z0-z1)*w))
    mesh('cu',vv,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],m)
vel=mat('vel',(.36,.012,.03),.7,sheen=(.8,(1,.3,.35)),bump=(60,.2)); blk=mat('blk',(.006,.007,.012),.9)
box(-1.75,1.75,yb-.25,yb+.6,0,3.9,walnut,.02); box(-1.45,1.45,yb-.30,yb+.5,0,3.55,blk); curtain(-1.45,-.05,0,3.5,yb-.42,7,vel); curtain(1.45,.05,0,3.5,yb-.42,7,vel)
box(-1.80,1.80,yb-.62,yb-.2,3.55,3.98,navy,.03); box(-1.84,1.84,yb-.66,yb-.2,3.94,4.0,brass,.01); box(-1.84,1.84,yb-.66,yb-.2,3.53,3.58,brass,.01)
cu=bpy.data.curves.new('x','FONT'); cu.body='AUDITORIUM'; cu.size=.27; cu.extrude=.012; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=1.25; cu.font=bpy.data.fonts.load('bric.ttf'); cu.materials.append(mat('sg',(1,.9,.7),.3,emit=E_((1,.72,.40),6))); o=link(bpy.data.objects.new('x',cu)); o.rotation_euler=(math.pi/2,0,0); o.location=(0,yb-.64,3.76)
# benches and palms at the sides
leaf=mat('leaf',(.035,.13,.03),.45,coat=.3); pot=mat('pot',(.86,.58,.24),.25,1)
for s in(-1,1):
    x,y=s*9.7,3.4; lathe([(0,0),(.36,0),(.46,.55),(.50,.60),(.46,.62),(0,.58)],pot,'Z',(x,y,0),64); rr=random.Random(5)
    for k in range(26):
        a=k*2.39996; L=1.2+rr.random()*.9; up=1.1+rr.random()*1.3; pts=[]; 
        for i in range(13): t=i/12; pts.append((x+math.cos(a)*L*t*.8,y+math.sin(a)*L*t*.8,.6+up*2.0*(t-.62*t*t)))
        vv=[]
        for i,p in enumerate(pts): t=i/12; wd=.15*math.sin(math.pi*min(1,t*1.05+.03))**.7; vv+=[(p[0]-math.sin(a)*wd,p[1]+math.cos(a)*wd,p[2]-.05*wd),(p[0],p[1],p[2]+.03),(p[0]+math.sin(a)*wd,p[1]-math.cos(a)*wd,p[2]-.05*wd)]
        mesh('lf',vv,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(12) for j in range(2)],leaf)
# the revolving stage
RS=6.5
lathe([(0,.0),(RS+.25,0),(RS+.25,.10),(RS+.10,.12),(RS+.10,.16),(RS,.17),(RS,.42),(RS-.05,.46),(0,.46)],navy,'Z',(0,0,0),220,30); lathe([(RS+.005,.40),(RS+.03,.42),(RS+.005,.445)],brass,'Z',(0,0,0),220); lathe([(RS+.105,.10),(RS+.27,.10),(RS+.27,.125),(RS+.105,.125)],brass,'Z',(0,0,0),220)
top=mat('top',(.03,.045,.20),.06,coat=1); lathe([(0,.462),(RS-.08,.462)],top,'Z',(0,0,0),220); lathe([(RS-.42,.4635),(RS-.39,.4635)],brass,'Z',(0,0,0),220)
b0=None; bl=mat('bl',(1,.9,.7),.3,emit=E_(W1,14),only_seen=True)
for i in range(168):
    a=2*math.pi*i/168; p=((RS+.02)*math.cos(a),(RS+.02)*math.sin(a),.29)
    if p[1]>1.5: continue
    if b0 is None: b0=ball(p,.035,bl,12)
    else: inst(b0,p)
if A:
    area((0,-1,HZ+.5),(0,-1,0),9,9,520,(1,.80,.58)); area((0,-13,6),(0,3,2.2),10,3,260,(1,.82,.64)); area((0,yb-1.1,3.4),(0,yb-1.2,0),2.6,.4,60,W1)
    for d in(29,50,71,109,130,151): a=math.radians(d); spot(((R-1.7)*math.cos(a),(R-1.7)*math.sin(a),HZ+.3),((R-.8)*math.cos(a),(R-.8)*math.sin(a),0),260,40,W1)
if mode=='glow':
    for q in(area((0,-6.0,1.7),(0,-20,1.5),3.0,1.9,700),area((0,-5.8,1.7),(0,9,3.4),3.0,1.9,520),area((0,-6.0,1.2),(0,-6.0,0),3.2,.9,190)): q.visible_glossy=False
D=17.0; camera((0,-D,2.6),FW,D,0,FW/AR*(.43-.5)*-1*-1)
S.camera.data.shift_y=-(.5-.43)*(FW/AR)/FW
if mode=='geo': print('GEO',{'front':proj((0,-6,.462)),'horizon':proj((0,1e6,2.6)),'edge':proj((0,-6.75,0)),'ceil_back':proj((0,R,HZ))}); sys.exit()
render(f'r/l_{mode}.png')
