"""SKYTRACE Su-57. Generate the Blender airframe and the runtime model, in metres."""
from pathlib import Path
import os,sys
W=Path(__file__).resolve().parent
ROOT=W.parent
AIR_ID='Su57';S_CENTER=10.05
def run(f):
 p=W/('lib' if f in ('base','stage','undercarriage','crew') else 'felon')/(f+'.py')
 exec(compile(p.read_text(),str(p),'exec'),globals())
for script in ('base','spine','inlets','wing','al41','deck','arms','wheels','markings'):
 if script=='base' or (W/'felon'/(script+'.py')).is_file():run(script)
make_all()
run('stage')
cam.data.name='Sukhoi • inspecting lens'
if (W/'felon'/'motion.py').exists():run('motion')
if os.getenv('BAKE')=='1':run('pack')
scene.render.resolution_x=int(os.getenv('WIDTH',1280))
scene.render.resolution_y=int(os.getenv('HEIGHT',832))
scene.cycles.samples=int(os.getenv('SAMPLES',4))
views={'plan':((0,0,38),(0,0,0),56,30.8),'profile':((-33,0,.02),(0,0,.41),67,22.),
'front':((-14.6,25.4,13.3),(0,-.561,.064),54,0),'aft':((13.4,-23.5,10.66),(0,-1.07,.119),51,0),
'back':((0,-31.5,4.6),(0,-3.636,.21),56,0),'belly':((-11.2,18.893,-20.3),(0,-.746,-.14),51,0),
'top3':((9.84,15.85,25.1),(0,-.289,.1),47,0),'face':((-1.7,29.,3.473),(0,1.,0),69,0),
'eyes':((3.94,11.237,2.36),(.01,5.84,.62),48,0),'hot':((-3.511,-14.75,2.453),(0,-7.36,-.09),44,0),
'fan':((-.596,-12.57,.537),(0,-8.43,-.09),30,0),
'gear':((-14.,24.,2.7),(0,-.218,-.2),50,0),'pit':((0,5.53,.978),(0,6.311,.477),17,0),
'bays':((6.3,3.78,-10.6),(0,-.89,-.486),45,0),'rail':((6.605,4.83,-4.019),(1.38,.32,-.35),38,0),
'drop':((-6.2,-4.41,-10.33),(.0,-2.258,-1.42),36,0),
'deploy':((3.84,2.37,-7.8),(.0,-1.037,-1.03),25,0),
'cruise':((3.285,1.347,-4.182),(.0,-2.537,-1.197),37,0),
'line':((.15,.013,-25.),(.0,-.776,-.719),45,14.8),
'walk':((7.26,4.69,-2.298),(1.118,-.574,-.783),39,0)}
for v in os.environ.get("VIEWS","front").split():
 if 'pose57' in globals():
  if v in ['bays','rail']:pose57(bays=1.,rail=1.)
  elif v in ['line']:pose57(bays=1.,rail=1.)
  elif v in ['deploy','cruise']:pose57(bays=1.,rail=1.,cruise=1.,unfold=1.,glide=1.931,depart=.077)
  elif v=='drop':pose57(bays=1.,rail=1.,drop=2.54,forward=1.373)
  elif v in ['gear','walk']:pose57(gear=1.,gearh=1.,canopy=1.,flap=1.)
  else:pose57()
 if v=='pit':
  for ob in nodes['Pilot'].children_recursive:ob.hide_render=True
 scene.frame_set(1)
 shoot('su_'+v,*views[v])
 if v=='pit':
  for ob in nodes['Pilot'].children_recursive:ob.hide_render=False
