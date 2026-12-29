# Moving surfaces. The rear edge is divided longitudinally into flaperons and ailerons.
def profile2(t,q,typ,f=1,h=0):
 # rows run from root to tip, columns from leading to trailing edge
 if typ==0:
  x0,a0=knots(t,[(0,1.875,8.197),(.076,2.197,8.50),(.158,2.611,8.87),(1.,6.77,12.63)])
  x1,a1=knots(t,[(0,1.83,15.647),(.176,2.738,15.655),(1.,6.77,13.820)])
 elif typ==1:
  x0,a0=knots(t,[(0.,1.927,15.694),(.47,2.994,15.74),(1.,4.457,17.135)])
  x1,a1=knots(t,[(0.,1.966,17.388),(.417,2.894,18.92),(1.,4.457,18.355)])
 else:
  x0,a0=knots(t,[(0.,12.612,.024),(.955,14.13,3.02),(1.,14.22,3.14)])
  x1,a1=knots(t,[(0.,17.239,.012),(.99,15.655,3.106),(1.,15.62,3.14)])
 x=mix(x0,x1,q);a=mix(a0,a1,q)
 v=knots(q,[(0,.018),(.015,.271),(.053,.468),(.12,.711),(.246,.897),(.36,.985),(.5,1.),(.72,.735),(.87,.412),(.978,.067),(1.,.014)])[0]
 if typ==2:
  return V((1.868+.467*a+.024*(x-14.35)+f*(.016+mix(.145,.038,t)*v+h),x,a))
 mid=(.107-.128*q+.039*sin(pi*q))*(1-t)-.095*t if typ==0 else -.045-.058*t-.033*q
 thick=(mix(.199,.048,t) if typ==0 else mix(.134,.039,t))*v
 return V((x,a,mid+f*(.011+thick+h)))
def st(s,typ,t,q,f=1,h=0):return sidept(s,profile2(t,q,typ,f,h))
def cut(t,typ):
 if typ==0:return knots(t,[(0,.752),(.19,.755),(.605,.711),(.938,.848),(1.,.795)])[0]
 if typ==1:return .76
 return .701+.039*t
