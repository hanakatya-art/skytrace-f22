group('Harbour • Gantries',17800)
# Port apron, overhead cranes and breakwater.
ccol=['a85042','994e3f','426e83','4d776c','b27e47','567790','d3c8af','3d556a','9eaa9c','585760']
crane='d57c43';frame='834839'
box((-4530,9.,-4925),(1642,8.1,963),'818787',8)
box((-5350,5.2,-4925),(35.,16.6,987),'6b787b')
for j in range(5):
 z=-4553-181*j
 x=-5323
 for k in [-1,1]:
  for l in [-1,1]:
   a=(x+k*32.,13.,z+l*23.)
   q=(x+k*24.,74,z+17*l)
   plank(a,q,5.51,7.,crane)
   box(a,(16.,16.,8.),frame)
   plank(q,(x+24*k,132,z+16*k),4.35,4.,crane)
  plank((x-151,83,z+k*16),(x+91,83,z+k*16),4.,8.,crane)
  plank((x+7,132,z+k*16),(x-119,87,z+k*16),1.,1.6,railcol)
  plank((x+7,132,z+k*16),(x+83,87,z+k*16),1.,1.6,railcol)
  for y in [132,57,34]:
   plank((x+21*k,y,z-19),(x+21*k,y,z+19),6,3.,crane)
  sig(x+24*k,132,z+16*k,'ff4c38',1.88,3)
 box((x+53,90,z),(25,16,32),'cec9b6',2)
 box((x-73,82,z),(22,11,24),'d6d0c9',9)
 for k in [-1,1]:rod((x-73,80,z+k*6),(x-73,46,z+k*6),.59,frame,5)
 box((x-73,45,z),(11,4,23),frame)
 blocker(x,z,83,51,104)
 contact(x,z,93,45,91)
for j in range(7):
 z=-4521.-135*j
 lane((-5224,13.34,z),(-4383,13.34,z),17.5,asphalt,6,65)
 for k in range(6):
  x=-5172.+129*k
  for l in range(8):
   if rand()<.116:continue
   h=rand()*9+8
   box((x,13.+h/2,z-19.-l*12),(99,h,9.34),pick(ccol),9)
   box((x+32,13.+h,z-19.-l*12),(33.,5.,9.34),pick(ccol),9)
  blocker(x,z-59,99,75,28)
 for k in range(4):sig(-5068+181*k,41,z,'ffde99',2.14)
for j in range(4):
 x=-4076;z=-4600-186*j
 box((x,27,z),(411,29,160),'9da6a3',9)
 box((x,43,z),(399,3.8,138),'939693',9)
 for i in range(6):
  box((x-155.+63*i,45,z),(20,4.3,132),'757f86',9)
  box((x-155.+63*i,24,z+81),(48,5.2,3.52),'5f7881',2)
 blocker(x,z,401,155,45)
 contact(x,z,416,141,42)
group('Harbour • Coastwise traffic',18650)
def freighter(x,z,yaw=0,scale=1.,port=False):
 def pt(a,b,c):return rotate((scale*a,scale*b,scale*c),x,z,yaw)
 def part0(c,d,color,typ=0):box(pt(*c),tuple(a*scale for a in d),color,typ,yaw)
 sides=[(-132,.11),(-111,13),(-87,18),(86,18),(114,15)]
 for (a,w),(b,v) in zip(sides,sides[1:]):
  for y,dy,mat in [(-2.,6.,'91392f'),(4.,13.,'233947')]:
   for s in [-1,1]:quad(pt(s*w,y,a),pt(s*v,y,b),pt(s*v,y+dy,b),pt(s*w,y+dy,a),mat)
  quad(pt(-w,17,a),pt(w,17,a),pt(v,17,b),pt(-v,17,b),'576969')
 part0((0,7.48,114),(30,18.77,1),'354a55')
 for k in range(12):
  for j in range(7):
   h=rf(5,12)
   part0(((j-3)*4.58,17.+h*.5,-94.+14.*k),(4.4,h,13.33),pick(ccol),9)
 part0((0,24,88),(24,15,31),'ddd8c8')
 part0((0,36,78),(33.,9,16),'bac9c2')
 part0((0,36,78),(34.,3.2,17),'4f666e',2)
 part0((0,44,78),(1,14,1),'ded9c5')
 part0((0,41,94),(8,19,8),'c0563e')
 for s in [-1,1]:sig(*pt(14*s,34,81),'4ffca5' if s>0 else 'ff4134',1.86,1)
 sig(*pt(0,51,78),'ffe0af',1.89,2)
 if not port:
  for s in [-1,1]:quad(pt(6*s,.47,93),pt(14*s,.47,94),pt(54*s,.47,309),pt(44*s,.47,281),'a8bdc5',7)
  quad(pt(-8,.65,104),pt(8,.65,104),pt(17,.65,226),pt(-19,.65,217),'95bfc7',7)
 blocker(x,z,39,203,39)
for p in [(-5401,-4904,0.,1.,True),(-5400,-5211,pi,.813,True),(-8501,-2503,-.21,1.342),(-10546,2345,.47,1.16),(-6777,-1168,-.16,.797),(-18022,3074,.274,1.33)]:freighter(*p)
# Small piers, moored sailing craft and promenade buildings along the downtown shore
group('Marina • Delta Harbour',13300)
for j in range(7):
 z=-2637+j*234.;x=shore(z)
 box((x-86,2.,z),(225.,4.2,11.42),'9a9c94')
 for s in [-1,1]:
  for k in range(9):
   a=x-21-19*k;v=z+s*23
   box((a,2,v),(8,6,28),pick(['eee7ce','d8d5c8','dedfd9','a5afac']))
   box((a,5.56,v),(6,3,14),'546c7d',2)
   if k%3!=0:rod((a,7,v),(a,rf(17,32),v),.25,'d1d1c7',4)
   else:sig(a,8,v,'fff1be',1.41)
  for i in range(4):
   c=x+102+rf(-12,18);a=z+s*(15+i*25)
   tower(c,a,rf(58,83),21,rf(21,53),12)
# wheel on bay pier (ring plus radiating spokes)
fx=-4697;fz=-304
box((fx,11,fz),(141,24,288),'96a19c')
for s in [-1,1]:
 plank((fx+22*s,19,fz-47),(fx,113,fz),6,5,'e5dfd2')
 plank((fx+22*s,19,fz+47),(fx,113,fz),6,5,'e5dfd2')
for j in range(40):
 a,b=j*tau/40,(j+1)*tau/40
 for s in [-1,1]:
  p=(fx+s*5,114+84*cos(a),fz+84*sin(a));q=(fx+s*5,114+84*cos(b),fz+84*sin(b))
  rod(p,q,1.8,ivory,5)
  if j%2==0:rod(p,(fx,114,fz),.504,'c6cac1',4)
 box((fx,p[1]-5,p[2]),(12,8,8),'58a6ad' if j%2 else 'c36d48',2)
 sig(fx,p[1]+1,p[2],'78eaff' if j%4 else 'ffe689',2.68)
blocker(fx,fz,28,160,195)
for n,points in enumerate([[(-5709,-3894),(-5976,-1303),(-6545,1492),(-7475,3174)],[(-5297,1886),(-5439,-273),(-5575,-2513),(-5722,-4101)],[(-9388,7316),(-9568,3794),(-9780,681),(-10166,-3552)]]):
 carline([(a,1.3,b) for a,b in points],3,14.3+n*3.,1,0.)
