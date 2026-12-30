# Coordinates in the construction scripts: X across, A aft of nose, Z up.
ROOT_ID='Su57'
both=[(-1,'L'),(1,'R')]
pearl=material('02 • winter grey','c3ccd1',.26,.444)
chisel=material('03 • composite','9badba',.315,.458)
lead=material('04 • radar lip','cdd2d5',.31,.453)
stone=material('06 • service panels','637990',.32,.481)
nose=material('09 • porcelain radome','c4ccce',.196,.423)
gun=material('17 • baked copper','66584d',.77,.39)
lowgrey=material('07 • shadow paint','91a2ad',.38,.464)
ice=material('36 • cockpit insulation','36565a',.36,.521)
bort=material('51 • markings','bcc4cc',.24,.46,'Bort','bort')
satin=material('15 • blued steel','34404d',.66,.352)
heat=material('40 • heat bands','6d635e',.73,.381,'Lyulka','foil')
amber=material('28 • blue iridium','647e89',.62,.103,alpha=.337)
ir=material('49 • IR window','452e36',.721,.096)
di=material('50 • optical coat','25426a',.633,.079)
signal=material('41 • red enamel','aa2436',.173,.452)
def samp(lo,hi,step=.098,ex=()):
 return sorted({round(q,7) for q in [*between(lo,hi,max(2,2+int(abs(hi-lo)/step))),*ex] if lo<=q<=hi})
def S(s,p):return V((s*p[0],p[1],p[2]))
def strip(fn,ln,w=.006,mat=fine,step=.053):
 l=[]
 for p,q in zip(ln,ln[1:]):
  l+=[fn(*blend(p,q,t)) for t in between(.0,1.,max(2,int((V(p)-V(q)).length/step)+1))[:-1]]
 l.append(fn(*ln[-1]))
 wire(l,w,mat,5)
def patchmap(rows,material,rect,rev=False,flip=False):
 x,y,w,h=rect
 uv=[((x+w*(1.-j/(len(row)-1) if flip else j/(len(row)-1)))/1536,1-(y+(1-i/(len(rows)-1))*h)/1024) for i,row in enumerate(rows) for j in range(len(row))]
 grid(rows,material,rev,True,uv=uv)
def inset(x,a,w,h,d=.037):
 return [(x-w/2+d,a-h/2),(x+w/2-d,a-h/2),(x+w/2,a-h/2+d),(x+w/2,a+h/2-d),(x+w/2-d,a+h/2),(x-w/2+d,a+h/2),(x-w/2,a+h/2-d),(x-w/2,a-h/2+d),(x-w/2+d,a-h/2)]
# width, crown, chine, keel. The forward cheeks flare into a broad, flat lifting body.
keel=[(0,.008,-.203,-.208,-.215),(.28,.122,-.102,-.196,-.326),(.72,.295,.024,-.169,-.437),(1.2,.442,.156,-.141,-.519),(1.96,.594,.347,-.111,-.588),(2.424,.683,.453,-.094,-.62),(2.95,.769,.503,-.075,-.642),(3.76,.842,.628,-.047,-.656),(4.453,.898,.753,-.023,-.648),(5.29,.952,.921,.012,-.638),(5.9,.977,1.023,.036,-.621),(6.45,1.037,.971,.068,-.615),(7.646,1.17,.851,.077,-.607),(8.67,1.323,.749,.079,-.607),(10.15,1.395,.631,.064,-.604),(11.58,1.436,.495,.05,-.608),(12.99,1.442,.399,.039,-.608),(14.74,1.454,.323,.021,-.608),(16.17,1.455,.294,-.01,-.539),(17.23,1.45,.267,-.024,-.423),(18.097,1.417,.234,-.017,-.29),(19.066,1.321,.175,-.025,-.219),(19.86,1.23,.029,-.037,-.088),(20.1,1.2,-.031,-.04,-.049)]
def pf(a):return herm(a,keel)
glazing=[(2.576,.018,.469,.487),(2.722,.286,.463,.559),(2.947,.424,.464,.683),(3.273,.498,.482,.831),(3.734,.54,.508,1.03),(4.059,.553,.553,1.19),(4.35,.557,.602,1.269),(4.644,.558,.631,1.299),(5.017,.548,.66,1.286),(5.389,.507,.725,1.204),(5.578,.437,.811,1.117),(5.727,.296,.929,1.073),(5.799,.143,.999,1.046),(5.842,.024,1.018,1.029)]
def can(a):return herm(a,glazing)
def gap(a):return can(a)[0] if 2.576<=a<=5.842 else 0.
def edge(a):
 if a<6.06:return pf(a)[0]
 return knots(a,[(6.06,.99),(7.528,1.19),(8.414,2.692),(10.16,3.194),(11.64,3.05),(13.56,2.987),(14.135,2.844),(14.93,2.769),(15.37,2.742),(16.41,2.64),(17.4,2.607),(18.46,2.578),(19.31,2.536)])[0]
