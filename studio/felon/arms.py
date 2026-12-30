# Fictional training stores. Visual models and pivots only; the game's trajectories
# are scripted. The alternative rear load uses folding glider wings.
weaponcat='07   /   Training stores'
baycat='08   /   Tandem bays'
case=material('57 • white enamel','d7dee0',.192,.411)
basecase=material('58 • graphite case','788384',.254,.484)
reverse=material('59 • zinc primer','bbc5b8',.306,.557)
finskin=material('60 • grey fin','b8c1c8',.311,.416)
def fin(c,t,points,thick,mat,trim=None):
 r=V((cos(t),0,sin(t)));n=V((-sin(t),0,cos(t)))
 pts=[V(c)+V((0,a,0))+r*q-n*thick*.5 for a,q in points]
 plate(pts,n*thick,mat,trim or iron)
def marker(c,a,r,j):
 # Printed Cyrillic type & red exercise bands on the dummy stores.
 c=V(c)
 for t in [0.,pi]:
  ps=[]
  for q in between(t-.381,t+.381,6):
   ps.append([c+V((cos(q)*(r+.0017),a+x,sin(q)*(r+.0017))) for x in [-.131,.131]])
  patchmap(ps[::-1] if t else ps,bort,(j*384+2,338,378,138),t!=0.,t==0.)
