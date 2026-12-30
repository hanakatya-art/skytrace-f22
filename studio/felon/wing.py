# The large stabilators sweep back past the nozzles. Each vertical tail pivots as a unit.
wcat='03   /   Wings and fins'
def edgefoil(t):return knots(t,[(0.,.0),(.018,.33),(.06,.58),(.136,.774),(.334,1.),(.48,.956),(.701,.712),(.918,.254),(.986,.042),(1.,0.)])[0]
def axis(s,kind,t,q,f=0,h=0.):
 if kind==2:
  # All-moving fin, on a canted axis.
  a=mix(14.652+1.947*t,17.948-.731*t,q)
  z=.169+t*2.117
  if t>.966:z-=.038*abs(q-.5)
  x=2.588+.369*z-.018*(a-16.)+f*(.008+edgefoil(q)*mix(.093,.024,t)+h)
  return V((s*x,a,z))
 if kind==0:
  x=2.576+t*4.474
  a0=knots(x,[(2.576,9.697),(3.174,10.142),(6.416,13.858),(7.05,14.594)])[0]
  a1=knots(x,[(2.576,17.264),(3.84,16.493),(5.,16.222),(6.465,15.979),(7.05,15.513)])[0]
  z=mix(.116-.117*q,.006-.06*q,t)
  width=mix(.164,.037,t)
 else:
  x=2.398+t*2.712
  a0=knots(x,[(2.398,17.149),(2.871,17.17),(3.784,16.528),(5.11,18.083)])[0]
  a1=knots(x,[(2.398,19.346),(2.61,19.329),(4.873,18.876),(5.11,18.083+.031)])[0]
  z=-.034+.024*t-.064*q
  width=mix(.112,.036,t)
 return V((s*x,mix(a0,a1,q),z+f*(.009+width*edgefoil(q)+h)))
