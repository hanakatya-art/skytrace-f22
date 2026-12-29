# geometry uses fuselage stations, metres aft of the apex
profile=[
 (0.,.012,-.232,-.247,-.259),(.25,.235,-.09,-.223,-.402),(.64,.424,.027,-.18,-.499),(1.18,.573,.134,-.139,-.59),(1.9,.709,.224,-.101,-.673),(2.6,.787,.344,-.074,-.737),(3.35,.852,.533,-.04,-.789),(4.2,.895,.68,-.008,-.854),(4.72,.921,.792,.017,-.866),
 (5.46,.974,.936,.055,-.89),(6.16,1.065,.905,.069,-.91),(6.87,1.233,.844,.091,-.932),(8.02,1.453,.751,.096,-.948),(9.76,1.57,.687,.088,-.943),(11.78,1.61,.613,.044,-.924),(13.1,1.69,.549,.012,-.87),(14.2,1.72,.426,-.034,-.748),(15.1,1.74,.274,-.067,-.601),(15.84,1.71,.139,-.1,-.437),(16.45,1.63,.052,-.117,-.298),(16.85,1.59,-.016,-.113,-.212)]
def pf(a):return herm(a,profile)
def chine(a):
 return knots(a,[(4.7,.92),(5.66,1.91),(8.51,2.208),(9.45,2.35),(11.36,2.21),(13.52,2.06),(14.74,2.01),(15.44,1.87),(16.62,1.66),(17.34,1.40)])[0]
can_frame=[(2.47,.02,.307,.325),(2.6,.159,.319,.426),(2.83,.382,.35,.61),(3.17,.493,.402,.799),(3.62,.553,.465,1.033),(4.23,.581,.564,1.267),(4.65,.578,.627,1.321),(5.08,.563,.71,1.276),(5.47,.512,.782,1.156),(5.8,.338,.85,1.045),(6.02,.114,.887,.971),(6.12,.024,.9,.916)]
def can(a):return herm(a,can_frame)
def gap(a):
 if a<2.47 or a>6.12:return 0.
 return can(a)[0]
def upper(x,a):
 x=abs(x);b,h,c,d=pf(a);r=x/b
 if 2.47<=a<=6.12:
  k,l,_=can(a)
  t=sat((x-k)/(b-k))
  base=mix(l,c,t**1.03)+.013*sin(pi*t)
 else:
  base=mix(h,c,sat(r)**1.73)
  if a>6.12:
   v=sat((a-6.12)/1.116)
   base=mix(mix(h,c,sat(r)**1.05),base,v)
 if a<=4.7:return base
 wide=chine(a)
 top=mix(h,c+.014,sat(x/wide)**1.5)
 peak=exp(-((x-.959)/.545)**2)
 top+=peak*(.167+.127*smooth((a-10.)/3.))-smooth((a-10.)/4.)*.256*exp(-(x/.495)**2)
 top-=.031*smooth((a-13.5)/1.75)
 ds=smooth((a-5.14)/2.65)
 base=mix(base,c+.021*(1.-smooth((x-b)/(max(0.,wide-b)+.015))),smooth((x-b+.09)/.125))
 return mix(base,top,ds)
def bottom(x,a):
 x=abs(x);b,h,c,d=pf(a)
 w=smooth((a-3.6)/2.87)
 front=mix(d,c,sat(x/b)**2.66)
 d=mix(d,-.955,smooth((a-5.5)/.86)*(1.-smooth((a-10.71)/.8)))
 if a<6.35:return mix(front,d+.028*x*x,smooth((a-5.06)/1.29))
 return d+.018*max(0,x-.84)+.034*(x-.91)**2*smooth((a-11.)/2.4)+.118*smooth((a-12.)/2.7)*exp(-(x/.38)**2)
def belly_bevel(a):
 return knots(a,[(5.4,1.23),(6.3,1.37),(7.9,1.5),(10.4,1.568),(11.1,1.678),(12.78,1.699),(14.0,1.71),(15.21,1.79),(16.4,1.61)])[0]
def upperp(x,a,r=0):return V((x,a,upper(x,a)+r))
def lowp(x,a,r=0):return V((x,a,bottom(x,a)-r))
def sidept(s,p):return V((s*p[0],p[1],p[2]))
def samples(lo,hi,step=.104,ex=()):
 v=between(lo,hi,2+int((hi-lo)/step))
 return sorted(set([round(q,6) for q in [lo,hi,*v,*ex] if lo<=q<=hi]))
