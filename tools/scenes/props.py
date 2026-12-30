import sys; sys.path.insert(0,'.')
from pl import *
name,W,SPP,FR=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]   # FR: "s" = one still, or number of frames
BG={'restaurants':(.80,.10,.035),'healthcare':(.03,.36,.33),'gyms':(.03,.25,.55),'salons':(.82,.22,.40),'fashion-retail':(.42,.55,.03),'food-brands':(.90,.40,.02),'architecture':(.16,.34,.11),'education':(.26,.12,.60),'tech':(.035,.09,.80),'automotive':(.62,.02,.05),'luxury':(.012,.10,.075),'other':(.72,.62,.46)}[name]
S=reset(W,W,SPP,bounces=9 if name in('healthcare','luxury','food-brands') else 6,adapt=.03)
sky([(-1,(.16,.15,.14)),(0,(.62,.60,.58)),(1,(.95,.97,1))],.26)
bg=mat('bg',BG,.9); pl_=mat('pl',tuple(min(1,c*.55+.36*max(BG)) for c in BG),.5,coat=.25); brass=mat('brass',(.88,.60,.26),.2,1); steel=mat('steel',(.62,.63,.66),.22,1); blk=mat('blk',(.015,.015,.02),.35,coat=.4); white=mat('white',(.86,.85,.82),.25,coat=.8); rub=mat('rub',(.022,.022,.026),.65); navy=mat('navy',(.018,.035,.19),.3,coat=.6); ivory=mat('ivory',(.84,.76,.60),.4,coat=.3); red=mat('red',(.72,.05,.025),.25,coat=.9)
# the set: a curved sweep and a round plinth
R=[(-7,0),( .9,0)]+[(.9+1.6*math.sin(a),1.6-1.6*math.cos(a)) for a in[math.pi/2*i/16 for i in range(1,17)]]+[(2.5,12)]
v=[];f=[]
for y,z in R: v+=[(-14,y,z),(14,y,z)]
f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R)-1)]; mesh('cyc',v,f,bg)
lathe([(0,0),(1.42,0),(1.45,.03),(1.45,.19),(1.42,.22),(0,.22)],pl_,'Z',(0,0,0),160); lathe([(1.45,.075),(1.468,.08),(1.468,.12),(1.45,.125)],brass,'Z',(0,0,0),160)
before=set(bpy.data.objects); G=.22
F='bric.ttf'
def txt(t,size,m,loc,rot=(math.pi/2,0,0),ex=.01,bev=0,font=F):
    cu=bpy.data.curves.new('x','FONT'); cu.body=t; cu.size=size; cu.extrude=ex; cu.bevel_depth=bev; cu.bevel_resolution=4; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.font=bpy.data.fonts.load(font,check_existing=True); cu.materials.append(m); o=link(bpy.data.objects.new('x',cu)); o.rotation_euler=rot; o.location=loc; return o
def grid(fn,nu,nv,m,cyc=False,solid=0):
    v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o=mesh('g',v,f,m)
    if solid: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid
    return o
