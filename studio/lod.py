"""Blender batch. Make two lower-cost, clean-flight wingman models from the editable source."""
import bpy,bmesh,math,os
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
W=Path(__file__).resolve().parent
ROOT=W.parent
QA=ROOT/'qa'
DEST=ROOT/'project/aircraft'
scene=bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
originals=[o for o in scene.objects if o.type=='MESH']
skip=('Jack','Leg','NoseLeg','Wheel','Dart','Fox','Hammer','Stick','PowerLevers','Rail','Pilot','Helmet','F22A_Cheek','F22A_Bay','F22A_Display','F22A_MFD','F22A_Wheel','F22A_Inspection','F22A_SkinLines','F22A_FlightInstruments','F22A_Controller','F22A_EscapeSeat','F22A_Projector','Spark','Plasma')
sukhoi='Su57' in bpy.data.objects
if sukhoi:
 skip+=('Cruise','Glide','HoodActuator','Su57_CheekL','Su57_CheekR','Su57_Bay','Su57_Wheel','Su57_Display','Su57_MFD','Su57_Panelling','Su57_FlightInstruments','Su57_Controller','Su57_EscapeSeat','Su57_Projector','Su57_CockpitTub','Su57_Service')
def make_mat(name,c,m,r):
 mat=bpy.data.materials.new(name)
 mat.use_nodes=True
 sh=mat.node_tree.nodes.get('Principled BSDF')
 sh.inputs['Base Color'].default_value=(*c,1.)
 sh.inputs['Roughness'].default_value=r;sh.inputs['Metallic'].default_value=m
 mat.diffuse_color=(*c,1.)
 return mat
def tex(pref,w0,h0,suf):
 m=next(x for x in bpy.data.materials if x.name.startswith(pref)).copy()
 m.name='SKYTRACE • '+suf
 tree=m.node_tree
 p=tree.nodes.get('Principled BSDF')
 p.inputs['Metallic'].default_value=.24
 p.inputs['Roughness'].default_value=.572
 t=next(x for x in tree.nodes if x.type=='TEX_IMAGE')
 image=t.image.copy()
 image.scale(w0,h0)
 image.name=suf+'.png'
 image.filepath_raw=str(QA/image.name)
 image.file_format='PNG'
 image.save()
 image.pack()
 t.image=image
 return m
def simplify(o,factor,keep):
 me=o.data.copy()
 # Tiny disconnected decal and screw islands are below a pixel in these variants.
 bm=bmesh.new()
 bm.from_mesh(me)
 group=set(bm.verts)
 discard=[]
 while group:
  current=[group.pop()]
  for v in current:
   for e in v.link_edges:
    n=e.other_vert(v)
    if n in group:
     current.append(n);group.remove(n)
  if len(current)<=1280:
   delta=max(max(q.co[k] for q in current)-min(q.co[k] for q in current) for k in range(3))
   if delta<keep:discard+=current
 if discard:bmesh.ops.delete(bm,geom=discard,context='VERTS')
 bm.to_mesh(me);bm.free()
 if not len(me.polygons):
  bpy.data.meshes.remove(me)
  return None
 part=bpy.data.objects.new('Reducer',me);scene.collection.objects.link(part)
 dec=part.modifiers.new("Trim","DECIMATE")
 dec.ratio=factor
 dec.use_collapse_triangulate=True
 graph=bpy.context.evaluated_depsgraph_get()
 obj=part.evaluated_get(graph)
 result=bpy.data.meshes.new_from_object(obj,depsgraph=graph)
 bpy.data.objects.remove(part,do_unlink=True)
 bpy.data.meshes.remove(me)
 return result
