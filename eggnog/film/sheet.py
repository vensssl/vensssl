import sys,time; sys.path.insert(0,'.')
from kit import *
s=reset()
DAVIS=dict(tone=(.74,.44,.31),hair=(.42,.13,.03),eye=(.10,.30,.45),style="quiff",scarf=(.42,.02,.02),seed=3)
CAP=dict(tone=(.68,.42,.30),hair=(.05,.03,.02),eye=(.16,.10,.04),coat="captain",style="side",hat="bicorne",beard="chops",stache=True,tall=1.12,drunk=.15,seed=5,nose=1.25,lids=.22)
a=Char(**DAVIS); a.pose(loc=(-.75,0,0),mouth="open",brow=1,L=(.45,-.25,.75),R=(-.45,-.25,.7),look=(.15,0),rz=.15)
b=Char(**CAP); b.pose(loc=(.1,.1,0),mouth="flat",lid=.25,brow=-.3,rz=.05)
c=Char(tone=(.72,.45,.34),hair=(.45,.43,.40),coat="boss",style="bald",fat=1.35,beard="chops",seed=8,drunk=.3,old=True,eye=(.2,.25,.3)); c.pose(loc=(.95,0,0),mouth="frown",brow=-.8,brang=.4,rz=-.1)
g=mat("fl",(.25,.2,.16),.7); box(g,8,8,.1,loc=(0,0,-.05)); box(g,8,.1,6,loc=(0,2,3))
light("AREA",(-2.5,-3,3.2),160,(1,.75,.5),1.2,target=(0,0,1)); light("AREA",(3,1,2.6),110,(.5,.65,1),1,target=(0,0,1)); world((.05,.06,.09),1)
cam=Cam(48,5.6); cam.at((0,-4.6,1.35),(0,0,.98))
s.render.engine='CYCLES'; s.render.resolution_x,s.render.resolution_y=1080,900; s.cycles.samples=48; s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath='/tmp/claude-0/s/906062061091/scratchpad/sheet.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('T',time.time()-t)
