# F-22A aft assembly. Two broad pivoting flaps, a faceted fixed boat-tail and an
# independently recessed circular augmentor behind each planar exhaust opening.
from math import copysign
engine_cat='07   /   Propulsion'
ceram=material('39 | Heat shield','443f3d',.41,.56)
thermal=material('40 | Pale liner','a0998e',.51,.45)
throat=material('41 | Core','15151a',.21,.61)
ember=material('42 | Augmentor','37231f',.32,.52,emit=.012)
gutter=material('54 | Seal rebate','28262a',.47,.54)
nozzle_shell=material('55 | Nozzle fairing','8b8780',.62,.413)
nozzle_cast=material('56 | Titanium diffuser','9c968d',.407,.51,emit=.03)
nozzle_cast2=material('57 | Inner ramp','938e86',.412,.538,'Titanium','heat2')
nozzle_heat=material('58 | Heat tint','776455',.54,.424)
nozzle_edge=material('59 | Flap edge','635b54',.54,.449)
flame_frame=material('60 | Flameholder vanes','625e57',.29,.522,emit=.074)
spacer=material('61 | Aft vane','353438',.33,.568)
burnhub=material('62 | Recessed centre','1c1b20',.22,.59,emit=.039)
aft_0=-.105
aft_x=.906
aft_hinge=16.255
# Stable polygon winding in the +station coordinate system.
def orient(points,normal,mat):
 v=[V(p) for p in points]
 cross=(v[1]-v[0]).cross(v[2]-v[0])
 poly(v,mat,cross.dot(V(normal))<0.)
def section_shell(rows,mat,inside=False,caps=False):
 # Cross sections run from the positive X edge toward positive Z.
 grid(rows,mat,not inside,False,True,caps)
