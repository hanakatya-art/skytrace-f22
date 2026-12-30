# Individual nacelles carrying an angular inlet lip, a dark ramp and split gear access.
naccat="02   /   Intakes"
lip=[(.899,7.863,-.033),(1.046,7.875,.012),(1.638,7.94,.046),(2.221,7.984,.054),(2.379,8.041,-.018),(2.417,8.18,-.16),(2.306,8.565,-.548),(2.119,8.926,-.925),(2.017,8.989,-1.026),(1.792,9.014,-1.068),(1.309,9.021,-1.096),(.921,8.997,-1.106),(.794,8.922,-1.054),(.708,8.824,-.916),(.734,8.437,-.529),(.817,8.026,-.168)]
angles=[-55,-35,0,34,56,73,93,115,130,149,182,211,228,240,267,289]
outer=[(.754,.021),(.986,.118),(1.553,.174),(2.324,.102),(2.442,.004),(2.489,-.22),(2.405,-.518),(2.283,-.82),(2.158,-.977),(1.973,-1.044),(1.5,-1.058),(1.013,-1.035),(.816,-.959),(.715,-.809),(.697,-.488),(.711,-.188)]
def nac(s,a,j):
 x0,a0,z0=lip[j]
 x1,z1=outer[j]
 x2=1.45+.70*sin(radians(angles[j]))
 z2=-.142+.683*cos(radians(angles[j]))
 t=smooth((a-9.5)/5.25)
 x=mix(x1,x2,t);z=mix(z1,z2,t)
 if a<9.64:
  u=sat((a-a0)/(9.64-a0))
  x=mix(x0,x1,u);z=mix(z0,z1,u)
 return V((s*x,a,z))
def nacpt(s,a,k):
 j=int(k);return nac(s,a,j%16).lerp(nac(s,a,(j+1)%16),k-j)
def nac_rows(s,a0,a1,fr,to,offs=.0):
 return [[nacpt(s,a,k)+V((s*offs*.55,0,-offs)) for k in between(fr,to,3+int(2.5*abs(to-fr)))] for a in samp(a0,a1,.114)]
def flapliner(s,x,a,h=.0):
 return V((s*x,a,upper(x,a)-.097+h))
