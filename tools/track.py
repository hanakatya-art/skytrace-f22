import numpy as np
from pathlib import Path
import zlib
b=np.frombuffer(zlib.decompress(Path('project/terrain/coast.dat').read_bytes()),'u1').reshape(2049,2049,4)
h=(b[:,:,0].astype('f')*32.+b[:,:,1]*.125)-512.
def alt(x,z):return h[int(np.round((z+32768)/32)),int(np.round((x+32768)/32))]
if __name__=='__main__':
 for z in [-5250,-4300,-3700,-3260,-2400,-1000,0,1000,2000,3000,5000,6800]:
  print(z,*['%4d'%int(alt(x,z)) for x in [-8000,-7000,-5500,-5000,-4500,-3500,-2200,-1000,0,1100,2500]])
 print('test range')
 for z in range(-3400,-1100,230): print(z,*['%3d'%int(alt(x,z)) for x in range(-17500,-15000,230)])
