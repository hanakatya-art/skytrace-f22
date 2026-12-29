# Haeon • two river banks, a deep-water commercial core, the museum quarter and satellite housing.
group('Haeon • Waterfront')
def river(x):return -3377+364*sin((x+3258)/1612)+.154*(x+2740)
def shore(z):
 # sampling the new shore, including the river entrances
 for x in range(-5580,-3000,16):
  if alt(x,z)>8:return x
 return -3900
def safeplot(x,z,r=37):
 return min([alt(x+u*r,z+v*r) for u,v in [(-1,1),(1,1),(-1,-1),(1,-1)]])>7.
CITYBASE=18.76
GRAN=208.
XS=-4520;ZS=-5260
XS_END=XS+26*GRAN;ZS_END=ZS+33*GRAN
coatings=['7993a1','758e98','8da0ab','b9c0bb','9faeac','828b94','b2aaa0','637989','8b948e','c1c2bb','7392a5','a0a9ae','677c89','5e7e89','305061','42546b','466575','3f555b','996957','d7cfc3','8c694d','295363']
dense=['ced1c6','9ca7a7','b4b5af','adb4b3','9ea6a5','878785','918f8d','71898f','909890','a8a399','a19589']
asphalt='41484b'
parks=[]
def tower(x,z,w,d,h,kind=10,y=CITYBASE,special=0):
 color=pick(coatings if h>65 else dense)
 yaw=pick([0.,0.,0.,.0,-.106,.136,.0,.0]) if special==0 else .0
 if h>135:kind=11
 top=h+y
 i=rf(4,173)
 box((x,y+h*.5,z),(w,h,d),color,kind,yaw,i)
 contact(x,z,w,d,h)
 blocker(x,z,.94*w,.94*d,top)
 if h>89. or rand()<.45:
  w1=w*rf(.29,.81);d1=d*rf(.42,.79);hh=rf(2.,6.7)+.025*h
  box((x,top+hh*.5,z),(w1,hh,d1),lum(color,.89),9,yaw)
  if h>78:
   for k in range(rng.randint(1,4)):
    box((x+rf(-.394,.394)*w,top+1.687,z+rf(-.416,.416)*d),(w*.14,3.37,d*.115),pick(['7f8788','b4b7b3','555f62']),0,yaw)
  if h>148.:
   sig(x,top+hh+1.1,z,'ff5146',1.94,3)
   if rand()>.5 or special:
    rad=rf(.27,.94)
    rod((x,top+hh,z),(x,top+hh+h*.124,z),rad,'b3baba',6,.16)
    sig(x,top+hh+h*.124,z,'ff6355',1.64,3)
 if h>110 and rand()<.46:
  # regular broken setbacks; mechanical floors
  for j in range(2):
   box((x,y+h*(.414+.419*j),z),(w+2.42,h*.026,d+2.42),lum(color,.732),0,yaw)
 if h>162 and rand()<.34:
  for k in [-1,1]:
   box((x+k*w*.432,y+h*.5,z),(w*.128,h*1.011,d+2.1),lum(color,1.19),12)
def roadpoint(x,z):
 return (x,CITYBASE+.17,z)
def good_street(x,z):
 return alt(x,z)>6 and alt(x,z)<32 and abs(z-river(x))>193+55*cos(x*.0015)
def roofcap(x,z,w,d,col):
 box((x,17,z),(w,3.6,d),col,8)
