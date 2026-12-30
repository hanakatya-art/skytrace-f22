# Make a neutral runtime rig and two separate, portable animated masters.
import json,struct
from itertools import chain
out=ROOT/'output'
out.mkdir(exist_ok=True)
proj=ROOT/'project'/'aircraft'
proj.mkdir(exist_ok=True)
scene.frame_start=1;scene.frame_end=720;scene.render.fps=30
scene.frame_set(1)
pose57()
bpy.context.view_layer.update()
root=nodes[family]
root['Airframe']='Su-57  /  ПАК ФА  /  057  •  SKYTRACE'
root['Rig']='Metres. Nose +Y in Blender, -Z in glTF. Station 10.05 at origin.'
root['Systems']='Two tandem main bays, two wing-root bays, two independent nozzle pivots'
root['Displays']='MFD0 and MFD1 multi-function panels. MFD2 attitude strip. MFD3 systems.'
root['Game']='Artistic game model. Animation and markings are illustrative.'
def select57():
 bpy.ops.object.select_all(action='DESELECT')
 for ob in [*nodes.values(),*registry.values()]:ob.select_set(True)
 bpy.context.view_layer.objects.active=root
select57()
source=proj/'Su57.glb'
bpy.ops.export_scene.gltf(filepath=str(source),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_normals=True,export_extras=True,export_draco_mesh_compression_enable=False,export_cameras=False,export_lights=False)
print('SAVED GAME GLB',source.stat().st_size,flush=True)
keys={
 'pitch':[(1,0),(18,.86),(35,-.52),(48,0),(423,0),(449,.84),(475,-.83),(505,0)],
 'yaw':[(1,0),(18,-.69),(35,.95),(48,0),(423,0),(449,.72),(475,-.64),(505,0)],
 'roll':[(1,0),(18,-.74),(35,.9),(48,0),(423,0),(449,-.45),(475,.53),(505,0)],
 'aperture':[(407,0),(431,1),(454,.673),(474,.99),(488,1.),(510,0)],
 'gearh':[(49,0),(61,1),(161,1),(174,0)],
 'gear':[(61,0),(88,1),(138,1),(161,0)],
 'canopy':[(91,0),(111,1),(120,1),(137,0)],
 'flap':[(51,0),(87,1),(138,1),(169,0)],
 'bays':[(180,0),(199,1),(273,1),(292,0),(307,0),(322,1),(382,1),(399,0)],
 'rail':[(199,0),(214,1),(258,1),(273,0),(534,0),(546,1),(578,1),(591,0)],
 'drop':[(222,0),(230,1.113),(237,2.16),(248,3.15),(257,3.72),(280,4.411),(292,5.),(293,0.)],
 'forward':[(222,0),(230,-.12),(237,.21),(248,5.14),(257,17.51),(280,65.),(292,87.),(293,0.)],
 'cruise':[(299,0),(300,1),(400,1),(401,0)],
 'glide':[(333,0),(340,1.359),(349,2.096),(361,2.525),(374,3.04),(399,4.12),(400,4.176),(401,0.)],
 'depart':[(333,0),(340,-.08),(349,.141),(361,.591),(374,6.341),(399,48.),(400,49.),(401,0.)],
 'unfold':[(344,0),(358,1),(400,1),(401,0)],
 'side_only':[(520,0),(534,1),(592,1),(606,0)],
 'short_drop':[(549,0),(556,.73),(568,1.87),(582,2.731),(606,3.858),(607,0.)],
 'short_fwd':[(549,0),(556,.18),(568,4.76),(582,24.65),(606,62.),(607,0.)],
 'rear_only':[(612,0),(629,1),(675,1),(690,0)],
 'bomb_drop':[(632,0),(642,1.69),(652,4.882),(664,10.283),(690,34.73),(691,0)],
 'bomb_fwd':[(632,0),(642,.073),(652,.451),(664,1.883),(690,6.73),(691,0)]}
def inspect_pose(f):
 vals={}
 for k,pts in keys.items():
  val=pts[-1][1] if f>=pts[-1][0] else pts[0][1]
  for (a,x),(b,y) in zip(pts,pts[1:]):
   if a<=f<=b:
    t=(f-a)/(b-a)
    val=mix(x,y,t if k in ('drop','forward','glide','depart') else smooth(t))
    break
  vals[k]=val
 pose57(**vals)
def gather():
 # Each sample is expressed in glTF +Y-up local transforms, without constraints.
 r={}
 for key,o in nodes.items():
  if key==family:continue
  x,y,z=o.location
  r[key,'translation']=(x,z,-y)
  a,b,c=o.scale
  r[key,'scale']=(a,c,b)
  q=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion()
  r[key,'rotation']=(q.x,q.z,-q.y,q.w)
 return r