def weapon(slot,tag,c):
 key=['Dart','Fox','Hammer','Cruise'][slot]+tag
 c=V(c)
 joint(key,c,cat=weaponcat)
 X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
 def turn(seq,m,n=18,caps=True):lathe(c,Y,seq,m,n,True,caps)
 def seam_at(q,rad,m,w=.011):
  turn([(q-w/2,rad),(q+w/2,rad)],m,18,False)
 if slot==0:
  # R-74M2 appearance. Small optical seeker, two forward vane sets and compact tail.
  turn([(-1.47,.019),(-1.458,.044),(-1.417,.058),(-1.37,.064)],smoke)
  turn([(-1.39,.064),(-1.34,.072),(-1.223,.079),(-.862,.084),(1.12,.084),(1.284,.089),(1.429,.084)],case)
  turn([(1.419,.086),(1.457,.086),(1.491,.072),(1.48,.052),(1.445,.044)],iron)
  for q,r,m,w in [(-1.377,.068,steel,.02),(-1.204,.081,iron,.012),(-.966,.086,fine,.008),(-.606,.087,chisel,.018),(-.378,.087,signal,.019),(.33,.086,fine,.016),(.72,.086,chisel,.021),(1.132,.087,mark,.012),(1.352,.092,titan,.079)]:
   seam_at(q,r,m,w)
  for i in range(4):
   t=i*pi*.5+pi*.25
   fin(c,t,[(-1.346,.061),(-1.28,.109),(-1.222,.113),(-1.194,.072)],.008,iron)
   fin(c,t,[(-1.132,.073),(-.971,.16),(-.928,.16),(-.97,.079)],.008,finskin)
   fin(c,t,[(-.918,.077),(-.729,.215),(-.646,.21),(-.617,.077)],.012,case)
   fin(c,t,[(.88,.079),(1.086,.207),(1.299,.206),(1.334,.083)],.013,case)
   fin(c,t,[(1.221,.172),(1.243,.215),(1.312,.218),(1.32,.171)],.017,steel)
   for j in [.09,.13,.177]:
    wire([c+V((j*cos(t),1.199,j*sin(t))),c+V((j*cos(t),1.311,j*sin(t)))],.004,stone,4)
  marker(c,.057,.084,slot)
 elif slot==1:
  # R-77M-style solid trailing fins, not the earlier weapon's lattice.
  turn([(-1.896,.006),(-1.846,.024),(-1.691,.058),(-1.523,.082),(-1.354,.095)],pearl,22)
  turn([(-1.355,.095),(-.731,.099),(1.478,.099),(1.812,.098)],case,22)
  turn([(1.792,.099),(1.895,.097),(1.923,.085),(1.902,.073),(1.838,.062)],iron,22)
  for j,m,w in [(-1.351,satin,.016),(-1.236,chisel,.021),(-.931,steel,.014),(-.551,signal,.023),(-.248,chisel,.012),(.489,satin,.014),(.98,chisel,.027),(1.385,steel,.029),(1.774,titan,.041)]:
   seam_at(j,.101,m,w)
  for i in range(4):
   t=i*pi*.5+pi*.25
   fin(c,t,[(-.489,.095),(-.161,.198),(.511,.198),(.686,.095)],.01,finskin)
   fin(c,t,[(1.105,.092),(1.478,.283),(1.732,.27),(1.76,.096)],.013,case)
   fin(c,t,[(1.512,.264),(1.54,.282),(1.711,.274),(1.731,.256)],.014,stone)
   r=V((cos(t),.0,sin(t)))
   pipe(c+r*.107+Y*1.358,c+r*.107+Y*1.771,.016,titan,8)
  for u in [-1,1]:box(c+V((.082*u,.263,-.051)),(.018,1.664,.016),finskin,.006)
  marker(c,.074,.099,slot)
 elif slot==2:
  turn([(-1.464,.061),(-1.408,.117),(-1.26,.167),(-1.09,.194),(-.871,.202),(.719,.202),(.868,.191),(1.289,.091),(1.435,.077)],basecase,24)
  turn([(-1.454,.076),(-1.412,.126),(-1.311,.157),(-1.224,.175)],stone,24)
  turn([(1.401,.083),(1.454,.077),(1.459,.049)],iron)
  for q,r,m,w in [(-1.201,.184,iron,.025),(-.899,.207,satin,.02),(-.798,.207,chisel,.041),(-.167,.205,iron,.02),(.617,.206,chisel,.036),(.76,.203,satin,.024)]:
   seam_at(q,r,m,w)
  for i in range(4):
   t=i*pi/2+pi*.25
   fin(c,t,[(-1.152,.183),(-.912,.285),(-.747,.295),(-.706,.193)],.016,stone)
   fin(c,t,[(.712,.197),(1.087,.371),(1.343,.371),(1.392,.071)],.02,basecase)
   fin(c,t,[(1.253,.103),(1.302,.372),(1.453,.351),(1.469,.1)],.023,chisel)
  marker(c,-.435,.202,slot)
 else:
  # Kh-69-inspired separate training pod. Faceted body, folded wings at rest.
  shape=[(-1.952,.054,.04),(-1.873,.121,.118),(-1.64,.183,.177),(-1.291,.199,.199),(-.594,.201,.202),(.449,.203,.204),(1.182,.193,.189),(1.624,.174,.154),(1.93,.121,.101)]
  def sec(a,rx,rz):
   return [c+V((rx*vx,a,rz*vz)) for vx,vz in [(.752,1),(-.752,1),(-1,.641),(-1,-.671),(-.616,-1),(.616,-1),(1,-.671),(1,.641)]]
  grid([sec(*row) for row in shape],lambda i,j:smoke if i==0 else (stone if j in [1,3,5,7] else basecase),True,False,True,True)
  for a in [-1.644,-1.257,-.614,.521,1.291,1.628]:
   wire(sec(a,*knots(a,shape)),.006,satin,5,True)
  # Facet edging, identification bands and flush stencils on the training round.
  def belt(a,d,m):
   rows=[sec(j,*[r+.0021 for r in knots(j,shape)]) for j in [a-d*.5,a+d*.5]]
   grid(rows,m,True,False,True)
  for a,wid,m in [(-1.599,.032,lead),(-1.55,.012,slate),(-1.499,.022,signal),(-.58,.017,steel),(.482,.016,dove),(1.057,.021,iron),(1.087,.043,chisel),(1.553,.037,steel)]:belt(a,wid,m)
  for sx,st in both:
   decal57(c+V((sx*.203,-.935,.0)),(0,-sx*.383,0),(0,0,.144),bort,(.751,.33,.248,.138),True)
   for z in [-.093,.103]:
    wire([c+V((sx*(knots(a,shape)[0]+.0017),a,z)) for a in [-.511,.449,1.182]],.004,iron,4)
   for a in [-1.222,-.713,-.419,.367,.618,.747,.878,1.007]:
    w=knots(a,shape)[0]
    for z in [-.083,.086]:
     v=c+V((sx*w,a,z))
     pipe(v,v+V((sx*.006,0,0)),.008,dove,6)
   for a in [.609,.958]:
    box(c+V((sx*.075,a,knots(a,shape)[1]+.002)),(.088,.173,.007),chisel,.006,(-.017,0,0))
   for a in [.819,.844,.869,.894]:
    wire([c+V((sx*x,a,.20)) for x in [.031,.114]],.0057,mark)
  for i in range(4):
   t=pi*.25+pi*.5*i
   fin(c,t,[(1.181,.179),(1.623,.357),(1.848,.352),(1.757,.144)],.013,slate,titan)
   fin(c,t,[(1.572,.333),(1.623,.36),(1.851,.355),(1.837,.324)],.016,lead)
   fin(c,t,[(1.387,.26),(1.614,.327),(1.761,.317),(1.712,.231)],.015,stone)
   wire([c+V((cos(t)*r,a,sin(t)*r)) for a,r in [(1.271,.196),(1.623,.357),(1.849,.35)]],.006,finskin)
  turn([(1.929,.107),(1.978,.101),(1.982,.077),(1.953,.061)],iron,15)
  box(c+V((0,.811,-.2)),(.178,.556,.045),satin,.017,(-.018,0.,0.))
  box(c+V((0,.808,-.224)),(.133,.436,.009),seam,.004)
  decal57(c+V((0,-.874,-.206)),(.287,0,0),(0,-.132,0),bort,(.751,.33,.248,.138),False)
  for s2,id2 in both:
   q=c+V((s2*.182,-.515,.056))
   joint("Glide"+tag+id2,q,key,weaponcat)
   plate([q+V((s2*dx,a,-.014)) for dx,a in [(-.094,-.075),(.05,-.031),(.05,1.017),(-.061,1.006),(-.103,.158)]],(0,0,.026),chisel,iron)
   pipe(q-V((0,0,.023)),q+V((0,0,.02)),.035,nick,11)
   for d in [-.015,.013]:
    wire([q+V((s2*.042,a,d)) for a in [.054,.985]],.0042,lead)
    wire([q+V((s2*x,a,d)) for x,a in [(-.041,.151),(-.024,.636),(-.012,.966)]],.0039,fine)
   for a,m in [(.908,basecase),(.935,case),(.962,signal)]:
    box(q+V((s2*-.005,a,-.001)),(.106,.023,.029),m)
  use(key,'Body',weaponcat)
 for a in [-.318,.387]:
  box(c+V((0.,a,[.091,.102,.206,.208][slot])),(.04,.125,.043),satin,.004)
 nodes[key]['Display']=['Р-74М2  /  R-74M2','Р-77М  /  R-77M','КАБ-500С  /  KAB-500S','Х-69  /  Kh-69'][slot]