rnd=random.Random(7); start=12
if name=='restaurants':
    bun=mat('bun',(.72,.33,.085),.42,coat=.35,mottle=2.2,sss=.15); crumb=mat('crumb',(.9,.68,.36),.8,bump=(40,.3)); pat=mat('pat',(.13,.045,.02),.55,bump=(16,1.6),coat=.25); let=mat('let',(.20,.46,.05),.4,coat=.3,sss=.2); che=mat('che',(1,.50,.03),.32,coat=.4,sss=.2); tom=mat('tom',(.75,.05,.02),.2,coat=.9); ses=mat('ses',(.93,.82,.58),.4,coat=.3)
    lathe([(0,0),(.90,0),(1.0,.05),(1.04,.14),(1.01,.25),(.95,.28),(0,.28)],bun,'Z',(0,0,G),128,60); lathe([(0,.281),(.95,.281),(.96,.29),(0,.30)],crumb,'Z',(0,0,G),96)
    grid(lambda u,w:((.55+.62*w)*math.cos(2*math.pi*u)*(1+.035*w*math.sin(2*math.pi*u*5)),(.55+.62*w)*math.sin(2*math.pi*u)*(1+.035*w*math.sin(2*math.pi*u*5)),G+.34+w*w*(.075*math.sin(2*math.pi*u*17)+.04*math.sin(2*math.pi*u*7+1))-.10*w**3),340,14,let,solid=.012)
    for a in(.5,2.6,4.7): lathe([(0,0),(.44,0),(.47,.03),(.47,.07),(.44,.10),(0,.10)],tom,'Z',(.50*math.cos(a),.50*math.sin(a),G+.38),64)
    lathe([(0,0),(.97,0),(1.05,.06),(1.06,.17),(1.0,.25),(0,.26)],pat,'Z',(0,0,G+.49),128,70)
    def ch(u,w):
        x,y=(u-.5)*2.06,(w-.5)*2.06; r=math.hypot(x,y); a=.42; X,Y=x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a); d=max(0,r-.98); return (X*(1-.10*d),Y*(1-.10*d),G+.775-1.02*d**1.25)
    grid(ch,60,60,che,solid=.035)
    prof=[(0,0),(.96,0),(1.06,.05),(1.10,.17),(1.07,.32),(.96,.48),(.76,.62),(.50,.71),(.25,.755),(0,.77)]; prof=[prof[0]]+spl(prof[1:],6); lathe(prof,bun,'Z',(0,0,G+.80),144,180)
    sd=None
    for i in range(105):
        t=(i+.5)/105; ph=math.acos(1-t*.72); th=i*2.39996; rr=1.09*math.sin(ph)*1.02; zz=.17+.60*math.cos(ph)**.9 if ph<1.5 else .17; 
        # follow the profile
        zz=next((z0+(z1-z0)*(rr-r0)/(r1-r0+1e-9) for (r0,z0),(r1,z1) in zip(prof[8:],prof[9:]) if min(r0,r1)<=rr<=max(r0,r1)),.2)
        loc=(rr*math.cos(th),rr*math.sin(th),G+.80+zz+.006); rot=(ph*.8*math.sin(-th),ph*.8*math.cos(th),th+rnd.random()*3)
        if sd is None: sd=ball(loc,.038,ses,14,(1.0,.62,.42)); sd.rotation_euler=rot
        else: inst(sd,loc,rot)
if name=='healthcare':
    teal=mat('teal',(.98,.97,.94),.12,coat=1); clear=thin('clear',(.97,1,1),.05); bA=mat('bA',(.95,.25,.12),.35,coat=.5); bB=mat('bB',(1,.72,.12),.35,coat=.5); bC=mat('bC',(.96,.95,.9),.35,coat=.5)
    piv=bpy.data.objects.new('p',None); link(piv); b4=set(bpy.data.objects); r=.50; L=.78
    lathe([(0,-L-r)]+[(r*math.cos(a),-L+r*math.sin(a)) for a in[-math.pi/2+math.pi/2*i/14 for i in range(1,15)]]+[(r,.10),(r-.035,.10),(r-.035,-.0),(0,0)],teal,'Z',(0,0,0),128,50)
    lathe([(0,L+r)]+[((r+.022)*math.cos(a),L+(r+.022)*math.sin(a)) for a in[math.pi/2-math.pi/2*i/14 for i in range(1,15)]]+[(r+.022,-.16),(r-.002,-.16)]+[((r-.012),-.10),(r-.012,L)]+[((r-.012)*math.cos(a),L+(r-.012)*math.sin(a)) for a in[math.pi/2*i/14 for i in range(1,15)]],clear,'Z',(0,0,0),128,50)
    pts=[]; k0={}
    for _ in range(9000):
        q=(rnd.uniform(-.46,.46),rnd.uniform(-.46,.46),rnd.uniform(.06,L+.30)); rr=math.hypot(q[0],q[1])
        if (math.hypot(rr,max(0,q[2]-L))>.415): continue
        if all((q[0]-p[0])**2+(q[1]-p[1])**2+(q[2]-p[2])**2>.0125 for p in pts): pts.append(q)
    for q in pts:
        k=rnd.choice([0,0,1,2]); 
        if k in k0: inst(k0[k],q)
        else: k0[k]=ball(q,.058,(bA,bB,bC)[k],16)
    new=[o for o in bpy.data.objects if o not in b4]
    for o in new: o.parent=piv
    piv.location=(.02,0,G+.92); piv.rotation_euler=(0,math.radians(38),math.radians(8))
    lathe([(0,0),(.36,0),(.41,.03),(.42,.09),(.41,.15),(.36,.18),(0,.19)],white,'Z',(.72,-.62,G),96); box(.72-.28,.72+.28,-.62-.018,-.62+.018,G+.182,G+.193,mat('gr',(.6,.6,.58),.5))
    lathe([(0,0),(.27,0),(.31,.03),(.32,.08),(.31,.13),(.27,.16),(0,.17)],bA,'Z',(-.85,-.50,G),96)
