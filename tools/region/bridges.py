group('Narrows Bridge • Cross-sea link',23200)
# Suspension crossing to the passenger terminal
A=(-7106,14.21,5391);B=(-4104,19.22,1618)
L=hypot(B[0]-A[0],B[2]-A[2])
Sx=-(B[2]-A[2])/L;Sz=(B[0]-A[0])/L
def deck(t,off=0.,elev=0.):
 a=lerp(A,B,t)
 return (a[0]+Sx*off,a[1]+elev+69.*ease(t/.362)*ease((1.-t)/.368),a[2]+Sz*off)
ivory='d2d0c4';rust='b15235';railcol='b5b7b1';asphalt='424a52'
for i in range(108):
 u=i/108;v=(i+1)/108
 p,q=deck(u),deck(v)
 plank(deck(u,0,-3.76),deck(v,0,-3.76),43.,7.23,'a25c43')
 lane(p,q,39.6,asphalt,6,L/(108*14.))
 for k in [-1,1]:
  plank(deck(u,20.38*k,1.02),deck(v,20.38*k,1.02),1.354,2.41,railcol)
  if i%2==0:
   pole=deck(u,19.3*k,11.1)
   plank(deck(u,19.3*k),pole,.42,.42,'a2acb4')
   sig(*pole,'ffe2a7',2.63,0)
 if i%3==0 and (u<.34 or u>.66):
  plank(deck(u,-14.,-9.11),deck(u,14.,-9.11),7.9,6.8,'a2a9a9')
  for k in [-1,1]:
   x,y,z=deck(u,k*12.,-8.)
   rod((x,.5,z),(x,y,z),4.53,'939892',8)
   tube((x,1.9,z),8.566,4.14,'7c8382',9)
 for j in range(4):
  q=deck(u+j/432)
  blocker(q[0],q[2],39,39,q[1])
for u in [.342,.658]:
 p=deck(u)
 for s in [-1,1]:
  a=deck(u,24.3*s);b=deck(u,22.*s,218.)
  plank((a[0],-1,a[2]),(a[0],a[1]-6,a[2]),19,17,ivory)
  plank(deck(u,24.3*s,-10),b,12.7,13.926,rust)
  tube((a[0],2.65,a[2]),22.37,6.41,'777e7d',10)
  sig(*b,'ff4a44',4.2,3)
  blocker(a[0],a[2],22,22,b[1])
 for h0 in [-7,71,181,210]:
  plank(deck(u,-23,h0),deck(u,23,h0),11.,9.,rust)
  if h0>90:plank(deck(u,-19,h0-5),deck(u,19,h0-5),6.,1.752,'e19352',3)
 for k in [-1,1]:
  plank(deck(u,k*21.,78.),deck(u,-k*21.,175.),7.,5.,rust)
for s in [-1,1]:
 for begin,end,n,curve in [(.194,.342,24,0),(.342,.658,66,1),(.658,.806,24,2)]:
  def high(k):
   if curve==0:return 12.+205*k**1.93
   if curve==2:return 12.+205*(1.-k)**1.93
   return 28.+189.*((k-.5)*2.)**2
  ps=[deck(mix(begin,end,i/n),s*22.,high(i/n)) for i in range(n+1)]
  for j in range(n):
   rod(ps[j],ps[j+1],1.371,rust,5)
   rod(ps[j],deck(mix(begin,end,j/n),s*20.),.496,'d4beb1',4)
   if j%2==0:sig(*ps[j],'ffd1a0',2.52,0)
for sign in [-1,1]:
 carline([deck(i/108,sign*7.,.87) for i in list(range(109))[::sign]],72,rf(22,32),0,0.)
# City crossing trusses and the two three-span road bridges
for j,k in enumerate([2,8,14,20,24]):
 x=XS+GRAN*k;z=river(x)
 group('Channel • Bayside roads',15100)
 w=34.51 if j in [0,3] else 25.
 points=[]
 for i in range(37):
  t=i/36.
  p=(x,CITYBASE+.22+21.*sin(t*pi)**2,z-431.+t*862.)
  points.append(p)
  if i in [6,12,24,30]:
   box((x,p[1]*.49,p[2]),(w-5.,p[1],11.),'858989')
   box((x,p[1]-.89,p[2]),(w+5.,4.,21.),'8c9599')
  if i:
   q=points[-2]
   lane(p,q,w,asphalt,6,2)
   plank((x,q[1]-2.26,q[2]),(x,p[1]-2.26,p[2]),w+.811,4.18,'778181')
   for s in [-1,1]:
    dx=x+w*.502*s;plank((dx,q[1]+.1,q[2]),(dx,p[1]+.1,p[2]),.81,2.5,railcol)
   blocker(x,p[2],w,28.,p[1])
  if i%2==0:sig(x-w*.496,p[1]+6,p[2],'ffd498',1.788)
 carline([(px,py+.87,pz) for px,py,pz in points],12,17,0,-3.)
 if j in [0,2,3]:
  for s in [-1,1]:
   xx=x+s*w*.501
   points=[(xx,33+63*sin(t*pi)**.86,z-156+t*312.) for t in np.linspace(0,1,33)]
   for k in range(32):
    rod(points[k],points[k+1],2.2,'ccd0ca',6)
    a,b,c=points[k]
    if b>40:rod(points[k],(xx,39.,c),.58,'dcd5bc',4)
    if k%3==1:sig(*points[k],'d1f5ff',1.988)
# service ferry, lighthouse at the entrance to the bay
group('West Point • Light station',21000)
def beacon(x,z):
 y=max(alt(x,z),1.)
 tube((x,y+2,z),29,8,'697475',14,19)
 for i in range(6):
  tube((x,y+9+9*i,z),14-i*1.44,9.,'eee3d4' if i%2==0 else 'b5573f',12,14-(i+1)*1.44)
 tube((x,y+59,z),10.,3.,'414d57')
 tube((x,y+65,z),6.,9.,'ffdfa4',12,6,4)
 tube((x,y+71,z),8.,4.,'9a4231',12,2)
 sig(x,y+65,z,'ffe8aa',5.,2)
for x,z in [(-6139,498),(-7194,-4950),(-8488,4624),(-6860,8978)]:beacon(x,z)
