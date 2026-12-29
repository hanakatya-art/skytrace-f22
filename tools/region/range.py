# Fictional remote range on a separate island
group('West Shoal • Flight trials',18400)
silos=[(-16404,-1827),(-16011,-2525),(-16910,-2355)]
for i,(x,z) in enumerate(silos):
 box((x,36.6,z),(143,3,140),'808884',1)
 for j in range(4):
  t=j*pi*.5
  for s in [-1,1]:
   p=(x+48*cos(t)-31*sin(t)*s,39.26,z+48*sin(t)+31*cos(t)*s)
   box(p,(6.,3.,31.),'beafa1',0,-t)
 for k in range(36):
  vals=[(x+39*cos(j*tau/36),38.306,z+39*sin(j*tau/36)) for j in [k,k+1]]
  lane(*vals,1.72,'dfb662')
  if k%9==0:sig(vals[0][0],39,vals[0][2],'ff8148',2.48,0)
 q=silos[(i+1)%3]
 lane((x,37.844,z),(q[0],37.844,q[1]),17.,'666b65',6,37)
 for k in range(4):
  box((x-108+k*27.,41,z-101),(24,9,43),'81857b' if k%2 else '868467',9)
for j in range(2):
 x=-16510+j*263.;z=-2198.;yy=alt(x,z)
 tube((x,yy+6.,z),22.,16.,'8b9095',17)
 tube((x,yy+15.,z),23.,4.28,'b2b2a7',17)
 rod((x+26,yy,z),(x+26,yy+67.,z),1.5,'cec2b9',7,.669)
 sig(x+26,yy+67.,z,'ff5229',2.61,3)