if name=='gyms':
    pc=mat('pc',(.022,.024,.032),.42,coat=.25,bump=(90,.5)); yel=mat('yel',(1,.62,.03),.3,coat=.8)
    pr=[(0,0),(.46,0),(.52,.02)]+[(.80*math.cos(a),.74+.80*math.sin(a)) for a in[math.radians(d) for d in range(-60,66,5)]]+[(.30,1.49),(0,1.50)]; lathe(pr,pc,'Z',(0,0,G),144,60)
    h=spl([(-.40,0,1.30),(-.56,0,1.52),(-.60,0,1.76),(-.42,0,1.97),(0,0,2.03),(.42,0,1.97),(.60,0,1.76),(.56,0,1.52),(.40,0,1.30)],10); tube([(x,y,z+G) for x,y,z in h],.105,pc,res=8,taper=lambda t:1.45-.45*min(1,math.sin(math.pi*t)*2.2))
    for s in(-1,1): tube([(s*(.565+.0),0,G+1.54),(s*.605,0,G+1.66)],.142,yel,res=8)
    lathe([(0,-.03),(.36,-.03),(.40,-.01),(.40,.12),(0,.12)],yel,'Y',(0,-.775,G+.74),96); txt('24',.42,pc,(0,-.812,G+.765),ex=.006); txt('KG',.12,pc,(0,-.812,G+.53),ex=.006)
if name=='salons':
    pk=mat('pk',(.93,.90,.86),.22,coat=1); pk2=mat('pk2',(.80,.09,.20),.25,coat=1); chrome=mat('chrome',(.85,.85,.88),.08,1)
    zc=G+1.50; H=lathe([(0,.86),(.20,.86),(.30,.84),(.44,.74),(.52,.55),(.55,.28),(.52,0),(.44,-.30),(.36,-.60),(.33,-.86),(.30,-.88),(.30,-.60),(0,-.55)][::-1],pk,'X',(.12,0,zc),144,50)
    lathe([(.335,-.60),(.375,-.60),(.375,-1.12),(.355,-1.16),(.31,-1.16),(.30,-1.10),(.30,-.7)],chrome,'X',(.12,0,zc),128); lathe([(0,-.95),(.30,-.95)],blk,'X',(.12,0,zc),64); [lathe([(r_,-.98),(r_+.012,-.98),(r_+.012,-.955),(r_,-.955)],chrome,'X',(.12,0,zc),64) for r_ in(.08,.17,.25)]
    lathe([(.555,.24),(.572,.25),(.572,.32),(.555,.33)],chrome,'X',(.12,0,zc),128); [lathe([(r_,.80-r_*.0),(r_+.02,.80),(r_+.02,.90),(r_,.90)],chrome,'X',(.12,0,zc),64) for r_ in(.05,.12,.19)]; lathe([(0,.80),(.26,.80),(.26,.845),(0,.845)],blk,'X',(.12,0,zc),64)
    hd=shape([rpoly([(-.165,0),(.165,0),(.24,1.25),(-.22,1.25)],.12)],.20,pk2,(.30,0,G+.06),1,.07); hd.rotation_euler=(math.pi/2,math.radians(-9),0)
    box(.20,.36,-.205,-.16,G+.92,G+1.10,chrome,.02); box(.235,.325,-.23,-.19,G+.96,G+1.02,blk,.01)
    tube([(x,y,z) for x,y,z in spl([(.36,0,G+.10),(.55,.05,G+.05),(.95,.1,G+.045),(1.15,-.25,G+.045),(.85,-.75,G+.045),(.2,-.95,G+.045),(-.5,-.85,G+.045),(-.95,-.45,G+.045)],12)],.04,blk,res=6)
