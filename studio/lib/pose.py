def set_angle(k,x=0,y=0,z=0):
 if k in nodes:nodes[k].rotation_euler=(-radians(x),radians(y),-radians(z))
def set_shift(k,x=0,y=0,z=0):
 if k in nodes:nodes[k].location=delta(piv[k]-piv[nodes[k].parent.name]+V((x,y,z)))
def pose(doors=0.,leg=0.,legdoors=0.,glass=0.,rail=0.,flaps=0.,vec=0.):
 for sign,id in [(-1,'L'),(1,'R')]:
  set_angle("Leg"+id,x=(1.-leg)*65)
  set_shift("Leg"+id,-sign*.215*(1.-leg),-.082*(1.-leg),.117*(1.-leg))
  set_angle("NoseLeaf"+id,y=-sign*legdoors*95)
  set_angle("GearLeaf"+id,y=-sign*legdoors*107)
  set_angle('BayInner'+id,y=sign*doors*86)
  set_angle('BayOuter'+id,y=-sign*doors*105)
  set_angle('SideDoor'+id,y=-sign*doors*134)
  set_angle('Slab'+id,x=vec*12)
  set_angle('NozzleTop'+id,x=vec*9)
  set_angle('NozzleBase'+id,x=vec*9)
  set_angle('Flap'+id,x=-flaps*21)
  set_angle('Roll'+id,x=-flaps*9)
  set_angle('Slat'+id,x=flaps*9)
  for j in range(2):
   k='Jack'+str(j)+id;set_angle(k,y=-sign*rail*64.5)
   if k in nodes:nodes[k].scale=(1,1,1.+rail*2.55)
  for k in ['Dart','Rail']:
   set_shift(k+id,sign*.806*rail,0,-.063*rail)
 set_angle('Canopy',x=-glass*31)
 set_angle('NoseLeg',x=-69*(1.-leg))
pose()