for s,tag in [(-1,'L'),(1,'R')]:
 use('F22A','Forward_'+tag)
 for lo,hi,m in [(0.,2.29,radome),(2.29,4.7,skin),(4.7,6.12,skin),(6.12,14.85,skin)]:
  rows=[]
  for a in samples(lo,hi,.078,[2.47,2.52,2.6,2.83,5.66,5.8,6.02,6.11,6.17,8.51,10.62,12.5]):
   half=pf(a)[0] if a<4.7 else chine(a)
   rows.append([upperp(s*x,a) for x in between(gap(a),half,24)])
  grid(rows,m,s<0)
 # radome, lower nose, and recessed nose wheel well
 for lo,hi,mat in [(0.,2.29,radome),(2.29,4.04,under),(4.04,6.02,under),(6.02,6.35,under)]:
  rows=[]
  for a in samples(lo,hi,.068):
   b=pf(a)[0]
   rows.append([lowp(s*x,a) for x in between(.224 if lo==4.04 else 0.,b,19)])
  grid(rows,mat,s>0)
 for lo,hi in [(0.,2.29),(2.29,4.7)]:
  rows=[]
  for a in samples(lo,hi,.045):
   b=pf(a)[0]
   rows.append([lowp(s*b,a),upperp(s*b,a)])
  grid(rows,radome if lo==0 else rim,s>0)
 label('Chines_'+tag)
 for lo,hi in [(4.7,5.66),(5.66,6.35),(6.35,8.7),(8.7,14.85)]:
  rows=[]
  for a in samples(lo,hi,.064):
   x=chine(a);h=upper(x,a)
   drop=.049+.06*smooth((a-4.7)/1.08)
   rows.append([V((s*(x-.085),a,upper(x-.085,a)+.004)),V((s*x,a,h+.003)),V((s*(x+.009),a,h-.018)),V((s*x,a,h-drop))])
  grid(rows,rim,s<0,sm=False)
 # Lower longitudinal strips. Openings are holes in the mesh.
 label('Lower_'+tag)
 for lo,hi,inner,outer in [(6.35,10.91,0.,.058),(6.35,10.91,.824,None),(10.91,11.13,0.,None),(11.13,12.86,0.,.905),(11.13,12.86,1.625,None),(12.86,14.85,0.,None)]:
  rows=[]
  for a in samples(lo,hi,.09):
   cap=belly_bevel(a) if outer==None else outer
   rows.append([lowp(s*x,a) for x in between(inner,cap,12)])
  grid(rows,under,s>0)
 def fside(a,u):
  x=chine(a);h=upper(x,a)-.109
  xb=belly_bevel(a)
  z=bottom(xb,a)
  u0=knots(u,[(0.,0.),(.15,.17),(.26,.278),(.81,.81),(.96,.925),(1.,1.)])[0]
  return V((s*(mix(x,xb,u0)+.035*sin(pi*u)),a,mix(h,z,u)))
 for lo,hi in [(6.35,6.73),(6.73,10.34),(10.34,11.14),(11.14,13.),(13.,14.85)]:
  rows=[]
  for a in samples(lo,hi,.072):
   rows.append([fside(a,u) for u in (0,.15,.26,.81,.96,1.)])
  for j in range(5):
   if j==2 and lo==6.73:continue
   grid([row[j:j+2] for row in rows],(alm if j in (0,4) else side),s<0)
 # Sculpted slanted intakes with a lip, a shadow transition and a solid inside.
 label('Inlet_'+tag)
 outer=[(.973,5.002,.025),(1.777,5.65,-.002),(1.88,5.776,-.056),(1.496,6.182,-.664),(1.363,6.235,-.793),(1.29,6.243,-.819),(.65,6.22,-.856),(.548,6.065,-.742),(.86,5.279,-.118)]
 # order from upper inboard, around bottom to inboard
 rimpts=[sidept(s,p) for p in outer]
 axis=V((s*1.194,5.9,-.409))
 rows=[]
 for k,dist in [(1.,0.),(.929,-.009),(.911,.031),(.9,.106),(.89,.38),(.806,.829),(.697,1.51)]:
  row=[]
  for p in rimpts:
   q=axis+(p-axis)*k
   q.y=p.y+dist
   row.append(q)
  rows.append(row)
 grid(rows,lambda i,j:[rim,steel,titan,iron,seam,nearblk][i],s>0,sm=False,loop=True)
 poly(rows[-1],nearblk,s>0)
 # extend the shroud to the main chine
 dest=[upperp(s*1.02,6.35),upperp(s*chine(6.35),6.35),fside(6.35,0),fside(6.35,.81),fside(6.35,.96),fside(6.35,1),lowp(.62*s,6.35),lowp(.859*s,6.35),upperp(.86*s,6.35)]
 grid([rimpts,dest],lambda i,j:side if j in (1,2,3,4) else under,s<0,sm=False,loop=True)
 grid([[rimpts[0],rimpts[1]],[upperp(.975*s,5.33),upperp(1.912*s,5.66)]],skin,s<0,False)
 for u in [0,.36,.68,.91,1]:
  a=mix(4.7,5.67,u);pt=upperp(chine(a)*s,a)
 # side splitter behind nose
 edgepts=[]
 for a in samples(4.70,6.35,.051):
  tx=pf(a)[0];w=smooth((a-4.70)/1.6)
  edgepts.append([lowp(tx*s,a),V(((tx+.04*w)*s,a,-.09-.13*w)),V((s*(tx+.032*w),a,.015))])
 grid(edgepts,side,s>0,sm=False)
 # fairings between upper shoulder and lower fuselage
 grid([[lowp(pf(a)[0]*s,a),lowp(mix(pf(a)[0],belly_bevel(a),t)*s,a)] for a,t in [(6.02,.01),(6.1,.25),(6.17,.56),(6.25,.78),(6.35,1)]],under,s>0)
 # The aft fairings are formed around the clear exit planes in engine.py.
 label('SkinLines_'+tag)
 def line_up(pp,m=fine,w=.006,uplift=.004):
  pts=[]
  for (x,a),(xt,at) in zip(pp,pp[1:]):
   pts += [upperp(s*mix(x,xt,t),mix(a,at,t),uplift) for t in between(0,1,max(3,int(math.hypot(x-xt,a-at)/.075)))[:-1]]
  wire(pts+[upperp(pp[-1][0]*s,pp[-1][1],uplift)],w,m)
 for x in [2.29,2.345]:
  b=pf(x)[0];wire([upperp(s*v,x,.002) for v in between(0.,b,19)]+[lowp(s*v,x,.002) for v in between(b,0.,19)],.0065 if x<2.3 else .0035,seam if x<2.3 else fine)
 line_up([(0.,2.42),(.24,2.65),(.494,2.84),(.577,3.18),(.635,3.78),(.675,4.45),(.616,5.42),(.517,5.68),(.126,6.122),(0.,6.205)],seam,.009)
 line_up([(.907,4.727),(.986,4.86),(1.82,5.735),(1.913,6.491),(1.966,7.2),(2.05,8.43),(2.18,8.6)],mark,.009)
 line_up([(.87,4.121),(.957,5.287),(1.07,5.923),(1.24,6.021),(1.36,6.734),(1.35,7.216),(1.67,7.533)],fine,.005)
 line_up([(.06,6.17),(.385,6.49),(.68,7.404),(.825,8.29),(.913,9.45),(.907,11.084),(.829,11.673),(.655,12.196),(.57,12.32)],fine,.007)
 line_up([(.24,7.424),(.457,7.727),(.622,8.373),(.674,9.906),(.453,10.143),(.451,11.388)],fine,.0045)
 for a in [7.235,9.815,12.75,13.52,14.546]:
  line_up([(0,a),(.486,a),(.725,a+.202),(.88,a+.202),(1.075,a),(1.65,a),(1.836,a+.185),(1.94,a+.185)],fine,.0057)
 for a in [9.89,10.24,10.59,10.94]:
  line_up([(0,a),(.274,a),(.341,a+.098),(.274,a+.19),(.159,a+.19),(.074,a+.094),(0,a+.094)],seam,.007)
 for a in [6.75,10.4,11.08,13.48]:
  wire([fside(a,u) for u in between(0,1,11)],.007,fine)
 for x,a in [(.435,6.847),(1.596,10.875),(.655,11.97)]:
  line_up([(x-.16,a),(x-.08,a-.16),(x+.102,a-.16),(x+.198,a),(x+.102,a+.16),(x-.08,a+.16),(x-.16,a)],seam,.006)
 # twin engine top fan bleed vents, and flush formation strips
 for x,a,w,b in [(.482,7.02,.241,.484),(1.184,10.14,.181,.29)]:
  def patch(u,v):return upperp(s*(x+(u-.5)*w),a+(v-.5)*b,.011)
  grid([[patch(u,v) for u in between(0,1,5)] for v in between(0,1,7)],nearblk,s<0)
  for j in range(7):wire([patch(u,(j+.5)/7) for u in between(.04,.96,5)],.0085,iron)
 for x,a,l,k in [(1.29,5.85,.52,.19),(1.38,6.073,.37,.074)]:
  grid([[upperp(s*(x+.62*t+v),a+t-.7*v,.0116) for v in [-k/2,k/2]] for t in between(-l/2,l/2,11)],phos if k>.1 else fine,s<0)
 line_up([(1.013,5.565),(1.156,5.565),(1.551,6.126),(1.527,6.184),(1.471,6.206),(1.013,5.565)],mark,.006)
 line_up([(.632,5.64),(.856,5.57),(.946,5.659),(.833,5.731),(.664,5.815),(.632,5.64)],mark,.009)
 # aft fuselage access panel and fasteners
 for x,a in [(1.023,8.4),(.26,7.95),(.764,12.4),(1.106,13.51)]:
  for j in range(11):
   q=upperp(s*x,a+j*.069,.004)
   pipe(q,q+V((0,0,.005)),.0085,mark,6)
