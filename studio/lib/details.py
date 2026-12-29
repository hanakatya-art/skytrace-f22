# Flush panels and saw-tooth edge treatments. All marks are our own UV artwork.
use('F22A','Overlays','10   /   Surface details')
def path(s,p,m=fine,w=.005,h=.004,fn=upperp):
 pts=[]
 for (x,a),(xx,b) in zip(p,p[1:]):
  for k in between(0,1,max(3,int(2.+math.hypot(x-xx,a-b)/.044)))[:-1]:
   pts.append(fn(s*mix(x,xx,k),mix(a,b,k),h))
 pts.append(fn(s*p[-1][0],p[-1][1],h))
 wire(pts,w,m,5)
def plaque(s,x,a,w,d,cham,mat,fn=upperp):
 pp=[(x-w/2+cham,a-d/2),(x+w/2-cham,a-d/2),(x+w/2,a-d/2+cham),(x+w/2,a+d/2-cham),(x+w/2-cham,a+d/2),(x-w/2+cham,a+d/2),(x-w/2,a+d/2-cham),(x-w/2,a-d/2+cham)]
 path(s,pp+[pp[0]],mat,.005,.003,fn)
# dorsal service access with an engraved oval and forward guide marks
for x,a,w,l in [(0.,7.951,.376,.721),(0.,11.625,.436,.458)]:
 plaque(1,x,a,w,l,.092,seam)
 path(1,[(x+.112*cos(q),a+.152*sin(q)) for q in between(0,tau,23)],mark,.006)
 for k in range(6):
  q=tau*k/6
  p=upperp(x+.089*cos(q),a+.126*sin(q),.007)
  pipe(p,p+V((0,0,.003)),.011,titan,5)
