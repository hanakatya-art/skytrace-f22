import os,sys,math,bpy,random
from pathlib import Path
from math import sqrt,sin,cos,pi,atan2,asin,radians,exp,tau
from mathutils import Vector as V,Matrix,Euler
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.render.engine='CYCLES'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
scene.render.use_file_extension=True
scene.render.film_transparent=False
scene.cycles.samples=8
scene.cycles.use_denoising=False
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=8
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.06
scene.render.fps=30
scene.frame_end=420
rnd=random.Random(103)
def col(s):
 rgb=bytes.fromhex(s)
 return tuple((v/255.)**2.2 for v in rgb)+(1.,)
mt={};uvs={};nodes={};piv={};blocks={};bins={};registry={}
def material(name,hx,metal=.35,rough=.4,tex='',mapping='body',emit=0.,alpha=1.):
 m=bpy.data.materials.new(name)
 m.diffuse_color=col(hx)[:3]+(alpha,)
 m.metallic=metal;m.roughness=rough
 m.use_nodes=True;n=m.node_tree.nodes;link=m.node_tree.links.new
 p=n.get("Principled BSDF")
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Base Color'].default_value=col(hx)
 if alpha<1.:
  p.inputs['Alpha'].default_value=alpha;m.surface_render_method='BLENDED'
  m.use_backface_culling=True
  p.inputs['Coat Weight'].default_value=.34
  p.inputs['Coat Roughness'].default_value=.12
 if tex:
  t=n.new('ShaderNodeTexImage');t.location=(-550,250)
  t.image=bpy.data.images.load(str(W/'maps'/(tex+'.png')),check_existing=True)
  link(t.outputs[0],p.inputs['Base Color'])
  uvs[m]=mapping
 if emit>0:
  if tex:link(t.outputs[0],p.inputs['Emission Color'])
  else:p.inputs['Emission Color'].default_value=col(hx)
  p.inputs['Emission Strength'].default_value=emit
 mt[name]=m
 return m
family=globals().get('AIR_ID','F22A')
center=globals().get('S_CENTER',9.46)
pak=family=='Su57'
skin=material('01 | Север • pixel','8191a4',.31,.475,'Boreal','pak') if pak else material('01 | Have Grey','909ba6',.47,.415,'Strata')
under=material('02 | Belly','939fa7',.42,.49)
rim=material('03 | RAM edge','b4bcc3',.34,.41)
alm=material('04 | Tapes','a4aeb7',.34,.41)
dove=material('05 | Light grey','a7b2ba',.4,.44)
slate=material('06 | Mottled titanium','647381',.49,.455)
side=material('07 | Side coating','828e99',.40,.47)
finmat=material('08 | Сокол • fins','748ba3',.28,.5,'Falcon','empennage') if pak else material('08 | Tail code','88939f',.39,.435,'Tail','fin')
radome=material('09 | Nose','8c9498',.18,.49)
fine=material('11 | Panel seams','57616c',.38,.48)
seam=material('12 | Shadow gaps','2b333c',.32,.52)
nearblk=material('13 | Carbon','11161b',.26,.565)
rub=material('14 | Rubber','1c1d21',.05,.74)
steel=material('16 | Hardened steel','77848a',.78,.22)
titan=material('17 | Titanium','746d67',.77,.32)
iron=material('18 | Dull steel','45474c',.68,.39)
nick=material('19 | Nickel','afb7bb',.82,.20)
bronze=material('20 | Burnished alloy','735c4a',.68,.315)
chalk=material('21 | Ceramic','dfe4e5',.25,.44)
cavity=material('22 | Satin white','b9c3bf',.26,.52)
orange=material('23 | Safety','d48126',.28,.35)
yellow=material('24 | Handle','ffcb4e',.1,.44)
red=material('25 | Egress','a04331',.18,.39)
olive=material('26 | Canvas','575741',.07,.8)
smoke=material('27 | Smoked lens','192d38',.52,.13)
gold=material('28 | Gold iridium','866834',.78,.115,alpha=.38)
headup=material('29 | HUD combiner','528276',.34,.22,alpha=.27)
phos=material('31 | Phosphor','b5c7a1',.11,.36,emit=.42)
ledG=material('32 | Starboard','1bf5a2',.1,.20,emit=2.5)
ledR=material('33 | Port','ff3921',.1,.20,emit=2.5)
ledW=material('34 | Strobe','def6ff',.1,.20,emit=2.15)
mark=material('35 | Tonal print','39444e',.12,.53)
teal=material('36 | Panel light','8deee7',.09,.4,emit=.92)
soft=material('37 | Cushion','393e34',.05,.77)
visor=material('38 | Pilot visor','202e34',.72,.105)
screens=[material('Display_'+str(i),'36515b',.07,.32,'MFD','mfd'+str(i),.8) for i in range(4)]
def world(v):return V((v[0],center-v[1],v[2]))
def delta(v):return V((v[0],-v[1],v[2]))
def mix(a,b,t):return a+(b-a)*t
def blend(a,b,t):return V(a).lerp(V(b),t)
def sat(x):return min(1.,max(x,0.))
def smooth(t):
 t=sat(t);return t*t*(3.-2.*t)
