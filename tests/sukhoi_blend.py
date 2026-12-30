"""Open SKYTRACE_Su57.blend in Blender's background mode, run with --python-exit-code 1."""
import bpy,math
s=bpy.context.scene
o=bpy.data.objects
assert s.frame_end==720 and s.render.fps==30
assert len(o['Su57'].children_recursive)>165
maps=[i for i in bpy.data.images if i.type=='IMAGE' and i.users>0]
assert len(maps)>=5
assert all(i.packed_file and i.filepath.startswith('//maps/') for i in maps)
def frame(f):
 s.frame_set(f)
 bpy.context.view_layer.update()
 assert s.camera is not None
 for key in ['VectorR','Canopy','LegL','NoseLeg','GlideLL','FoxL','HammerR']:
  assert all(math.isfinite(v) for q in o[key].matrix_world for v in q),key
def z(k):return o[k].matrix_world.translation.z
frame(1)
assert abs(z('HammerL')+.339)<1e-4 and o['CruiseL'].scale.x<.01
frame(88)
for k in ['WheelL','WheelR','WheelNL','WheelNR']:
 assert abs(z(k)-(.287 if 'N' in k else .449)+1.882)<.001,k
frame(111)
assert o['Canopy'].rotation_quaternion.angle>.551
frame(214)
assert z('DartL')<-.84 and o['BayFrontL'].rotation_quaternion.angle>1.7
frame(257)
assert z('FoxL')<-3.
frame(358)
assert o['CruiseR'].scale.x>.99 and o['GlideRL'].rotation_quaternion.angle>1.31
frame(431)
assert min(o[k].rotation_quaternion.angle for k in o.keys() if k.startswith('Feather') and o[k].type=='EMPTY')>.139
frame(582)
assert z('DartR')<-2.4
frame(664)
assert z('HammerR')<-10.
frame(720)
assert abs(z('HammerL')-z('HammerR'))<1e-4
print('SU57 BLEND OK',len(maps),'packed sheets,',len(s.timeline_markers),'cameras,',len([x for x in o if x.type=='MESH']),'meshes')
