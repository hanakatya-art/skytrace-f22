"""Produce a standalone reusable animation library without touching the runtime's static rig."""
from pathlib import Path
import json, struct, math, os
from math import cos,sin,radians
from itertools import chain
BASE = Path(__file__).resolve().parent.parent
file = BASE/'project/aircraft/F22A.glb'
out = BASE/'output'/'SKYTRACE_F22A.glb'
out.parent.mkdir(exist_ok=True)
src=file.read_bytes()
assert src[:4]==b'glTF' and src[16:20]==b'JSON'
n=struct.unpack_from('<I',src,12)[0]
j=json.loads(src[20:n+20])
data=bytearray(src[n+28:])
ids={v['name']:i for i,v in enumerate(j['nodes'])}
def base(name,attr):
 return j['nodes'][ids[name]].get(attr,[0,0,0] if attr=='translation' else [1,1,1] if attr=='scale' else [0,0,0,1])
def addbuf(rows,typ):
 rows=list(rows)
 while len(data)%4:data.append(0)
 start=len(data)
 vals=tuple(chain.from_iterable(rows))
 data.extend(struct.pack('<%df'%len(vals),*vals))
 view=len(j['bufferViews'])
 j['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(data)-start))
 idx=len(j['accessors'])
 record=dict(bufferView=view,componentType=5126,count=len(rows),type=typ)
 if typ=='SCALAR':
  record.update(min=[min(vals)],max=[max(vals)])
 j['accessors'].append(record)
 return idx
def keyrange(t,keys):
 for a,b in zip(keys,keys[1:]):
  if t<=a[0]:return a[1]
  if t<=b[0]:
   u=(t-a[0])/(b[0]-a[0])
   return a[1]+(b[1]-a[1])*u*u*(3-2*u)
 return keys[-1][1]
def qrot(axis,r):
 an=radians(r/2.)
 a=[0.,0.,0.,cos(an)]
 a[axis]=sin(an);return a
def arm(k):return -1 if k=='L' else 1
j['animations']=[]
class Clip:
 def __init__(self,k,seconds,rate=15):
  self.val={}
  self.ts=[seconds*i/max(1,round(seconds*rate)) for i in range(round(seconds*rate)+1)]
  self.mesh=dict(name=k,samplers=[],channels=[])
  j['animations'].append(self.mesh)
 def add(self,t,tag,path,v):
  self.val.setdefault((tag,path),[]).append(v)
 def turn(self,t,obj,axis,theta):
  self.add(t,obj,'rotation',qrot(axis,theta))
 def shift(self,t,obj,d):
  self.add(t,obj,'translation',[x+y for x,y in zip(base(obj,'translation'),d)])
 def seal(self):
  clk=addbuf(([v] for v in self.ts),'SCALAR')
  for (obj,tag),row in self.val.items():
   assert len(row)==len(self.ts)
   if tag=='rotation':
    assert max(abs(1.-sum(u*u for u in v)) for v in row)<1e-6
   out=addbuf(row,'VEC4' if tag=='rotation' else 'VEC3')
   channel=len(self.mesh['samplers'])
   self.mesh['samplers'].append(dict(input=clk,output=out,interpolation='LINEAR'))
   self.mesh['channels'].append(dict(sampler=channel,target=dict(node=ids[obj],path=tag)))
def gear(c,t,d,leg):
 c.turn(t,'NoseLeg',0,69.*(1.-leg))
 for tag in 'LR':
  s=arm(tag)
  c.turn(t,'Leg'+tag,0,-65.*(1.-leg))
  c.shift(t,'Leg'+tag,[.215*s*leg,-.117*leg,.082*leg])
  c.turn(t,'NoseLeaf'+tag,2,s*95*d)
  c.turn(t,'GearLeaf'+tag,2,s*107*d)
def controls(c,t,a,r,h,fl=0,jet=0):
 for tag in 'LR':
  s=arm(tag)
  c.turn(t,'Slab'+tag,0,-15*a-5*s*r+fl*1.93)
  c.turn(t,'Rudder'+tag,1,-17*h)
  c.turn(t,'Slat'+tag,0,-9*fl-4*abs(a))
  c.turn(t,'Roll'+tag,0,9*fl-15*s*r)
  c.turn(t,'Flap'+tag,0,21*fl)
  c.turn(t,'NozzleTop'+tag,0,-9*a-3.88*jet)
  c.turn(t,'NozzleBase'+tag,0,-9*a+3.88*jet)
 c.turn(t,'Stick',0,-6.6*a)
 c.turn(t,'Helmet',1,-14.*r)
def bay(c,t,d,sides='LR'):
 for tag in sides:
  s=arm(tag)
  c.turn(t,'BayInner'+tag,2,-s*86*d)
  c.turn(t,'BayOuter'+tag,2,s*105*d)
def rails(c,t,d,r,sides='LR',payload=True):
 for tag in sides:
  s=arm(tag)
  c.turn(t,'SideDoor'+tag,2,s*134*d)
  for n in range(2):
   name='Jack%d'%n+tag
   c.turn(t,name,2,s*64.5*r)
   c.add(t,name,'scale',[1,1+2.55*r,1])
  c.shift(t,'Rail'+tag,[s*.806*r,-.063*r,0])
  if payload:c.shift(t,'Dart'+tag,[s*.806*r,-.063*r,0])
c=Clip("01_Inspection",12.)
for t in c.ts:
 e=lambda *a:keyrange(t,a)
 a=e((0,0),(.6,.73),(1,-.581),(1.32,0))
 r=e((0,0),(.6,-.91),(1,1.),(1.32,0))
 d=e((0,0),(1.29,0),(1.61,1),(4.92,1),(5.32,0))
 l=e((0,0),(1.61,0),(2.29,1),(4.17,1),(4.92,0))
 v=e((0,0),(2.4,0),(3.19,1),(3.66,1),(4.17,0))
 b=e((0,0),(5.53,0),(6.1,1),(10.12,1),(10.87,0))
 z=e((0,0),(6.26,0),(6.91,1),(9.7,1),(10.12,0))
 gear(c,t,d,l);controls(c,t,a,r,r,l,0.)
 c.turn(t,'Canopy',0,31*v)
 bay(c,t,b);rails(c,t,b,z)
c.seal()
for op in [0,1]:
 c=Clip("02_GearDown" if not op else "03_GearUp",2.)
 for tt in c.ts:
  t=2.-tt if op else tt
  gear(c,t,keyrange(t,[(0,0),(.537,1)]),keyrange(t,[(0,0),(.54,0),(2,1)]))
 c.seal()
c=Clip("04_OpenCanopy",1.45)
for t in c.ts:c.turn(t,"Canopy",0,31*keyrange(t,[(0,0),(1.45,1)]))
c.seal()
c=Clip("05_FlightControls",5.2)
for t in c.ts:
 v=lambda n:sin(math.tau*(t-n)) if n<t<n+1. else 0.
 controls(c,t,v(0),v(1),v(2),max(0.,v(3)),max(0.,v(4)))
c.seal()
c=Clip("06_WeaponsBay",1.31)
for t in c.ts:
 d=keyrange(t,[(0,0),(.65,1)])
 bay(c,t,d);rails(c,t,d,keyrange(t,[(0,0),(.66,0),(1.31,1)]))
c.seal()
for k,slot in enumerate(['Dart','Fox','Hammer']):
 for tag in 'LR':
  side=arm(tag)
  c=Clip("%02d_%s_%s"%(7+2*k+int(tag=='R'),['AIM9X','AIM120C','GBU32'][k],tag),2.8,24)
  release=.923 if k==0 else .549
  for t in c.ts:
   d=keyrange(t,[(0,0),(.524,1.),(1.61,1.),(2.18,0)])
   r=keyrange(t,[(0,0),(.539,0),(.896,1.),(1.214,1.),(1.6,0)])
   u=max(0.,t-release)
   accel=max(0.,u-.276)
   if k==0:
    rails(c,t,d,r,tag,False)
    v=[side*(.806*(1. if u>0 else r)+.39*u+accel*.8),-.063*(1. if u>0 else r)-.63*min(1.,u/.313),-23.45*accel**2]
   else:
    bay(c,t,d,tag)
    v=[side*.09*u,-3.89*u-3.13*u*u,u*.691] if k==2 else [side*.194*u,-min(2.98*u,2.716)-accel*.39,-30.16*accel**2+min(.295,.776*u)]
   c.shift(t,slot+tag,v)
   c.turn(t,slot+tag,0, -min(u*u*9.52,34) if k==2 else min(6.,accel*2.3))
  c.seal()
c=Clip('13_NozzleInspection',3.4,30)
for t in c.ts:
 op=keyrange(t,[(0.,0.),(.93,1.),(2.29,1.),(3.4,0.)])
 for tag in 'LR':
  c.turn(t,'NozzleTop'+tag,0,-56.*op)
  c.turn(t,'NozzleBase'+tag,0,56.*op)
c.seal()
j['asset']['generator']='Skytrace • Blender 4.3 / game clip library'
j['scenes'][0]['name']='F22A 06-112'
j['buffers'][0]['byteLength']=len(data)
js=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*((-len(js))%4)
assert len(data)%4==0
head=struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')
out.write_bytes(head+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
assert out.stat().st_size==len(js)+len(data)+28
print('GLB',out.stat().st_size,'nodes',len(ids),'meshes',len(j['meshes']),'clips',len(j['animations']))
print([a['name'] for a in j['animations']])