for s,tag in both:
 use(family,'Inlet_'+tag,naccat)
 mouth=[S(s,p) for p in lip]
 axis=V((s*1.542,8.474,-.547))
 rings=[]
 for k,dist in [(1.,0.),(.971,-.009),(.938,-.003),(.906,.032),(.891,.132),(.86,.562),(.809,1.11),(.652,1.755)]:
  rows=[]
  for p in mouth:
   pt=axis+(p-axis)*k;pt.y=p.y+dist
   rows.append(pt)
  rings.append(rows)
 grid(rings,lambda i,j:[lead,steel,chisel,titan,iron,satin,nearblk][i],s>0,False,True)
 poly(rings[-1],nearblk,s<0)
 wire(mouth,.0095,chisel,6,True)
 for j in range(16):
  wire([rings[k][j] for k in [3,4,5,6,7]],.007,mark,4)
 # A deeply recessed ramp catches the sky at oblique angles.
 for b in [0,1]:
  p=[(.904,8.134+b*.421,-.057-b*.249),(2.235,8.292+b*.421,-.031-b*.249),(2.201,8.72+b*.421,-.286-b*.248),(.863,8.64+b*.421,-.289-b*.248)]
  plate([S(s,v) for v in p],(0,0,.022),satin)
  wire([S(s,p[2]),S(s,p[3])],.012,steel,6)
  for i in range(8):
   wire([S(s,blend(p[0],p[1],(i+.5)/8)),S(s,blend(p[3],p[2],(i+.5)/8))],.006,iron,4)
 # Outward flare passes into a nearly circular engine tunnel.
 grid([[nac(s,mix(p[1],9.661,q),j) for j,p in enumerate(lip)] for q in between(0,1,14)],lambda i,j:lead if i==0 else pearl if j<8 else lowgrey,s<0,True,True)
 for a0,a1 in [(9.661,10.399),(10.399,12.592),(12.592,14.95)]:
  for fr,to in [(0,4),(4,5),(5,9),(9,16)]:
   if fr==5 and a0==10.399:continue
   rows=nac_rows(s,a0,a1,fr,to)
   grid(rows,pearl if fr<5 else lowgrey,s<0,True)
 for a in [9.36,9.52,10.386,12.604,13.173,14.256]:
  wire([nacpt(s,a,k) for k in between(4.3,13.7,31)],.0057,fine)
 for k in [5.064,7.926,10.188,11.928,12.534]:
  if k<9:continue
  wire([nacpt(s,a,k) for a in samp(9.56,14.917,.141)],.0048,fine)
 for i in range(8):
  a=9.632+.071*i
  wire([nacpt(s,a,k)+V((s*.002,0,-.003)) for k in between(8.796,11.256,9)],.012,mark,5)
  wire([nacpt(s,a+.019,k)+V((s*.006,0,-.004)) for k in between(8.791,11.261,9)],.009,steel,5)
 # Shoulder underside and rail fairing.
 use(family,"Nacelle_"+tag,naccat)
 for a0,a1 in [(7.542,8.414),(8.414,9.682),(9.682,12.56),(12.56,14.73)]:
  rows=[]
  for a in samp(a0,a1,.096,[8.12,10.16,11.64,13.56,14.135]):
   x=edge(a)
   inner=min(x-.003,2.131)
   p=toppt(s*x,a)
   rows.append([V((s*inner,a,min(p.z-.037,.006))),p+V((-s*.081,0,-.062)),p+V((-s*.009,0,-.019)),p])
  grid(rows,lambda i,j:pearl if j<1 else chisel,s>0,False)
 # Close the underside above the inlet. Its upper lip sits flush with this panel.
 pts=[(1.188,7.529,.077),(2.694,8.412,.092),(2.438,8.345,-.101),(2.389,8.042,-.026),(1.629,7.94,.041),(.917,7.864,-.023)]
 plate([S(s,p) for p in pts],(0.,0.,.029),pearl)
 # Pivoting shoulder strake. The taper follows the forward chine.
 joint('Levcon'+tag,(s*1.86,7.889,.107),cat=naccat)
 def lev(t,u,ff=1,more=0):
  a0,x0=knots(t,[(0.,6.056,.978),(.91,7.792,2.548),(1.,8.371,2.683)])
  a1,x1=mix(7.531,8.407,t),mix(1.191,2.681,t)
  x=mix(x0,x1,u);a=mix(a0,a1,u)
  h=mix(mix(.019,.064,t),.102-.012*t,u)+.018*sin(u*pi)
  return V((x*s,a,h+ff*(.012+.058*(1.-t)*sin(u*pi)**.475+more)))
 for ff in [-1,1]:
  for q0,q1,m in [(0,.137,lead),(.137,.989,skin if ff>0 else pearl),(.989,1.,stone)]:
   grid([[lev(t,u,ff) for u in samp(q0,q1,.055)] for t in samp(0,1,.049,[.91])],m,s*ff>0)
  for t in [.288,.616,.911]:
   wire([lev(t,q,ff,.002) for q in between(0,1,11)],.005,fine)
  for q in [.137,.991]:
   wire([lev(t,q,ff,.003) for t in between(0,1,22)],.009 if q>.9 else .004,seam if q>.9 else fine)
 for q in [0,1]:
  grid([[lev(t,q,f) for f in [-1,1]] for t in samp(0,1,.043,[.91])],lead if q==0 else steel,(q==0)==(s>0))
 for t in [0,1]:
  grid([[lev(t,u,f) for f in [-1,1]] for u in between(0,1,20)],iron,(t==1)==(s>0))
