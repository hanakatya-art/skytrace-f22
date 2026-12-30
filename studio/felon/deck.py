# Separate fixed armoured windscreen, hinged canopy, displaced IRST fairing
# and two large MFI faces. Local station axes are shared with the flight rig.
pitcat='05   /   Flight deck'
canopycat='06   /   Canopy and optics'
panel=material('44 • instrument panel','26333a',.294,.586)
knob=material('45 • Bakelite','425762',.213,.496)
flight=material('46 • aircrew','546779',.038,.79)
helmet=material('47 • flight helmet','d6d7cf',.29,.401)
web=material('48 • flight harness','838575',.071,.622)
def bubble(a,u,h=.0):
 w,z,zt=can(a)
 t=pi*.5*u
 return V(((w+h)*sin(t),a,z+(zt-z+h)*max(.0,cos(t))**.873))
def hoop(u):return 3.908+.286*abs(u)**1.68
def hoodpoint(q,u,h=0):
 a=mix(2.576,hoop(u),q+1.) if q<0. else mix(hoop(u),5.842,q)
 return bubble(a,u,h)
joint('Canopy',(0,5.746,1.017),cat=canopycat)
for movable,lo,hi in [(False,-1.,0.),(True,0.,1.)]:
 use("Canopy" if movable else family,"Bow" if movable else "FixedGlass",canopycat)
 qs=samp(lo,hi,.043,[-.914,-.946,-.045,-.02,.017,.039,.812,.89,.95,.979])
 ts=samp(-1.,1.,.043,[-.931,.931,-.899,.899])
 def glazing_color(i,j):
  q=(qs[i]+qs[i+1])/2.
  if abs(ts[j])>.936 or abs(q)<.02 or q<-.915 or q>.839:return stone
  if abs(ts[j])>.897 or abs(q)<.037 or q<-.898 or q>.822:return rub
  return amber
 grid([[hoodpoint(q,u) for u in ts] for q in qs],glazing_color)
 for q,m,r in [(.012 if movable else -.012,stone,.016),(.036 if movable else -.042,nick,.0046),(.843 if movable else -.926,stone,.012)]:
  wire([hoodpoint(q,u,.0015) for u in ts],r,m,7)
 for s,tag in both:
  for u,r,m in [(1.,.029,stone),(.931,.012,satin),(.905,.004,nick)]:
   wire([hoodpoint(q,u*s,.004) for q in qs],r,m,6)
  for q in qs[2:-2:2]:
   p=hoodpoint(q,.966*s,.017)
   pipe(p,p+V((s*.008,0,.001)),.005,steel,6)
use(family,'CockpitTub',pitcat)
for s,tag in both:
 ts=samp(2.575,5.843,.059)
 wire([bubble(a,s) for a in ts],.026,nearblk,7)
 grid([[bubble(a,s),V((s*min(.456,can(a)[0]),a,-.287))] for a in ts],nearblk,rev=s<0)
 wire([bubble(a,s*.996,-.017) for a in ts],.014,satin)
 for q in between(4.19,5.17,7):
  p=bubble(q,s)
  pipe(p,p+V((-s*.072,.0,-.068)),.012,iron,6)
# Conceal the instrument backs, reveal the well when the canopy opens.
box((0,4.396,-.256),(1.014,3.41,.084),nearblk)
box((0,5.429,.293),(.853,.646,1.182),panel,.074,(-.079,0,0),.74)
box((0,5.523,.941),(.53,.338,.123),seam,.034,(.119,0,0),.686)
for j in range(8):
 box((-.19+j*.054,5.531,1.017),(.017,.175,.006),rub,.002,(.143,0,0))
for s,tag in both:
 for a in [5.331,5.412]:
  pipe((s*.16,a,.881),(s*.19,5.638,1.013),.025,nick)
  pipe((s*.20,a,.55),(s*.21,a,.922),.034,iron)
joint('HoodActuator',(0,5.576,.877),'Canopy',canopycat)
pipe((0,5.548,.928),(0,5.707,1.022),.027,iron)
use(family,'IRST',canopycat)
# Offset optical head nested into its streamlined enclosure.
xx=.163
for a,b in [(2.153,2.796)]:
 rows=[]
 for q in between(0,1,19):
  z=.362+.15*q+.087*sin(q*pi)
  rr=.047+.123*sin(pi*q)**.53
  rows.append([(xx+rr*cos(t),mix(a,b,q),z+.117*sin(t)*sin(q*pi)**.599) for t in between(0,tau,29)[:-1]])
 grid(rows,stone,True,True,True,True)
ball((xx,2.427,.573),(.149,.165,.143),titan,26,12)
ball((xx,2.386,.592),(.145,.149,.141),ir,26,15)
for q,m in [(2.402,mark),(2.421,nick),(2.445,stone)]:
 ring((xx,q,.587),(0,1,0),.148,.009,m,24,5)
