"""Extract only the rigged twin exhaust from the full SKYTRACE animated GLB.
Usage: python3 studio/aft_glb.py [input.glb] [output.glb]
The external module is rebased to the midpoint of the four flap pivots.
"""
from pathlib import Path
import struct,json,sys,math,re
from copy import deepcopy
root=Path(__file__).resolve().parents[1]
file=Path(sys.argv[1]) if len(sys.argv)>1 else root/'output'/'SKYTRACE_F22A.glb'
dest=Path(sys.argv[2]) if len(sys.argv)>2 else root/'output'/'F22A_Aft.glb'
dest.parent.mkdir(exist_ok=True,parents=True)
src=file.read_bytes()
assert src[:4]==b'glTF' and src[16:20]==b'JSON'
n=struct.unpack_from('<I',src,12)[0]
j=json.loads(src[20:n+20])
buf=src[n+28:]
destbuf=bytearray()
dst={'asset':{'generator':'SKYTRACE 1.3 / aft assembly','version':'2.0'},'scene':0,'scenes':[{'name':'F-22A exhaust module','nodes':[0]}]}
keys=['nodes','meshes','materials','textures','images','samplers','bufferViews','accessors']
for k in keys:dst[k]=[]
nid={v['name']:i for i,v in enumerate(j['nodes'])}
oldroot=j['scenes'][0]['nodes'][0]
X=[nid['Nozzle'+q+r] for q in ('Top','Base') for r in 'LR']
anchor=[round(sum(j['nodes'][i]['translation'][axis] for i in X)/len(X),5) for axis in range(3)]
dst['nodes'].append({'name':'F22A_Aft','extras':{'Attach_glTF':anchor,'Attach_Blender':[anchor[0],-anchor[2],anchor[1]],'Hint':'Match to F22A at the attach offset. Remove the original aft module if replacing it.'},'children':[]})
ind={}
def copy(k,i):
 key=(k,i)
 if key in ind:return ind[key]
 a=deepcopy(j[k][i])
 nxt=len(dst[k]);ind[key]=nxt
 dst[k].append(a)
 def sub(q,kk,value):
  if kk in q:q[kk]=copy(value,q[kk])
 if k=='bufferViews':
  pos=a.get('byteOffset',0)
  length=a['byteLength']
  destbuf.extend(bytes((-len(destbuf))%4))
  a['byteOffset']=len(destbuf)
  destbuf.extend(buf[pos:pos+length])
  assert a.get('buffer',0)==0
 elif k in ['images','accessors']:sub(a,'bufferView','bufferViews')
 elif k=='textures':
  sub(a,'source','images');sub(a,'sampler','samplers')
 elif k=='materials':
  for block in [a,a.get('pbrMetallicRoughness',{}),*a.get('extensions',{}).values()]:
   for name,value in block.items():
    if name.endswith('Texture'):sub(value,'index','textures')
 elif k=='meshes':
  for p in a['primitives']:
   sub(p,'indices','accessors');sub(p,'material','materials')
   for name in p['attributes']:sub(p['attributes'],name,'accessors')
 elif k=='nodes':
  sub(a,'mesh','meshes')
  if a.get('children'):a['children']=[copy('nodes',x) for x in a['children']]
 return nxt
for i in j['nodes'][oldroot]['children']:
 orig=j['nodes'][i]
 if orig['name'].startswith(('F22A_Boat_tail_','F22A_CentreKeel','F22A_Duct','F22A_Shroud','Nozzle','Exhaust')):
  ii=copy('nodes',i)
  dst['nodes'][0]['children'].append(ii)
  dst['nodes'][ii]['translation']=[orig.get('translation',[0.,0.,0.])[a]-anchor[a] for a in range(3)]
assert len(dst['meshes'])==11 and len(dst['nodes'])==18
dst['animations']=[]
for a in j['animations']:
 if a['name'] not in ('05_FlightControls','13_NozzleInspection'):continue
 out={'name':'01_Vector' if a['name'].startswith('05') else '02_OpenClose','channels':[],'samplers':[]}
 for channel0 in a['channels']:
  ch=deepcopy(channel0)
  node=ch['target']['node']
  if node not in X:continue
  ch['target']['node']=ind['nodes',node]
  smp=deepcopy(a['samplers'][ch['sampler']])
  smp['input']=copy('accessors',smp['input'])
  smp['output']=copy('accessors',smp['output'])
  ch['sampler']=len(out['samplers'])
  out['channels'].append(ch)
  out['samplers'].append(smp)
 assert len(out['channels'])==4
 dst['animations'].append(out)
extensions=sorted(set(e for mat in dst['materials'] for e in mat.get('extensions',{})))
if extensions:dst['extensionsUsed']=extensions
destbuf.extend(bytes((-len(destbuf))%4))
dst['buffers']=[{'byteLength':len(destbuf)}]
js=json.dumps(dst,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*((-len(js))%4)
dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(destbuf)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(destbuf),b'BIN\x00')+destbuf)
assert dest.stat().st_size==len(js)+len(destbuf)+28
print(dest.name,dest.stat().st_size,'bytes', 'original offset',anchor,'meshes',len(dst['meshes']),'tri',sum(dst['accessors'][p['indices']]['count']//3 for item in dst['meshes'] for p in item['primitives']),'maps', [a['name'] for a in dst['images']])
