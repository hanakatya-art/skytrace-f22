"""Generate seamless fine-scale surfaces and lit cloud cutouts for the coast."""
from pathlib import Path
import math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
path=Path('project/terrain')
rng=np.random.default_rng(8495)
def tobyte(a):return np.uint8(np.clip(a,0.,1.)*255.+.5)
def noisef(n,w,ny=None):
 x=np.arange(w,dtype='f')/w
 v,u=np.meshgrid(x*(ny or n),x*n,indexing='ij')
 p=rng.standard_normal((ny or n,n),dtype='f')
 return map_coordinates(p,[v,u],order=3,mode='grid-wrap')
def rgb(n):
 def fb(start,k,r=.63,stretch=1):
  return sum(noisef(int(start*2**i),n,int(stretch*start*2**i))*r**i for i in range(k))
 fine=fb(43,5,.77)
 a1=fb(5,7)
 rock=fb(5,7,.667,1.8)
 pebbles=abs(fb(28,5,.62))
 rough=.101*rock+.024*fine-.078*pebbles
 mask=.5+fb(3,7,.57)*.148
 grain=rng.standard_normal((n,n),dtype='f')
 return np.stack((.5+a1*.157+fine*.03,.588+rough+grain*.029,mask,.5+grain*.16+fine*.059),axis=-1)
Image.fromarray(tobyte(rgb(1024))).save(path/'aggregate.png',compress_level=4)
# multi-octave water slopes, one packed texture, anisotropic ripples
n=768
r=np.zeros((n,n),dtype='f')
for j in range(6):
 k=6*2**j
 r+=noisef(k,n,int(k*2.02))*.63**j
r+=abs(noisef(87,n,237))*.099
a,b=np.gradient(r)
blue=(r-np.mean(r))/r.std()
waves=np.stack((.5+a/a.std()*.175,.5+b/b.std()*.174,.5+blue*.19),axis=-1)
Image.fromarray(tobyte(waves)).save(path/'wind.png')
# Sun-lit cumulus. Integrate density along the viewing ray, from back to front.
def puff(j):
 W=576;H=302;D=37
 y,x=np.mgrid[0:H,0:W].astype('f')
 y=(y/H-.5)*1.08;x=x/W*2.-1.
 banks=[]
 for i in range(20):
  u=rng.uniform(-.697,.697);r=rng.uniform(.133,.307)
  v=min(.25,.35-r*.62+abs(u)*.017)
  banks.append((u,v,rng.uniform(-.217,.157),r,rng.uniform(.51,1.)*r,r))
 for i in range(11):
  u=rng.uniform(-.536,.536)
  r=rng.uniform(.136,.344)
  banks.append((u,rng.uniform(-.11,.17)+abs(u)*.23,rng.uniform(-.123,.173),r*.893,r,r))
 # medium scale depth variation
 noises=[rng.standard_normal((max(2,k//2),k,k*2),dtype='f') for k in (4,8,16,32,64,128)]
 rads=[]
 for k in range(D):
  d=(k/(D-1.)-.5)*1.06
  field=np.full_like(x,-2.)
  for u,v,z,w,h,L in banks:
   val=(1.-((x-u)/w)**2-((y-v)/h)**2-((z-d)/L)**2)*min(w,h)*.64
   field=np.maximum(field,val)
  # rounded density and turbulent edges
  n1=0.
  for i,grid in enumerate(noises):
   sc=grid.shape[1]
   n1+=map_coordinates(grid,[(d*.75+.5)*sc*.5*np.ones_like(x),(y*.831+.5)*sc,(x+.98)*sc],mode='grid-wrap',order=1)*(.62**i)
  field=np.clip((field+.061*n1+.012)/.075,0,1)
  mask=np.clip((1.-abs(x))/.148,0.,1.)*np.clip((.529-abs(y))/.145,0.,1.)
  mask*=np.clip((.381-y)/.072+.092*n1,0,1)
  rads.append((field*mask).astype('f'))
 den=np.array(rads)
 ints=np.zeros_like(den)
 # optical depth along approximate diagonal sun ray
 for k in range(1,D):
  ints[k,11:,6:]=ints[k-1,:-11,:-6]*.98+den[k-1,:-11,:-6]*.34
 shadow=np.exp(-gaussian_filter(ints,(.67,4.,4.))*1.22)
 T=np.ones_like(x);light=np.zeros_like(x)
 for k in range(D):
  a=1.-np.exp(-den[k]*.395)
  light+=T*a*(.566+.421*shadow[k]+.08*(-y+.15))
  T*=1.-a
 alpha=1.-T
 light=light/np.maximum(1e-4,alpha)
 return np.stack((.64*light+.36*light**2,.814*light+.215*light**2,.407+.649*light,alpha),axis=-1)
sheet=Image.new('RGBA',(1152,604))
for i in range(4):
 c=Image.fromarray(tobyte(puff(i)))
 sheet.paste(c,(i%2*576,i//2*302))
 print('cloud',i+1,flush=True)
sheet.save(path/'clouds.png')
