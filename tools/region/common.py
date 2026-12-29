"""Offline geometry batching for the world. Coordinates are X east, Y up, Z south."""
from pathlib import Path
from math import sin,cos,radians,atan2,pi,tau,hypot,ceil,floor,exp,sqrt
import sys,struct,random,zlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import defaultdict
from functools import lru_cache
sys.path.append('tools')
from track import alt,h
vec=np.array
def V(*xyz):return np.array(xyz,dtype=float)
def norm(v):return v/max(.00001,np.linalg.norm(v))
def ease(x):
 x=min(1,max(0,x));return x*x*(3.-2.*x)
def mix(a,b,t):return a+(b-a)*t
def lerp(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
rng=random.Random(82111)
rand=rng.random;rf=rng.uniform;pick=rng.choice
root=Path('project/terrain')
@lru_cache(None)
def tint(a):
 if isinstance(a,str):return tuple(v/255. for v in bytes.fromhex(a))
 return tuple(a[:3])
def lum(a,u):return tuple(min(.999,x*u) for x in tint(a))
# Area partitions include boxes instanced by material model, and arrays for architectural details.
parts={}
foglights=[]
movers=[]
def group(name,vis=24800):
 global name0,batch,inst,pcs
 name0=name
 if name not in parts:parts[name]=[[],[[],[],[],[],[],[]],vis]
 inst,batch,pcs=parts[name]
def quad(p0,p1,p2,p3,col,typ=0,seed=0,uv=None):
 v,n,c,u,k,ix=batch
 a=len(v)
 v.extend([p0,p1,p2,p3]);c.extend([tint(col)+(1.,)]*4)
 p=np.subtract(p1,p0);q=np.subtract(p3,p0)
 normal=(p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])
 n.extend([normal]*4)
 u.extend(uv or [(0,0),(1,0),(1,1),(0,1)])
 k.extend([(typ,seed)]*4);ix.extend([a,a+2,a+1,a,a+3,a+2])
def rod(p1,p2,r,c,s=6,r2=None,kind=0):
 p=vec(p1);q=vec(p2);w=norm(q-p);a=norm(np.cross(w,(0,1,0) if abs(w[1])<.9 else (1,0,0)));b=np.cross(w,a)
 if r2==None:r2=r
 circle=[a*cos(i*tau/s)+b*sin(i*tau/s) for i in range(s+1)]
 for u,v in zip(circle,circle[1:]):quad(p+r*u,p+r*v,q+r2*v,q+r2*u,c,kind)
def disc(p,r,col,kind=0,n=18):
 x,y,z=p
 for i in range(n):
  pts=[(x+cos(k*tau/n)*r,y,z+sin(k*tau/n)*r) for k in [i+.0,i+.5,i+1.]]
  quad(*pts,(x,y,z),col,kind)
def tube(p,r,h,c,n=12,r2=None,kind=0):
 x,y,z=p
 rod((x,y-h/2,z),(x,y+h/2,z),r,c,n,r2,kind)
 disc((x,y+h/2,z),r if r2==None else r2,lum(c,1.05),kind,n)
def box(p,dim,c,kind=0,ang=0,seed=0,tilt=0,tiltx=0):
 # shorthand affine box. Godot MultiMesh buffer stores three vec4 rows.
 x,y,z=p;w,h,d=dim
 a,b=cos(ang),sin(ang)
 if not tilt and not tiltx:
  mat=(a*w,0.,b*d,x,0.,h,0.,y,-b*w,0.,a*d,z)
 else:
  ca,sa=cos(tilt),sin(tilt);cb,sb=cos(tiltx),sin(tiltx)
  basis=vec([[a,0,b],[0,1,0],[-b,0,a]])@vec([[ca,-sa,0],[sa,ca,0],[0,0,1]])@vec([[1,0,0],[0,cb,-sb],[0,sb,cb]])
  mat=tuple(np.column_stack((basis*vec(dim)[None,:],p)).reshape(-1))
 inst.append(mat+tuple(tint(c))+(1.,float(kind),float(seed),0.,1.))
def plank(p,q,w,h,c,kind=0):
 x,y,z=p;a,b,d=q;dx=a-x;dy=b-y;dz=d-z;run=hypot(dx,dz)
 box(((x+a)*.5,(y+b)*.5,(z+d)*.5),(w,h,hypot(run,dy)),c,kind,atan2(dx,dz),tiltx=-atan2(dy,run))
