# Self-contained, independently removable game stores. No real-world operating data.
storecat='08   /   Payload'
paint=material('49 | Payload OD','4b5244',.34,.49)
bands=material('50 | Class stripe','d19628',.28,.36)
pencil=material('51 | Factory stencil','bfcec4',.17,.46,'Stencils','legends')
def stencil(c,X,Y,i,rev=True):
 sheet(c,X,Y,pencil,(.004,.125*i+.003,.992,.118),rev)
def payload(kind,tag,x,a,z):
 name=['Dart','Fox','Hammer'][kind]+tag
 joint(name,(x,a,z),cat=storecat)
 L=[3.01,3.66,3.02][kind]
 def pos(y,dx=0,dz=0):return V((x+dx,a+y-L/2,z+dz))
 def part(rows,m,n=20,sm=True):
  lathe(pos(0),(0,1,0),rows,m,n,sm)
 def band(b,t,r,m):
  part([(b,r),(b+t,r)],m)
 def fins(data,r,m):
  for j in range(4):
   k=pi*.25+j*pi*.5
   t=V((cos(k),0,sin(k)))
   corner=V((-sin(k),0,cos(k)))*.0066
   pts=[pos(y)+t*d-corner*.5 for y,d in data]
   plate(pts,corner,m,steel)
   if kind!=0:wire([pos(y)+t*d for y,d in data[:-1]],r,steel,4)
 if kind==0:
  # iridescent faceted seeker, prominent aft fins and roller assembly
  part([(0,.009),(.007,.029),(.027,.047),(.052,.054),(.081,.056)],smoke,23)
  part([(.08,.058),(.099,.064),(.173,.064),(.179,.061),(.285,.063),(.322,.063)],iron)
  part([(.32,.064),(.38,.065),(.455,.064),(.46,.067),(2.85,.067),(2.93,.066),(2.98,.06)],cavity)
  for b,h,k,m in [(.097,.011,.065,steel),(.246,.023,.065,bronze),(.419,.045,.068,bands),(.472,.005,.068,slate),(1.53,.04,.068,bronze),(1.586,.02,.068,slate),(2.71,.022,.069,iron),(2.807,.011,.068,steel),(2.961,.025,.064,steel)]:
   band(b,h,k,m)
  fins([(.229,.058),(.374,.121),(.425,.114),(.429,.061)],.002,iron)
  fins([(2.489,.06),(2.803,.214),(2.943,.214),(2.877,.061)],.002,side)
  band(2.969,.041,.056,iron);band(3.009,.002,.048,nearblk)
  r=.067;lab=.965
 elif kind==1:
  part([(0,.006),(.049,.022),(.172,.046),(.319,.067),(.495,.083),(.699,.088)],chalk,24)
  part([(.69,.089),(.695,.09),(3.569,.09),(3.622,.079)],cavity,24)
  for b,h,m in [(.696,.018,slate),(.761,.047,bands),(.845,.009,alm),(1.465,.009,slate),(1.501,.012,side),(2.19,.069,bronze),(2.33,.017,alm),(3.21,.013,iron),(3.346,.024,side),(3.554,.023,iron)]:band(b,h,.091,m)
  fins([(1.649,.084),(2.02,.235),(2.212,.235),(2.231,.086)],.002,alm)
  fins([(3.143,.086),(3.409,.227),(3.575,.227),(3.53,.083)],.0022,dove)
  for k in [-1,1]:
   box(pos(2.26,0,.087*k),(.021,1.707,.016),alm,.002)
   box(pos(1.417,0,.082*k),(.024,.127,.02),steel,.002)
  band(3.614,.046,.078,titan);band(3.659,.002,.061,nearblk)
  r=.09;lab=1.114
 else:
  # painted cast body, light midbody strakes and four tail plates
  part([(0,.012),(.035,.049),(.065,.06)],iron)
  part([(.04,.037),(.074,.056),(.155,.081),(.326,.119),(.55,.158),(.78,.178),(1.683,.178),(1.967,.157),(2.193,.13),(2.272,.127)],paint,24)
  for a0,b,r0,r1,m in [(.37,.419,.13,.139,bands),(.438,.454,.142,.145,bands),(.805,.834,.18,.18,olive),(1.659,1.694,.18,.18,olive),(2.117,2.175,.146,.14,iron)]:part([(a0,r0),(b,r1)],m,24)
  part([(2.135,.144),(2.241,.149),(2.345,.146),(2.877,.116),(2.994,.098),(3.02,.089)],dove,15,False)
  band(2.251,.022,.15,side);band(2.286,.015,.15,steel)
  fins([(.878,.171),(1.416,.207),(2.247,.207),(2.198,.128)],.002,alm)
  fins([(2.301,.131),(2.745,.256),(2.959,.256),(2.858,.109)],.0024,side)
  r=.178;lab=1.24
 for d in [-1,1]:
  stencil(pos(lab,d*(r+.00045)),(0,-d*r*6.76,0),(0,0,.418*r),kind,rev=False)
  for i in range(3):
   strp=alm if kind<2 else bronze
   box(pos(lab+r*3.93+i*.021,d*r,0),(.003,.009,r*.5),strp)
 # hardpoint shoe
 for q in [-.427,.40]:
  box(pos(L/2+q,0,r),(.052,.113,.038),iron,.004)
 return name