def bridge(a):
 return herm(a,[(14.73,1.055),(15.63,.908),(16.868,.827),(17.76,.709),(18.615,.619),(19.354,.452),(19.87,.186),(20.1,.009)])[0]
def upper(x,a):
 x=abs(x)
 w,h,c,b=pf(a)
 if gap(a)>0.:
  l,f,_=can(a);r=sat((x-l)/(w-l))
  return mix(f,c,r**1.088)+.028*sin(pi*r)
 cabin=mix(h,c,sat(x/w)**(1.273+.553*(1.-smooth((a-1.)/2.54))+.431*smooth((a-5.85)/1.06)))
 if a<=6.06:return cabin
 # Raised nacelles are separated from the centre keel by a characteristic valley.
 peak=knots(a,[(6.06,.0),(7.54,.083),(8.43,.14),(9.4,.14),(10.5,.196),(11.82,.339),(13.07,.388),(14.97,.439),(16.,.33)])[0]
 core=c+.178+(h-c-.178)*(1.-smooth((x-.014)/1.147))
 top=core+peak*exp(-((x-1.436)/.547)**2.0)
 top-=.039*smooth((a-12.18)/2.7)
 top-=.223*smooth((x-2.289)/1.004)
 top=mix(top,c+.014,smooth((x-1.893)/.992))
 cabin=mix(cabin,top,smooth((a-6.0)/2.66))
 if a<7.59:
  cabin=mix(cabin,c+.025,smooth((x-w+.116)/.136)*smooth((a-6.06)/.41))
 if a<14.73:return cabin
 r=x/bridge(a)
 tail=mix(h,c,sat(r)**2.42)
 return mix(cabin,tail,smooth((a-14.73)/1.845))
def bottom(x,a):
 w,h,c,b=pf(a)
 x=abs(x)
 if a<6.081:
  flat=smooth((a-3.388)/2.686)
  centre=.338*smooth((a-3.614)/.935)
  return mix(mix(b,c,sat((x-centre)/(w-centre))**2.38),b+.011*x,flat)
 if a<=14.73:return b+.012*x
 return mix(b+.007*x,mix(b,c,sat(x/bridge(a))**2.032),smooth((a-14.73)/1.889))
def toppt(x,a,h=0.):return V((x,a,upper(x,a)+h))
def lowpt(x,a,h=0.):return V((x,a,bottom(x,a)-h))
def skintrace(s,points,w=.006,m=fine):strip(lambda x,a:toppt(s*x,a,.0026),points,w,m)
def centrelim(a):
 if a<=6.06:return pf(a)[0]-.278*smooth((a-3.24)/2.82)
 return knots(a,[(6.06,.72),(7.53,.864),(8.963,.826),(10.7,.808),(14.73,.861)])[0]