if name=='fashion-retail':
    lea=mat('lea',(.80,.70,.53),.42,coat=.25,bump=(150,.45)); tan=mat('tan',(.42,.14,.035),.4,coat=.35,bump=(120,.4)); st=mat('st',(.92,.86,.72),.6)
    body=[(-.98,0),(.98,0),(1.02,.05),(.88,1.18),(.80,1.25),(-.80,1.25),(-.88,1.18),(-1.02,.05)]; shape([rpoly(body,.16)],.50,lea,(0,0,G+.04),1,.09)
    fl=[(-.86,1.30),(.86,1.30),(.90,1.18),(.86,.74),(.62,.55),(.14,.50),(-.14,.50),(-.62,.55),(-.86,.74),(-.90,1.18)]; shape([rpoly(fl,.20)],.03,tan,(0,-.365,G+.04),1,.028); box(-.80,.80,-.36,.30,G+1.31,G+1.385,tan,.035)
    for i in range(46): t=i/45; P=spl([(-.80,1.12),(-.78,.80),(-.56,.63),(0,.575),(.56,.63),(.78,.80),(.80,1.12)],20); q=P[int(t*(len(P)-1))]; box(q[0]-.013,q[0]+.013,-.412,-.404,G+.04+q[1]-.004,G+.04+q[1]+.004,st)
    box(-.13,.13,-.45,-.39,G+.50,G+.74,brass,.02); lathe([(0,-.035),(.05,-.035),(.06,-.02),(.06,.02)],brass,'Y',(0,-.45,G+.62),32)
    for s in(-1,1): lathe([(.10,-.03),(.13,0),(.10,.03),(.07,0),(.10,-.03)],brass,'X',(s*.62,-.0,G+1.45),48); box(s*.62-.06,s*.62+.06,-.07,.07,G+1.36,G+1.42,brass,.015)
    tube([(x,0,z) for x,z in spl([(-.62,G+1.50),(-.60,G+1.85),(-.38,G+2.17),(0,G+2.28),(.38,G+2.17),(.60,G+1.85),(.62,G+1.50)],12)],.058,tan,res=6)
if name=='food-brands':
    lab=mat('lab',(1,1,1),.22,.0,coat=.9); nt=lab.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); at=nt.nodes.new('ShaderNodeMath'); at.operation='ARCTAN2'; nt.links.new(sx.outputs[1],at.inputs[0]); nt.links.new(sx.outputs[0],at.inputs[1]); m1=nt.nodes.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m1.inputs[1].default_value=3; nt.links.new(at.outputs[0],m1.inputs[0]); sn=nt.nodes.new('ShaderNodeMath'); sn.operation='SINE'; nt.links.new(m1.outputs[0],sn.inputs[0]); m2=nt.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY_ADD'; m2.inputs[1].default_value=.13; nt.links.new(sn.outputs[0],m2.inputs[0]); nt.links.new(sx.outputs[2],m2.inputs[2]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.1; mr.inputs[2].default_value=1.95; nt.links.new(m2.outputs[0],mr.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation='CONSTANT'; e=rp.color_ramp.elements; cols=[(.70,.03,.05),(.96,.88,.70),(.98,.38,.03),(.96,.88,.70),(.02,.32,.36),(.96,.88,.70),(.70,.03,.05)]; pos=[0,.22,.28,.44,.50,.66,.72]
    e[0].position=0; e[0].color=(*cols[0],1); e[1].position=pos[-1]; e[1].color=(*cols[-1],1); [e.new(p).__setattr__('color',(*c,1)) for p,c in list(zip(pos,cols))[1:-1]]; nt.links.new(mr.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs['Base Color'])
    lathe([(.52,.12),(.62,.24),(.62,1.86),(.52,2.02)],lab,'Z',(0,0,G),160,60); lathe([(0,.05),(.40,.05),(.44,0),(.48,0),(.52,.12)],steel,'Z',(0,0,G),160); lathe([(.52,2.02),(.525,2.07),(.51,2.09),(.49,2.07),(.47,2.0),(.40,1.99),(0,2.0)],steel,'Z',(0,0,G),160)
    tb=shape([[(.17*math.cos(a)*(1.25 if math.sin(a)>0 else 1),.24*math.sin(a)) for a in[2*math.pi*i/32 for i in range(32)]],[(.07*math.cos(a),-.09+.07*math.sin(a)) for a in[2*math.pi*i/20 for i in range(20)]]],.012,steel,(0,-.10,G+2.05),1,.006,(math.radians(4),0,0))
    dr=thin('dr',(.90,.90,.90),.16,.03,1.6); d0=None
    for i in range(330):
        a=rnd.random()*6.283; z=.28+rnd.random()*1.55; s=.010+.030*rnd.random()**3; loc=(.622*math.cos(a),.622*math.sin(a),G+z)
        if d0 is None: d0=ball(loc,1,dr,16,(s*.55,s,s*1.1)); d0.rotation_euler=(0,0,a)
        else: inst(d0,loc,(0,0,a),(s*.55,s,s*1.1))
    # an orange, one half
    pe=mat('pe',(1,.34,.01),.35,coat=.5,bump=(60,.6)); fl_=mat('fl',(1,.42,.03),.25,coat=.8,sss=.3); pith=mat('pith',(1,.82,.55),.5)
    o1=ball((-.92,-.35,G+.36),.36,pe,48); c=(.86,-.62,G+.33); R_=(math.radians(72),0,math.radians(18)); hh=lathe([(0,-.34)]+[(.34*math.cos(a),.34*math.sin(a)) for a in[-math.pi/2+math.pi/2*i/12 for i in range(1,13)]]+[(.31,.004),(0,.004)],pe,'Z',c,64,60); hh.rotation_euler=R_
    d=lathe([(0,.006),(.315,.006),(.312,.012),(0,.012)],pith,'Z',c,64); d.rotation_euler=R_
    for k in range(9):
        a0=2*math.pi*k/9; pts=[(.045*math.cos(a0+.35),.045*math.sin(a0+.35))]+[(.275*math.cos(a0+.07+.56*j/6),.275*math.sin(a0+.07+.56*j/6)) for j in range(7)]; sg=shape([pts],.02,fl_,c,1,.01,R_); sg.location=Vector(c)+(sg.rotation_euler.to_matrix()@Vector((0,0,.012)))