def trenches(s,tag):
 use('F22A','Bay'+tag,storecat)
 # lower bay opened into the hull
 zl=-.955;roof=-.123
 for x in [.058,.824]:
  box((s*x,8.628,(zl+roof)*.5),(.029,4.57,roof-zl),cavity)
  for i in range(12):
   box((x*s,6.483+i*.392,-.53),(.079,.035,.763),dove,.003)
  wire([(s*(x+.034*(-1 if x>.5 else 1)),a,-.604) for a in [6.43,7.16,8.66,9.53,10.814]],.013,steel,5)
 for a in [6.356,10.898]:
  box((s*.441,a,-.539),(.769,.026,.827),dove)
 box((s*.438,8.64,roof),(.761,4.534,.074),cavity)
 for i in range(8):
  a=6.76+i*.524
  box((s*.44,a,roof-.104),(.76,.087,.146),alm,.008)
  for x in [.21,.61]:
   box((s*x,a,-.311),(.1,.158,.195),chalk,.014)
   pipe((s*x,a,-.392),(s*x,a,-.53),.026,steel,8)
 for x in [.183,.326,.543,.74]:
  wire([(s*x,a,-.303) for a in [6.447,6.8,9.376,10.763]],.017,iron if x<.3 else titan,6)
 for x in [.241,.595]:
  box((s*x,8.646,-.447),(.132,2.56,.112),cavity,.009)
  for k in [-1,1]:
   box((s*x,8.605+.525*k,-.492),(.107,.19,.116),iron,.012)
   pipe((s*x,8.605+.525*k,-.53),(s*x,8.605+.525*k,-.602),.031,nick,10)
 # bi-fold, serrated door seam
 for d,leaf in [(-1,'Inner'),(1,'Outer')]:
  hinge=.058 if d<0 else .824
  joint('Bay'+leaf+tag,(s*hinge,8.63,zl),cat=storecat)
  pts=[]
  for a in [6.36,6.627,6.812,8.11,8.263,8.378,8.776,8.889,9.051,10.351,10.482,10.631,10.902]:
   tooth=.049 if a in [6.627,8.263,8.889,10.482] else 0.
   pts.append((s*(.441+d*.006+tooth),a,zl-.002))
  plates=[(s*hinge,6.359,zl-.002)]+pts+[(s*hinge,10.902,zl-.002)]
  plate(plates,(0,0,.032),under,steel)
  wire(pts,.0086,seam,5)
  xc=hinge-d*.18
  for i in range(10):
   a=6.579+.456*i
   box((s*xc,a,zl+.046),(.315,.408,.036),cavity,.006)
   box((s*xc,a,zl+.066),(.233,.324,.015),alm,.004)
   pipe((s*hinge,a-.059,zl+.015),(s*hinge,a+.059,zl+.015),.033,iron,8)
  wire([(s*(xc-.13*d),6.416,zl+.077),(s*(xc-.13*d),10.786,zl+.077)],.0155,steel)
  for a in [7.033,9.599]:
   box((s*xc,a,zl-.003),(.133,.23,.005),alm,.002)
  for a in [6.356,10.907]:
   wire([(s*hinge,a,zl-.002),(s*.447,a,zl-.002)],.008,seam)
 payload(1,tag,s*.244,8.594,-.673)
 payload(2,tag,s*.614,8.601,-.674)
 # diagonal side shoulder doors and movable launch rail
 use('F22A','Cheek'+tag,storecat)
 def cheek(a,u,d=0.):
  w=chine(a);h=upper(w,a)-.109;xb=belly_bevel(a);z=bottom(xb,a)
  u0=mix(.278,.81,(u-.26)/.55)
  return V((s*(mix(w,xb,u0)+.035*sin(pi*u)-d*.883),a,mix(h,z,u)+d*.47))
 aa=samples(6.73,10.34,.18)
 for u in [.26,.81]:
  grid([[cheek(a,u,d) for d in [.0,.148,.278,.49]] for a in aa],alm,rev=(s<0)==(u==.26))
  wire([cheek(a,u,.214) for a in aa],.014,steel)
 grid([[cheek(a,u,.49) for u in [.26,.81]] for a in aa],cavity,rev=s>0)
 for a in [6.73,10.34]:
  poly([cheek(a,.26),cheek(a,.81),cheek(a,.81,.49),cheek(a,.26,.49)],alm,rev=(s<0)==(a<8))
 for a in [6.876,7.49,8.02,8.694,9.336,10.197]:
  for u in [.27,.8]:
   pipe(cheek(a,u,.03),cheek(a,u,.484),.024,chalk,6)
  pipe(cheek(a,.27,.46),cheek(a,.79,.46),.022,dove,6)
 joint('SideDoor'+tag,cheek(8.509,.26),cat=storecat)
 aa=samples(6.737,10.333,.102)
 for d,m in [(-.004,side),(.035,cavity)]:
  grid([[cheek(a,u,d) for u in [.262,.52,.806]] for a in aa],m,rev=(s<0)==(d<0))
 for u in [.264,.806]:
  wire([cheek(a,u,-.004) for a in aa],.009,seam)
  wire([cheek(a,u,.038) for a in aa],.0185,dove,6)
  grid([[cheek(a,u,d) for d in [-.004,.035]] for a in aa],alm,rev=(s<0)==(u>.5))
 for i,a in enumerate(between(6.743,10.332,10)):
  pipe(cheek(a,.268,.049),cheek(a,.795,.049),.019,alm,6)
  if i in [0,9]:
   wire([cheek(a,u,-.004) for u in [.262,.503,.809]],.0085,seam,5)
   poly([cheek(a,.26),cheek(a,.81),cheek(a,.81,.039),cheek(a,.26,.039)],fine,rev=(s<0)==(a>8))
  elif i in [1,4,6,8]:
   pipe(cheek(a-.132,.265,.036),cheek(a+.132,.265,.036),.036,iron,9)
 for a in [7.085,9.802]:
  p=cheek(a,.65,-.005);pipe(p,p+V((s*.008,0,-.005)),.043,slate,10)
 # parallel-link deployment mechanism
 for j,a in enumerate([7.976,9.04]):
  o=(s*1.363,a,-.17)
  joint('Jack'+str(j)+tag,o,cat=storecat)
  pipe(o,(s*1.40,a,-.381),.049,iron,9)
  pipe((s*1.40,a,-.381),(s*1.468,a,-.437),.029,nick,9)
  pipe((s*1.363,a-.084,-.17),(s*1.363,a+.084,-.17),.056,steel,11)
 joint('Rail'+tag,(s*1.479,8.532,-.429),cat=storecat)
 box((s*1.479,8.532,-.426),(.127,2.144,.079),iron,.009)
 for d in [-1,1]:
  box((s*(1.479+d*.052),8.532,-.462),(.024,2.055,.04),nick,.003)
 for y in [7.819,8.108,8.741,9.184]:
  box((s*1.479,y,-.377),(.134,.089,.063),dove,.009)
 payload(0,tag,s*1.478,8.532,-.559)
for s,tag in [(-1,'L'),(1,'R')]:trenches(s,tag)
