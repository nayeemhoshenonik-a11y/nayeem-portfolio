import sys; sys.path.insert(0,'.')
from pl import *
S=reset(760,760,96,transparent=True); sky([(-1,(.3,.3,.3)),(0,(.6,.6,.62)),(1,(1,1,1))],.7)
blk=mat('blk',(.018,.018,.024),.32,coat=.6); brass=mat('brass',(.88,.60,.26),.2,1)
lathe([(.80,0),(.80,.50),(.83,.56),(.90,.58),(.98,.55),(1.0,.48),(1.0,.30),(.97,.27),(.97,.12),(1.0,.08),(1.0,0)],blk,'Z',(0,0,0),220,30)
for i in range(110): a=2*math.pi*i/110; o=box(.965,1.004,-.010,.010,.13,.26,blk,.004,2); o.rotation_euler=(0,0,a)
lathe([(.80,.44),(.815,.50),(.835,.52),(.80,.52)],brass,'Z',(0,0,0),220)
area((-3,3,5),(0,0,0),2.4,2.4,260); area((3.5,-2,4),(0,0,0),1.2,3,90); area((-1,-4,3),(0,0,0),3,1,50)
c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); S.camera=o; c.type='ORTHO'; c.ortho_scale=2.06; o.location=(0,0,10); render('r/loupe.png')