def lane(p,q,w,c,kind=0,n=1,seed=0):
 x,y,z=p;a,b,d=q
 m=hypot(a-x,d-z)
 dx=(d-z)*.5*w/m;dz=(x-a)*.5*w/m
 quad((x-dx,y,z-dz),(x+dx,y,z+dz),(a+dx,b,d+dz),(a-dx,b,d-dz),c,kind,seed,uv=[(0,0),(1,0),(1,n),(0,n)])
def flat(x,z,w,d,y,c,kind=0,seed=0,rot=0):
 a,b=cos(rot),sin(rot)
 quad(*[(x+j*w*a+i*d*b,y,z+i*d*a-j*w*b) for j,i in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],c,kind,seed)
def ribbon(points,w,c,kind=0,n=1):
 for p,q in zip(points,points[1:]):lane(p,q,w,c,kind,n)
def sig(x,y,z,c='fff2c6',w=1.,mode=0):
 foglights.append((x,y,z,*tint(c),w,float(mode)))
def texton(x,z,w,d,y,j,angle=0):
 flat(x,z,w,d,y,'ffffff',5,j,angle)
def prop(p,dim,c,w=0,ang=0):
 box(p,dim,c,w,ang)
def rotate(p,x,z,ang,y=0):
 u,h,v=p
 return (x+u*cos(ang)+v*sin(ang),y+h,z+v*cos(ang)-u*sin(ang))
def line(points,c,r=.23,n=5):
 for a,b in zip(points,points[1:]):rod(a,b,r,c,n)
def carline(points,count,speed,typ=0,offset=0):
 movers.append((points,count,speed,typ,offset))
solid=np.zeros((2304,2048),dtype='<u2') # 8 m samples near the developed area
def blocker(x,z,w,d,top):
 if top<1:return
 a,b=round((x+10240-w/2)/8),round((z+7168-d/2)/8)
 e,g=round((x+10240+w/2)/8),round((z+7168+d/2)/8)
 if b<0 or a<0 or e>=2048 or g>=2304:return
 area=solid[b:g+1,a:e+1]
 np.maximum(area,round(top),out=area)
def pack():
 stream=bytearray()
 def sendfmt(fmt,*vals):stream.extend(struct.pack('<'+fmt,*vals))
 def arr(a,t='<f4'):
  data=np.asarray(a,dtype=t).tobytes()
  sendfmt('I',len(data));stream.extend(data)
 sendfmt('I',len(parts))
 tc,ic=0,0
 for name,(inst,batch,vis) in parts.items():
  k=name.encode();sendfmt('I',len(k));stream.extend(k)
  sendfmt('f',vis);arr(inst)
  tc+=len(batch[-1])//3+12*len(inst);ic+=len(inst)
  for j,b in enumerate(batch):
   if j==1 and len(b):
    b=np.array(b,dtype='f');lengths=np.linalg.norm(b,axis=1)
    b/=np.maximum(1e-8,lengths)[:,None];b[lengths<1e-8]=[0,1,0]
   arr(b,'<u4' if j==5 else '<f4')
 arr(foglights)
 sendfmt('I',len(movers))
 for points,count,speed,typ,offset in movers:
  sendfmt('IfIf',count,speed,typ,offset)
  arr(points)
 arr(solid,'<u2')
 blob=zlib.compress(stream,5)
 (root/'region.dat').write_bytes(struct.pack('<I',len(stream))+blob)
 print('objects',ic,'triangles',tc,'sections',len(parts),'lights',len(foglights),'traffic routes',len(movers),'size',len(stream),len(blob),flush=True)
# Simple contact and sun shadow atlases for low-altitude scenery.
from PIL import ImageOps
shade_map=Image.new('L',(3072,3072),0)
ao_map=Image.new('L',(3072,3072),0)
shade_brush=ImageDraw.Draw(shade_map)
ao_brush=ImageDraw.Draw(ao_map)
def cs(x,z):return (round((x+10240)*.1875),round((z+7168)*.1875))
def contact(x,z,w,d,h):
 x0=x-w/2;x1=x+w/2;z0=z-d/2;z1=z+d/2
 a=h*.7375;b=-h*.543
 shade_brush.polygon([cs(*p) for p in [(x0,z1),(x1,z1),(x1+a,z1+b),(x1+a,z0+b),(x0+a,z0+b),(x0,z0)]],fill=231)
 ao_brush.rectangle([cs(x0-6,z0-6),cs(x1+6,z1+6)],fill=255)
def shadow_file():
 shade=shade_map.filter(ImageFilter.GaussianBlur(.83))
 softmap=ao_map.filter(ImageFilter.GaussianBlur(2.12))
 Image.merge('RGB',[shade,softmap,shade.filter(ImageFilter.GaussianBlur(2.78))]).save(root/'streets.png')
