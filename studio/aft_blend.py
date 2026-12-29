"""Build a focused, adjustable exhaust module from a clean copy of SKYTRACE_F22A.blend.
Use Blender in background with the model loaded, then this Python script.
No embedded scripts or add-ons are used in the saved file.
"""
from pathlib import Path
import os,bpy,math
from mathutils import Vector,Euler
from math import pi
b=bpy
s=b.context.scene
assert 'F22A' in b.data.objects and 'NozzleTopL' in b.data.objects
s.frame_set(1)
context=b.context
deps=b.context.evaluated_depsgraph_get()
s.timeline_markers.clear()
s.camera=None
s.animation_data_clear()
out=Path(os.getenv('AFT_FILE',str(Path(__file__).resolve().parents[1]/'output/F22A_Aft.blend'))).resolve()
assert out!=Path(b.data.filepath).resolve()
out.parent.mkdir(exist_ok=True,parents=True)
c0=b.data.collections.get('07   /   Propulsion')
assert c0 is not None
members=list(c0.all_objects)
print('PROPULSION',len(members),[o.name for o in members],flush=True)
root=b.data.objects['F22A']
original=[x.matrix_world.translation.copy() for x in members if x.name in {'Nozzle'+name+tag for name in ['Top','Base'] for tag in 'LR'}]
assert len(original)==4
origin=sum(original,Vector((0,0,0)))/4
print('AFT ORIGIN',tuple(origin))
assert (origin-Vector((0,-6.795,-.105))).length<.0001
for ob in list(b.data.objects):
 if ob.type=='LIGHT' or ob==root or ob in members:ob.animation_data_clear()
 else:b.data.objects.remove(ob,do_unlink=True)
assert len([q for q in members if q.type=='MESH'])==11
assert len([q for q in members if q.type=='EMPTY'])==6
for col in list(b.data.collections):
 if col!=c0 and not col.all_objects:b.data.collections.remove(col)
for tx in list(b.data.texts):b.data.texts.remove(tx)
for ac in list(b.data.actions):
 if not ac.users or not ac.users-ac.use_fake_user:b.data.actions.remove(ac)
root.animation_data_clear()
root.name='Aft module'
for k in list(root.keys()):del root[k]
# Re-centre the top-level children while preserving the four hinge centres.
root.location=(0,0,0)
for ob in list(root.children):ob.location-=origin
for lamp in [a for a in b.data.objects if a.type=='LIGHT']:lamp.location-=origin
for col in list(root.users_collection):col.name='01   /   Controls'
c0.name='02   /   Twin nozzle assembly'
for c in list(b.data.collections):
 if any(q.type=='LIGHT' for q in c.objects):c.name='03   /   Lighting'
ctl=root.users_collection[0]
root.empty_display_size=.23
root.empty_display_type='PLAIN_AXES'
for ob in members:
 if ob.type=='EMPTY':ob.empty_display_size=.095
 if ob.parent!=root and ob.parent not in members:raise AssertionError(ob.name)
controller=root
controller['Demo']=True
controller.id_properties_ui('Demo').update(description='Play the built-in six second inspection sequence. Disable for manual controls.',default=True)
for k,lo,hi,description in [('Open',0.,1.,'Maintenance opening from stowed to fully raised'),('Pitch',-1.,1.,'Pitch in flight; automatically blends out when the module is open')]:
 controller[k]=.0
 controller.id_properties_ui(k).update(min=lo,max=hi,soft_min=lo,soft_max=hi,precision=3,description=description,default=.0)
s.name='SKYTRACE   /   Twin nozzle inspection'
s.frame_start=1;s.frame_end=180;s.render.fps=30;s.render.fps_base=1.0
s.render.resolution_x=1920;s.render.resolution_y=1200;s.render.resolution_percentage=100
s.render.filepath='//Aft_'
s.render.image_settings.file_format='PNG'
s.cycles.samples=40
s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=True
sequence=b.data.objects.new('Sequence channels',None)
ctl.objects.link(sequence)
sequence.empty_display_size=.06
sequence.hide_render=True
sequence.hide_select=True
for frame,service,vector in [(1,0,0),(25,0,0),(41,0,1),(55,0,-1),(69,0,0),(74,0,0),(98,1,0),(116,1,0),(142,0,0),(180,0,0)]:
 for k,v in [('Open',service),('Pitch',vector)]:
  sequence[k]=float(v)
  sequence.keyframe_insert(data_path='["'+k+'"]',frame=frame,group='Nozzle demo')