# Visible bay liners, cable chases, hangers and independent doors.
def long_door(k,x1,x2,start,end,z0,m,cat=baycat,ribs=8):
 shift=1 if x2>x1 else -1
 b=.5*(start+end);width=abs(x1-x2);c=(x1+x2)*.5
 joint(k,(x1,b,z0),cat=cat)
 plate([(x1,start,z0),(x2,start,z0),(x2,end,z0),(x1,end,z0)],(0,0,.024),m,iron)
 box((c,b,z0+.029),(width-.037,end-start-.06,.017),reverse,.011)
 for x in [x1,x2]:
  pipe((x,start,z0),(x,end,z0),.0065,seam,5)
  pipe((x,start,z0+.043),(x,end,z0+.043),.014,cavity,7)
 for a in [start,end]:pipe((x1,a,z0),(x2,a,z0),.007,satin,5)
 for a in between(start+.052,end-.052,ribs):
  box((c,a,z0+.053),(width-.041,.034,.034),chisel,.006)
  pipe((x1+shift*.021,a-.051,z0+.044),(x1+shift*.021,a+.051,z0+.044),.029,titan,8)
  for x in [x1+shift*.061,x2-shift*.061]:
   pipe((x,a,z0-.003),(x,a,z0-.007),.012,fine,6)
 for x in [x1+.072*shift,x2-.072*shift]:
  wire([(x,start+.033,z0+.044),(x,end-.033,z0+.044)],.008,olive)
