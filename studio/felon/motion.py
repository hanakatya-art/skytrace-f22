from mathutils import Quaternion
def pose57(bays=0.,rail=0.,gear=0.,gearh=0.,canopy=0.,flap=0.,pitch=0.,yaw=0.,roll=0.,aperture=0.,cruise=0.,unfold=0.,drop=0.,forward=0.,glide=0.,depart=0.,short_drop=0.,short_fwd=0.,bomb_drop=0.,bomb_fwd=0.,side_only=0.,rear_only=0.):
 # Convert the Godot flight rig's X/right, Y/up, Z/aft to the Blender authoring frame.
 def angle(key,x=0.,y=0.,z=0.):
  nodes[key].rotation_euler=(radians(x),radians(-z),radians(y))
 def axis_turn(key,v,d):
  nodes[key].rotation_mode='QUATERNION'
  nodes[key].rotation_quaternion=Quaternion(V((v[0],-v[2],v[1])).normalized(),radians(d))
 def shift(key,x=0.,a=0.,z=0.):
  nodes[key].location=delta(piv[key]-piv[nodes[key].parent.name]+V((x,a,z)))
 def uniform(key,t):
  nodes[key].scale=(max(.001,t),)*3
 angle('Canopy',33.*canopy)
 angle('Stick',pitch*7.,0.,roll*12.)
 angle('PowerLevers',-17.*aperture)
 angle('Helmet',pitch*5.,-yaw*15.)
 fold=1.-gear
 angle('NoseLeg',-74.*fold)
 shift('NoseLeg',0.,-.433*fold,.032*fold)
 uniform('NoseLeg',smooth(gearh*1.711))
 for s,tag in both:
  angle('NoseLeaf'+tag,z=s*95.*gearh)
  angle('GearLeaf'+tag,z=s*30.*gearh)
  angle('Leg'+tag,-51.*fold)
  shift('Leg'+tag,-s*.026*fold,-.592*fold,.119*fold)
  uniform('Leg'+tag,smooth(gearh*1.711))
  angle('Levcon'+tag,-(flap*15.+pitch*12.+s*9.*roll))
  angle('Slab'+tag,-pitch*19.+roll*s*9.+flap*8.)
  angle('Slat'+tag,-flap*16.)
  angle('Flap'+tag,flap*21.)
  angle('Roll'+tag,flap*8.+s*roll*21.)
  axis_turn('Rudder'+tag,(s*.369,1.,0.),yaw*22.)
  angle('Vector'+tag,-pitch*13.+s*roll*5.,yaw*9.)
  for j in range(16):
   t=j*tau/16
   axis_turn('Feather'+tag+('%02d'%j),(-sin(t),cos(t),0),aperture*9.3)
  angle('BayFront'+tag,z=s*101.*bays)
  angle('BayAft'+tag,z=s*101.*max(bays,rear_only))
  angle('SideDoor'+tag,z=s*106.*max(bays,side_only))
  for k in ['Rail','Dart']:shift(k+tag,z=-.56*rail)
  for j in range(2):nodes['Jack'+str(j)+tag].scale.z=1.+4.1*rail
  uniform('Hammer'+tag,1.-cruise)
  uniform('Cruise'+tag,cruise)
  for u,tt in both:angle('Glide'+tag+tt,y=u*78.*unfold if tag=='R' else 0.)
 shift('FoxL',0.,-forward,-drop)
 shift('CruiseR',0.,-depart,-glide)
 shift('DartR',0.,-short_fwd,-.56*rail-short_drop)
 shift('HammerR',0.,-bomb_fwd,-bomb_drop)
 angle('HammerR',-min(65.,bomb_drop*4.5))
pose57()