def surface(s,tag,typ):
 cat=['02   /   Planform','03   /   Stabilators','04   /   Tails'][typ]
 name=['Wing','Slab','Fin'][typ]+tag
 moving=['Flap','Slab','Rudder'][typ]+tag
 mid=st(s,typ,.42,.5)
 if typ==1:joint(name,st(s,typ,.30,.41,1,-.102),cat=cat)
 else:use("F22A",name,cat)
 if typ==0:
  joint(moving,st(s,typ,.112,cut(.112,0),1,-.136),cat=cat)
  joint("Roll"+tag,st(s,typ,.62,cut(.62,0),1,-.067),cat=cat)
  joint("Slat"+tag,st(s,typ,.2,.131,1,-.1),cat=cat)
 elif typ==2:joint(moving,st(s,typ,.12,cut(.12,2),1,-.09),cat=cat)
 def shape(t,k):
  c=st(s,typ,t,0).lerp(st(s,typ,t,1),0)
  width=(c-st(s,typ,t,1)).length
  lead=min(.124,[.294,.206,.178][typ]/width)
  trailing=min(.168,[.181,.158,.122][typ]/width)
  return knots(k,[(0,0),(.06,lead),(.221,min(.296,lead+(.077 if typ==0 else .124))),(.54,.49),(.76,cut(t,typ)),(.92,1.-trailing),(1.,1.)])[0]
 def pt(t,k,f=1,d=.0):return st(s,typ,t,shape(t,k),f,d)
 def choose(k,t):
  if typ==0:
   if k>.76 and .138<t<.589:return moving
   if k>.76 and .589<t<.946:return "Roll"+tag
   if k<.221 and .138<t<.946:return "Slat"+tag
  if typ==2 and k>.76 and .066<t<.861:return moving
  if typ==1:return name
  return 'F22A'
 def board(a,t):
  u=choose(a,t)
  use(u,name if u=='F22A' else 'Skin',cat)
 tknots=[[0,.138,.589,.946,1],[0,.417,.47,1],[0,.066,.861,.956,1]][typ]
 qknots=[0.,.06,.221,.54,.76,.92,1.]
 for tt,(tl,tr) in enumerate(zip(tknots,tknots[1:])):
  for qi,(ql,qr) in enumerate(zip(qknots,qknots[1:])):
   tm=(tl+tr)*.5;qm=(ql+qr)*.5
   board(qm,tm)
   ts=samples(tl,tr,.042,[.076,.158,.955])
   qs=samples(ql,qr,.036,[.019,.13,.315,.437,.621,.799,.97])
   for f in [-1,1]:
    if qm<.06 or qm>.92 or (typ==0 and tm>.946):m=rim
    elif typ==2:
     if tm>.956:m=slate
     elif tm<.066:m=side
     else:m=finmat if f==1 else skin
    else:m=skin if f==1 else under
    if qm>.76 and qm<.92 and typ==2:m=side if f>0 else slate
    rows=[[pt(t,q,f) for q in qs] for t in ts]
    grid(rows,m,rev=(s*f>0) if typ!=2 else (s*f<0))
   for q,adj in [(ql,-.0001),(qr,.0001)]:
    if q not in [0,1] and choose(q+adj,tm)==choose(qm,tm):continue
    rows=[[pt(t,q,-1),pt(t,q,1)] for t in ts]
    grid(rows,rim if q in [0.,1.] else iron,((q==ql)==(s>0))!=(typ==2),False)
   for t,adj in [(tl,-.0001),(tr,.0001)]:
    if t not in [0,1] and choose(qm,t+adj)==choose(qm,tm):continue
    grid([[pt(t,q,1),pt(t,q,-1)] for q in qs],rim if t==1 else iron,((t==tl)==(s>0))!=(typ==2),False)
   for f in [-1,1]:
    if ql>0. and ql!=.54:
     width=.009 if ql in [.221,.76] and typ!=1 else .004
     wire([pt(t,ql,f,.001) for t in ts],width,seam if width>.006 else fine)
    if tl>0. and (typ!=1 or qi>3) and (qi>3 or qi<2 or tl in [.946,.956]):
     wire([pt(tl,q,f,.002) for q in qs],.0051,fine)
 if typ==0:
  for v in [.24,.488,.702,.864]:
   board(.435,v)
   wire([pt(v,k,1,.002) for k in between(.221,.76,18)],.0039,fine)
  for v in [.23,.429,.488,.807]:
   board(.12,v)
   wire([pt(v,k,1,.002) for k in between(.004,.22,7)],.006,fine)
  board(.55,.968)
  for f in [-1,1]:
   for a,b,mat in [(.952,.982,slate),(.955,.979,phos)]:
    grid([[pt(t,q,f,.006 if mat==slate else .01) for q in between(.312 if mat==slate else .336,.721 if mat==slate else .699,12)] for t in [a,b]],mat,s*f>0)
   grid([[pt(t,q,f,.014) for q in [.182,.264]] for t in [.966,.994]],ledG if s>0 else ledR,s*f>0)
  for t in [.269,.497,.753,.885]:
   board(.82,t)
   for u in [t-.008,t+.008]:
    wire([pt(u,q,-1,.005) for q in between(.696,.876,9)],.011,alm)
   pipe(pt(t,.749,-1,.026),pt(t,.854,-1,.024),.026,side,8,.012)
 if typ==1:
  for f in [-1,1]:
   wire([pt(.897,k,f,.0019) for k in between(.014,.976,23)],.0046,fine)
   for a in [.19,.747]:
    wire([pt(a,k,f,.0027) for k in between(.007,.24,10)],.004,fine)
 if typ==2:
  board(.45,.57)
  for f in [-1,1]:
   for t0,t1,q0,q1,m,h in [(.833,.966,.064,.75,slate,.004),(.866,.948,.092,.724,mark,.007),(.679,.805,.136,.179,phos,.011)]:
    if f==1 and m in [slate,mark]:continue
    grid([[pt(t,k,f,h) for k in between(q0,q1,17)] for t in between(t0,t1,7)],m,rev=s*f<0)
   wire([pt(t,.281,f,.001) for t in between(.072,.443,8)],.004,fine)
   wire([pt(.813,k,f,.002) for k in between(.07,.73,20)],.005,mark)
   # flush tail chord light and protective bezel
   for xx,mat in [(0.,seam),(.008,phos)]:
    grid([[pt(t,k,f,.011+xx) for k in [.126+xx,.198-xx]] for t in between(.596+xx,.825-xx,9)],mat,rev=s*f<0)
  light=pt(.947,.98,1,.012);ball(light,(.037,.073,.032),ledW,12,6)
  v0=st(s,typ,.86,cut(.86,2));v1=st(s,typ,.055,cut(.055,2))
  pipe(v1,v0,.019,iron)
for s,tag in [(-1,'L'),(1,'R')]:
 for typ in [0,1,2]:surface(s,tag,typ)