for s,tag in both:
 use(family,'Forward_'+tag,'01   /   Spine')
 for a0,a1,mat in [(0,2.27,nose),(2.27,2.576,skin),(2.576,5.842,skin),(5.842,6.06,skin),(6.06,7.528,skin),(7.528,8.414,skin),(8.414,14.73,skin),(14.73,16.73,skin),(16.73,19.506,skin),(19.506,20.1,lead)]:
  rows=[]
  for a in samp(a0,a1,.063,[2.627,2.694,2.722,2.947,5.727,5.799,5.829,7.531,8.414,10.16,14.135,15.69,17.86,19.87]):
   hi=edge(a) if a0<14.73 else bridge(a)
   rows.append([toppt(s*x,a) for x in between(gap(a) if a0==2.576 else .0,hi,32 if a0>=6.06 and a0<14.73 else 17)])
  grid(rows,mat,s<0)
 label('Lower_'+tag)
 for a0,a1,start,end,m in [(0.,2.27,0,None,nose),(2.27,4.549,0,None,pearl),(4.549,6.06,.298,None,pearl),(6.06,6.318,.298,None,pearl),(6.318,6.47,0,None,pearl),(6.47,10.54,.71,None,lowgrey),(10.54,10.74,0,None,lowgrey),(10.74,14.813,.71,None,lowgrey),(14.813,16.83,0,None,lowgrey),(16.83,19.506,0,None,skin),(19.506,20.1,0,None,lead)]:
  rows=[]
  for a in samp(a0,a1,.074):
   hi=centrelim(a) if a<14.73 else bridge(a)
   rows.append([lowpt(s*x,a) for x in between(start,hi,13)])
  grid(rows,m,s>0)
 # Shoulder side: join upper chines to lower hull; open seam above each intake.
 label('CheekFacet_'+tag)
 for a0,a1 in [(2.27,4.93),(4.93,6.06),(6.06,7.528),(7.528,8.41)]:
  rows=[]
  for a in samp(a0,a1,.059):
   k=edge(a) if a<7.528 else 1.19
   e=centrelim(a)
   za=upper(k,a);zb=bottom(e,a)
   rows.append([(s*k,a,za),(s*mix(k,e,.399),a,mix(za,zb,.543)),(s*e,a,zb)])
  grid(rows,pearl,s<0,sm=False)
 # Sides of the weapon tunnel and aft sting.
 for a0,a1 in [(8.406,14.73),(14.73,17.06),(17.06,20.099)]:
  rows=[]
  for a in samp(a0,a1,.091):
   x=centrelim(a) if a<14.73 else bridge(a)
   rows.append([lowpt(s*x,a),toppt(s*x,a)])
  grid(rows,lowgrey if a0<17 else pearl,s>0)
 label('Panelling_'+tag)
 for a in [2.267,2.305]:
  w=pf(a)[0]
  wire([toppt(s*x,a,.004) for x in between(0.,w,18)]+[lowpt(s*x,a,.004) for x in between(w,.0,18)],.006 if a<2.28 else .0035,mark)
 for a in [.48,.643,1.373]:
  wire([toppt(s*pf(q)[0]*a/1.48,q,.0025) for q in samp(.17,2.23,.101)],.0031,dove,4)
 for a in [3.164,3.86,4.951,5.93]:
  begin=gap(a)+.018;end=pf(a)[0]
  wire([toppt(s*x,a,.0022) for x in between(begin,end,17)]+[lowpt(s*x,a,.002) for x in between(centrelim(a),.307 if a>4.5 else .001,15)],.0048,fine)
 for a in [6.482,7.534,8.44,9.47,10.336,11.632,12.847,13.961,14.727,15.425,16.812,17.983,19.008,19.509]:
  k=edge(a)-.006 if a<14.73 else bridge(a)
  aa=a-.104
  if k>1.8:
   skintrace(s,[(0,a),(.61,a),(.812,aa),(1.143,aa),(1.197,a),(k-.297,a),(k-.21,aa),(k,aa)],.0047)
  else:skintrace(s,[(0,a),(k,a)],.0048)
 for line in [[(.104,5.864),(.386,6.126),(.752,7.756),(.876,9.615),(.873,10.948),(.701,12.563),(.721,14.708)],[(.16,6.058),(.339,6.476),(.521,7.983),(.562,9.891),(.49,11.541),(.532,12.847),(.415,14.6),(.41,16.792),(.25,18.973)],[(1.14,8.21),(1.089,9.807),(1.181,11.52),(1.014,12.851),(.978,14.704)],[(1.804,8.2),(1.818,9.442),(1.998,10.484),(2.049,11.652),(2.103,14.715)],[(2.305,8.26),(2.442,9.339),(2.494,10.706),(2.575,12.068),(2.55,13.81)]]:
  skintrace(s,line,.006)
 # Delineate the shoulder and seat inspection panels.
 skintrace(s,[(.181,2.459),(.507,2.839),(.558,3.075),(.627,3.918),(.649,4.888),(.558,5.531),(.29,5.79),(.0,5.933)],.0077,mark)
 for x,a,w,h in [(.233,6.709,.231,.35),(.329,8.484,.39,.69),(.392,10.711,.25,.44),(.228,12.911,.321,.595),(1.35,9.338,.438,.428),(1.501,10.815,.551,.449),(1.472,13.625,.647,.253),(2.299,10.196,.282,.394),(.223,16.015,.211,.343)]:
  skintrace(s,inset(x,a,w,h),.0045)
 for j in range(3):
  for i in range(11):
   a=7.881+j*2.9+i*.094
   p=toppt(s*(.299 if j==0 else .608),a,.003)
   pipe(p,p+V((0,0,.004)),.0073,mark,6)
# Narrow antenna boom and dielectric end.
use(family,"Sting","01   /   Spine")
for a,w,z in [(18.343,.24,.205),(18.496,.207,.175)]:
 box((0,a,z),(w,.166,.057),lead,.018,(.104,0,0),.844)
box((0,18.33,.235),(.12,.113,.032),smoke,.008)
pipe((0,20.011,-.04),(0,20.104,-.04),.025,satin,12,.006)