samples={}
for f in range(1,721):
 inspect_pose(f)
 samples[f]=gather()
# The glTF contains lightweight independent inspection clips and one full sweep.
src=source.read_bytes()
n=struct.unpack_from('<I',src,12)[0]
doc=json.loads(src[20:n+20]);data=bytearray(src[n+28:])
ids={v['name']:i for i,v in enumerate(doc['nodes'])}
def addbuf(rows,typ):
 while len(data)%4:data.append(0)
 start=len(data)
 values=tuple(chain.from_iterable(rows))
 data.extend(struct.pack('<%df'%len(values),*values))
 view=len(doc['bufferViews'])
 doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(data)-start))
 idx=len(doc['accessors'])
 record=dict(bufferView=view,componentType=5126,count=len(rows),type=typ)
 if typ=='SCALAR':record.update(min=[min(values)],max=[max(values)])
 doc['accessors'].append(record)
 return idx
doc['animations']=[]
def clip(name,a,b):
 ts=list(range(a,b+1))
 timeline=addbuf([((f-a)/30.,) for f in ts],'SCALAR')
 anim=dict(name=name,samplers=[],channels=[])
 for key,first in samples[1].items():
  k,path=key
  row=[samples[f][key] for f in ts]
  if all(x==first for x in row):continue
  assert k in ids,k
  assert 'matrix' not in doc['nodes'][ids[k]],k
  outidx=addbuf(row,'VEC4' if path=='rotation' else 'VEC3')
  cursor=len(anim['samplers'])
  anim['samplers'].append(dict(input=timeline,output=outidx,interpolation='LINEAR'))
  anim['channels'].append(dict(sampler=cursor,target=dict(node=ids[k],path=path)))
 assert anim['channels'],name
 doc['animations'].append(anim)
for name,a,b in [('00  Inspection',1,720),('01  Flight controls',1,48),('02  Wheels down',49,88),('03  Canopy',89,137),('04  Gear up',138,174),('05  Open bays',180,199),('06  R-74M2 rails',199,214),('07  R-77M release',218,273),('08  Close bays',273,292),('09  Kh-69 present',300,329),('10  Kh-69 release',330,399),('11  Thrust vectoring',407,510),('12  Nozzle aperture',407,431),('13  R-74M2 release',520,606),('14  KAB-500S release',612,690)]:
 clip(name,a,b)