if name=='architecture':
    con=mat('con',(.80,.79,.76),.7,bump=(50,.2)); wd=mat('wd',(.50,.22,.075),.45,wood=(.2,1,6),coat=.2); gl=mat('gl',(.06,.09,.11),.03,coat=1); gls=mat('gls',(1,.72,.40),.2,emit=((1,.62,.28),2.2)); grs=mat('grs',(.20,.36,.08),.95,bump=(70,.8)); wat=mat('wat',(.01,.22,.32),.04,coat=1); leaf=mat('leaf',(.10,.24,.05),.9,bump=(14,2.2)); bark=mat('bark',(.25,.13,.06),.8)
    box(-1.12,1.12,-.86,.86,G,G+.12,con,.02); box(-1.09,1.09,-.83,.83,G+.12,G+.135,grs); g=G+.135
    box(-.70,.78,-.30,.62,g,g+.05,con,.01); box(-.55,.42,-.10,.55,g+.05,g+.50,con); box(-.50,.40,-.115,-.10,g+.09,g+.47,gls); [box(-.50+i*.225-.008,-.50+i*.225+.008,-.13,-.11,g+.07,g+.49,blk) for i in range(5)]; box(-.55,.42,-.13,-.10,g+.47,g+.5,blk)
    box(-.86,.62,-.36,.58,g+.50,g+.55,con,.008); box(-.10,.92,-.42,.42,g+.55,g+1.02,wd,.006); box(-.03,.85,-.436,-.42,g+.63,g+.95,gl); [box(-.03+i*.293-.008,-.03+i*.293+.008,-.45,-.43,g+.62,g+.96,blk) for i in range(4)]; box(-.16,1.0,-.50,.48,g+1.02,g+1.065,con,.008); box(.905,.93,-.30,.10,g+.63,g+.95,gls)
    for x in(.74,): box(x,x+.04,-.36,-.32,g+.05,g+.55,blk)
    box(-.95,.30,-.76,-.42,g-.02,g+.022,con,.005); box(-.90,.25,-.72,-.46,g+.01,g+.026,wat); [box(-.70+i*.13,-.61+i*.13,-.28,-.18,g+.05,g+.052,wd) for i in range(0)]
    [box(.42+i*.0,.70,-.50-i*.12,-.41-i*.12,g,g+.012,con) for i in range(3)]
    for x,y,h,r in((-.86,.44,.62,.27),(.98,.60,.44,.20),(.90,-.62,.30,.17),(-.92,.02,.34,.17)):
        tube([(x,y,g),(x+.01,y,g+h)],.02,bark); ball((x,y,g+h+r*.7),r,leaf,28,(1,1,1.05)); ball((x+r*.5,y-.05,g+h+r*.35),r*.66,leaf,24)
    start=-24
