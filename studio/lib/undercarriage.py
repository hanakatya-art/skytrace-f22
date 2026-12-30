gearc='09   /   Landing gear'
tire=material('52 | Tyre sidewall','161a1d',.01,.71)
def tyre(c,r,w,parent,tag,hub=None):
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
  pipe(c,q-X*s*.02,r*.455,hub or iron,24)
  pipe(q-X*s*.027,q+X*s*.022,r*.198,hub or chalk,20)
  pipe(q+X*s*.018,q+X*s*.037,r*.079,nick,15)
  for j in range(10):
   k=tau*j/10;v=V((0,cos(k),sin(k)))
   box(q+v*r*.318-X*s*.003,(.039,.284*r,.051*r),seam if hub else cavity,.0,(k,0,0))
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
