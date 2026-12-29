group('Haeon Flight Station',23500.)
X=-7870.;Z=6800.;CY=14.14
north=Z-1715; south=Z+1715
tar='434649';arc='646766';sand='aba595';bluegray='61757f';concrete='93958e';stripe='f9cc55';rm='d4d5c7';ntex='181b22'
# raised rigid pavement, shoulders, turnoffs
box((X,12.988,Z),(87,1.98,3504),'686c69')
flat(X,Z,64,3430,14.183,tar,13)
tx=X+149.
flat(tx,Z,32,3414,14.096,arc,1)
flat(tx+272,Z-50,456,2632,14.086,'888985',1)
flat(tx+276,Z-86,422,2440,14.129,'878885',1)
flat(tx+343,Z-20,40,3062,14.076,'55585a',1)
for j in range(2):
 s=1-2*j
 for k in range(55):
  z=north+31.45+62.37*k
  sig(X+s*32.9,14.542,z,'fff2cc',1.8,1)
  sig(tx+s*16.,14.409,z,'5a9bff',1.11,1)
 for k in range(181):
  if k%2:continue
  sx=X+s*21.
  sig(X+.06,14.247,north+12.+k*18.84,'f3f0db' if k<146 else 'f5ae58',1.09,1)
 for k in range(18):
  sig(X-33.+66.*k/17,14.465,Z+s*1717,'3dffb4',2.77,2)
 for k in range(10):
  z=Z+s*(1745+k*35)
  for u in ([-2,-1,0,1,2] if k in [2,5,7] else [0]):
   x=X+u*6.
   sig(x,14.277,z,'fff0c7',2.3,2)
   box((x,14.083,z),(1.,.46,.33),'cabca6',3)
 for k in range(4):
  x=X-s*(54.+k*9.);z=Z+s*1282
  box((x,14.38,z),(1.86,.94,1.23),'ced1c7')
  sig(x,14.79,z+s*.638,'ff6158' if k>=2 else 'fff4cd',1.54,2)
 # retaining walls; western sea wall, eastern promenade and perimeter path
 bx=-7650+s*736.
 for k in range(2):
  box((bx-k*s*7.,5.,Z),(10.,17.-k*2,4016),'747d7c')
 box((bx-s*11,13.,Z),(14,2.33,4012),arc)
 for kk in [-1,1]:
  pts=[]
  for i in range(19):
   t=pi*.5*i/18
   pts.append((-7650+s*(409.+331.*cos(t)),6.1,Z+kk*(1993+330*sin(t))))
  for p,q in zip(pts,pts[1:]):plank(p,q,10.,14.21,'737a78')
 box((-7650.,6.45,Z+s*2320),(828.,13.1,11.4),'737a78')
 # high intensity hold signs
 for k in [0,1]:
  zz=Z+s*(1541.-k*899.)
  flat(X+90,zz,135.,36.,14.113,arc,1)
  for r in [-1,1]:
   pts=[]
   for j in range(17):
    t=j*pi/32
    pts.append((tx-31.+31.*sin(t),14.209,zz+r*31.*(1.-cos(t))))
   ribbon(pts,.48,stripe)
  lane((X+37,14.201,zz),(tx-31,14.201,zz),.51,stripe)
  for r in [-1,1]:
   flat(X+85.+r*.87,zz,.37,27,14.212,stripe)
   texton(X+100.,zz+r*6.8,13.,3.,14.208,14+k,pi/2)
  for u in [-1,1]:
   box((X+84,14.87,zz+u*22.5),(1.03,1.73,5.32),ntex)
   for t in [-1,1]:
    x=X+84+t*.523
    quad((x,15.62,zz+u*22.5-2.42),(x,15.62,zz+u*22.5+2.42),(x,14.12,zz+u*22.5+2.42),(x,14.12,zz+u*22.5-2.42),'ffffff',5,14+k)
  for r in [0,1]:
   # angled high-speed exits with a yellow line
   zz0=Z+s*(1088-r*642)
   p1=(X+34.,14.118,zz0)
   p2=(tx,14.118,zz0+s*175.)
   lane(p1,p2,26.,arc,1);lane((p1[0],14.212,p1[2]),(p2[0],14.212,p2[2]),.48,stripe)
lane((tx,14.22,north+13.),(tx,14.22,south-13.),.5,stripe)
for x in [tx+92,tx+279]:
 flat(x,Z,32,2458,14.187,'6f7373',1);flat(x,Z,.52,2458,14.229,stripe)
# apron shelters with curved corrugated revetments
def shelter(x,z,w,d,full,i):
 h=w*.315;g=14.133
 box((x+d*.071,g+h*.301,z),(d*.913,h*.624,w),'7d827d')
 for s in [-1,1]:
  box((x,g+h*.314,z+s*w*.503),(d,h*.672,w*.051),'979e99')
  box((x+d*.22,g+h*.355,z+s*w*.54),(d*.337,h*.712,w*.076),'737b77')
 pts=[]
 for j in range(13):
  t=j*pi/12
  pts.append((z+w*.542*cos(t),g+h*(.612+.51*sin(t))))
 for (a,y),(b,v) in zip(pts,pts[1:]):
  quad((x-d*.54,y,a),(x+d*.54,y,a),(x+d*.54,v,b),(x-d*.54,v,b),'838d8b',9)
  quad((x-d*.497,y,a),(x-d*.497,g+h*.601,a),(x-d*.497,g+h*.601,b),(x-d*.497,v,b),'a6aaa3')
 for s in [-1,1]:
  for j in range(12):
   a,y=pts[j];b,v=pts[j+1]
   plank((x+s*d*.541,y,a),(x+s*d*.541,v,b),.65,.611,'b5b4ab')
 front=x-d*.501
 box((front+.35,g+h*.312,z),(.81,h*.605,w*.959),'252c2f')
 for k in range(6):
  q=z+(k-2.5)*w*.153
  if full and k>0 and k<5:continue
  box((front-.34,g+h*.31,q),(.7,h*.592,w*.149),pick(['727c7f','596769','5c686b']),9)
  box((front-.8,g+h*.452,q),(.3,1.55,w*.117),'476476',2)
 quad((front-.93,g+h*.937,z-w*.102),(front-.93,g+h*.937,z+w*.102),(front-.93,g+h*.659,z+w*.102),(front-.93,g+h*.659,z-w*.102),'ffffff',5,8+i%4)
 sig(x,g+h*1.124,z,'ff5341',1.3,3)
 blocker(x,z,d,w,h+g)
 contact(x,z,d,w,h)
 return front