for side in 'LR':
 for which,sign in [('Top',-1.),('Base',1.)]:
  o=b.data.objects['Nozzle'+which+side]
  o.rotation_mode='XYZ'
  o.rotation_euler=(0,0,0)
  dr=o.driver_add('rotation_euler',0).driver
  dr.type='SCRIPTED'
  for name,source,prop in [('play',controller,'Demo'),('manual',controller,'Open'),('angle',controller,'Pitch'),('auto',sequence,'Open'),('curve',sequence,'Pitch')]:
   v=dr.variables.new();v.name=name;v.type='SINGLE_PROP'
   t=v.targets[0];t.id_type='OBJECT';t.id=source;t.data_path='["'+prop+'"]'
  f=math.radians(sign*56)
  p=math.radians(-9)
  dr.expression='(%0.11f*auto+%0.11f*curve) if play else (%0.11f*manual+%0.11f*angle*(1.-manual))'%(f,p,f,p)
  if not dr.is_simple_expression:raise AssertionError(dr.expression)
cams=b.data.collections.new('04   /   Inspection cameras')
s.collection.children.link(cams)
def add(title,where,at,mm=54,orth=0):
 data=b.data.cameras.new(title); ob=b.data.objects.new(title,data)
 cams.objects.link(ob);data.lens=mm
 data.clip_start=.03;data.clip_end=100;data.display_size=.29
 ob.location=where
 if orth:
  data.type='ORTHO';data.ortho_scale=orth
  ob.rotation_euler=(0.,0.,-pi*.5)
 else:ob.rotation_euler=(Vector(at)-Vector(where)).to_track_quat('-Z','Y').to_euler()
 return ob
profile=add('01   /   Top interface',(0,.19,13),(0,0,0),orth=9.3)
hero=add('02   /   Claw shells',(-5.58,-7.64,5.29),(0,.028,0.),58)
rear=add('03   /   Open service',(0,-10.65,.01),(0,.14,0),59)
underside=add('04   /   Lower liners',(-4.9,-8.11,-3.71),(0,.1,0),53)
for title,f,cam in [('Shells',1,hero),('Pitch',27,underside),('Return',58,hero),('Open',74,rear),('Inspection',99,rear),('Close',117,hero),('Serrations',143,profile),('Home',165,hero)]:
 mark=s.timeline_markers.new(title,frame=f);mark.camera=cam
s.camera=hero
s.frame_set(1)
b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for img in b.data.images:
 if img.type=='IMAGE' and img.source=='FILE':
  assert img.packed_file is not None,img.name
  img.filepath='//maps/'+img.name
for o in b.data.objects:o.select_set(False)
controller.select_set(True);context.view_layer.objects.active=controller
helptext=b.data.texts.new('START HERE')
helptext.write('''SKYTRACE • Full-size aft module, separate rig

Select "Aft module" in collection 01. Open Object Properties > Custom Properties.
Leave Demo enabled to scrub or play frames 1–180 at 30 fps. Numpad 0 toggles cameras.
Turn Demo OFF to use Open (maintenance spread) and Pitch (flight movement).
Opening overrides pitch progressively so the two poses cannot conflict.
The four pivot drivers are simple math expressions. No scripts or add-ons are required.
The grey shroud includes the serrated skin interface. The forward edge of this
partial model is the attachment boundary, normally buried in the fuselage.

To overlay this model at its original position on the full Blender F-22A:
Move the selected root to (0, -6.795, -0.105). Hide the original collection 07.
The separate game GLB uses (0, -0.105, 6.795) in glTF coordinates.
A visual game asset inspired by aircraft photographs. Not a technical drawing.
''')
for window in b.data.screens:
 for area in window.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False
   sp.clip_start=.025;sp.clip_end=250.
   sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
   sp.region_3d.view_location=(.0,.0,.0)
   sp.region_3d.view_distance=7.5
   sp.region_3d.view_rotation=hero.rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='CAMERA'
   sp.region_3d.view_camera_zoom=9.
  elif area.type=='PROPERTIES':
   try:area.spaces.active.context='OBJECT'
   except TypeError:pass
  elif area.type=='TEXT_EDITOR':area.spaces.active.text=helptext
s.frame_set(1);context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('BUILD AFT COMPLETE',out,out.stat().st_size)