if name=='education':
    cs=[((.90,.16,.06),(-.52,-.05,0),-14,'A'),((.03,.20,.72),(.56,.05,0),16,'B'),((1,.60,.04),(.02,0,1),-4,'C')]; wdb=mat('wdb',(.80,.56,.30),.45,wood=(1,1,.18),coat=.3)
    for c,(x,y,l),r,t in cs:
        m_=mat('c'+t,c,.35,coat=.6); a=.48; e=bpy.data.objects.new('e',None); link(e); b4=set(bpy.data.objects); box(-a,a,-a,a,-a,a,wdb,.05)
        for rot in((0,0,0),(0,0,math.pi/2),(0,0,math.pi),(0,0,-math.pi/2),(-math.pi/2,0,0)):
            pv=bpy.data.objects.new('pv',None); link(pv); q=shape([[(-.38,-.38),(.38,-.38),(.38,.38),(-.38,.38)],[(-.32,-.32),(-.32,.32),(.32,.32),(.32,-.32)]],.02,m_,(0,-a-.002,0),1,.004); T=txt(t,.66,m_,(0,-a-.004,.01),ex=.014,bev=.004); q.parent=pv; T.parent=pv; pv.rotation_euler=rot; pv.parent=e
        for o in bpy.data.objects:
            if o not in b4 and o.parent is None: o.parent=e
        e.location=(x,y,G+a+l*.97); e.rotation_euler=(0,0,math.radians(r))
    # pencil
    yl=mat('yl',(1,.62,.03),.3,coat=.7); p=bpy.data.objects.new('pp',None); link(p); q=[lathe([(0,0),(.075,0),(.075,1.5),(0,1.5)],yl,'Z',(0,0,0),6,20),lathe([(.075,1.5),(.0,1.76)],wdb,'Z',(0,0,0),24),lathe([(.024,1.68),(0,1.765)],blk,'Z',(0,0,0),16),lathe([(.08,-.10),(.083,0),(.08,.02)],steel,'Z',(0,0,0),24),lathe([(0,-.22),(.06,-.22),(.075,-.19),(.075,-.10)],mat('er',(.9,.28,.32),.6),'Z',(0,0,0),24)]
    for o in q: o.parent=p; o.rotation_euler=(0,0,math.radians(15))
    p.location=(-.72,-.98,G+.065); p.rotation_euler=(math.radians(90),0,math.radians(82)); p.scale=(.82,.82,.82)
if name=='tech':
    be=mat('be',(.80,.73,.60),.45,coat=.15,bump=(200,.15)); be2=mat('be2',(.62,.55,.43),.5); scr=mat('scr',(.01,.02,.12),.05,coat=1,emit=((.05,.16,1),1.1)); wh=mat('wh',(1,1,1),.3,emit=((1,1,1),2.6)); ylw=mat('ylw',(1,.7,.1),.3,emit=((1,.62,.08),2.2)); key=mat('key',(.88,.83,.72),.5)
    box(-.80,.80,-.30,.86,G+.30,G+1.86,be,.09,6); box(-.62,.62,-.20,.70,G+.08,G+.34,be2,.04); box(-.72,.72,-.36,.60,G,G+.10,be,.03)
    shape([[(-.62,-.44),(.62,-.44),(.66,-.40),(.66,.42),(.62,.46),(-.62,.46),(-.66,.42),(-.66,-.40)]],.02,be2,(0,-.305,G+1.27),1,.006); grid(lambda u,w:((u-.5)*1.20,-.335-.035*(1-(2*u-1)**2)*(1-(2*w-1)**2),G+1.27+(w-.5)*.80),24,18,scr)
    ar=[(0,0),(0,-.40),(.095,-.315),(.165,-.465),(.235,-.435),(.165,-.29),(.29,-.28)]; shape([[(x+.02,y+.20) for x,y in ar]],.012,wh,(0,-.40,G+1.27),1)
    for x,z,w,m_ in((-.50,.30,.26,ylw),(-.50,.22,.40,wh),(-.50,.14,.33,wh),(-.50,-.22,.20,wh),(-.50,-.30,.30,ylw)): box(x,x+w,-.383,-.379,G+1.27+z-.018,G+1.27+z+.018,m_)
    box(.10,.62,-.315,-.29,G+.52,G+.56,blk,.005); box(.44,.52,-.33,-.29,G+.42,G+.46,be2,.005); ball((-.58,-.305,G+.50),.025,ylw,12); [box(-.62+i*.075,-.59+i*.075,-.31,-.29,G+.42,G+.58,be2) for i in range(1,5)]
    kb=box(-.74,.74,-1.12,-.58,G,G+.09,be,.03); k0=None
    for r in range(4):
        for c in range(12 if r<3 else 1):
            x,y=-.66+c*.12,-.66-r*.115
            if r==3: box(-.36,.36,y-.045,y+.045,G+.09,G+.135,key,.012); continue
            if k0 is None: k0=box(x-.048,x+.048,y-.045,y+.045,G+.09,G+.14,key,.014); kx,ky=x,y
            else: inst(k0,(x-kx,y-ky,0))