def wing(s,tag,kind):
 name=['Wing','Slab','Rudder'][kind]+tag
 if kind==2:joint(name,(s*2.63,16.73,.173),cat=wcat)
 if kind==1:joint(name,axis(s,kind,.238,.43),cat=wcat)
 if kind==0:
  for key,t,q in [('Slat',.39,.126),('Flap',.202,.789),('Roll',.69,.722)]:
   joint(key+tag,axis(s,kind,t,q),cat=wcat)
 def select(t,q):
  if kind==0:
   if q<.195 and .136<t<.88:return 'Slat'+tag
   if q>.748 and .241<t<.875:return ('Flap' if t<.584 else 'Roll')+tag
   return family
  return name
 def affix(t,q):
  key=select(t,q)
  use(key,name if key==family else 'Skin',wcat)
 def pt(t,q,f=1,h=0.):
  w=(axis(s,kind,t,1)-axis(s,kind,t,0)).length
  rim=min(.141,[.183,.137,.113][kind]/max(w,.15))
  tail=min(.118,[.115,.104,.071][kind]/max(w,.12))
  lead=min(.289,rim+.062+.02*t)
  lower=knots(t,[(0,.818),(.275,.809),(.583,.758),(.873,.708),(1,.786)])[0]
  return axis(s,kind,t,knots(q,[(0,0),(.07,rim),(.195,lead),(.402,.364),(.748,lower),(.93,1-tail),(1.,1.)])[0],f,h)
 breaks=[[0,.136,.241,.584,.875,.88,1],[0,.129,.869,1],[0,.065,.928,1]][kind]
 ch=[0.,.07,.195,.748,.93,1.]
 for ti,(t0,t1) in enumerate(zip(breaks,breaks[1:])):
  ts=samp(t0,t1,.035,[.13366,.282522,.858294,.869245,.17441,.511062,.91261,.966])
  for k,(q0,q1) in enumerate(zip(ch,ch[1:])):
   qs=samp(q0,q1,.038,[.019,.135,.236,.402,.625,.818,.96])
   t=.5*(t0+t1);q=.5*(q0+q1)
   affix(t,q)
   for f in [-1,1]:
    mat=skin if kind!=2 else finmat
    if kind==1 and f<0:mat=lead
    if kind==2 and t<.065:mat=stone
    if kind==2 and t>.928:mat=lead
    if kind==0 and t>.88:mat=chisel
    if q<.07 or q>.93:mat=lead if kind!=0 or t<.88 else chisel
    if kind==2 and q>.93:mat=pearl
    grid([[pt(v,u,f) for u in qs] for v in ts],mat,(s*f>0)!=(kind==2))
    if q0 in [.07,.195,.748,.93] and (kind==0 or q0 in [.07,.93]):
     deep=kind==0 and ((q0==.195 and .136<t<.88) or (q0==.748 and .241<t<.875))
     wire([pt(v,q0,f,.002) for v in ts],.0088 if deep else .0041,seam if deep else fine,5)
    if t0>.0 and (kind>0 or t0!=.875):
     wire([pt(t0,u,f,.002) for u in qs],.0053,mark if k in (1,3) else fine,4)
   for u,n in [(q0,-.001),(q1,.001)]:
    if u not in (0,1) and select(t,q)==select(t,u+n):continue
    grid([[pt(v,u,j) for j in [-1,1]] for v in ts],lead if u in (0,1) else iron,((u==q0)==(s>0))!=(kind==2),False)
   for v,n in [(t0,-.001),(t1,.001)]:
    if v not in (0,1) and select(t,q)==select(v+n,q):continue
    grid([[pt(v,u,j) for j in [1,-1]] for u in qs],lead if v in (0,1) else iron,((v==t0)==(s>0))!=(kind==2),False)
 if kind==0:
  for t in [.176,.349,.494,.697,.802]:
   affix(t,.34)
   for f in [1,-1]:wire([pt(t,q,f,.0023) for q in between(.195,.748,19)],.0037,fine,5)
   affix(t,.11)
   wire([pt(t,q,1,.0022) for q in between(.0,.195,8)],.0048,mark)
  use(family,name,wcat)
  # Underwing fairings and protected tip navigation lights.
  for t in [.335,.579,.825]:
   p=pt(t,.697,-1,.015)
   lathe(p,(0,1,.039),[(-.34,.012),(-.132,.061),(0,.085),(.113,.082),(.398,.064),(.583,.018),(.631,.005)],pearl,12)
   ring(p,(0,1,.04),.084,.006,fine,12,4)
   for u in [-1,1]:
    pipe(p+V((.049*u,-.061,.0)),p+V((.044*u,.276,-.023)),.011,titan,6)
  x=pt(.988,.309,0,.0)
  for m,y0,y1 in [(seam,.262,.483),(ledG if s==1 else ledR,.29,.449)]:
   for f in [-1,1]:
    grid([[pt(t,q,f,.004 if m==seam else .008) for q in between(y0,y1,7)] for t in ([.963,.997] if m==seam else [.97,.994])],m,s*f>0)
  ball(x,(.043,.065,.034),ledG if s>0 else ledR,10,6)
  for t in [.388,.584]:
   affix(t,.436)
   p=pt(t,.458,-1,.053)
   lathe(p,(0,1,0),[(-.464,.009),(-.22,.046),(.119,.049),(.406,.019)],lowgrey,10)
 if kind==2:
  for f in [-1,1]:
   for v in [.187,.498,.764]:
    wire([pt(v,q,f,.002) for q in between(.092,.226,10)],.0035,fine)
   # Registration near the base of each fin.
   if f>0:
    rows=[[pt(t,q,f,.004) for q in between(.384,.712,19)] for t in between(.144,.209,6)]
    patchmap(rows,bort,(770,481,762,237),s<0,s>0)
  ball(pt(.944,.906,0),(.029,.074,.033),ledW,10,6)
  pipe(pt(.065,.421,0),pt(.085,.407,0),.089,satin,15)
for s,tag in both:
 for kind in (0,1,2):wing(s,tag,kind)
 use(family,'FinPylon_'+tag,wcat)
 # Outboard fairing above each engine. It narrows to a long sharp spindle.
 profile=[(12.183,2.31,.041,.08,.022),(13.416,2.387,.13,.284,.142),(14.853,2.451,.143,.387,.247),(16.18,2.496,.097,.427,.269),(17.74,2.506,.061,.295,.217),(18.673,2.535,-.022,.152,.113),(19.311,2.537,-.062,.012,.013)]
 def spine(a,t,h=0):
  x,z,w,b=herm(a,profile)
  return V((s*(x+cos(t)*(w+h)),a,z+sin(t)*(b+h)))
 for a,b,m in [(12.183,14.85,skin),(14.85,17.794,skin),(17.794,18.782,chisel),(18.782,19.311,lead)]:
  grid([[spine(v,k) for k in between(0,tau,25)[:-1]] for v in samp(a,b,.081)],m,s>0,True,True,True)
 for a in [14.852,15.245,16.505,17.798,18.783]:
  wire([spine(a,k,.0012) for k in between(0,tau,23)[:-1]],.0055,fine,5,True)
 # Slender closure strip at the base of the fin.
 for f in [1,-1]:
  grid([[V((s*x,a,(.066+.066*sin((a-14.351)*.814)) if f>0 else -.08)) for x in between(2.044,2.637,7)] for a in samp(14.383,17.289)],skin if f>0 else pearl,s*f<0)
 pipe((s*2.63,16.469,.164),(s*2.63,16.469,.32),.163,iron,24)
 for z,r,m in [(.264,.175,nearblk),(.291,.166,nick),(.319,.151,stone)]:
  ring((s*2.63,16.469,z),(0,0,1),r,.015,m,22,5)