def between(a,b,n):return [mix(a,b,i/(n-1)) for i in range(n)]
def knots(q,rows):
 if q<=rows[0][0]:return rows[0][1:]
 for a,b in zip(rows,rows[1:]):
  if q<=b[0]:
   u=(q-a[0])/(b[0]-a[0])
   return [mix(x,y,u) for x,y in zip(a[1:],b[1:])]
 return rows[-1][1:]
def herm(q,rows):
 # monotone cubic with clamped outer slopes
 if q<=rows[0][0] or q>=rows[-1][0]:return knots(q,rows)
 for k,(r1,r2) in enumerate(zip(rows,rows[1:])):
  if q>r2[0]:continue
  r0=rows[max(0,k-1)];r3=rows[min(len(rows)-1,k+2)]
  h=r2[0]-r1[0];t=(q-r1[0])/h
  vals=[]
  for i in range(1,len(r1)):
   y1=r1[i];y2=r2[i];s=(y2-y1)/h
   left=(y1-r0[i])/(r1[0]-r0[0]) if k else s
   right=(r3[i]-y2)/(r3[0]-r2[0]) if r3!=r2 else s
   m=0. if left*s<=0 else 2*s*left/(s+left)
   n=0. if s*right<=0 else 2*right*s/(right+s)
   vals.append(mix(y1,y2,smooth(t))+h*t*(1-t)*((1-t)*m-t*n))
  return vals
def collection(name):
 if name not in bins:
  c=bpy.data.collections.new(name);scene.collection.children.link(c);bins[name]=c
 return bins[name]
group='';sub='';unit=''
def joint(name,loc=(0,center,0),parent=family,cat=None):
 global group,sub,unit
 if cat:group=cat
 unit=name;sub='Body'
 assert name not in nodes,name
 obj=bpy.data.objects.new(name,None);collection(group).objects.link(obj)
 nodes[name]=obj;piv[name]=V(loc)
 obj.empty_display_type='PLAIN_AXES';obj.empty_display_size=.115
 if parent:
  obj.parent=nodes[parent]
  obj.location=delta(piv[name]-piv[parent])
 else:obj.location=world(loc)
 return obj
def use(name,section='Body',cat=None):
 global group,unit,sub
 unit=name;sub=section
 if cat:group=cat
def label(k):
 global sub
 sub=k
def partkey():return (group,unit,sub)
def batch():
 key=partkey()
 if key not in blocks:blocks[key]=[[],[],[],[],[]]
 return blocks[key]
def put(vs,fs,m,sm=False,rev=False,uv=None):
 v,f,ms,sh,tex=batch();i=len(v)
 v.extend(vs);tex.extend(uv or [None]*len(vs))
 for j,face in enumerate(fs):
  if not rev:face=face[::-1]
  f.append(tuple(i+l for l in face));ms.append(m if not callable(m) else m(j));sh.append(sm)
