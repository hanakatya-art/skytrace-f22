import bpy,os,sys,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
glb=Path(os.getenv("GLB_FILE",root/"output/SKYTRACE_F22A.glb"))
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb))
bpy.context.view_layer.update()
o=bpy.data.objects
print("NODES",len(o),len(bpy.data.meshes),len(bpy.data.images))
tracks=set()
for ob in o:
 ad=ob.animation_data
 if ad:
  for nt in ad.nla_tracks:
   for strip in nt.strips:
    tracks.add(nt.name)
    assert strip.action
    assert strip.frame_end>strip.frame_start
print("TRACKS",sorted(tracks))
for name in ('LegL','Canopy','NoseLeg','BayOuterL','SideDoorR','DartL','FoxR','HammerL'):
 ad=o[name].animation_data
 print(name,ad.action.name if ad.action else None,[n.name for n in ad.nla_tracks])
for i in bpy.data.images:
 print(i.name,i.size[:],i.packed_file is not None)
assert len(bpy.data.meshes)==88
assert '13_NozzleInspection' in tracks and len(tracks)==13
assert all(i.size[0]>0 for i in bpy.data.images)
print("Blender GLB import OK")