for k in range(16):
 z=Z-1111+147*k
 x=tx+409
 if k not in (7,8):
  shelter(x,z,95,81,k%5==1,k)
  lane((x-38,14.172,z),(x-128,14.172,z),.52,stripe)
  for s in (-1,1):
   box((x-4.,19.,z+s*56.),(45,10,13),concrete,9)
 for j in [0,1]:
  x0=tx+182+j*46.
  flat(x0,z,2.4,60.,14.196,rm)
  flat(x0,z-28.,39.,1.84,14.198,rm)
  for q in range(3):
   flat(x0+7.,z-17.+q*18,14.,.63,14.193,stripe)
 for a in [tx+53,tx+323]:
  rod((a,14.,z+59),(a,43.,z+59),.472,'8f9796',7,.261)
  box((a,43,z+59),(5.3,1.56,1.56),'bbb9ad',3)
  sig(a,43.2,z+59,'ffe8bd',2.45,0)
 if k<13:
  for i in range(2):
   a=tx+353+i*22
   box((a,15.2,z+54),(3.37,2.98,11.3),'b7b7ab' if i else '656c4e')
   box((a,15.6,z+59.5),(3.29,2.94,2.61),'687a76',2)
# flight line control tower, ring glazing, stair core and roof
TX=tx+377;TZ=Z-44
box((TX,20,TZ),(114,13.4,95),'b4b6ae',10,0,3)
box((TX,28,TZ),(91,6,73),'6e7778',9)
for j in range(3):
 box((TX-20+17*j,32,TZ+21),(13,3.,18),'8b999c')
tube((TX,53,TZ),13.4,58,'c9c7bb',9,10.)
tube((TX,82,TZ),13.,9.,'55626a',10,21.)
tube((TX,87,TZ),23.,1.2,'d1d0c5',10)
tube((TX,92,TZ),17.2,10,'345263',10,22.,2)
tube((TX,97.52,TZ),23.4,1.18,'bdbdb3',10)
tube((TX,100,TZ),18.,4.,'7c8584',10,12.)
for j in range(10):
 t=tau*j/10
 rod((TX+17.35*cos(t),87,TZ+17.35*sin(t)),(TX+22.14*cos(t),97.6,TZ+22.14*sin(t)),.469,concrete,5)
 if j%2==0:sig(TX+19*cos(t),98.7,TZ+19*sin(t),'fe6456',1.43,3)
rod((TX,101,TZ),(TX,124,TZ),.552,'ddd7c4',7,.201);sig(TX,124,TZ,'ff4439',2.6,3)
blocker(TX,TZ,49,49,100)
for j in range(4):
 x=tx+399+(j%2)*54;z=Z+52+(j//2)*54
 tube((x,24,z),22.,20.,'d2d4cb',20)
 tube((x,31,z),22.24,2.,'ac5742',20)
 tube((x,34.65,z),21.,1.3,'acb3af',20,19.)
 blocker(x,z,38,38,34)
# wind indicators at runway ends
for s in [-1,1]:
 x=X-133.;z=Z+s*1436
 rod((x,14.,z),(x,32.,z),.194,'c3cbc5',7,.127)
 for k in range(5):
  rod((x+1.25*k,32.-k*.27,z+k*.31),(x+1.25*(k+1),32.-(k+1)*.27,z+(k+1)*.31),1.01-k*.129,'e86234' if k%2==0 else 'ddd5c2',10,.88-k*.129)
for j in range(6):
 x=X+495.+(j%3)*109
 z=Z-1821-(j//3)*167
 box((x,21,z),(99,16,83),pick(['c6c1b4','969fa1','a0aba9']),10,0,2)
 box((x,31,z),(88.,6.1,76.5),'788384',9)
 blocker(x,z,97,84,31)
# Revetments and an approach lighting pier
group('Breakwater',13500)
for x in [-8416,-6880]:
 for i in range(215):
  z=4760+i*19.
  box((x+rf(-6,6),1,z),(rf(9,20),rf(6,13),rf(14,25)),pick(['777a76','686f70','777f7d']),0,rf(0,.4),tilt=rf(-.36,.34),tiltx=rf(-.56,.39))
for s in [-1,1]:
 for j in range(15):
  z=Z+s*(2128+j*32)
  rod((X,0,z),(X,13.955,z),.89,'a4aaa7')
  sig(X,14.,z,'fff4ca',2.,1)
 pl=(X,12.2,Z+s*2099);end0=(X,12.2,Z+s*2576)
 plank(pl,end0,3.,.94,'747c7a')
contact(TX,TZ,37,37,89)
contact(TX,TZ,117,95,14)