def design_block(x,z,ii,jj):
 if (ii,jj) in {(0,15),(1,16),(9,17),(13,24),(5,13),(7,14),(5,20),(3,25),(1,29),(13,13),(0,27),(0,28),(1,23),(0,12),(5,28),(10,22)}:return
 # compact civic square; tall glazed mixed-use centre; low-rise waterfront
 r=hypot((x+3073)*.85,(z+1522))
 r2=hypot(x+1310,z-233)
 r3=hypot(x+1900,z+4483)
 h=20.+211*exp(-(r/906.)**1.23)+129*exp(-(r2/727.)**1.31)+89*exp(-(r3/699.)**1.34)
 h*=.716+.38*abs(sin(ii*31.4+jj*.521))+(.398 if (ii*3+jj)%8==1 else 0.)
 tag=rand();zone=int((ii*4+jj)%12)
 park=tag<.071 or (r<434 and zone in [0,7]) or (ii==0 and jj%4==1)
 if x<-3700 and z<-4280:return
 if abs(x+3000)<142 and abs(z+1500)<137:return
 if (abs(x+3950)<220 and abs(z+661)<216) or (abs(x+1226)<239 and abs(z-681)<231):return
 if abs(z-river(x))<281+55*cos(x*.0015):return
 if not safeplot(x,z,86):return
 y=CITYBASE
 box((x,15.8,z),(GRAN-24,5.78,GRAN-24),pick(['747d7a','67716c','838685','727a72','5d6862']) if not park else '4a6848',8)
 if park:
  for k in [1,-1]:
   lane((x-87,y,z-k*87),(x+87,y,z+k*87),6.44,'aba99c')
  parks.append((x,z,82.))
  return
 if h>108. and tag<.43:
  base0=rf(9,21)
  box((x,y+.5*base0,z),(148,base0,119),pick(dense),12,0,rf(0,47))
  contact(x,z,148,119,base0)
  for k in [-1,1]:
   tower(x+k*38,z-k*19,rf(51,69),rf(58,83),h*rf(.747,1.56),11,y+base0)
 elif h<61 and zone in [3,5,9]:
  # three slab apartment blocks with rooftop service sheds
  hl=h*rf(.666,1.6)
  for j in range(3):tower(x-59+j*59,z,32,rf(85,155),hl,12,y)
 elif tag<.577 and h<104.:
  for i in range(3):
   for j in range(3):
    if rand()<.113:continue
    tower(x-58+i*58+rf(-3,3),z-58+j*58+rf(-3,3),rf(28,46),rf(29,49),h*rf(.435,1.369),10,y)
 else:
  for i in [-1,1]:
   for j in [-1,1]:
    if rand()<.085:continue
    tower(x+i*43+rf(-6,6),z+j*43+rf(-6,6),rf(39,73),rf(39,71),h*rf(.545,1.545),pick([10,10,12]),y)