def aft_fairings():
 # Diamond-shaped central spine with a clipped end, a lower recess and a blade seal.
 use('F22A','CentreKeel',engine_cat)
 heights=[(14.56,.279,.206,.575,.52),(14.85,.298,.211,.551,.58),
          (15.17,.263,.244,.532,.66),(15.59,.25,.321,.508,.77),
          (16.01,.25,.394,.442,.81),(16.272,.251,.391,.395,.82),
          (16.604,.246,.289,.325,.83),(16.987,.241,.198,.219,.80),
          (17.23,.227,.14,.132,.77),(17.495,.188,.055,.058,.74),(17.538,.165,.035,.038,.73)]
 def keel(a,f=0):
  w,t,b,k=knots(a,heights)
  zz=[(w,0),(w*.981,.49*t),(w*k,t),(.04,t*1.036),(-.04,t*1.036),(-w*k,t),(-w*.981,.49*t),(-w,0),(-w*.949,-.43*b),(-w*.719,-b),(-w*.229,-b*1.01),(w*.229,-b*1.01),(w*.719,-b),(w*.949,-.43*b)]
  return [V((x,a,aft_0+z)) for x,z in zz]
 section_shell([keel(a) for a,*b in heights],lambda i,j:(rim if j in (2,3,4) else (alm if j in (1,5,8,12) else side if j in (0,6) else slate)),False,True)
 wire([keel(a)[3].lerp(keel(a)[4],.5)+V((0,0,.003)) for a,*_ in heights if a>=15.17],.0052,fine,5)
 for a in [15.88,16.277,17.189]:
  wire(keel(a),.0075,fine,6,True)
 for x in [-.135,.135]:
  for a in [16.081,16.389]:
   z=aft_0+knots(a,heights)[1]*1.024
   pipe((x,a,z),(x,a,z+.004),.0155,iron,9)
   pipe((x,a,z+.003),(x,a,z+.0055),.009,alm,9)
 # Distinct small faceted ventral fairing under the central prismatic spine.
 rows=[]
 for a,w,z,h in [(14.54,.117,-.573,.075),(15.38,.159,-.59,.128),(16.02,.163,-.552,.108),(16.593,.16,-.456,.14),(16.9,.125,-.382,.136),(17.134,.078,-.289,.083),(17.19,.058,-.213,.052)]:
  rows.append([(w*x,a,z+h*y) for x,y in [(1,0),(.74,1),(-.74,1),(-1,0),(-.7,-.77),(-.36,-1),(.36,-1),(.7,-.77)]])
 section_shell(rows,lambda i,j:under if j in [0,1,2,3,7] else side,False,True)
 for sign,tag in [(-1,'L'),(1,'R')]:
  use('F22A','Boat_tail_'+tag,engine_cat)
  # Side tails are shaped as solid wedges in the space between each ramp and stabilator.
  spec=[(13.592,1.563,2.096,.347,.441),(14.35,1.566,2.09,.327,.466),
        (14.85,1.562,2.116,.29,.423),(15.517,1.552,2.104,.307,.391),
        (16.208,1.554,2.103,.368,.356),(16.449,1.554,2.12,.338,.317),
        (16.842,1.57,2.148,.245,.219),(17.218,1.602,2.119,.147,.14),
        (17.458,1.636,2.043,.062,.071),(17.55,1.732,1.995,.033,.043)]
  def shoulder(a):
   lo,hi,t,b=knots(a,spec)
   row=[(1.,.0),(.891,.35),(.619,.744),(.169,1.),(.0,.867),(.012,.0),(.0,-.861),(.146,-1.),(.63,-.692),(.915,-.32)]
   return [V((sign*mix(lo,hi,k),a,aft_0+z*(t if z>=0 else b))) for k,z in row]
  def paint(i,j):
   if j in [4,5]:return alm if i>=5 else iron
   if j in [3,6]:return alm
   if j in [1,2]:return skin if i<5 else side
   if j in [0,9]:return rim
   return under
  grid([shoulder(a) for a,*b in spec],paint,sign>0,False,True,True)
  for a in [15.475,16.378,16.49,17.32]:
   wire(shoulder(a),.006 if a!=16.378 else .009,seam if a<16.412 else fine,6,True)
  # Narrow pilot seams on the flat cheeks as they fold to a sharp trailing lip.
  for edge in (1,3,7):
   wire([shoulder(a)[edge] for a,*_ in spec if a>14.8],.0043,fine,5)
  # Closed return from the body into the side cheek. Continue the lower
  # airframe contour into the wedge instead of leaving a flat tab below it.
  def aft_join(a):
   q=shoulder(a)
   body_a=14.844
   xb=belly_bevel(body_a)
   xe=chine(body_a)
   def side_mark(x,z):return V((x*sign,a,z))
   z0=bottom(xb,body_a)
   z1=upper(xe,body_a)
   start=[side_mark(x,bottom(x,body_a)) for x in (1.545,1.684,xb)]
   start.extend([side_mark(mix(xb,xe,t)+.035*sin(pi*t),mix(z0,z1-.109,t)) for t in (.337,.732,.921,1.)])
   start.extend([side_mark(xe,z1),side_mark(1.913,upper(1.913,body_a)),side_mark(1.751,upper(1.751,body_a)),side_mark(1.548,upper(1.548,body_a))])
   end=[q[6]+V((-.019*sign,0,.012)),q[7],q[7].lerp(q[8],.54),q[8],q[9],q[9].lerp(q[0],.61),q[0],q[1],q[2],q[3],q[4]+V((-.018*sign,0,-.013))]
   out=[]
   for k,(p0,p1) in enumerate(zip(start,end)):
    t=smooth((a-14.824)/(1.397 if k<4 else 1.247))
    p=p0.lerp(p1,t)
    if k<4:p.z-=.015*sin(pi*t)
    if k>=7:p.z+=.012*sin(pi*t)
    out.append(p)
   return out
  rows=[aft_join(a) for a in (14.827,14.849,14.945,15.071,15.207,15.395,15.619,15.822,16.016,16.11,16.205,16.239)]
  grid(rows,lambda i,j:under if j<3 else side if j<6 else rim if j==6 else skin,sign>0,False)