if name=='automotive':
    bod=mat('bod',(.86,.84,.78),.16,coat=1); st=mat('st',(.03,.10,.62),.18,coat=1); ch=mat('ch',(.8,.8,.83),.1,1); lea=mat('lea',(.30,.10,.03),.5); hel=mat('hel',(.95,.45,.02),.15,coat=1); zc=G+.50
    pr=[(0,-1.32),(.13,-1.31),(.21,-1.24),(.27,-1.05),(.315,-.70),(.34,-.30),(.345,.10),(.33,.50),(.26,.90),(.13,1.24),(0,1.36)]; prs=spl(pr[1:-1],8); b_=lathe([pr[0]]+prs+[pr[-1]],bod,'X',(0,0,0),96,180); b_.location=(0,0,zc)
    for lo,hi in((-1.0,-.86),): q=[p for p in prs if lo<=p[1]<=hi]; lathe([(r+.004,x) for r,x in q],st,'X',(0,0,zc),96,180)
    stp=[]; 
    for r,x in prs: stp.append((x,r))
    v=[];f=[]
    for x,r in stp:
        for a in(-.26,-.13,0,.13,.26): v.append((x,(r+.005)*math.sin(a),zc+(r+.005)*math.cos(a)))
    f=[(5*i+j,5*i+j+1,5*i+j+6,5*i+j+5) for i in range(len(stp)-1) for j in range(4)]; mesh('stripe',v,f,st)
    lathe([(0,-1.33),(.10,-1.325),(.12,-1.31),(.12,-1.25)],blk,'X',(0,0,zc),48); [box(-1.35,-1.32,-.10,.10,zc-.075+i*.03,zc-.068+i*.03,ch) for i in range(6)]; lathe([(.115,-1.34),(.14,-1.32),(.135,-1.28),(.115,-1.29)],ch,'X',(0,0,zc),64)
    ball((.30,0,zc+.27),.24,blk,32,(1.25,.86,.5)); lathe([(.225,0),(.25,.012),(.24,.035),(.22,.02)],lea,'Z',(.30,0,zc+.325),64).scale=(1.22,.86,1); ball((.36,0,zc+.50),.165,hel,40); grid(lambda u,w:(.36-.172*math.cos((u-.5)*2.2)*math.cos((w-.5)*.6),.172*math.sin((u-.5)*2.2),zc+.50+.172*math.sin((w-.5)*.6)),20,6,blk)
    grid(lambda u,w:(.02-.06*w-.06*math.cos((u-.5)*math.pi),.21*math.sin((u-.5)*math.pi),zc+.31+.15*w*math.cos((u-.5)*2.4)),20,6,mat('ws',(.7,.85,.95),.03,trans=.85),solid=.008)
    for s in(-1,1):
        ro=lathe([(0,-.02),(.175,-.02),(.18,0),(0,0)],white,'Y',(-.30,s*.322,zc+.125),64); ro.rotation_euler=(math.radians(-20)*(-s),0,0); T=txt('3',.30,st,(-.30,s*.349,zc+.135),(math.pi/2+math.radians(-20),0,0 if s<0 else math.pi),ex=.004)
        for x,r,w in((-.82,.33,.20),(.80,.40,.26)):
            y=s*(.60 if x<0 else .62); lathe([(r*.60,-w/2),(r*.90,-w/2),(r,-w*.32),(r+.008,0),(r,w*.32),(r*.90,w/2),(r*.60,w/2)],rub,'Y',(x,y,G+r),96,50); lathe([(r*.62,-w*.42),(r*.60,-w*.30),(r*.50,-w*.12),(r*.5,w*.12),(r*.60,w*.30),(r*.62,w*.42)],ch,'Y',(x,y,G+r),96)
            for k in range(18): a=2*math.pi*k/18; tube([(x+.05*math.cos(a+.25),y+s*w*.28,G+r+.05*math.sin(a+.25)),(x+r*.55*math.cos(a),y+s*w*.05*(1 if k%2 else -1),G+r+r*.55*math.sin(a))],.007,ch,res=2)
            lathe([(0,-.05),(.055,-.05),(.065,-.03),(.065,.05),(0,.05)],brass,'Y',(x,y+s*w*.30,G+r),32); tube([(x,0,G+r),(x,y,G+r)],.028,ch)
        tube([(x_,y_,z_) for x_,y_,z_ in spl([(-.62,s*.28,zc-.10),(-.45,s*.38,zc-.15),(.2,s*.40,zc-.17),(.75,s*.36,zc-.14),(1.30,s*.32,zc-.08)],8)],.038,ch) if s<0 else None
    start=-8
