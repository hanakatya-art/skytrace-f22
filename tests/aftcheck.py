from pathlib import Path
import bpy,math,json,os
from mathutils import Vector
scene=bpy.context.scene
objects=bpy.data.objects
control=objects['Aft module']
def checkat(frame,spread,pitch):
 control.update_tag()
 scene.frame_set(frame)
 bpy.context.view_layer.update()
 for tag in 'LR':
  for n,sign in [('Base',1.),('Top',-1.)]:
   ob=objects['Nozzle'+n+tag]
   dx=ob.animation_data.drivers[0]
   assert dx.is_valid and dx.driver.is_valid and dx.driver.is_simple_expression
   expected=sign*spread*56.-9.*pitch*(1.-spread)
   assert abs(math.degrees(ob.rotation_euler.x)-expected)<.0005,(frame,n,tag,math.degrees(ob.rotation_euler.x),expected)
 print('PASS AFT',frame,spread,pitch,scene.camera.name)
assert set(x.name for x in bpy.data.images if x.source=='FILE' and x.type=='IMAGE')=={'Strata.png','Titanium.png'}
assert all(x.packed_file is not None for x in bpy.data.images if x.source=='FILE' and x.type=='IMAGE')
assert control['Demo'] and 'ExhaustL' in objects and 'ExhaustR' in objects
for f,s,d in [(1,0,0),(41,0,1),(55,0,-1),(74,0,0),(98,1,0),(116,1,0),(142,0,0),(150,0,0),(180,0,0)]:checkat(f,s,d)
control['Demo']=False
for spread,pitch in [(0.,-1.),(0.,1.),(.74,-.86),(1.,1.),(1.,-1.),(.5,.5),(0.,0.)]:
 control['Open']=spread;control['Pitch']=pitch
 checkat(104,spread,pitch)
for tag,x in [('L',-.906),('R',.906)]:
 for k,z in [('Top',.366),('Base',-.366)]:
  p=objects['Nozzle'+k+tag].matrix_world.translation
  assert (p-Vector((x,0,z))).length<.00001
print('PASS module hinge alignment')
print('AFT VERIFIED',len([ob for ob in objects if ob.type=='MESH']))