for rad,ay,m in [(.077,2.256,gun),(.059,2.252,smoke),(.046,2.245,di),(.022,2.24,visor)]:
 pipe((xx,ay+.04,.614),(xx,ay,.614),rad,m,18)
ball((xx+.02,2.231,.638),(.008,.005,.007),phos,8,5)
# Rear defensive sensor blister.
p=toppt(0,6.232)
lathe(p,(0,0,1),[(-.019,.113),(.038,.097),(.044,.076)],slate,24)
ball(p+V((0,0,.04)),(.077,.077,.068),smoke,20,9)
ring(p+V((0,0,.034)),(0,0,1),.083,.008,titan,19,5)
def decal57(c,right,up,mat,rect,rev=True):
 x,y,w,h=rect;R=V(right)*.5;U=V(up)*.5;c=V(c)
 poly([c-R-U,c+R-U,c+R+U,c-R+U],mat,rev=rev,uv=[(x,1-y-h),(x+w,1-y-h),(x+w,1-y),(x,1-y)])
def letter57(c,X,Y,i):
 decal57(c,X,Y,bort,((i%8*192+1)/1536.,(i//8*84+1)/1024.,190./1536.,82./1024.))
def mfi(i,x,a,z,w,tilt,swing=0):
 use(family,'DisplayBox',pitcat)
 R=Euler((tilt,0,swing)).to_matrix()
 X,Y,Z=[R@V(d) for d in [(1,0,0),(0,1,0),(0,0,1)]]
 def here(x0,y0,z0):return V((x,a,z))+R@V((x0,y0,z0))
 for d,r,h,m in [(-.041,.084,.061,ice),(-.009,.032,.05,satin),(.006,.014,.042,panel),(.011,.006,.009,rub)]:
  box(here(0,d,0),(w+h,r,w+h),m,.006,R)
 for k in [-1.,1.]:
  for j in range(7):
   d=k*(w*.5+.013)
   u=(j-3)*w/7.74
   for q in [0,1]:
    vx,vz=(d,u) if q==0 else (u,d)
    box(here(vx,.016,vz),(.012 if not q else .023,.012,.023 if not q else .012),knob,.002,R)
    box(here(vx,.023,vz),(.005 if not q else .009,.0012,.009 if not q else .005),phos,.0006,R)
  for e in [-1.,1.]:
   p=here(k*(w*.5+.012),.012,e*(w*.5+.013))
   pipe(p,p+Y*.008,.007,iron,9)
   pipe(p+Y*.008,p+Y*.009,.004,steel,6)
 label('MFD'+str(i))
 decal57(here(0,.0149,0),X*w,Z*w,screens[i],(.5*(i%2),.5*(i//2),.5,.5))
use(family,'FlightInstruments',pitcat)
box((0,3.592,.29),(.941,.546,.522),nearblk,.029,(.132,0,0),.88)
box((0,3.453,.503),(.826,.787,.142),rub,.078,(.126,0,0),.842)
for s,tag in both:
 plate([(s*.411,3.215,.452),(s*.481,3.493,.372),(s*.537,3.932,.357),(s*.46,3.946,.55),(s*.345,3.245,.542)],(.0,.006,.016),rub,iron)
 wire([(s*.478,3.963,.329),(s*.458,3.976,.499),(s*.387,3.949,.62),(s*.172,3.9,.627),(0.,3.888,.632)],.018,rub,6)
 box((s*.289,3.907,.539),(.286,.079,.087),ice,.009,(.095,0,.071*s))
 for j in range(4):
  x=s*(.181+j*.062)
  box((x,3.951,.539),(.058,.026,.043),red if j==3 else panel,.005)
  letter57((x,3.965,.545),(.05,0,0),(0,0,.021),j+(4 if s>0 else 0))
  box((x,3.966,.529),(.035,.001,.003),teal if j<3 else orange)
 box((s*.389,4.559,-.003),(.253,.97,.231),ice,.029,(0,.125*s,0),.87)
 for j in range(6):
  a=4.17+.148*j
  box((s*.388,a,.124),(.217,.137,.036),panel,.006)
  for k in range(3):
   x=s*(.319+k*.068)
   letter57((x,a+.034,.143),(.058,0,0),(0,-.023,0),(k+j*3+int(8*s))%32)
   if (j+k)%2:
    lathe((x,a-.014,.141),(0,0,1),[(0,.025),(.004,.025),(.006,.019),(.028,.018),(.032,.014)],knob,11,False)
    box((x,a-.021,.176),(.003,.014,.003),chalk)
   else:
    pipe((x,a-.013,.141),(x,a-.013,.15),.014,nick,9)
    pipe((x,a-.013,.145),(x,a+.002,.17),.0057,red if j==3 else chalk,8)
 for j in range(4):
  box((s*(.309+.046*j),4.103,.217),(.032,.052,.041),satin,.005)
  ball((s*(.309+.046*j),4.132,.227),(.009,.006,.009),ledG if j<2 else orange,8,4)
 box((s*.146,3.984,-.174),(.127,.056,.142),rub,.017,(.36,0,0))
 for j in range(5):pipe((s*.146-.05,4.008,-.211+j*.022),(s*.146+.05,4.008,-.211+j*.022),.004,titan,5)
# Two large square displays plus two auxiliary channels.
mfi(0,-.208,3.939,.264,.34,.171,-.079)
mfi(1,.208,3.939,.264,.34,.171,.079)
mfi(2,-.123,4.017,-.049,.143,.362,-.078)
mfi(3,.123,4.017,-.049,.143,.362,.078)
use(family,'Controller',pitcat)
box((0,3.903,.511),(.237,.091,.119),ice,.014,(.151,0,0))
for j in range(8):
 x=(j%4-1.5)*.051;z=.542-(j//4)*.041
 box((x,3.949,z),(.048,.022,.038),knob,.005)
 letter57((x,3.961,z),(.043,0,0),(0,0,.019),j+8)
for s,tag in both:
 for j in range(4):
  z=.084+.083*j
  c=V((s*.455,3.986,z))
  box(c,(.054,.128,.072),ice,.01)
  lathe(c,(0,1,0),[(.06,.019),(.072,.023),(.092,.018)],rub,13,False)
  box(c+V((0,.093,.009)),(.004,.003,.014),lead,.001)
# Wide head-up display and independent central stick.
label('Projector')
box((0,3.602,.581),(.37,.321,.089),satin,.039,(.1,0,0))
for r,m,q in [(.117,iron,.623),(.099,smoke,.632),(.091,headup,.635)]:
 pipe((0,3.618,q-.014),(0,3.618,q),r,m,27)
for s,tag in both:
 plate([(s*.194,3.576,.635),(s*.177,3.421,.942),(s*.173,3.499,.946),(s*.184,3.779,.614)],(s*.016,0,0),panel,iron)
 pipe((s*.185,3.671,.627),(s*.175,3.45,.928),.011,iron)
 for j in range(4):
  pipe((s*.176,3.535+j*.039,.611),(s*.21,3.535+j*.039,.611),.008,nick,8)
for a in [3.607,3.646]:
 ps=[(-.177,a,.645),(.177,a,.645),(.168,a-.152,.954),(.128,a-.166,.986),(-.128,a-.166,.986),(-.168,a-.152,.954)]
 poly(ps,headup,True)
 wire(ps,.0027,teal if a>3.61 else smoke,5,True)
# Padded headrest, harness and ejection rails.
label('EscapeSeat')
box((0,4.84,.455),(.488,.181,1.197),satin,.037,(-.197,0,0),.948)
box((0,4.71,.456),(.447,.206,.773),soft,.052,(-.215,0,0),.872)
box((0,4.543,.119),(.463,.491,.151),olive,.036)
box((0,4.959,.988),(.414,.184,.345),nearblk,.039,(-.069,0,0),.894)
box((0,4.837,.972),(.336,.152,.297),rub,.057,(-.202,0,0))
for s,tag in both:
 pipe((s*.241,4.823,.068),(s*.225,5.026,1.029),.031,iron)
 pipe((s*.204,4.91,.763),(s*.198,5.007,1.084),.042,nearblk)
 wire([(s*.26,4.78,.62),(s*.232,4.927,.982),(s*.225,4.929,1.166),(s*.167,4.805,1.163)],.019,iron)
 wire([(s*.151,4.841,.841),(s*.133,4.566,.697),(s*.127,4.591,.322)],.024,web)
 box((s*.233,4.806,.795),(.047,.257,.094),rub,.021)
 for j in range(6):
  box((s*.237,4.811+j*.021,.98),(.022,.02,.032),orange if j%2 else nearblk)
 wire([(s*.039,4.325,.192),(s*.075,4.304,.226),(s*.104,4.352,.233),(s*.079,4.385,.174)],.012,signal)
joint('PowerLevers',(-.326,4.351,.147),cat=pitcat)
for x in [-.357,-.301]:
 pipe((x,4.35,.133),(x,4.329,.337),.023,iron)
 box((x,4.311,.371),(.049,.145,.074),rub,.017,(.31,0,0))
 box((x,4.329,.406),(.036,.069,.016),steel,.003)
pipe((-.284,4.321,.367),(-.256,4.321,.367),.015,red,9)
joint('Stick',(0,4.212,-.041),cat=pitcat)
lathe((0,4.211,-.046),(0,0,1),[(.0,.067),(.105,.067),(.126,.042),(.144,.052),(.174,.04),(.184,.049),(.208,.032)],rub,15)
wire([(0,4.211,.13),(0,4.212,.243),(.008,4.269,.35),(0,4.249,.411)],.028,panel,11)
box((0,4.253,.413),(.108,.076,.083),knob,.018,(.123,.08,0))
for x,z,m in [(-.022,.431,signal),(.028,.417,iron),(-.016,.396,nick)]:
 pipe((x,4.286,z),(x,4.309,z),.014,m,8)
box((0,4.22,.35),(.036,.029,.048),red,.013)
run('crew')
