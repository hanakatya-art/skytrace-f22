import bpy,os,json,math
from pathlib import Path
from mathutils import Vector as Vec
s=bpy.context.scene
o=bpy.data.objects
print('CHECK Blender',bpy.app.version_string,s.name,s.frame_start,s.frame_end,s.render.fps)
print('CHECK Packed',[(i.name,i.size[:],i.packed_file is not None) for i in bpy.data.images if i.source=='FILE'])
print('CHECK nodes',len([i for i in o if i.type=='EMPTY']),'mesh',len([i for i in o if i.type=='MESH']), 'actions',len(bpy.data.actions),'lights',len([i for i in o if i.type=='LIGHT']))
print('CHECK polygons',sum(len(i.data.polygons) for i in o if i.type=='MESH'))
for f in [1,20,69,97,184,208,228,247,272,321,322,335,357,360,373,393,420]:
 s.frame_set(f)
 bpy.context.view_layer.update()
 if f in [321,357,373,393,420]:
  for wing in 'LR':
   a=56. if f in [357,373] else .0
   assert abs(math.degrees(o['NozzleTop'+wing].rotation_euler.x)+a)<.01
   assert abs(math.degrees(o['NozzleBase'+wing].rotation_euler.x)-a)<.01
 print('CHECK frame',f,'main',*[tuple(round(v,2) for v in o[name].matrix_world.translation) for name in ['WheelL','WheelN','DartL','FoxL']], 'glass',round(math.degrees(o['Canopy'].rotation_euler[0]),3),'door',round(math.degrees(o['BayOuterL'].rotation_euler[1]),3),flush=True)
s.frame_set(1)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert len(bpy.data.actions)>15
if os.getenv('STILL'):
 s.render.filepath=str(Path(__file__).resolve().parents[1]/'qa'/(os.getenv('STILL')+'.png'))
 s.render.resolution_percentage=int(os.getenv('PCT',100))
 s.cycles.samples=int(os.getenv('N',64))
 s.cycles.use_adaptive_sampling=True
 s.cycles.adaptive_threshold=.012
 bpy.ops.render.render(write_still=True)