def well(p,q,k,w=.709,z=-.61,h=.058):
 length=q-p;a=(q+p)/2
 use(family,k,baycat if k!='Wheelwells' else '09   /   Landing gear')
 box((.0,a,h),(w*2,length,.044),reverse)
 for u in [p,q]:
  box((0,u,(z+h)/2),(w*2,.024,h-z),chisel)
  for j in range(7):
   box(((j-3)*w*.241,u,.5*(z+h)),(.016,.048,h-z-.038),chalk)
 for x in [-w,w]:
  sign0=-1 if x<0 else 1
  box((x,a,.5*(z+h)),(.026,length,h-z),cavity)
  for i in range(3):
   wire([(x-sign0*.023,t,r) for t,r in [(p+.03,z+.081+i*.092),(p+.17,z+.159+i*.096),(q-.2,z+.159+i*.096),(q-.081,z+.088+i*.094)]],.011,[rub,bronze,steel][i],6)
 for a0 in between(p+.081,q-.081,9 if w>.36 else 6):
  box((0,a0,h-.039),(2*w,.045,.059),dove,.005)
  for s,tag in both:
   box((s*(w-.02),a0,(z+h)/2),(.052,.037,h-z-.04),reverse,.009)
   pipe((s*(w-.046),a0,z+.045),(s*(w-.046),a0,h-.097),.0125,steel,6)
for j,(p,q) in enumerate([(6.47,10.54),(10.74,14.813)]):
 key='Front' if j==0 else 'Aft'
 well(p,q,'Bay'+key)
 for s,tag in both:
  use(family,'Bay'+key,baycat)
  a=(p+q)/2
  for b in [a-.312,a+.382]:
   box((s*.342,b,-.044),(.185,.263,.096),slate,.017)
   pipe((s*.342,b,-.037),(s*.342,b,-.207 if j==0 else -.133),.038,nick,12)
  box((s*.342,a,.001),(.118,2.576,.078),iron,.01)
  long_door('Bay'+key+tag,s*.708,s*.004,p+.009,q-.009,-.611,lowgrey)
  weapon(1 if j==0 else 2,tag,(s*.342,a,-.307 if j==0 else -.339))
  if j==1:weapon(3,tag,(s*.342,a,-.332))
# Paired, shallow lateral launch fairings below the wing roots.
for s,tag in both:
 use(family,'Canoe'+tag,baycat)
 def cross(x,a,z):return V((s*x,a,z))
 def outerrail(a,x0,x1,h):
  return [cross(x0,a,.062),cross(x0-.036,a,h*.677),cross(x0,a,h),cross(x1,a,h),cross(x1+.011,a,h*.784),cross(x1+.067,a,.08)]
 for a,b in [(8.43,9.188),(9.188,12.373),(12.373,13.693)]:
  rows=[]
  for v in samp(a,b,.108):
   x0,x1,z=herm(v,[(8.43,2.52,2.563,-.109),(9.188,2.49,2.963,-.504),(12.373,2.49,2.963,-.504),(13.693,2.578,2.624,-.079)])
   rows.append(outerrail(v,x0,x1,z))
  for k in range(5):
   if k==2 and a==9.188:continue
   grid([r[k:k+2] for r in rows],chisel if k in (1,3) else pearl,s>0)
 for a in [9.213,12.346]:wire(outerrail(a,2.49,2.963,-.504),.006,fine,5)
 use(family,'Cheek'+tag,baycat)
 for q in [9.185,12.374]:
  box((s*2.73,q,-.209),(.46,.024,.56),reverse,.021)
 box((s*2.72,10.78,.021),(.449,3.174,.054),reverse)
 for x in [2.504,2.946]:
  box((s*x,10.788,-.217),(.023,3.166,.527),dove)
  wire([(s*(x-.013),a,-.334) for a in [9.201,12.322]],.012,bronze)
 long_door('SideDoor'+tag,s*2.965,s*2.493,9.191,12.369,-.506,pearl,ribs=7)
 joint('Rail'+tag,(s*2.727,10.769,-.136),cat=baycat)
 box((s*2.727,10.769,-.126),(.101,1.816,.051),steel,.008)
 box((s*2.727,10.769,-.169),(.051,1.531,.044),iron,.004)
 for j,a in enumerate([10.276,11.293]):
  joint('Jack'+str(j)+tag,(s*2.727,a,.011),cat=baycat)
  pipe((s*2.727,a,.011),(s*2.727,a,-.121),.029,nick)
 weapon(0,tag,(s*2.727,10.769,-.287))
