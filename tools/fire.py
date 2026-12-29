"""Generate atlas of hot particle kernels, their cooled trails, and smoke."""
import numpy as np,math
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(665)
N=384; path='project/fx/lobes.png'
def map1(n):
 return np.array(Image.fromarray(rng.standard_normal((n,n),dtype='f')).resize((N,N),Image.Resampling.BICUBIC),dtype='f')
def noise(n):return sum(map1(n*2**i)*(.579**i) for i in range(6))
def sat(x):return x.clip(0.,1.)
def cap(x):
 t=sat(x)
 return t*t*(3.-2.*t)
def grain(s):return np.uint8(sat(s)*255.)
y,x=np.mgrid[-1:1:complex(N),-1:1:complex(N)].astype('f')
t=np.arctan2(y,x);r=np.hypot(x,y)
def particle(j):
 n=noise(8);q=noise(5)
 u,v=n*.092+x,y+q*.091
 r0=np.hypot(u,v)
 p=np.zeros_like(x)
 for k in range(67):
  spread=.45 if k>6 else .69
  a,b=rng.uniform(-1.,1.,2)*spread
  rad=rng.uniform(.11,.385)
  p=np.maximum(p,np.sqrt(sat(1.-(((u-a)**2+(v-b)**2)/(rad*rad)))))
 a=cap((1.-r)/.266)
 h=.167*n+.16*q+.397*(1.-r)+p*.521
 if j<4:
  opacity=(h*1.733+sat(.61-r0))*a
  core=sat(h+.643-r0*.84)
  red=cap(core*2.81)
  green=cap((core-.219)*1.55)
  blue=cap((core-.458)*1.541)
  rgba=[red,green*.917+blue*.083,blue*.87,opacity]
 elif j<8:
  # backlit folds in thick smoke
  hy,hx=np.gradient(gaussian_filter(h,1.65))
  b=.374+.271*(1.-y)*.5+.133*(1.-x)*.5+.156*p+q*.057+.067*n+(hx+hy)*2.2
  opacity=cap((h-.114)*1.53+(1.-r)*.474)*a
  rgba=[b*.98,b*.99,b*1.017,opacity]
 elif j==8:
  opacity=cap((1.-r)*1.234+.12*h)*(1.-r*.431)*a
  rgba=[.89+x*.04,.925+x*.041,.97+n*.015,opacity]
 elif j==9:
  rgba=[np.ones_like(r),np.ones_like(r),np.ones_like(r),np.exp(-r*r*6.)]
 elif j==10:
  b=np.exp(-(x*x*136+y*y*6.1))
  rgba=[np.full_like(b,1.),.351+.649*b,.272+.701*b,b]
 elif j==11:
  b=cap((1.-r)/.36)*np.exp(-r*3.14)
  rgba=[np.full_like(b,1.),.485+.515*b,.137+.86*b,b]
 elif j==12:
  b=cap(1.-abs(r-.68)*6.)*.61*a
  rgba=[.81+n*.03,.863+n*.04,.932+n*.04,b]
 elif j==13:
  b=cap((.95-r0)/.211)
  b2=cap((.95-r)/.216)
  level=(1.-r)*.49+.474+n*.035
  rgba=[level*.679,level*.854,level*.985,b*b2]
 elif j==14:
  b=a*sat((.768-r)*.97+n*.105+.17)
  rgba=[np.full_like(b,.91),np.full_like(b,.937),np.full_like(b,.967),b]
 else:
  b=np.exp(-r*r*6.)+.44*np.exp(-y*y*436.)*sat(1.-abs(x))
  rgba=[np.ones_like(b)]*3+[b]
 return Image.fromarray(grain(np.stack(rgba,axis=-1)))
im=Image.new('RGBA',(N*4,N*4))
for i in range(16):im.paste(particle(i),((i%4)*N,(i//4)*N))
im.save(path)
