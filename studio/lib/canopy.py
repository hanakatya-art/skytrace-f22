# Hollow teardrop canopy and over-centre frame
joint('Canopy',(0,5.97,.88),cat='05   /   Canopy')
def canopy_point(a,u,h=0.):
 w,z,zt=can(a)
 # broad and rounded at the crown, steeper at the rail
 t=u*pi*.5
 return V(((w+h)*sin(t),a,z+(zt-z+h)*max(0.,cos(t))**.76))
ts=samples(2.48,6.11,.06,[2.499,2.56,2.675,5.813,6.05])
ns=between(-1,1,39)
grid([[canopy_point(a,q) for q in ns] for a in ts],lambda i,j:gold if 2.671<ts[i]<5.811 and j>1 and j<36 else (seam if j in (1,36) else alm))
for s in [-1,1]:
 for u,m,r in [(1.,side,.028),(.948,rub,.019),(.913,nick,.0047)]:
  wire([canopy_point(a,u*s,.001) for a in ts],r,m,7)
 for a in [2.74,5.857]:
  wire([canopy_point(a,q*s,.004) for q in between(0.,.996,16)],.010,seam,6)
 use('F22A','Deck','05   /   Canopy')
 wire([canopy_point(a,s) for a in ts],.038,nearblk,6)
 grid([[V((s*can(a)[0],a,can(a)[1])),V((s*.36,a,-.413))] for a in ts],nearblk,rev=s<0)
 use('Canopy')
for a in [2.52,6.052]:
 wire([canopy_point(a,q,.007) for q in between(-1.,1.,18)],.047,dove,9)
use("F22A","CockpitTub","06   /   Flight deck")
box((0,4.4,-.33),(.832,3.47,.13),nearblk)
box((0,5.37,.323),(.768,.958,.981),seam,.09)
box((0,3.18,.13),(.89,1.05,.465),nearblk,.088,top=.84)
box((0,3.49,.347),(.976,.73,.126),rub,.036,(.095,0.,0.),top=.89)