def build(level):
 coarse=level==2
 stem=('Su57' if sukhoi else 'F22A')+'_LOD%d'%level
 group=bpy.data.collections.new(stem);scene.collection.children.link(group)
 paint=make_mat('RAM • merged tones',(1.,1.,1.),.271,.524)
 canopy=make_mat('Smoked iridium',(.031,.068,.097) if sukhoi else (.097,.067,.039),.616,.192)
 canopy.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.37
 sz=512 if coarse else 1536
 materials=[paint,tex('01 |',sz,sz,('Boreal_%d' if sukhoi else 'Strata_%d')%sz),tex('08 |',int(sz*.75),int(sz*.5),('Falcon_%d' if sukhoi else 'Tail_%d')%sz),canopy]
 palette={};positions=[];faces=[];smooth=[];surface=[];uv=[]
 for o in originals:
  k=o.name
  if k.startswith(skip):continue
  if sukhoi:k=k.replace('Su57_','F22A_')
  factor=.268 if not coarse else .087
  keep=.093 if not coarse else .277
  if k.startswith(('F22A_Forward','F22A_Chines','F22A_Boat','F22A_Lower','F22A_Inlet','F22A_CentreKeel')):
   factor=.218 if not coarse else .054;keep=.12
  if k.startswith(('Canopy','F22A_Duct','Nozzle')):
   factor=.189 if not coarse else .073
  if k.startswith(('Nozzle','F22A_Duct')):
   factor=.21 if not coarse else .146
   keep=.079 if coarse else .045
  if k.startswith(('Feather','Vector')):
   factor=.23 if not coarse else .089;keep=.112 if not coarse else .241
  if k.startswith('Nozzle'):
   factor=.355 if not coarse else .184
  if k.startswith(('F22A_Overlays','F22A_Service')):
   factor=.61 if not coarse else .244
  if k.startswith(('SideDoor','GearLeaf','Bay','NoseLeaf','F22A_Deck','F22A_Shroud')):
   factor=.24 if not coarse else .079
  if k.startswith(('Rudder','Roll','Slat','Flap','Slab','F22A_Fin','F22A_Wing')):
   factor=.369 if not coarse else .112;keep=.12 if not coarse else .22
  me=simplify(o,factor,keep)
  if not me:continue
  j=len(positions)
  positions.extend([o.matrix_world@v.co for v in me.vertices])
  texdata=me.uv_layers.active.data if me.uv_layers.active else None
  for p in me.polygons:
   mat=me.materials[p.material_index]
   n=mat.name[:2]
   # Preserve the two colour sheets and merge all hard-to-see accents into one small palette.
   idx={'01':1,'08':2,'28':3}.get(n,0)
   if idx in (1,2) and not texdata:idx=0
   faces.append(tuple(i+j for i in p.vertices))
   smooth.append(p.use_smooth)
   surface.append(idx)
   c=tuple(mat.diffuse_color[:3])+(1.,) if idx==0 else (1.,1.,1.,1.)
   if c not in palette:palette[c]=len(palette)
   tile=palette[c]
   for li in p.loop_indices:
    uv.extend(tuple(texdata[li].uv) if idx in (1,2) else ((.5+tile%8)/8.,(.5+tile//8)/8.))
  bpy.data.meshes.remove(me)
 me=bpy.data.meshes.new(stem)
 me.from_pydata(positions,[],faces)
 for mat in materials:me.materials.append(mat)
 me.polygons.foreach_set("material_index",surface)
 me.polygons.foreach_set("use_smooth",smooth)
 tex0=me.uv_layers.new(name="Coating")
 tex0.data.foreach_set("uv",uv)
 assert len(palette)<=64
 colors=list(palette.keys())+[(.35,.35,.35,1.)]*(64-len(palette))
 image=bpy.data.images.new(name=stem+'_Tones',width=128,height=128,float_buffer=True)
 image.pixels.foreach_set([a for y in range(128) for x in range(128) for a in colors[(y//16)*8+x//16]])
 image.filepath_raw=str(QA/(stem+'_Tones.png'))
 image.file_format='PNG'
 image.save()
 image=bpy.data.images.load(image.filepath_raw)
 image.pack()
 tree=paint.node_tree
 t=tree.nodes.new('ShaderNodeTexImage');t.image=image
 t.location=(-493,112)
 tree.links.new(t.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
 me.update()
 obj=bpy.data.objects.new(stem,me);group.objects.link(obj)
 obj['Role']='Static clean flight. Use the master rig at close range.'
 obj['Scale']='metres'
 obj['LOD']=level
 obj['Nominal_range']='60 - 220 m' if not coarse else '220 m and beyond'
 bpy.ops.object.select_all(action='DESELECT')
 obj.select_set(True)
 bpy.context.view_layer.objects.active=obj
 dst=DEST/(stem+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_normals=True,export_extras=True,export_image_format='JPEG',export_jpeg_quality=92,export_cameras=False,export_lights=False,export_vertex_color='NONE')
 print('ASSET',stem,'triangles',sum(len(p)-2 for p in faces),'materials',len(materials),'dimensions',tuple(round(v,4) for v in obj.dimensions),'bytes',dst.stat().st_size,flush=True)
 bpy.data.objects.remove(obj,do_unlink=True)
 bpy.data.meshes.remove(me)
for level in (1,2):build(level)