aft_fairings()
def build_core(u,tag):
 h=aft_0
 use('F22A','Duct'+tag,engine_cat)
 # Round rear flameholder gives way to four planar liners. All vanes are actual plates.
 def loop(a,b,c,e=1,n=64):
  pts=[]
  for j in range(n):
   an=tau*j/n
   cx=cos(an);sz=sin(an)
   pts.append(V((u+b*copysign(abs(cx)**e,cx),a,h+c*copysign(abs(sz)**e,sz))))
  return pts
 grid([loop(*q) for q in [(14.914,.533,.523,1.),(15.201,.562,.523,.968),(15.576,.603,.47,.737),(15.843,.618,.391,.419),(16.059,.631,.35,.234),(16.257,.63,.338,.153)]],lambda i,j:(throat if i<2 else (spacer if i<4 else ceram)),False,True,True)
 for a,b,c,e in [(15.396,.583,.493,.825),(15.857,.619,.387,.4),(16.151,.628,.344,.197)]:
  wire(loop(a,b*.991,c*.994,e),.0072,iron if a>=15.83 else spacer,5,True)
 plate(loop(14.954,.542,.535),(0,-.064,0),throat)
 for i,(r,m) in enumerate([(.162,burnhub),(.23,spacer),(.337,ember),(.438,spacer),(.484,iron),(.505,gutter)]):
  wire(loop(14.982+.019*i,r,r),.009 if i in [2,3,4] else .013,m,6,True)
 for j in range(18):
  an=tau*(j+.5)/18.
  def ring0(radius,a,rot=0):
   return V((u+radius*cos(an+rot),a,h+radius*sin(an+rot)))
  # Broad straight radial ribs and the dark blades behind them.
  plate([ring0(.214,15.123,-.071),ring0(.477,15.123,-.034),ring0(.477,15.123,.034),ring0(.214,15.123,.071)],(0,-.088,0),flame_frame,ceram)
  plate([ring0(.254,15.031,.089),ring0(.462,15.031,.171),ring0(.462,15.031,.228),ring0(.254,15.031,.18)],(0,-.031,0),spacer)
  pipe(ring0(.454,15.12),ring0(.454,15.133),.008,iron,6)
 lathe((u,15.034,h),(0,1,0),[(0,.256),(.061,.252),(.072,.237),(.198,.221),(.243,.214),(.267,.18)],burnhub,48)
 for i,(a,r) in enumerate([(15.102,.246),(15.221,.226),(15.254,.218)]):
  wire(loop(a,r,r),.0087,spacer if i==0 else gutter,6,True)
 for j in range(12):
  theta=tau*j/12
  pos=V((u+.178*cos(theta),15.281,h+.178*sin(theta)))
  pipe(pos,pos+V((0,.005,0)),.0087,spacer,7)
 # Fixed inner sidewall halves show the fine horizontal joint at centre height.
 for e in [-1,1]:
  for f in [-1,1]:
   def wall(t,q,offset=0.):
    x=.591+.044*q+.025*t+offset
    a=15.639+t*(.959-.195*q)
    return V((u+e*x,a,h+f*(.366*q+.004)))
   t0=[0.,.16,.412,.63,.747,.815,.946,1.]
   q0=[0.,.04,.851,1.]
   def wallmat(i,j):return gutter if j==0 else (ceram if i<4 else iron if i==4 else nozzle_cast if i==5 else thermal)
   grid([[wall(t,q) for q in q0] for t in t0],wallmat,e*f<0,False)
   grid([[wall(t,q,.04) for q in q0] for t in t0],slate,e*f>0,False)
   grid([[wall(1.,q,d) for d in (0,.04)] for q in q0],iron,e*f>0,False)
   wire([wall(t,.015,-.003) for t in t0],.006,gutter,5)
   wire([wall(.978,q,-.003) for q in q0],.0065,iron,5)
   # Hard graphite seals extend to the aft lips of both fixed cheeks.
   for dt,m in [(0.,gutter),(.027,thermal),(.051,iron)]:
    wire([(u+e*.657,16.415+dt,h+f*.353),(u+e*.638,16.639+dt,h)],.012,m,6)
# The grey edge of the airframe has two full depth teeth per nacelle. The
# front skin, shadowed seal and interlocking darker shoe have different heights.
sleeve=material('63 | Graphite cuff','514d4c',.61,.451,'Titanium','heat0')
socket=material('64 | Retaining strip','736963',.63,.439)
claw=material('65 | Vector fairing','716e6b',.6,.431,'Titanium','heat1')
claw_high=material('66 | Ridge facets','79736e',.579,.405,'Titanium','heat1')
claw_side=material('67 | Edge facets','686463',.621,.461,'Titanium','heat1')
claw_tip=material('68 | Tip insert','938a7d',.611,.428,'Titanium','heat3')
hot_lip=material('69 | Ramp rim','aea598',.557,.42)
joint_seal=material('70 | Compression seal','1a191c',.36,.644)
def dihedral(v):
 return knots(abs(v),[(0.,1.),(.116,.995),(.258,.956),(.47,.85),(.61,.722),(.72,.586),(.84,.389),(.934,.163),(1.,0.)])[0]
