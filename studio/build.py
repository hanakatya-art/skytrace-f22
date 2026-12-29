from pathlib import Path
import os,sys
W=Path(__file__).resolve().parent
ROOT=W.parent
def run(f):
 p=W/'lib'/(f+'.py')
 if p.exists():exec(compile(p.read_text(),str(p),'exec'),globals())
for script in ['base','hull','surfaces','canopy','engine','cockpit','stores','gear','details']:run(script)
make_all()
run('stage')
run('pose')
scene.render.resolution_x=int(os.getenv('WIDTH',1024))
scene.render.resolution_y=int(os.getenv('HEIGHT',700))
scene.cycles.samples=int(os.getenv('SAMPLES',4))
if os.getenv("BAKE")=="1":run("bake")
for view0 in os.getenv('VIEWS','hero').split():
 if view0=='hero':shoot('front',(-14,26,13),(0,-.23,.21),53)
 if view0=='back':shoot('back',(17,-25,9),(0,-.71,.25),54)
 if view0=='top':shoot('plan',(0,0,32),(0,0,0),55,29.)
 if view0=='low':shoot('belly',(-16,21,-14),(0,0,-.3),52)
 if view0=='cockpit':
  for ob in nodes['Pilot'].children_recursive:ob.hide_render=True
  shoot('flightdeck',(0,4.91,.89),(0,5.741,.395),15)
  for ob in nodes['Pilot'].children_recursive:ob.hide_render=False
 if view0=='profile':shoot('pro',(34,0,.02),(0,0,.56),60,21)
 if view0=='face':shoot('nose',(7,18,3.1),(0,4.07,.2),58)
 if view0=='tail':shoot('fan',(2,-15,1),(0,-6.,.0),51)
 if view0=='bay':pose(1,rail=1);shoot('bay',(-4.45,1.1,-7.),(0,.12,-.5),38)
 if view0=='close':shoot('glass',(2.9,7.5,1.82),(0,5.13,.694),38)
 if view0=='gear':pose(0,1,1,1,0,1);shoot('gear',(17,21,2.7),(0,-.25,.0),45)
 if view0=='wheel':pose(0,1,1,0,0,1);shoot('wheel',(6,1,-2.2),(.29,-1.992,-.814),48)
 if view0=='loaded':pose(1,1,1,0,1,.7);shoot('inspect',(-14.35,19.54,-7.24),(0,-.513,-.21),44)
