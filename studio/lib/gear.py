gearc='09   /   Landing gear'
tire=material('52 | Tyre sidewall','161a1d',.01,.71)
def tyre(c,r,w,parent,tag):
 joint('Wheel'+tag,c,parent,gearc)
 c=V(c);X=V((1,0,0))
 def lat(data,m,n=32,smooth=True):
  lathe(c,X,[(x*w,r*y) for x,y in data],m,n,smooth,False)
 lat([(-1,.475),(-1.05,.59),(-1.04,.698),(-.96,.848),(-.79,.957),(-.65,.988),(-.55,.994),(-.502,.979),(-.462,.995),(-.22,1.),(-.191,.979),(-.126,1.),(.126,1.),(.191,.979),(.22,1.),(.462,.995),(.502,.979),(.55,.994),(.65,.988),(.79,.957),(.96,.848),(1.04,.698),(1.05,.59),(1,.475)],tire,36)
 lat([(-1.01,.457),(-1.02,.515),(-.966,.52),(-.66,.46),(.65,.46),(.966,.52),(1.02,.515),(1.01,.457)],cavity,27)
 for s in [-1,1]:
  q=c+s*X*(w*1.006)
  ring(q,X,r*.473,.012,steel,22,5)
  ring(c+s*X*(w*1.051),X,r*.643,.0038,nearblk,26,4)
  pipe(c,q-X*s*.02,r*.455,iron,24)
  pipe(q-X*s*.027,q+X*s*.022,r*.198,chalk,20)
  pipe(q+X*s*.018,q+X*s*.037,r*.079,nick,15)
  for j in range(10):
   k=tau*j/10;v=V((0,cos(k),sin(k)))
   box(q+v*r*.318-X*s*.003,(.039,.284*r,.051*r),cavity,.0,(k,0,0))
   p=q+v*r*.354
   pipe(p+X*s*.016,p+X*s*.022,.019*r,steel,6)
 for j in range(4):
  k=j*pi*.5
  for s in [-1,1]:
   p=c+X*s*w*1.052+V((0,cos(k)*r*.627,sin(k)*r*.627))
   box(p,(.003,.083*r,.032*r),mark,.0,(k,0,0))
def oleo(p,q,r):
 p=V(p);q=V(q)
 for start,end,k,m in [(0,.486,1.,cavity),(.03,.127,1.118,alm),(.176,.193,1.075,iron),(.428,.511,1.023,chalk),(.506,.924,.687,nick),(.839,.926,1.03,titan),(.86,1.02,.976,cavity)]:
  pipe(p.lerp(q,start),p.lerp(q,end),r*k,m,12)
def pin(c,r,w,m=steel):
 pipe(V(c)-V((w/2,0,0)),V(c)+V((w/2,0,0)),r,m,10)
def bay_wall(x0,x1,a0,a1):
 for x,s0 in [(x0,1),(x1,-1)]:
  z=bottom(x,a1)
  grid([[lowp(x,a),V((x,a,-.028))] for a in samples(a0,a1,.096)],cavity,rev=s0>0)
  for a in between(a0+.068,a1-.068,7):
   box((x+s0*.011,a,-.42),(.025,.04,.744),dove)
  for h in [-.712,-.354]:
   wire([(x+s0*.027,a,h) for a in [a0+.025,a1-.025]],.009,titan)
 for a in [a0,a1]:
  grid([[lowp(x,a),V((x,a,-.03))] for x in between(x0,x1,11)],dove,rev=a==a1)
 box(((x0+x1)*.5,(a0+a1)*.5,-.018),(x1-x0,a1-a0,.037),cavity)
