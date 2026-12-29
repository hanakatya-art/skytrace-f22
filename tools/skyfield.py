"""Tiled cumulus volume and pre-integrated light transport for the island sim."""
from pathlib import Path
import zlib
import numpy as np
from scipy.ndimage import zoom,gaussian_filter,shift
from PIL import Image
rng=np.random.default_rng(661044)
path=Path('project/terrain')
N,F=256,40
W,H=24250,2710
def tile(n,k=0,order=3):
    a=(k,n,n) if k else (n,n)
    t=zoom(rng.standard_normal(a,dtype='f'),([F/k] if k else [])+[N/n,N/n],order=order,mode="grid-wrap",grid_mode=True)
    return (t-t.mean())/t.std()
def smooth(x):
    x=x.clip(0.,1.)
    return x*x*(3.-2.*x)
def pix(a):return np.uint8(np.round(a.clip(0,1)*255))
def torusnoise(n,octaves,decay=.55):
    return sum(decay**i*tile(min(n*2**i,N)) for i in range(octaves))
t=np.linspace(0.,1.,F,dtype='f')[:,None,None]
base=torusnoise(4,5,.55)
mid=torusnoise(12,4,.557)
mass=.493+.188*base+.105*mid+.024*tile(67)
floor=.041+tile(12)*.021
width=.38+smooth((mass-.291)*1.44)*.567
cloud=smooth((t-floor)*12.7)*smooth((width-t)*2.31)
turb=tile(12,3)+tile(23,4)*.621+tile(46,7)*.435+tile(92,12)*.276+tile(192,21)*.127
holes=abs(tile(21,4))*.542+abs(tile(62,9))*.284+abs(tile(163,22))*.216
shape=mass*cloud-.495+turb*.117-holes*.074
den=smooth(shape*3.94)*smooth((1.-t)*10.)
den*=.956+.177*turb
den=den.clip(0.,1.)
def light(v):
    # accumulate optical depth along the tilted sun rays crossing the slab
    dx,dz=v[0]/v[1]*H*N/(F*W),v[2]/v[1]*H*N/(F*W)
    vol=np.zeros_like(den)
    for k in range(F-2,-1,-1):
        vol[k]=shift(vol[k+1]+den[k+1],[-dz,-dx],order=1,mode='grid-wrap')*.978
    ill=np.exp(-gaussian_filter(vol,(.43,.549,.549),mode='wrap')*.259*(1.+.055/v[1]))
    return ill,vol[0].copy()
day,s0=light((-.555,.737,.401))
sunset,s1=light((-.485,.164,-.878))
rgba=np.stack((den,day,sunset,gaussian_filter(den,(.87,.94,.94),mode='wrap')),axis=-1)
data=zlib.compress(pix(rgba).tobytes(),9)
(path/'cumulus.dat').write_bytes(data)
maps=np.stack([smooth(s/4.9) for s in [s0,s1]],axis=-1)
Image.fromarray(pix(np.concatenate([maps,maps[:,:,:1]],axis=-1)),'RGB').save(path/'overcast.png')
print('Coverage', np.mean(s0>.6), 'size', len(data), flush=True)
