# Two round, fully detailed vectoring exhaust assemblies. Sixteen separate petals
# per engine, plus the overlapping seals, liner, hinge covers and deep flameholder.
prop='04   /   Propulsion'
glow=material('42 • turbine glow','ce5424',.39,.52,emit=.028)
insulation=material('39 • ceramic barrier','94816e',.36,.643)
blades=material('55 • graphite seals','393331',.36,.611)
def jetshell(x,a0):
 def point(t,a,r):return V((x+r*cos(t),a,-.142+r*sin(t)))
 return point
def wrap(p,arr,m,nt=64,inside=False):
 ts=between(0.,tau,nt+1)
 rows=[[p(t,a,r) for t in ts] for a,r in arr]
 coords=[(t/tau,1-sat((a-14.728)/4.09)) for a,r in arr for t in ts]
 grid(rows,m,not inside,True,uv=coords)
for s,tag in both:
 x=s*1.45;p=jetshell(x,14.728)
 use(family,'Duct_'+tag,prop)
 # Staggered boundary of the painted dorsal covers and the metallic engine blister.
 fixed=[(14.417,.669),(14.718,.701),(14.821,.708),(15.413,.703),(15.952,.689),(16.24,.668),(16.483,.656),(16.872,.666),(17.019,.647),(17.155,.635),(17.337,.595)]
 wrap(p,fixed,heat)
 for a,r,k,m in [(14.755,.706,.027,satin),(14.805,.708,.012,nick),(15.762,.694,.012,gun),(16.048,.684,.016,iron),(16.504,.658,.01,nick),(16.891,.666,.019,satin),(16.942,.663,.012,titan),(17.077,.641,.014,iron)]:
  ring((x,a,-.142),(0,1,0),r,k,m,56,5)
 # Raised spine at the transition. Flat top panels are not projected onto the exhaust.
 for j in range(16):
  t=j*tau/16
  u=t+.024
  if j in [2,6,10,14]:
   for m,r in [(gun,.009),(titan,.015)]:
    grid([[p(t+v,a,knots(a,fixed)[0]+r) for v in between(-.079,.079,6)] for a in samp(15.894+r,16.472-r,.09)],m,True)
  wire([p(t,a,knots(a,fixed)[0]+.0034) for a in [14.826,15.721,16.043,16.486,16.832]],.0055,iron,4)
  for a0 in [16.612,16.748]:
   q=p(u,a0,.665)
   pipe(q,p(u,a0,.672),.018,nick,6)
  # External inspection hatch and its countersunk fittings.
  if j%4==0:
   grid([[p(t+v,a,knots(a,fixed)[0]+.009) for v in between(-.124,.124,6)] for a in [15.178,15.425,15.61]],satin,True)
   grid([[p(t+v,a,knots(a,fixed)[0]+.012) for v in between(-.088,.088,6)] for a in [15.201,15.42,15.592]],titan,True)
   for v in [-.08,.08]:
    for a in [15.229,15.579]:
     pipe(p(t+v,a,.709),p(t+v,a,.718),.009,iron,7)
 # Joint axis is well ahead of the moving iris.
 joint('Vector'+tag,(x,17.22,-.142),cat=prop)
 wrap(p,[(16.932,.527),(17.034,.61),(17.212,.627),(17.352,.63),(17.52,.638),(17.618,.629),(17.694,.603)],heat)
 for a,r,m in [(17.198,.626,titan),(17.419,.635,iron),(17.511,.638,gun),(17.585,.63,satin)]:
  ring((x,a,-.142),(0,1,0),r,.009,m,48,5)
 wrap(p,[(16.762,.496),(17.178,.541),(17.535,.551),(17.71,.566)],blades,48,True)
 # Flameholder vanes, concentric rings and a dark hub, visible from aft.
 c=V((x,16.897,-.142))
 lathe(c,(0,1,0),[(-.067,.558),(0,.539)],nearblk,48)
 for rad,m in [(.128,satin),(.186,glow),(.215,iron),(.317,glow),(.343,bronze),(.433,glow),(.473,iron),(.539,bronze)]:
  ring(c+V((0,.038,0)),(0,1,0),rad,.011 if rad<.36 else .016,m,42,5)
 for j in range(24):
  t=j*tau/24
  grid([[p(t+off*(.31/r),16.918+off,r) for off in [-.032,.0,.022]] for r in [.117,.298,.514]],lambda i,j:iron if j==0 else gun,False,False)
  pipe(p(t,16.99,.208),p(t,16.972,.512),.0085,satin,5)
 lathe(c,(0,1,0),[(0,.151),(.063,.139),(.12,.095),(.139,.048)],iron,24)
 for j in range(16):
  c0=tau*(j+.5)/16
  for y0 in [17.286,17.473]:
   wire([p(t,y0,.641) for t in between(c0-.151,c0+.151,5)],.012,gun,5)
  wire([p(c0,a,r) for a,r in [(17.06,.61),(17.255,.636),(17.478,.645),(17.584,.634)]],.008,iron,5)
  a0=17.558
  # Rectangular, rounded ram cover around the hinge.
  grid([[p(c0+t,a,r+.007*cos(t*15)) for t in between(-.073,.073,6)] for a,r in [(17.123,.623),(17.173,.643),(17.403,.656),(17.517,.652),(17.614,.616)]],titan,True)
  for t in [-.057,.057]:
   pipe(p(c0+t,17.536,.647),p(c0+t,17.536,.661),.012,iron,7)
 # One hinge per feather; a slightly wider inner seal overlaps the next feather.
 for j in range(16):
  t=j*tau/16
  key='Feather'+tag+('%02d'%j)
  joint(key,p(t,17.579,.611),'Vector'+tag,prop)
  for offset,seq,m,half,sgn in [
   (0.,[(17.536,.616),(17.711,.612),(18.023,.553),(18.444,.482),(18.664,.446),(18.703,.432)],heat,.188,1),
   (.19635,[(17.554,.594),(17.717,.586),(18.381,.482),(18.639,.426),(18.693,.402)],iron,.127,1),
   (.19635,[(17.561,.57),(17.846,.541),(18.381,.46),(18.639,.405),(18.695,.395)],insulation,.14,-1),
   (0.,[(17.542,.564),(17.783,.551),(18.464,.441),(18.681,.398),(18.707,.404)],insulation,.192,-1)]:
   ts=between(-half,half,7)
   grid([[p(t+offset+q,a+(abs(q)*.16 if a>18.62 else 0.),r+.007*cos(q*10.2)) for q in ts] for a,r in seq],m,sgn>0,True,uv=[((t+offset+q)/tau,1.-(a-14.728)/4.09) for a,r in seq for q in ts])
  for side0 in [-1,1]:
   u=t+side0*.187
   wire([p(u,a,r) for a,r in [(17.574,.618),(17.709,.612),(18.444,.484),(18.691,.439),(18.731,.428)]],.0057,blades,4)
   grid([[p(t+side0*.187,a,r+h) for h in [-.032,.002]] for a,r in [(17.571,.611),(17.719,.609),(18.444,.482),(18.693,.439)]],iron,side0<0,False)
  grid([[p(t+q,18.705+.161*abs(q),r+.007*cos(q*10.2)) for q in between(-.191,.191,7)] for r in [.404,.433]],titan)
  # Thermal streaks and the lip bound the taper at all apertures.
  for q in [-.127,.118]:
   wire([p(t+q,a,r) for a,r in [(17.663,.615),(17.739,.612),(18.293,.516),(18.583,.466)]],.0038,iron,4)
  for a,r in [(17.91,.523),(18.03,.504),(18.256,.47),(18.43,.441)]:
   wire([p(t+q,a,r) for q in between(-.15,.15,5)],.0056,bronze,4)
 joint('Exhaust'+tag,(x,18.694,-.142),'Vector'+tag,prop)