doc['asset']['generator']='SKYTRACE 1.4 • Blender 4.3 / flight rig'
doc['scenes'][0]['name']='Su-57 • 057'
doc['buffers'][0]['byteLength']=len(data)
js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*((-len(js))%4)
header=struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')
dest=out/'SKYTRACE_Su57.glb'
dest.write_bytes(header+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
print('SAVED GLB',dest.stat().st_size,len(doc['animations']),'clips',flush=True)
# Blender keys on mechanical pivots only. Every object remains editable.
for (k,channel),initial in samples[1].items():
 seq=[rec[k,channel] for rec in samples.values()]
 if all(x==initial for x in seq):continue
 o=nodes[k]
 attr={'rotation':'rotation_quaternion','translation':'location','scale':'scale'}[channel]
 if channel=='rotation':o.rotation_mode='QUATERNION'
 for j,x in enumerate(seq):
  if 0<j<len(seq)-1 and x==seq[j-1] and x==seq[j+1]:continue
  if channel=='rotation':value=(x[3],x[0],-x[2],x[1])
  elif channel=='translation':value=(x[0],-x[2],x[1])
  else:value=(x[0],x[2],x[1])
  setattr(o,attr,value)
  o.keyframe_insert(data_path=attr,frame=j+1,group='Inspection')
for o in nodes.values():
 if not o.animation_data or not o.animation_data.action:continue
 for fc in o.animation_data.action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
cam.data.clip_start=.029
aim(cam,(-14.6,25.4,13.3),(0,-.561,.064),51)
rig=collection('STUDIO   /   Inspection cameras')
def shot(f,name,eye=None,at=None,mm=None):
 marker=scene.timeline_markers.new(name,frame=f)
 node=cam
 if eye:
  data0=bpy.data.cameras.new(name);data0.clip_start=.035;data0.clip_end=300.
  node=bpy.data.objects.new('CAM   /   '+name,data0);rig.objects.link(node)
  aim(node,eye,at,mm)
 marker.camera=node
shot(1,'057  /  FLIGHT')
shot(12,'CONTROL CHECK',(10.8,-17.13,7.37),(0,-2.6,.06),42.)
shot(49,'LANDING GEAR',(-13.76,11.13,-4.62),(0.,-.335,-.38),33.)
shot(90,'CANOPY',(5.36,9.92,2.94),(0,4.541,.88),45.)
shot(138,'RETRACT',(-14.34,-13.47,-4.96),(0,-1.117,-.303),33.)
shot(180,'TANDEM BAYS',(-5.62,3.93,-10.76),(.0,-.723,-.579),35.)
shot(214,'R-77M',(-13.3,4.798,-5.19),(0,1.964,-1.614),28.)
shot(259,'R-74M2 RAILS',(7.213,4.813,-3.563),(1.795,-.637,-.564),36.)
shot(295,'STRIKE LOAD',(-5.352,-4.1,-9.288),(.0,-1.7,-.744),36.)
shot(330,'Kh-69',(5.625,2.678,-6.262),(.0,-2.051,-1.259),37.)
shot(362,'DEPLOY',(-13.7,4.11,-6.043),(0,.46,-1.358),31.)
shot(383,'SECURE',(4.387,-5.244,-9.553),(0,-1.387,-.83),36.)
shot(405,'PETALS',(-3.511,-14.75,2.453),(0,-7.36,-.09),41.)
shot(440,'VECTOR',(0.,-17.21,-.22),(0,-6.993,-.19),50.)
shot(485,'NOZZLES',(-5.574,-13.857,4.977),(0.,-6.655,.138),41.)
shot(511,'CLEAN')
shot(520,'R-74M2 RACK',(6.771,3.66,-4.663),(2.379,-.641,-.716),43.)
shot(550,'R-74M2 RELEASE',(9.836,5.166,-3.936),(2.631,.5,-1.241),35.)
shot(580,'DOORS',(6.843,-4.092,-4.914),(2.196,-.676,-.546),39.)
shot(612,'KAB-500S',(3.397,.556,-6.312),(.069,-2.786,-.684),36.)
shot(636,'BOMB AWAY',(11.618,.512,-5.162),(.212,-2.487,-2.729),31.)
shot(663,'BAY SECURE',(-6.74,-5.931,-9.218),(0,-1.421,-.64),39.)
shot(694,'CLEAN')
scene.frame_set(1);scene.camera=cam
scene.render.resolution_x=2400;scene.render.resolution_y=1500;scene.cycles.samples=96
try:
 import _cycles
 scene.cycles.use_denoising=_cycles.with_openimagedenoise
except (AttributeError,ImportError):scene.cycles.use_denoising=False
scene.render.filepath='//SU57_'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=root
for block in bpy.data.screens:
 for area in block.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO'
   sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
   sp.overlay.show_overlays=False;sp.show_gizmo=False
   sp.clip_start=.01;sp.clip_end=1000
   sp.region_3d.view_distance=22.25;sp.region_3d.view_location=(0,-.193,.283)
   sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='PERSP'
  if area.type=='OUTLINER':
   area.spaces.active.show_restrict_column_render=True
   area.spaces.active.show_restrict_column_viewport=True
info=bpy.data.texts.new('START HERE')
info.write("""SKYTRACE  •  1.4  /  Su-57  /  057                   1 unit = 1 metre

Press Numpad 0 for the inspection cameras, then Space to play.
The timeline is 24 seconds at 30 fps. All keys are editable.
001 flight      018 pitch / roll      088 wheels      111 cockpit
199 open bays   214 R-74M2 rails      237 R-77M       273 rail return
300 Kh-69 fit   333 separation        358 wing deploy 431 aperture
449 vectoring   549 R-74M2            632 KAB-500S    694 clean

The Su57 parent carries the complete model. The nose points along +Y
in Blender and -Z in glTF. Collections group mechanical systems.
The four cockpit panels show UV stills in this file. Their live feeds
are rendered by the native desktop game.
The aft weapons are alternatives. Reuse frame 1 for KAB-500S and
frame 300 for Kh-69. Both fit in the same space. When editing the rig,
set CruiseL/R and HammerL/R to complementary uniform scales.
SKYTRACE_Su57.glb has the full inspection and fourteen reusable clips.
The game's Su57.glb uses the same joints with live control inputs.
Original artwork for entertainment. Markings, loadouts, deployment
and aircraft motion are artistic approximations of public imagery.
""")
bpy.ops.file.pack_all()
for im in bpy.data.images:
 if im.packed_file:im.filepath='//maps/'+im.name
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'SKYTRACE_Su57.blend'),compress=True)
print('SAVED BLEND',flush=True)