for s,tag in [(-1,'L'),(1,'R')]:
 label('Inspection'+tag)
 # face of the forward equipment compartment
 path(s,[(.44,2.36),(.484,2.738),(.678,3.221),(.752,3.867),(.766,4.295),(.811,4.513),(.863,4.684)],fine)
 path(s,[(.011,2.423),(.087,2.501),(.235,2.553),(.302,2.671),(.475,2.749),(.668,2.966),(.743,3.038),(.781,3.349)],fine,.004)
 path(s,[(.684,3.56),(.72,3.759),(.694,4.016),(.638,4.023),(.647,3.765),(.684,3.56)],mark)
 for a in [2.592,3.058,3.82,4.341]:
  b=pf(a)[0]
  pp=[(.401,a),(.556,a),(.635,a-.124),(b-.031,a-.124)]
  path(s,pp,fine,.005,.004,lowp)
 path(s,[(.03,2.36),(.112,2.534),(.334,2.731),(.386,3.439),(.336,3.942),(.452,4.134),(.455,4.86),(.38,4.983),(.395,5.75),(.329,5.816),(.323,6.01)],fine,.005,.004,lowp)
 path(s,[(.014,3.638),(.155,3.638),(.216,3.728),(.332,3.728),(.451,3.938),(.504,4.528),(.443,4.682)],fine,.005,.004,lowp)
 # prominent formation strips and arrow on each side, tangent to the curved skin
 def conform(x,a,w,l,i,ofs=.012):
  origin=upperp(s*x,a,ofs)
  X=V((0,-s*l,-s*(upper(x,a+l/2)-upper(x,a-l/2))))
  Y=upperp(s*(x-w/2),a)-upperp(s*(x+w/2),a)
  stencil(origin,X,Y,i,False)
 conform(.738,4.275,.037,.451,7)
 conform(.708,4.732,.04,.42,3,.016)
 for a in [3.235,4.598,5.136]:
  p=upperp(s*(.715 if a<4 else .78),a,.003)
  ball(p,(.022,.023,.022),titan,9,5)
 for x,a,k,l in [(.75,3.293,.035,.212),(.889,4.942,.04,.28)]:
  for y in range(2):
   i=y*.004
   grid([[upperp(s*v,aa,.013+y*.006) for v in [x-k/2+i,x+k/2-i]] for aa in between(a-l+i,a+l-i,12)],phos if y else mark,s<0)
 # port gun fairing / starboard systems access
 pts=[(.931,5.67),(1.055,5.78),(1.264,6.284),(1.302,6.669),(1.243,6.747),(1.054,6.625),(.904,6.03),(.931,5.67)]
 path(s,pts,mark,.005)
 if s==-1:
  ps=[(.968,5.722),(1.051,5.793),(1.152,6.048),(1.134,6.188),(1.046,6.08),(.974,5.86)]
  poly([upperp(-x,a,.033) for x,a in ps],iron,rev=True)
  path(s,ps+[ps[0]],alm,.009,.036)
  for j in range(3):
   path(s,[(1.083+j*.024,6.186+j*.047),(1.151+j*.012,6.209+j*.047)],seam,.011,.025)
 for x,a,w,l in [(1.047,6.888,.302,.194),(.903,7.642,.42,.307),(1.794,8.623,.23,.347),(1.161,9.371,.552,.346),(1.796,10.624,.302,.62),(1.45,11.874,.361,.357),(.382,12.982,.327,.453)]:
  plaque(s,x,a,w,l,min(w,l)*.288,fine)
 # beveled underside service doors, actuators and fasteners
 for x,a,w,l in [(.967,6.943,.204,.321),(1.256,7.363,.179,.398),(1.28,8.211,.157,.344),(1.328,9.261,.269,.526),(1.188,10.277,.362,.743),(.548,11.87,.472,.925),(.221,13.215,.291,.281),(1.11,13.77,.435,.504)]:
  plaque(s,x,a,w,l,min(w,l)*.287,mark,lowp)
  for i in [-1,1]:
   p=lowp(s*x,a+l*.416*i,.006)
   pipe(p,p+V((0,0,-.002)),.009,steel,5)
 for y in [6.48,6.934,8.67,9.983,10.813]:
  xx=belly_bevel(y)
  path(s,[(.824,y),(1.,y),(1.071,y+.078),(xx-.08,y+.078),(xx,y)],fine,.005,.004,lowp)
 for a in [11.149,12.72,13.573,14.059,14.472]:
  path(s,[(0.,a),(.35,a),(.544,a+.147),(.695,a+.147),(.837,a)]+([(1.683,a)] if a>=13.122 else []),fine,.005,.004,lowp)
 path(s,[(.258,10.946),(.37,11.29),(.37,12.329),(.47,12.443),(.47,12.837),(.31,13.111),(.32,13.851),(.561,14.08),(.561,14.718),(.674,14.806)],seam,.006,.005,lowp)
 for x in [.96,1.241]:
  for j in range(7):
   a=12.997+j*.074
   path(s,[(x-.093,a),(x+.075,a+.013)],mark,.015,.004,lowp)
 # short conformal antenna bumps, fasteners, position lights
 for x,a in [(.395,3.226),(.555,6.166),(1.015,8.472),(.759,12.504)]:
  p=lowp(s*x,a,.002)
  ball(p,(.047,.096,.023),alm,11,6)
 for k in [0,1]:
  x=1.771-k*.166;a=13.93+k*.187
  p=upperp(s*x,a,.0)
  ball(p,(.043,.085,.024),slate,11,6)
  ball(p+V((0,0,.012)),(.039,.048,.019),ledW if k==0 else phos,9,6)
 # gear service diamonds
 for x,a in [(1.073,10.67),(.477,6.178)]:
  path(s,[(x-.061,a),(x,a-.084),(x+.061,a),(x,a+.084),(x-.061,a)],fine,.007,.004,lowp)
 # wing root fasteners
 for i in range(22):
  a=7.276+i*.164;x=1.673+.131*sin(i*.1)
  p=upperp(x*s,a,.005)
  pipe(p,p+V((0,0,.003)),.009,iron,5)
 # doubler at fin and pivot
 patch=[]
 for a in samples(12.824,15.719,.112):
  r=sin((a-12.824)/(15.719-12.824)*pi)**.41
  patch.append([(s*(1.741+u*r*.246),a,.046+.222*(1.-u*u)*r) for u in between(-1,1,11)])
 grid(patch,skin,s<0)
 # INS warning lights and stud row across the canopy
 wire([canopy_point(a,s,.021) for a in samples(3.396,5.719,.131)],.006,iron)
 for a in between(3.02,5.518,14):
  p=canopy_point(a,s*1.)
  pipe(p,p+V((s*.039,0,.026)),.009,steel,6)
label('Service')
# underside low observable light covers
for a in [3.224,11.303,13.897]:
 p=lowp(.0,a)
 ball(p,(.072,.118,.027),slate,14,6)
 ball(p+V((0,0,-.023)),(.047,.077,.018),ledR if a==11.303 else smoke,12,6)
p=upperp(0.,6.687)
ball(p,(.078,.141,.042),slate)
ball(p+V((0,0,.029)),(.041,.083,.037),ledR)
# small intake vanes / artificial horizon access
for s in [-1,1]:
 for j in range(5):
  p1=V((s*(.991+j*.137),5.709+j*.081,-.112));p2=V((s*(.74+j*.137),6.53,-.758))
  pipe(p1,p2,.0154,iron,5)