def poly(ps,m,rev=False,uv=None):put(ps,[tuple(range(len(ps)))],m,False,rev,uv)
def grid(rows,m,rev=False,sm=True,loop=False,caps=False,uv=None):
 n=len(rows);d=len(rows[0]);w=d if loop else d-1
 pts=[p for row in rows for p in row]
 fs=[]
 for i in range(n-1):
  for j in range(w):
   a=i*d+j;b=i*d+(j+1)%d
   fs.append((a,b,b+d,a+d))
 put(pts,fs,m if not callable(m) else lambda t:m(t//w,t%w),sm,rev,uv)
 if caps:
  poly(rows[0],m if not callable(m) else m(0,0),not rev);poly(rows[-1],m if not callable(m) else m(n-2,w-1),rev)
def basis(axis):
 n=V(axis).normalized();u=(V((0,0,1)) if abs(n.z)<.91 else V((0,1,0))).cross(n).normalized()
 return u,n.cross(u).normalized(),n
def lathe(c,axis,pairs,m,n=16,sm=True,caps=True,phase=0):
 u,v,z=basis(axis);c=V(c);rows=[]
 for l,r in pairs:rows.append([c+z*l+(u*cos(j*tau/n+phase)+v*sin(j*tau/n+phase))*r for j in range(n)])
 grid(rows,m,sm=sm,loop=True,caps=caps)
def pipe(a,b,r,m,n=10,r2=None,caps=True):
 a=V(a);b=V(b);t=b-a
 if t.length<.00001:return
 lathe(a,t,[(0,r),(t.length,r if r2==None else r2)],m,n,caps=caps)
def wire(pts,r,m,n=5,loop=False):
 p=[V(a) for a in pts]
 if len(p)<2:return
 rows=[];x=None
 for i,a in enumerate(p):
  before=(p[(i-1)%len(p)] if i or loop else p[0])
  after=(p[(i+1)%len(p)] if i<len(p)-1 or loop else p[-1])
  normal=(after-before).normalized()
  if x is None or abs(x.dot(normal))>.95:x=basis(normal)[0]
  else:x=(x-normal*x.dot(normal)).normalized()
  y=normal.cross(x)
  rows.append([a+(x*cos(j*tau/n)+y*sin(j*tau/n))*r for j in range(n)])
 if loop:rows.append(rows[0])
 grid(rows,m,loop=True)
def box(c,w,m,bev=.0,rot=(0,0,0),top=1.,shift=(0,0)):
 a,b,d=[x*.5 for x in w];rot=Euler(rot).to_matrix() if type(rot)!=Matrix else rot
 o=V(c);q=min(a*.68,b*.68,bev);h=min(d*.4,q*.58)
 rows=[]
 for z,f in ([(-d,h),(-d+h,0),(d-h,0),(d,h)] if bev else [(-d,0),(d,0)]):
  t=(z+d)/(2*d)
  j=(a-f)*mix(1.,top,t);k=(b-f)*mix(1.,top,t)
  corn=q-f*.75
  pts=[(j-corn,k),(-j+corn,k),(-j,k-corn),(-j,-k+corn),(-j+corn,-k),(j-corn,-k),(j,-k+corn),(j,k-corn)] if bev else [(j,k),(-j,k),(-j,-k),(j,-k)]
  rows.append([o+rot@V((x+shift[0]*(t-.5),y+shift[1]*(t-.5),z)) for x,y in pts])
 grid(rows,m,sm=False,loop=True,caps=True)
def ball(c,r,m,n=14,k=9,rotation=None):
 a,b,d=r;rows=[]
 for t in between(-pi/2+.01,pi/2-.01,k):
  row=[]
  for i in range(n):
   q=V((a*cos(t)*cos(tau*i/n),b*cos(t)*sin(tau*i/n),d*sin(t)))
   row.append(V(c)+(rotation@q if rotation else q))
  rows.append(row)
 grid(rows,m,loop=True,caps=True)
def ring(c,axis,R,r,m,n=24,k=7):
 u,v,z=basis(axis)
 pts=[V(c)+(u*cos(j*tau/n)+v*sin(j*tau/n))*R for j in range(n)]
 wire(pts,r,m,n=k,loop=True)
def plate(pts,offs,m,trim=None):
 a=[V(p) for p in pts];o=V(offs)
 b=[p+o for p in a]
 rev=((a[1]-a[0]).cross(a[2]-a[1])).dot(o)<0.
 grid([a,b],trim or m,rev,False,True)
 poly(a,m,not rev);poly(b,m,rev)
def make_all():
 total=0
 for (bucket,key,tag),(verts,faces,materials,sh,uv) in blocks.items():
  me=bpy.data.meshes.new(key+' '+tag)
  me.from_pydata([delta(V(q)-piv[key]) for q in verts],[],faces)
  ob=bpy.data.objects.new(key+'_'+tag,me);collection(bucket).objects.link(ob)
  ob.parent=nodes[key];ob.location=(0,0,0)
  registry[(key,tag)]=ob
  mm=list(dict.fromkeys(materials))
  for mat in mm:me.materials.append(mat)
  lookup={m:j for j,m in enumerate(mm)}
  me.polygons.foreach_set('material_index',[lookup[m] for m in materials])
  me.polygons.foreach_set('use_smooth',sh)
  if any(m in uvs for m in mm):
   layer=me.uv_layers.new(name='Coating')
   coords=[]
   for face,mat in zip(faces,materials):
    how=uvs.get(mat,'body')
    for j in face:
     if uv[j] is not None:s,t=uv[j]
     else:
      x,a,z=verts[j]
      if how=='pak':
       s=x/15.+.5;t=1.-(a+.25)/20.8
      elif how=='empennage':
       s=(a-13.8)/5.1;t=(z+.15)/2.75
      elif how.startswith('heat'):
       tile=int(how[-1])
       across=sat(.5+(abs(x)-.906)/1.369)
       k=sat(abs((x-.906 if x>=0. else x+.906)/.648))
       coord=(a-16.247)/(1.017-.456*k)
       if tile==0:coord=(a-15.046)/1.204
       s=(tile%2+.015+.97*across)*.5
       t=1.-(tile//2+.015+.97*sat(coord))*.5
      elif how=='fin':
       s=(a-11.55)/6. if x<0 else (17.648-a)/6.
       t=(z+.4)/3.8
      else:s=x/14.4+.5;t=1.-(a+.45)/19.8
     coords.extend((s,t))
   layer.data.foreach_set('uv',coords)
  me.update()
  total+=sum((len(f)-2) for f in faces)
 print('AIRFRAME |',len(blocks),'mesh groups |',total,'triangles',flush=True)
joint(family,parent=None,cat='01   /   Airframe')