def transition(u,tag,f):
 h=aft_0
 use('F22A','Shroud'+tag,engine_cat)
 a0=14.828
 def ramp(v,a,lift=0.):
  x=u+v*.659
  low=knots(a,[(a0,.221),(15.068,.281),(15.415,.342),(15.82,.359),(16.165,.378),(16.256,.374)])[0]
  peak=knots(a,[(a0,.635),(15.163,.641),(15.514,.634),(15.927,.615),(16.146,.593),(16.256,.582)])[0]
  if f<0:
   low+=.117*(1.-smooth((a-15.27)/.691))
   peak-=.014
  zz=mix(upper(x,a0) if f>0 else bottom(x,a0),h+f*mix(low,peak,dihedral(v)),smooth((a-a0)/.795))
  return V((x,a,zz+f*lift))
 # Full pitch teeth, a narrow bevel and a countersunk hairline where they meet.
 def teeth(v):
  return 15.449-.322*(1.-abs(2.*abs(v)-1.))
 vs=sorted(set([0.]+[sign*k for sign in (-1,1) for k in (.115,.247,.333,.428,.486,.5,.514,.592,.689,.75,.843,.921,.975,1.)]))
 def stages(v):
  k=teeth(v)
  y=16.241-.016*abs(v)
  return [(a0,-.012),(a0+.022,.0037),(mix(a0,k,.441),.005),(mix(a0,k,.772),.013),
          (k-.055,.019),(k-.014,.021),(k-.003,.016),(k+.002,-.012),
          (k+.008,-.019),(k+.022,-.019),(k+.025,-.006),(k+.034,-.002),
          (k+.062,0.),(k+.095,0.),(mix(k,y,.432),.003),(mix(k,y,.587),.002),
          (15.981-.023*(abs(v)),.002),(16.019-.023*abs(v),.004),
          (16.029-.023*abs(v),.006),(16.048-.023*abs(v),.001),
          (16.132-.02*abs(v),.005),(y-.054,.005),(y-.029,.002),
          (y-.02,-.016),(y-.012,-.024),(y,-.023)]
 def colors(i,j):
  edge=abs(vs[j]+vs[j+1])*.5
  if i<=4:return skin if f>0 else under
  if i==5:return alm if f>0 else side
  if i==6:return slate
  if i<=9:return joint_seal
  if i==10:return iron
  if i==11:return socket
  if i==12:return nozzle_edge
  if i<16:return sleeve
  if i==16:return socket
  if i==17:return nozzle_heat
  if i==18:return iron
  if i<22:return socket if edge<.72 else nozzle_edge
  if i==22:return iron
  return joint_seal
 def arm0(v,i):return ramp(v,*stages(v)[i])
 # Smooth only continuous spans between the lips, recessed sill and hinge.
 for i0,i1 in [(0,5),(5,6),(6,7),(7,10),(10,11),(11,13),(13,16),(16,18),(18,19),(19,22),(22,25)]:
  grid([[arm0(v,i) for v in vs] for i in range(i0,i1+1)],lambda i,j:colors(i+i0,j),f<0,i1-i0>1)
 for v in [-1.,1.]:
  grid([[ramp(v,a,z),V((u+v*.659,a,h))] for a,z in stages(v)],slate,f*v<0,False)
 # Two keyed side rails on each thermal shield and a staggered band of fasteners.
 for v in [-.969,-.841,.841,.969]:
  wire([arm0(v,i)+V((0,0,.002*f)) for i in range(11,22)],.0038,gutter,5)
 for v in (-.914,-.753,-.614,-.331,-.12,.12,.331,.614,.753,.914):
  for a in [teeth(v)+.074,16.105-.02*abs(v)]:
   p=ramp(v,a,.006)
   pipe(p,p+V((0,0,f*.004)),.0109,iron,8)
   pipe(p+V((0,0,f*.004)),p+V((0,0,f*.0055)),.0053,thermal,6)
 for x0 in [-.841,-.261,.261,.841]:
  q=arm0(x0,22)
  wire([q+V((x*.009,a,.001*f)) for x,a in [(-2,-.054),(2,-.054),(2,.014),(-2,.014),(-2,-.054)]],.004,gutter,5)
 grid([[arm0(v,-1),V((u+v*.65,16.235,h+f*.315))] for v in vs],gutter,f>0,False)
 pipe((u-.634,16.257,h+f*.363),(u+.634,16.257,h+f*.363),.046,gutter,14)
 for a,b in [(-.64,-.566),(.567,.638)]:
  pipe((u+a,16.257,h+f*.363),(u+b,16.257,h+f*.363),.0495,titan,12)

