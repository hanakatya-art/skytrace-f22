# Flush ID panels and a collection of small, colour-coded maintenance marks.
for s,tag in both:
 use(family,"Service_"+tag,"04   /   Surface detail")
 def panel57(x,a,w,h,region,lift=.008):
  rows=[[toppt(s*u,d,lift) for d in between(a-w/2,a+w/2,21)] for u in between(x+h/2,x-h/2,7)]
  patchmap(rows,bort,region,s<0,s>0)
 panel57(.714,5.473,.742,.164,(2,482,762,232))
 panel57(.693,4.444,.223,.039,(2,722,762,230))
 panel57(1.527,9.744,.285,.061,(770,722,762,230))
 for x,a,r in [(.744,4.671,.077),(.626,3.582,.061),(1.537,9.944,.076),(.383,14.255,.064),(2.238,11.119,.061)]:
  pts=[toppt(s*(x+r*.577*cos(t)),a+r*sin(t),.01) for t in [0,tau/3,2*tau/3]]
  poly(pts,chalk,s<0)
  wire(pts,.009,signal,5,True)
  wire([toppt(s*x,a+r*.291,.015),toppt(s*x,a-r*.288,.015)],.005,signal,5)
 for a in [3.349,4.044,4.681,5.153]:
  p=toppt(s*(gap(a)+.029),a,.008)
  pipe(p,p+V((s*.012,0,.001)),.016,slate,8)
 # Separate broadband receiver panel and a small, dark probe recess.
 for x,a,w,h,m in [(.857,5.812,.054,.198,slate),(.693,3.245,.054,.113,mark),(.384,7.211,.068,.279,dove),(.962,10.567,.154,.295,stone),(.934,13.994,.113,.494,chisel)]:
  grid([[toppt(s*u,b,.0067) for u in between(x-w*.5,x+w*.5,5)] for b in between(a-h*.5,a+h*.5,9)],m,s<0)
  skintrace(s,inset(x,a,w,h,min(.021,w*.2)),.0045,mark)
 for x,a,l,count in [(1.304,10.319,.183,7),(.623,11.859,.116,5),(1.287,13.129,.261,9),(.268,17.439,.122,5)]:
  for j in range(count):
   b=a+.034*j
   skintrace(s,[(x,b),(x+l,b-.017)],.0132,mark)
   skintrace(s,[(x,b+.011),(x+l,b-.006)],.0059,chisel)
 # Air-data vanes between the radome joint and windshield.
 for x,a in [(.519,2.411),(.624,2.848)]:
  p=toppt(x*s,a,.006)
  n=V((s*.762,-.19,.618)).normalized()
  pipe(p-n*.019,p+n*.019,.041,stone,10)
  pipe(p+n*.011,p+n*.087,.012,nick,7,.007)
  pipe(p+n*.087-V((0,.055,0)),p+n*.087+V((0,.079,0)),.009,steel,7,.003)
 # Discrete static wicks on the fixed edge of each wing tip.
 for t in [.91,.958,.98]:
  p=axis(s,0,t,1.)
  pipe(p-V((0,.052,0)),p+V((s*.021,.17,.006)),.0083,satin,6,.0043)
# Starboard shoulder gun port. Cosmetic only.
use(family,'Port','04   /   Surface detail')
for x,a,w,h,r,m in [(1.167,8.937,.171,.624,.01,stone),(1.167,8.823,.121,.361,.017,mark),(1.167,8.781,.089,.176,.023,nearblk)]:
 grid([[toppt(u,b,r) for u in between(x-w*.5,x+w*.5,6)] for b in between(a-h*.5,a+h*.5,13)],m)
 skintrace(1,inset(x,a,w,h,.016),.0071,iron)
for x,a,w in [(0.,7.596,.133),(0.,14.279,.141),(0.,16.864,.069)]:
 p=toppt(x,a)
 plate([p+V((-.009,t*w,d*w)) for t,d in [(-.51,-.119),(.23,.766),(.543,.692),(.525,-.166)]],(.018,0.,0.),pearl,stone)
 ball(p,(.036,.115,.021),chisel,14,8)
for k,z in [(6.88,.018),(16.057,.014)]:
 p=toppt(0.,k,.008)
 lathe(p,(0.,0.,1.),[(0.,.048),(z,.044)],seam)
 ball(p+V((0,0,z)),(.036,.042,.017),ledR,14,8)