if name=='luxury':
    vel=mat('vel',(.05,.008,.02),.7,sheen=(1,(.9,.2,.4)),bump=(110,.3)); cush=mat('cush',(.82,.76,.66),.6,sheen=(1,(1,.95,.9)),bump=(100,.2)); gold=mat('gold',(1,.66,.25),.11,1); dia=mat('dia',(1,1,1),0,trans=1,ior=2.2)
    box(-.86,.86,-.70,.70,G,G+.52,vel,.07,6); box(-.76,.76,-.60,.60,G+.50,G+.60,cush,.05,6); tube([(-.865,-.705,G+.50),(.865,-.705,G+.50),(.865,.705,G+.50),(-.865,.705,G+.50)],.014,gold,True)
    L=bpy.data.objects.new('lid',None); link(L); a_=box(-.86,.86,-.70,.70,0,.44,vel,.07,6); b_=box(-.76,.76,-.60,.60,-.03,.03,cush,.03,6); a_.parent=b_.parent=L; a_.location=(0,-.70,0); b_.location=(0,-.70,0); L.location=(0,.70,G+.54); L.rotation_euler=(math.radians(-104),0,0)
    for s in(-1,1): box(-.30,.30,s*.045-.03,s*.045+.03,G+.585,G+.64,cush,.025,5)
    r=.42; zc=G+.56+r*.72; tube([(r*math.cos(t),0,zc+r*math.sin(t)) for t in[2*math.pi*i/96 for i in range(96)]],.045,gold,True,8); d=.235; zd=zc+r+.17
    for k in range(6): t=2*math.pi*k/6+.3; tube([(.03*math.cos(t),.03*math.sin(t),zc+r-.01),(d*.62*math.cos(t),d*.62*math.sin(t),zd-.05),(d*1.0*math.cos(t),d*1.0*math.sin(t),zd+.035),(d*.90*math.cos(t),d*.90*math.sin(t),zd+.065)],.016,gold)
    n=16; V=[(0,0,-.43*d*2)]+[(d*math.cos(2*math.pi*i/n),d*math.sin(2*math.pi*i/n),-.012) for i in range(n)]+[(d*math.cos(2*math.pi*i/n),d*math.sin(2*math.pi*i/n),.012) for i in range(n)]+[(d*.80*math.cos(2*math.pi*(i+.5)/8),d*.80*math.sin(2*math.pi*(i+.5)/8),.10*d*2*.95) for i in range(8)]+[(d*.56*math.cos(2*math.pi*i/8),d*.56*math.sin(2*math.pi*i/8),.162*d*2) for i in range(8)]
    F_=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]
    A_,B_,C_=1+n,1+2*n,1+2*n+8
    for i in range(8): g0,g1,g2=A_+2*i,A_+(2*i+1)%n,A_+(2*i+2)%n; k,k1=B_+i,B_+(i+1)%8; t0,t1=C_+i,C_+(i+1)%8; F_+=[(g0,g1,k),(g1,g2,k),(g0,k,t0),(t0,k,t1),(k,A_+(2*i+2)%n,t1)]
    F_+=[tuple(C_+i for i in range(8))]; D=mesh('dia',V,F_,dia,False); D.location=(0,0,zd)
    for x,y in((.0,0),): spot((-1.6,-2.4,4.2),(0,0,zd),420,16,(1,1,1),.02); spot((1.8,-2.2,3.4),(0,0,zd),260,16,(1,.95,.9),.02)
if name=='other':
    cob=mat('cob',(.03,.075,.66),.14,coat=1); q=txt('?',3.0,cob,(0,0,G+1.12),ex=.20,bev=.07); bpy.context.view_layer.update(); bb=[q.matrix_world@Vector(c) for c in q.bound_box]; q.location.z+=G-min(p.z for p in bb)+.0; q.location.x-=(min(p.x for p in bb)+max(p.x for p in bb))/2
piv=bpy.data.objects.new('PIV',None); link(piv)
for o in bpy.data.objects:
    if o not in before and o is not piv and o.parent is None and o.type!='LIGHT': o.parent=piv
area((-4.2,-4.6,6.2),(0,0,1.0),3.6,3.6,370,(1,.95,.88)); area((5.2,-1.6,3.4),(0,0,1.1),1.4,4.4,215,(.86,.92,1)); area((0,2.2,6.4),(0,0,1.1),4.5,1.2,170); area((-2.6,-7,1.6),(0,0,1.0),2.6,2.6,40)
o=camera((0,-10.2,3.55),0,0,look=(0,0,1.16),lens=93)
if FR=='s': piv.rotation_euler=(0,0,math.radians(start)); render(f'r/p_{name}.png')
else:
    n=int(FR); import os; os.makedirs(f'r/t_{name}',exist_ok=True)
    for i in range(n):
        fp=f'r/t_{name}/{i:03d}.png'
        if os.path.exists(fp): continue
        piv.rotation_euler=(0,0,math.radians(start-27+54*i/(n-1))); S.render.filepath=fp; bpy.ops.render.render(write_still=True)
    print('OK turn',name,flush=True)