for i in range(26):
 for j in range(33):
  if j%6==0:group('Blocks %d • %d'%(i//6,j//6),18650)
  x=XS+GRAN*(.5+i);z=ZS+GRAN*(.5+j)
  design_block(x,z,i,j)
# Street network with centre dividers, sidewalks, signals and traffic
group('Boulevards',16350)
for axis in [0,1]:
 for i in range(27 if axis==0 else 34):
  if axis==0 and i in [0,1,2,3]:first=5
  else:first=0
  points=[]
  for j in range(first,34 if axis==0 else 27):
   x=XS+GRAN*(i if not axis else j);z=ZS+GRAN*(j if not axis else i)
   p=(x,CITYBASE+.149+.047*axis,z)
   ok=good_street(x,z)
   if x<-3723 and z<-4226:ok=False
   if ok and points and abs(p[2]-river(p[0]))>283:
    a=points[-1]
    width=28 if i%4==0 else 19.18
    lane(lerp(a,p,-.059),lerp(a,p,1.059),width,asphalt,6,14)
    if not axis or i%4==0:
     for q in range(3):
      b=lerp(a,p,.25+q*.25)
      sig(b[0]+(width*.46 if not axis else .0),b[1]+9.,b[2]+(width*.46 if axis else 0.),'ffcb83',1.73)
    if i%4==0:
     base=lerp(a,p,.5)
     for s in [-1,1]:
      ax=base[0]+(0 if axis else s*13.1);az=base[2]+(s*13.1 if axis else 0)
      box((ax,23.,az),(.49,10.75,.49),'697378')
   if ok:points.append(p)
   if (not ok or j==(33 if axis==0 else 26)) and points:
    if len(points)>7 and (i%3==0 or (i%4==0 and axis)):
     for k in [1,-1]:
      carline([(px,py+.79,pz) for px,py,pz in points[::k]],int(len(points)*.67),rf(9,16),0,4.2)
    points=[]
# Embankment quays and riverside ring
for s in [-1,1]:
 path=[]
 for i in range(92):
  x=-4790+67*i;z=river(x)+s*(275+55*cos(x*.0015))
  path.append((x,17.8,z))
 for p,q in zip(path,path[1:]):
  plank((p[0],8.,p[2]),(q[0],8.,q[2]),29.,19.5,'717d7e')
  lane(p,q,26.,asphalt,6,4)
 carline([(x,y+.78,z) for x,y,z in path],56,18,0,4)
 for p in path[::2]:sig(p[0],24.,p[2],'ffe0a2',1.8)
for z in range(-3600,1760,48):
 x=shore(z)
 if x<-3920 and not abs(z-river(x))<394:
  box((x+14.,9.,z),(61.,19.1,51.),'848c89',8)
  if rand()>.52:parks.append((x+12,z,19))
# a few distinctive silhouette breaks
group('Exchange • Point tower',27900)
x=-3000;z=-1500
roofcap(x,z,214,237,'84918f')
tower(x,z,154,148,53,11,special=1)
for i in range(6):
 w=95.-i*8.48
 yy=63.+69*i
 box((x,yy+35,z),(w,72.,w),lum('4f778b',1-.012*i),11,i*.081,5.16)
 box((x,yy+69,z),(w+3,3.65,w+3),'a4b7bd',3 if i in [1,3,5] else 0,i*.081)
 for s in [-1,1]:
  ox,oy,oz=rotate((w*.482*s,yy+31,0.),x,z,.081*i)
  box((ox,oy,oz),(3.2,76.,w*.32),'b5bebd',0,i*.081)
tube((x,496,z),21,47,'a7b1b3',8,5.)
rod((x,507,z),(x,556,z),2.64,'a7afac',8,.94)
for j in range(3):sig(x,525+j*15,z,'ff5351',3.24,3)
blocker(x,z,87.,88.,511);contact(x,z,86,86,492)
# public stadium with rings of seating
group('Haeon • Coastal park',16650)
sx=-3950;sz=-661
roofcap(sx,sz,387,342,'54704a')
flat(sx,sz,82,146,19.1,'659253')
for i in range(16):flat(sx,sz-68.43+i*9.1,73.,9.,19.14,pick(['568053','558755']))
for i in range(56):
 p,q=[(sx+144*cos(k*tau/56),32.,sz+123*sin(k*tau/56)) for k in [i,i+1]]
 plank(p,q,51,26.,'b0b4ab')
 plank((p[0],48,p[2]),(q[0],48,q[2]),58,7.,'d6d8d4',9)
 for m in [0,1]:
  f=.739+.043*m
  p0=lerp((sx,2,sz),p,f);q0=lerp((sx,2,sz),q,f)
  plank(p0,q0,12.,15.+m*7,'407184' if not m else 'd48153')
 if i%7==0:
  rod(p,(p[0],76,p[2]),1.3,'959e9b')
  sig(p[0],76,p[2],'d8f6ff',5.22)
blocker(sx,sz,298,241,47)
# Low tinted atrium, surrounding park, observation spire
sx=-1226;sz=681
roofcap(sx,sz,394,383,'4b704b');parks.append((sx,sz,188))
tube((sx,122,sz),20,210,'d1d0c5',12,6.)
tube((sx,224,sz),18,29.,'d6dbd3',16,37)
tube((sx,241,sz),38,14,'5b788a',16,37,2)
tube((sx,250,sz),39,9.,'e3e0cf',16,22)
rod((sx,253,sz),(sx,361,sz),5,'b4b7b2',8,.63)
sig(sx,361,sz,'ff4343',3.8,3)
blocker(sx,sz,50,50,274)
