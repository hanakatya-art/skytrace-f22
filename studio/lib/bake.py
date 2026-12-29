# Build a portable clean-configuration GLB and a fully keyed inspection master.
out=ROOT/'output'
out.mkdir(exist_ok=True)
proj=ROOT/'project'/'aircraft'
proj.mkdir(exist_ok=True)
scene.render.fps=30
scene.frame_start=1;scene.frame_end=420
scene.frame_set(1)
def kpose(obj,frame,keys=['rotation_euler','location','scale']):
 for k in keys:obj.keyframe_insert(data_path=k,frame=frame,group="Showcase")
pose()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in [*nodes.values(),*registry.values()]:ob.select_set(True)
bpy.context.view_layer.objects.active=nodes['F22A']
nodes['F22A']['Family']='F-22A / SKYTRACE 06-112'
nodes['F22A']['Origin']='Metres. Nose +Y in Blender, -Z in glTF. Centre at fuselage station 9.46 m.'
nodes['F22A']['Flight deck']='MFD0 map, MFD1 radar, MFD2 attitude, MFD3 systems'
nodes['F22A']['Payload']='Dart short range, Fox medium range, Hammer glide bomb'
bpy.ops.export_scene.gltf(filepath=str(proj/'F22A.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_normals=True,export_extras=True,export_draco_mesh_compression_enable=False,export_cameras=False,export_lights=False)
print('GLB EXPORTED',flush=True)
# In Blender, operate linked transform channels by scrubbing the scene.
for label0,f in [('CLEAN',1),('CONTROL CHECK',20),('GEAR DOWN',69),('CANOPY',97),('CLEAN',156),('BAYS',184),('EXTENDED RAILS',208),('RELEASE',228),('IGNITION',247),('CLEAR',281),('AFT NOZZLES',321),('EXPANSION',335),('FULL OPEN',357),('STOWED',393),('CLEAN',411)]:
 scene.timeline_markers.new(label0,frame=f)
frames0=[
 (1,0,0,0,0,0,0,0),(20,0,0,0,0,0,.65,-.8),(31,0,0,0,0,0,.21,1),(39,0,0,0,0,0,0,0),
 (47,0,0,1,0,0,.27,0),(69,0,1,1,0,0,1,0),(74,0,1,1,0,0,1,0),(97,0,1,1,1,0,1,0),
 (110,0,1,1,1,0,1,0),(127,0,1,1,0,0,1,0),(148,0,0,1,0,0,.3,0),(156,0,0,0,0,0,0,0),(166,0,0,0,0,0,0,0),
 (184,1,0,0,0,0,0,0),(188,1,0,0,0,0,0,0),(208,1,0,0,0,1,0,0),(228,1,0,0,0,1,0,0),(238,1,0,0,0,1,0,0),(247,1,0,0,0,1,0,0),(260,1,0,0,0,1,0,0),(274,1,0,0,0,1,0,0),(288,1,0,0,0,1,0,0),(301,1,0,0,0,0,0,0),(321,0,0,0,0,0,0,0),(322,0,0,0,0,0,0,0),(334,0,0,0,0,0,0,0),(357,0,0,0,0,0,0,0),(373,0,0,0,0,0,0,0),(393,0,0,0,0,0,0,0),(411,0,0,0,0,0,0,0),(420,0,0,0,0,0,0,0)]
for f,d,l,g,c,r,b,v in frames0:
 pose(d,l,g,c,r,b,v)
 for si,t in [(-1,'L'),(1,'R')]:
  if f>=321:
   op=1. if 357<=f<=373 else 0.
   set_angle('NozzleTop'+t,x=56.*op)
   set_angle('NozzleBase'+t,x=-56.*op)
  set_angle('Rudder'+t,z=17*v)
  set_angle('Roll'+t,x=-b*9+v*si*11)
 set_angle('Helmet',z=-12*v)
 set_angle('Stick',y=v*12,x=v*7)
 set_angle('PowerLevers',x=v*23)
 dy,dz=knots(f,[(1,0.,0.),(228,0.,0.),(238,.12,-1.248),(247,-.518,-2.243),(260,-8.51,-3.226),(274,-31.,-4.56),(321,-91.,-7.27),(322,0.,0.),(420,0.,0.)])
 set_shift('FoxL',0,dy,dz)
 for name,ob in nodes.items():
  if name!='F22A' and not name.startswith(('Exhaust','Wheel','Pilot','Hammer','FoxR')):kpose(ob,f)
# Blender-only plume, kept in its own collection, out of the GLB.
def plume(name,x,z,r,l,color,energy):
 mat=material('FX | '+name,color,0,.38,emit=energy)
 vs=[(0,0,0)]+[(r*cos(tau*i/20),0,r*sin(tau*i/20)) for i in range(20)]+[(0,-l,0)]
 fs=[(1+i,1+(i+1)%20,21) for i in range(20)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(mat)
 ob=bpy.data.objects.new(name,me);collection('11   /   Release demo').objects.link(ob)
 ob.parent=nodes['FoxL'];ob.location=(x,-1.828,z)
 for f,k in [(1,0.),(245,0.),(247,.65),(251,1.),(259,.836),(273,1.),(288,.867),(300,0.),(420,0.)]:
  ob.scale=(min(1.,k*3),k,min(1.,k*3));kpose(ob,f,['scale'])
 return ob
plume('Plasma',0,0,.063,2.14,'fffccd',8)
for j in range(5):plume('Spark'+str(j),.046*cos(tau*j/5),.046*sin(tau*j/5),.022,1.24+.497*sin(j*.83),'ff8444',3.6)
# Authoring view shows the clean aircraft by default.
scene.frame_set(1)
aim(cam,(-13.125,25.15,12.86),(0,.593,.229),54)
scene.render.resolution_x=2400;scene.render.resolution_y=1500;scene.cycles.samples=96
try:
 import _cycles
 scene.cycles.use_denoising=_cycles.with_openimagedenoise
except (AttributeError,ImportError):
 scene.cycles.use_denoising=False
scene.render.filepath='//F22_'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=nodes['F22A']
for block in bpy.data.screens:
 for area in block.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO'
   sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
   sp.overlay.show_overlays=False;sp.show_gizmo=False
   sp.clip_start=.01;sp.clip_end=1000
   sp.region_3d.view_distance=21.61;sp.region_3d.view_location=(0,0,.437)
   sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='PERSP'
  if area.type=='OUTLINER':
   area.spaces.active.show_restrict_column_render=True
   area.spaces.active.show_restrict_column_viewport=True
text0=bpy.data.texts.new('START HERE')
text0.write('''SKYTRACE   •   F-22A   /   06-112    |    1 unit = 1 m
Sculpted for the Coastal Ops flight game. Independent artistic approximation.

Inspect at frames
  001  Clean flight, 020 flight control check
  069  Undercarriage, 097 open cockpit
  184  Internal stores, 208 side racks extended
  228  Stylized release, 247 ignition
  302  Sawtooth joint, 321 exhaust in profile
  335  Nozzle inspection, 357 flaps open, 393 stowed, 411 overview

The wide-open position is a display pose for the hangar, separate from
the small coordinated movements of both panels in flight.

Select F22A for the complete aircraft. Children of the named Empty pivots
follow the master. The cockpit, the helmet and the payload can be hidden.
Show overlays to see pivots. The outliner groups components by system.
The static GLB is intentionally free of scene tools and animation clips.
Its editable node pivots are animated by the accompanying Godot game.

The MFDs in this file display UV artwork. Use the desktop build for live
instrument feeds, flight physics, moving contacts and world effects.
The plot is fictional and this is not a training or engineering model.
Texture drawings and meshwork were authored for this project.
''')
bpy.ops.file.pack_all()
run("cameras")
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'SKYTRACE_F22A.blend'),compress=True)
print('SAVED BLEND',flush=True)
