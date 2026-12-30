# Two nose wheels and widely spaced mains. The three compressed tyres share
# a contact plane at -1.882 m, the same datum used for terrain in the game.
run('undercarriage')
hubgreen=material('53 • wheel enamel','38694f',.34,.44)
lamp57=material('54 • xenon','bbcdd2',.4,.134,emit=.66)
well(4.549,6.318,'Wheelwells',.298,-.631,h=0.)
for s,tag in both:
 long_door('NoseLeaf'+tag,s*.298,s*.004,4.554,6.314,-.636,pearl,gearc,5)
 # A curved skin cut directly from the intake's outside contour.
 joint('GearLeaf'+tag,nacpt(s,11.49,5.),cat=gearc)
 for j,m,oo in [(0,lowgrey,.002),(1,reverse,-.028)]:
  grid(nac_rows(s,10.407,12.584,5.,9.,oo),m,(s<0)==(j==0),True)
 for a in [10.407,12.584]:
  wire([nacpt(s,a,k) for k in between(5.,9.,18)],.007,seam,6)
 for k in [5.,9.]:
  wire([nacpt(s,a,k) for a in between(10.406,12.583,27)],.0095,seam,5)
 for a in between(10.462,12.538,7):
  wire([nacpt(s,a,k)+V((-s*.033,0,.036)) for k in between(5.023,8.971,16)],.022,chisel,6)
  p=nacpt(s,a,5.02)
  pipe(p-V((0,.05,0)),p+V((0,.05,0)),.034,steel,10)
 for k in [5.558,8.534]:
  wire([nacpt(s,a,k)+V((-s*.033,0,.042)) for a in between(10.443,12.541,21)],.015,reverse,6)
 use(family,'Wheelwells',gearc)
 def wall(a):
  return [nacpt(s,a,5),V((s*1.707,a,-.202)),V((s*1.656,a,-.614)),nacpt(s,a,9)]
 grid([wall(a) for a in samp(10.397,12.594,.108)],cavity,s>0,False)
 for a in [10.4,12.591]:
  poly(wall(a)+[nacpt(s,a,k) for k in between(8.72,5.24,7)],dove,s>0)
 for a in between(10.456,12.539,7):
  wire(wall(a),.023,chisel,7)
  box((s*1.766,a,-.356),(.087,.113,.133),steel,.012)
 for j in range(3):
  wire([(s*(1.749+j*.136),a,-.239-.018*sin(a*4.423)) for a in between(10.433,12.526,18)],.015,[iron,bronze,rub][j])
 joint('Leg'+tag,(s*1.91,11.627,-.415),cat=gearc)
 def sidep(x,a,z):return V((x*s,a,z))
 C=sidep(2.052,12.071,-1.433)
 p0=sidep(1.912,11.627,-.409);p1=sidep(1.872,11.951,-1.426)
 oleo(p0,p1,.096)
 pin(p0,.133,.486);pin(C,.087,.468,iron)
 pipe(p1,sidep(1.87,12.061,-1.436),.111,cavity)
 # Brake manifold, torque link, two retract arms and cabling.
 for v in [-.054,.054]:
  m=sidep(1.892+v,11.627,-.927);n=sidep(1.886+v,11.614,-1.214)
  pipe(m,n,.025,cavity);pipe(n,p1,.033,cavity)
  pin(n,.032,.046,iron)
 p2=sidep(1.82,11.171,-.663)
 pipe(sidep(1.843,10.796,-.381),p2,.048,dove)
 oleo(p2,sidep(1.873,11.821,-1.014),.047)
 pin(p2,.057,.169)
 for j,m in enumerate([rub,iron]):
  wire([sidep(1.823+.021*j,a,z) for a,z in [(11.599,-.401),(11.658,-.91),(11.774,-1.287),(11.879,-1.48),(12.072,-1.498),(12.124,-1.455)]],.011,m,7)
 tyre(C,.449,.131,'Leg'+tag,tag,hubgreen)
joint('NoseLeg',(0,5.003,-.174),cat=gearc)
p0=V((0,5.004,-.204));p1=V((0,5.113,-1.452))
oleo(p0,p1,.072)
pin(p0,.106,.419);pin((0,5.25,-1.595),.065,.442,iron)
pipe(p1,(0,5.253,-1.597),.054,chisel)
for s,tag in both:
 use('NoseLeg','Leg',gearc)
 pipe((s*.046,5.073,-.863),(s*.179,5.334,-.458),.031,cavity)
 pipe((s*.179,5.334,-.458),(s*.174,5.667,-.267),.046,chisel)
 for p in [V((s*.175,5.334,-.458)),V((s*.045,5.062,-.873))]:pin(p,.049,.093,steel)
 wire([(s*.092,a,z) for a,z in [(4.981,-.327),(5.012,-.756),(5.077,-1.192),(5.097,-1.344),(5.22,-1.311),(5.492,-1.482)]],.012,iron,6)
 tyre((s*.122,5.25,-1.595),.287,.079,'NoseLeg','N'+tag,hubgreen)
use('NoseLeg','Leg',gearc)
# Prominent rear mudguard with drilled stiffeners.
def fender(t,x,d=0.):
 return V((x,5.25+(.337+d)*cos(t),-1.595+(.337+d)*sin(t)))
grid([[fender(t,x) for x in [-.218,.218]] for t in between(-.219,1.712,22)],olive)
for x in [-.208,-.121,-.043,.043,.121,.208]:
 wire([fender(t,x,.006) for t in between(-.22,1.697,22)],.007,iron,5)
pipe((0.,4.964,-.735),(0.,4.856,-.735),.082,iron,20)
pipe((0.,4.849,-.735),(0.,4.828,-.735),.071,lamp57,20)
ring((0.,4.825,-.735),(0.,1.,0.),.075,.009,chisel,24)
box((0.,5.006,-.579),(.184,.168,.133),slate,.011)
pipe((0.,4.907,-.576),(0.,4.899,-.576),.041,lamp57,16)
for j in range(3):
 pipe((0,5.068,-.883-.032*j),(0,5.071,-.899-.032*j),.076,[signal,chalk,signal][j])
