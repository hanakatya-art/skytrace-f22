"""Create named camera markers on the .blend master, leaving the game rig untouched."""
import bpy
from mathutils import Vector
s=bpy.context.scene
main=bpy.data.objects['Hero']
rig=bpy.data.collections.get('STUDIO   /   Detail cameras')
if not rig:
 rig=bpy.data.collections.new('STUDIO   /   Detail cameras')
 s.collection.children.link(rig)
def shot(frame,label,where,at,mm):
 name='CAM   /   '+label
 if where:
  data=bpy.data.cameras.new(name)
  data.lens=mm
  data.clip_start=.038
  data.clip_end=330.
  node=bpy.data.objects.new(name,data);rig.objects.link(node)
  node.location=Vector(where)
  node.rotation_euler=(Vector(at)-Vector(where)).to_track_quat('-Z','Y').to_euler()
 else:node=main
 marker=next((v for v in s.timeline_markers if v.frame==frame),None)
 if marker is None:marker=s.timeline_markers.new(label,frame=frame)
 marker.camera=node
 s.camera=main
 return node
shot(1,'CLEAN',None,None,0)
shot(17,'CONTROL SURFACES',(12.35,-18.3,7.13),(0,-2.4,.47),43.)
shot(40,'UNDERCARRIAGE',(13.75,13.4,-4.92),(0.,-.56,-.432),33.)
shot(77,'CANOPY',(5.51,9.29,2.62),(0.,4.73,1.19),51.)
shot(130,'GEAR RETRACT',(-12.57,-15.08,-4.57),(0.,-1.4,-.366),32.)
shot(166,'INTERNAL STORES',(-4.53,2.443,-7.82),(0,.18,-.39),39.)
shot(229,'SEPARATION',(-15.83,3.22,-5.58),(-.126,.33,-1.203),28.7)
shot(265,'RAIL RETURN',(5.369,4.02,-6.99),(0.,.62,-.47),38.)
shot(302,'SAWTOOTH',(-.446,-6.548,11.626),(.0,-6.548,.0),61.)
shot(321,'AFT NOZZLES',(-3.01,-14.6,.66),(0,-6.721,.03),55.)
shot(335,'EXPANSION',(0.,-15.732,-.102),(0.,-6.995,-.104),56.)
shot(393,'STOWED',(-4.362,-10.674,5.899),(0.,-6.662,.113),53.)
shot(411,'CLEAN',None,None,0)
s.frame_set(1);s.camera=main
for image in bpy.data.images:
 if image.packed_file:image.filepath='//maps/'+image.name
info=bpy.data.texts.get('START HERE')
if info is not None:
 orig=info.as_string()
 orig=orig.replace('The static GLB is intentionally free of scene tools and animation clips.\nIts editable node pivots are animated by the accompanying Godot game.', '''Press Numpad 0 to see the inspection camera sequence. The timeline markers
change the camera at frames 1, 17, 40, 77, 130, 166, 229, 265, 302, 321,
335, 393 and 411.
The separate SKYTRACE_F22A.glb includes a library of 13 reusable clips.
In the source project, aircraft/F22A.glb is the neutral rig for live input.
Its node pivots are animated by the accompanying Godot game.''')
 info.clear();info.write(orig)
s.render.filepath='//F22_'