def ramp_flap(u,tag,f):
 # A convex, ridged outside over a flat replaceable hot face. The two surfaces
 # intentionally have different section curves but form one solid moving shell.
 h=aft_0
 pivot=V((u,aft_hinge,h+f*.366))
 joint('Nozzle'+('Top' if f==1 else 'Base')+tag,pivot,cat=engine_cat)
 def shield(v,t,face=1.,extra=0.):
  edge=abs(v)
  length=1.017-.456*edge
  y=length*t
  a=aft_hinge-.008+y
  width=.639+.011*smooth(t*.94)-.004*t
  inner=-.0325-.0285*y+.0063*sin(pi*t)-.0035*edge**2
  # Faceted vault, high at the knuckle, tapering toward the central point.
  # The long bevel on each face turns down to a low, sharp V-shaped tip.
  crown=knots(t,[(0.,.208),(.056,.221),(.222,.245),(.398,.241),(.589,.192),(.74,.126),(.853,.064),(.921,.027),(.984,.004),(1.,0.)])[0]
  outline=mix(dihedral(v),max(0.,1.-edge*1.094),smooth((t-.243)/.539))
  shoulder=(.046+.015*(1-edge))*(1.-smooth((t-.573)/.402))
  accent=.021*(1.-min(abs(v)*3.1,1.))*sin(pi*t)
  outer=inner+.034+crown*outline+shoulder+accent
  return V((u+width*v,a,h+f*(.366+(outer if face>0 else inner)+extra)))
 cols=sorted(set([0.]+[s*v for s in [-1,1] for v in (.109,.26,.406,.519,.61,.72,.84,.928,.956,.978,1.)]))
 ts=[0.,.029,.06,.096,.222,.398,.589,.74,.853,.921,.947,.962,.984,1.]
 def coloring(front,i,j):
  x=abs(cols[j]+cols[j+1])*.5
  if x>.978 or i==12:return nozzle_edge
  if x>.956 or i==10:return hot_lip if i!=10 else iron
  if i==11:return thermal
  if front<0:
   if i in [0,1]:return socket
   return nozzle_cast2
  if i==0:return joint_seal
  if i==1:return iron
  if i==2:return nozzle_edge
  if i>=8:return claw_tip
  if x>.84:return nozzle_edge
  if x>.61:return claw_side
  if i>=6 or (x<.11 and i>=4):return claw_high
  return claw
 for front in (1,-1):
  # Separate normals at the crest, the two cheeks and the V-shaped terminal bevel.
  cs=[0,cols.index(-.84),cols.index(-.61),cols.index(.0),cols.index(.61),cols.index(.84),len(cols)-1]
  if front<0:cs=[0,len(cols)-1]
  for i0,i1 in ([(0,2),(2,8),(8,10),(10,13)] if front>0 else [(0,13)]):
   for j0,j1 in zip(cs,cs[1:]):
    grid([[shield(v,t,front) for v in cols[j0:j1+1]] for t in ts[i0:i1+1]],lambda i,j:coloring(front,i+i0,j+j0),front*f<0,True)
  wire([shield(v,.952,front,.0018*front) for v in cols],.003,nozzle_edge,5)
  for x in (-.966,.966):
   wire([shield(x,t,front,.0013*front) for t in ts],.003,iron,5)
  if front<0:
   for j in range(1,20):
    x=-.917+j*.0914
    grid([[shield(v,t,-1.,-.0009) for v in (x-.0081,x+.0081)] for t in [.106,.593,.916]],nozzle_cast,f>0,False)
  else:
   for x in (-.909,.909):
    for a in [.138,.837]:
     p=shield(x,a,1.,.002)
     pipe(p,p+V((0,0,.005*f)),.0098,nozzle_edge,7)
 for end in (0.,1.):
  grid([[shield(v,end,d) for d in (1.,-1.)] for v in cols],thermal if end>0 else gutter,(end>.5)==(f>0),False)
 for v in (-1.,1.):
  grid([[shield(v,t,face) for face in (-1.,1.)] for t in ts],nozzle_edge,v*f>0,False)
for s,tag in [(-1,'L'),(1,'R')]:
 u=s*aft_x
 build_core(u,tag)
 for f in (1,-1):
  transition(u,tag,f)
  ramp_flap(u,tag,f)
 joint("Exhaust"+tag,(u,16.522,aft_0),cat=engine_cat)
