"""Procedural material atlas for the two metal exhaust flaps, seal and inner lining."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import zoom
N=640
v,u=np.mgrid[0:1:complex(0,N), -1:1:complex(0,N)]
rng=np.random.default_rng(49293)
def pattern(h,w):
    return zoom(rng.normal(size=(h,w)),(N/h,N/w),order=1)
def patina(which):
    # Flow is longitudinal. Darker shoulders, heat bloom, tool grain, wear at the edges.
    x=abs(u)
    g=2.4*pattern(14,16)+pattern(46,76)*3.7+4.6*pattern(115,148)+3.1*pattern(352,353)
    g+=pattern(42,510)*5.7+pattern(8,220)*3.4+pattern(5,80)*2.+rng.normal(0.,3.1,(N,N))
    streak=pattern(5,40)
    if which==0:
        c=[99.,92.,85.]
        g+=5.*np.sin(v*5.54)-17.*x**3-21.*np.exp(-v*14)-17.*np.exp(-(1.-v)*15)
        g+=4.*streak
        t=np.sin(v*13+streak*.19)
    elif which==1:
        c=[124.,118.,113.]
        g+=10.*np.sin(v*4.37)-20.*x**2.6-27.*np.exp(-v*11)+np.exp(-(1.-v)*7)*22.
        g+=4.6*streak
        t=-np.sin(v*9-.24+streak*.2)
    elif which==2:
        c=[149.,143.,133.]
        g+=5.4*streak+2.*np.cos(2.*np.pi*u*9)-9.*x**6-28.*np.exp(-v*9)
        t=.72*np.cos(v*5.-.31+streak*.36)
    else:
        c=[147.,139.,129.]
        g+=3.*streak+8.*np.cos(v*27)
        t=np.sin(v*9)
    return np.clip(np.array(c)+g[...,None]+np.array([4.1,.25,-5.7])*t[...,None],0.,255.).astype('uint8')
p=Path(__file__).resolve().parent/'maps'/'Titanium.png'
im=Image.fromarray(np.vstack([np.hstack([patina(k),patina(k+1)]) for k in (0,2)]))
im.save(p)
print('MAP',p.name,im.size)