def door(tag,hinge,end,a0,a1):
 k=1 if end>hinge else -1
 joint(tag,(hinge,.5*(a0+a1),bottom(hinge,.5*(a1+a0))),cat=gearc)
 aa=samples(a0+.007,a1-.007,.1)
 for d,mat in [(.006,under),(-.025,cavity)]:
  grid([[lowp(x,a,d) for x in between(hinge,end,7)] for a in aa],mat,rev=(k>0)==(d>0))
 for x in [hinge,end]:
  grid([[lowp(x,a,d) for d in [.006,-.025]] for a in aa],steel,rev=(x==end)==(k>0))
  wire([lowp(x,a,.006) for a in aa],.008,seam,6)
  wire([lowp(x-.018*k,a,-.037) for a in aa],.0155,cavity)
 for a in (aa[0],aa[-1]):
  grid([[lowp(x,a,d) for d in [.006,-.025]] for x in between(hinge,end,7)],side,rev=(a==aa[0])==(k>0))
  wire([lowp(x,a,.006) for x in between(hinge,end,7)],.008,seam)
 for a in between(a0+.081,a1-.084,6):
  wire([lowp(x,a,-.04) for x in between(hinge+k*.015,end-k*.022,5)],.019,dove,6)
  pipe(lowp(hinge,a-.078,-.037),lowp(hinge,a+.078,-.037),.028,steel,8)
 # latch plates
 for a in between(a0+.16,a1-.16,3):
  p=lowp(end-.041*k,a,.008)
  pipe(p,p+V((0,0,-.0018)),.023,slate,7)
use('F22A','Wheelwells',gearc)
bay_wall(-.224,.224,4.04,6.02)
for s,tag in [(-1,'L'),(1,'R')]:
 use('F22A','Wheelwells',gearc)
 bay_wall(*sorted([s*.905,s*1.625]),11.13,12.86)
 door('NoseLeaf'+tag,s*.225,s*.006,4.04,6.02)
 door('GearLeaf'+tag,s*1.624,s*.907,11.13,12.86)
 # main trunnion and moving assembly
 p=V((s*1.13,11.238,-.297));q=V((s*1.304,11.806,-1.431))
 joint('Leg'+tag,p,cat=gearc)
 oleo(p,q,.078)
 pin(p,.097,.329,iron)
 pin(q+V((s*.124,0,0)),.089,.318,cavity)
 # trailing scissor and secondary actuator
 v1=p.lerp(q,.449);v2=p.lerp(q,.916)
 top=v1.lerp(v2,.465)+V((s*.013,.223,.022))
 for a,b in [(v1,top),(top,v2)]:
  for k in [-1,1]:
   off=V((k*.046,0,0));pipe(a+off,b+off,.021,alm,8)
 for pt in [v1,v2,top]:pin(pt,.027,.142,nick)
 oleo(p+V((s*.376,.074,.013)),p.lerp(q,.72),.042)
 wire([p+V((s*.157,.054,0)),p+V((s*.221,.135,-.26)),p.lerp(q,.733)+V((s*.163,-.039,0)),q+V((s*.094,-.028,0))],.014,rub,5)
 wire([p+V((-s*.081,0,.125)),v1+V((-s*.092,0,.027)),top+V((-s*.082,0,-.061)),q+V((-s*.077,.163,.001)),q+V((s*.121,0,.017))],.011,seam)
 c=(s*1.54,11.806,-1.431)
 pin((s*1.413,11.806,-1.431),.171,.096,iron)
 tyre(c,.449,.123,'Leg'+tag,tag)
joint('NoseLeg',(0,5.91,-.399),cat=gearc)
p=V((0,5.91,-.399));q=V((0,5.434,-1.476))
pin(p,.084,.39,iron)
oleo(p,q,.06)
v1=p.lerp(q,.493);v2=p.lerp(q,.90)
tip=v1.lerp(v2,.45)+V((0,-.155,.021))
for a,b in [(v1,tip),(tip,v2)]:
 for s in [-1,1]:
  off=V((s*.028,0,0));pipe(a+off,b+off,.017,chalk,8)
for pt in [v1,tip,v2]:pin(pt,.024,.118,steel)
p0=(0,5.47,-.496)
oleo(p0,p.lerp(q,.604),.039)
wire([(.081,5.937,-.432),(.08,5.637,-.923),(.094,5.592,-1.23),(.115,5.46,-1.46),(.104,5.538,-1.57)],.009,seam)
for s in [-1,1]:
 pipe((s*.041,5.469,-1.334),(s*.114,5.503,-1.593),.041,cavity,8,.029)
pin((0,5.503,-1.593),.042,.266)
box((0,5.547,-1.065),(.22,.083,.126),cavity,.012)
for s in [-1,1]:
 pipe((s*.05,5.522,-1.052),(s*.05,5.466,-1.049),.046,iron,12)
 pipe((s*.05,5.464,-1.049),(s*.05,5.459,-1.048),.037,ledW,12)
tyre((0,5.503,-1.593),.287,.079,'NoseLeg','N')
