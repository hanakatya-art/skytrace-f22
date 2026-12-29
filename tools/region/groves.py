from track import h
# Scatter wooded belts, park rows and alpine conifers.
tree_groups=defaultdict(list)
def tree(x,z,w,height,mode,base=None):
 if base is None:base=float(alt(x,z))
 if base<5:return
 y=base+.449*height
 if mode>1:col=pick(['556c3b','46633d','5a7140','687f42','627b40','7a7d42','3a6041','576d36'])
 else:col=pick(['34533e','324e41','2e4d35','465d39','496745','385547','47684c','294637'])
 c=lum(col,rf(.79,1.18))
 # a unit-scale matrix in the actual render, size and variation in custom data
 tree_groups[(int(x//3072),int(z//3072))].append((w,0.,0.,x,0.,height,0.,y,0.,0.,w,z,*c,1.,mode,rand(),0.,0.))
for x,z,r in parks:
 for k in range(int(r*r/159)):
  u=rf(-r,r);v=rf(-r,r)
  if abs(abs(u)-abs(v))>6.:tree(x+u,z+v,rf(7,16),rf(11,22),rng.randint(2,3),18.52)
for j in range(287):
 a=-4440+j*21
 if a>832:break
 for k in [-1,1]:
  z=river(a)+(297+55*cos(a*.0015))*k
  if (a-XS)%208>20:tree(a,z,11.3,16.81,rng.randint(2,3),17.)
for i in range(85):
 a=rng.randint(0,24)
 x=XS+GRAN*a
 z=ZS+GRAN*rng.randint(4,31)
 if not safeplot(x,z,143) or abs(z-river(x))<360:continue
 for j in range(9):
  tree(x+17*pick([-1,1]),z-79+j*19.,rf(8,11),rf(11,17),rng.randint(2,3),18.5)
# Regional clusters draw as billboarded impostors, using high detail at the apron perimeter.
for i in range(4920):
 x=rf(-20614,23515);z=rf(-20579,23118)
 if alt(x,z)<14 or alt(x,z)>1659:continue
 if -5590<x<1393 and -6029<z<2028:continue
 if -8900<x<-6736 and 4318<z<9300:continue
 if -17991<x<-14860 and -3320<z<-1138:continue
 rad=rf(170,624)
 for j in range(rng.randint(27,75)):
  k=rf(0,tau);w=rand()**.61
  tx=x+rad*cos(k)*w;tz=z+rad*sin(k)*w*.61
  ti=int(tx/32+1024.5);tj=int(tz/32+1024.5)
  if ti<1 or tj<1 or ti>=2047 or tj>=2047:continue
  ht=h[tj,ti]
  if ht<8 or ht>1680:continue
  if abs(h[tj+1,ti]-h[tj-1,ti])+abs(h[tj,ti+1]-h[tj,ti-1])>53:continue
  if -4629<tx<993 and -5480<tz<1760:continue
  if -8600<tx<-6780 and 4338<tz<9190:continue
  r=rng.randint(0,1) if ht>571 else rng.randint(0,3)
  y=rf(18.,43.)*(.819 if ht>1123 else 1.)
  # bilinear interpolation, exactly matching the flight radar altimeter
  u=tx/32.+1024;v=tz/32.+1024;i0=int(u);j0=int(v)
  y0=mix(mix(h[j0,i0],h[j0,i0+1],u-i0),mix(h[j0+1,i0],h[j0+1,i0+1],u-i0),v-j0)
  tree(tx,tz,y*(rf(.43,.652) if r<2 else rf(.64,1.05)),y,r,y0-1.9)
for j in range(2934):
 z=rf(-5390,1683);x=shore(z)+rf(64.,195.)
 if not (-2750<z<1560):continue
 if x<-4550 and (z< -1446 or z> -85):tree(x,z,rf(8,15),rf(11,23),rng.randint(0,3))
for k in range(643):
 x=rf(-7228,-7061);z=rf(4882,8510)
 if(abs(z-5210)>409):tree(x,z,rf(7,12),rf(10,18),rng.randint(0,3),14.)
# Pack GPU-ready transform, colour and custom data arrays.
st=bytearray();st.extend(struct.pack('<I',len(tree_groups)))
for (x,z),instances in tree_groups.items():
 a=np.asarray(instances,dtype='f')
 a[:,[3,7,11]]=np.around(a[:,[3,7,11]],1)
 a[:,[0,5,10]]=np.around(a[:,[0,5,10]],0)
 a[:,12:15]=np.around(a[:,12:15],2)
 a[:,17]=np.around(a[:,17],1)
 if len(a)>1:np.random.default_rng(x*13+z+40001).shuffle(a)
 data=a.astype('<f4').tobytes()
 st.extend(struct.pack('<iffI',len(a),(x+.5)*3072.,(z+.5)*3072.,len(data)))
 st.extend(data)
(root/'trees.dat').write_bytes(struct.pack('<I',len(st))+zlib.compress(st,5))
print('trees',sum(len(v) for v in tree_groups.values()),len(tree_groups),flush=True)
