extends RefCounted
# Fictional radio targets for the exercise ranges.
var cache={}
var mesh
var lit
var sheet
var mt
const CHAR="202832"
const FIN="5e6870"
const PALE="c0c9c6"
const STRIPE="e45b28"

func _init():
	mt=StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo=true
	mt.cull_mode=BaseMaterial3D.CULL_DISABLED
	mt.roughness=.544
	mt.metallic=.317
	lit=StandardMaterial3D.new()
	lit.vertex_color_use_as_albedo=true
	lit.cull_mode=BaseMaterial3D.CULL_DISABLED
	lit.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	lit.emission_enabled=true
	lit.emission=Color(.27,.067,.011)
	for k in ["drone","radar","receiver","truck","drum","projectile","flare","seeker","airliner"]:
		make(k)

func instance(kind:String) -> MeshInstance3D:
	var o=MeshInstance3D.new()
	o.name=kind
	o.mesh=cache[kind]
	if kind=="radar":
		o.add_child(instance("receiver"))
	if kind in ["projectile","flare","seeker","airliner"]:
		o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return o

func tri(a:Vector3,b:Vector3,c:Vector3,col:String,light:=false):
	var normal=(b-a).cross(c-a).normalized()
	if normal.length_squared()<.1:return
	var st=sheet if light else mesh
	st.set_color(Color(col))
	st.set_normal(normal)
	st.add_vertex(a)
	st.add_vertex(c)
	st.add_vertex(b)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,col:String,light:=false):
	tri(a,b,c,col,light);tri(a,c,d,col,light)

func panel(p:Array,off:Vector3,col:String,edge:String):
	for j in range(2,p.size()):
		tri(p[0],p[j-1],p[j],col)
		tri(p[j]+off,p[j-1]+off,p[0]+off,col)
	for i in p.size():
		var k=(i+1)%p.size()
		quad(p[i],p[i]+off,p[k]+off,p[k],edge)

func box(p:Vector3,d:Vector3,color:String,light:=false):
	var ax=[Vector3.RIGHT*d.x*.5,Vector3.UP*d.y*.5,Vector3.BACK*d.z*.5]
	for j in 3:
		for s in [-1,1]:
			var a=p+ax[j]*s
			var b=ax[(j+1)%3]*s
			var e=ax[(j+2)%3]
			quad(a-b-e,a+b-e,a+b+e,a-b+e,color,light)

func rod(p:Vector3,q:Vector3,r:float,c:String,r1:=-1.,n:=10,hot:=false):
	var axis=(q-p).normalized()
	var ex=axis.cross(Vector3.UP if absf(axis.y)<.9 else Vector3.RIGHT).normalized()
	var ey=axis.cross(ex)
	if r1<0:r1=r
	for j in n:
		var k=j*TAU/n
		var a=cos(k)*ex+sin(k)*ey
		k+=TAU/n
		var b=cos(k)*ex+sin(k)*ey
		quad(p+r*a,p+r*b,q+r1*b,q+r1*a,c,hot)
		tri(p,p+r*b,p+r*a,c,hot)
		tri(q,q+r1*a,q+r1*b,c,hot)

func make(k:String):
	mesh=SurfaceTool.new()
	sheet=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	mesh.set_material(mt)
	sheet.set_material(lit)
	match k:
		"drone","airliner":aerial(k)
		"radar","truck","drum":surface_target(k)
		"receiver":receiver()
		"projectile","seeker","flare":
			if k=="flare":
				rod(Vector3.ZERO,Vector3(0,0,.29),.115,STRIPE,.052,8)
				box(Vector3.ZERO,Vector3(.154,.161,.54),"ffdea3",true)
			else:
				rod(Vector3(0,0,-1.85),Vector3(0,0,-1.17),.008,FIN,.113,12)
				rod(Vector3(0,0,-1.165),Vector3(0,0,1.84),.113,PALE,.113,12)
				for j in 4:
					var v=Vector3(cos(j*PI*.5),sin(j*PI*.5),0.)
					tri(Vector3(0,0,1.173),Vector3(0,0,1.779)+v*.341,Vector3(0,0,1.832),FIN)
				box(Vector3(0,0,1.83),Vector3(.184,.184,.038),"ffae46",true)
	var am=mesh.commit()
	sheet.commit(am)
	cache[k]=am

func aerial(k:String):
	if k=="airliner":
		rod(Vector3(0,0,-21),Vector3(0,0,-16),.13,"eff0eb",2.31,17)
		rod(Vector3(0,0,-16),Vector3(0,0,14),2.31,"e9e6dc",2.31,17)
		rod(Vector3(0,0,14),Vector3(0,1,22),2.31,"c5cfd7",.626,17)
		panel([Vector3(0,1,10),Vector3(0,10,20),Vector3(0,10,23),Vector3(0,1,21)],Vector3(.45,0,0),"38506b","d3a156")
		for s in [-1,1]:
			panel([Vector3(0,0,-5),Vector3(21*s,1,8),Vector3(21*s,1,10),Vector3(0,0,4)],Vector3(0,-.51,0),"b6bec5","a6b4bc")
			rod(Vector3(s*8.,-.94,-3),Vector3(s*8.,-.94,2),1.346,"d2d5d4",1.081,15)
			panel([Vector3(0,1,14),Vector3(s*7.,1.3,20),Vector3(s*7.,1.3,22),Vector3(0,1,19)],Vector3(0,-.244,0),"859fab",FIN)
			for j in range(21):
				box(Vector3(s*2.271,.48,-12+j*1.18),Vector3(.09,.49,.476),"393a3f")
			box(Vector3(21*s,.97,8.634),Vector3(.417,.345,.651),"ff4e2b" if s<0 else "47e995",true)
		return
	var profile=[[.09,-.115,-7.91],[1.305,.382,-3.16],[1.687,.713,.858],[1.612,.637,4.698],[.824,.39,6.085]]
	var prior=[]
	for a in profile:
		var row=[]
		for j in 10:
			var u=j*TAU/10.
			var q=Vector3(a[0]*cos(u),sin(u)*maxf(.074,a[1]),a[2])
			row.append(q)
		if prior.size():
			for j in 10:
				var i=(j+1)%10
				quad(prior[j],prior[i],row[i],row[j],FIN if j<5 else CHAR)
		prior=row
	rod(Vector3(0,.228,-4.48),Vector3(0,.77,-1.07),.231,CHAR,.49,14)
	for s in [-1,1]:
		var points=[Vector3(s*.733,.054,-4.775),Vector3(s*8.84,.049,2.634),Vector3(s*8.7,-.084,4.376),Vector3(s*4.486,.04,3.361),Vector3(s*1.069,.191,5.473)]
		panel(points,Vector3.DOWN*.172,FIN,CHAR)
		panel([Vector3(s*6.28,.219,.357),Vector3(s*8.909,.19,2.709),Vector3(s*8.841,.18,4.453),Vector3(s*6.224,.223,3.824)],Vector3.DOWN*.541,STRIPE,"932a1c")
		panel([Vector3(s*1.241,.314,1.231),Vector3(s*3.367,2.722,4.821),Vector3(s*3.356,2.743,5.772),Vector3(s*1.239,.314,5.873)],Vector3(s*.145,0.,0.),CHAR,STRIPE)
		rod(Vector3(s*1.476,.156,-1.181),Vector3(s*1.476,.176,5.548),.544,CHAR,.694,11)
		rod(Vector3(s*1.476,.176,5.55),Vector3(s*1.476,.176,5.87),.565,"e47636",.416,12,true)
		box(Vector3(8.799*s,.14,3.482),Vector3(.197,.266,.452),"ff623c",true)
		box(Vector3(.44*s,.706,.578),Vector3(.195,.286,3.894),"c1c5c2")
	rod(Vector3(0,0,5.373),Vector3(0,0,6.294),.761,CHAR,.521,9)

	# Drone markings, inlet lips, nozzle rings, position lamps and sensor ports.
	for side in [-1.,1.]:
		rod(Vector3(1.476*side,.156,-1.255),Vector3(1.476*side,.156,-1.174),.45,"17232e",.484,14)
		rod(Vector3(1.476*side,.176,5.873),Vector3(1.476*side,.176,5.893),.355,"ffad54",.355,16,true)
		for m in 3:
			var p=Vector3(side*(3.187+m*.52),.134,.216+m*.417)
			rod(p,p+Vector3(side*.56,0.,.486),.063,"98a2a5",.041,5)
			box(Vector3(side*1.474,.713,2.121+m*.346),Vector3(.604,.082,.128),CHAR)
		box(Vector3(side*7.22,.261,3.163),Vector3(.505,.068,.822),PALE)
		box(Vector3(side*1.458,.775,1.123),Vector3(.184,.131,.19),"ff4842" if side<0 else "45efaf",true)
	rod(Vector3(0,.076,-6.27),Vector3(0,.147,-5.829),.216,CHAR,.345,12)
	rod(Vector3(0,.127,-6.329),Vector3(0,.13,-6.265),.124,"c05a29",.135,12,true)

func receiver():
	# Only the rotating assembly turns. The ladder, equipment and rails stay fixed.
	box(Vector3(0,19.3,0),Vector3(3.,7.4,2.75),"404b50")
	box(Vector3(0,24.,0),Vector3(22.,9.7,1.75),CHAR)
	for j in 8:
		var x=j*2.61-9.17
		for h in 4:
			var y=20.5+h*2.322
			box(Vector3(x,y,-.968),Vector3(2.497,2.173,.312),"707d75" if (j+h)%3 else "818b81")
			box(Vector3(x,y-.768,-1.151),Vector3(2.256,.135,.105),"3b4a4c")
			box(Vector3(x,y,.956),Vector3(2.503,2.121,.237),"394449" if (j+h)%3 else "485355")
		box(Vector3(x+1.284,24.,1.127),Vector3(.178,9.215,.373),"8d978a")
	for h in [-1.,1.]:
		box(Vector3(0.,24.+h*4.682,0.),Vector3(22.14,.443,2.71),"abb3a9")
		box(Vector3(h*10.631,24.,-.05),Vector3(.636,9.761,2.739),"a25632")
		rod(Vector3(0,23.87,2.05),Vector3(h*10.24,28.59,1.546),.167,"aab9b9")
		rod(Vector3(0,23.87,2.05),Vector3(h*10.24,19.48,1.546),.167,"808d88")
		rod(Vector3(h*1.59,16.441,.017),Vector3(h*7.702,23.84,1.699),.281,"5a6965")
		box(Vector3(h*10.608,28.991,0.),Vector3(.279,.28,.335),"ffc647",true)
		rod(Vector3(h*3.579,28.61,0.),Vector3(h*3.579,31.42,0.),.067,CHAR)
	box(Vector3(0,24.,1.694),Vector3(3.42,4.82,1.312),"626c63")
	for i in 6:box(Vector3(0,22.681+.48*i,2.381),Vector3(2.724,.192,.181),CHAR)
	rod(Vector3(0,27,0),Vector3(0,34.,0),.193,PALE)
	rod(Vector3(0,33.8,0),Vector3(0,34.22,0),.443,CHAR)
	box(Vector3(0,34.35,0),Vector3(.676,.764,.732),"ff3030",true)

func surface_target(k:String):
	if k=="truck":
		box(Vector3(0,2.856,0),Vector3(6.78,2.615,17.66),"535841")
		box(Vector3(0,5.3,-5.682),Vector3(6.97,3.94,5.92),"827958")
		box(Vector3(0,7.328,-5.733),Vector3(7.164,.358,6.244),"625f46")
		box(Vector3(0,2.04,-8.98),Vector3(7.495,.784,.714),CHAR)
		for j in 5:box(Vector3(0,2.74+j*.383,-8.79),Vector3(3.29,.215,.36),"2a3131")
		for s in [-1.,1.]:
			box(Vector3(s*1.681,5.986,-8.719),Vector3(3.073,1.57,.37),"223745")
			box(Vector3(s*3.496,5.955,-5.914),Vector3(.157,1.614,3.73),"223745")
			box(Vector3(s*3.823,5.977,-8.471),Vector3(.79,.898,.352),CHAR)
			box(Vector3(s*3.536,3.856,.304),Vector3(.783,.331,17.375),"7d7b5d")
			for j in 4:
				var p=Vector3(s*3.051,1.68,-5.99+4.11*j)
				rod(p,p+Vector3(s*.917,0,0),1.677,"222529",1.677,16)
				rod(p+Vector3(s*.92,0,0),p+Vector3(s*1.026,0,0),.962,"676756",.893,16)
				rod(p+Vector3(s*1.03,0,0),p+Vector3(s*1.124,0,0),.471,CHAR,.41,12)
			for j in 2:
				var p=Vector3(s*1.472,4.82+j*1.94,6.81)
				var a=Vector3(0.,4.221,-9.61)
				rod(p,p+a,.927,"757966",.927,14)
				for t in [.041,.234,.743,.959]:rod(p+a*t,p+a*(t+.043),.998,CHAR,.997,14)
				rod(p+a,p+1.031*a,.844,"303a3b",.851,14)
				rod(p,p-.029*a,.859,"434539",.83,14)
			box(Vector3(s*2.517,3.103,-9.),Vector3(.94,.61,.283),"ffe0aa",true)
			box(Vector3(s*2.666,2.685,8.928),Vector3(.834,.433,.21),"f6542a",true)
			rod(Vector3(3*s,5,-3.),Vector3(3*s,13,-3.),.071,CHAR)
			box(Vector3(s*2.615,4.882,4.115),Vector3(.735,1.491,6.146),"555745")
		return
	var r=11.4 if k=="drum" else 7.56
	rod(Vector3.ZERO,Vector3(0,11.53,0),r,"8b9797",r,24)
	for i in [0.,3.76,7.202,8.63,11.364]:
		rod(Vector3(0,i,0),Vector3(0,i+.264,0),r+.197,"465056",r+.197,24)
	rod(Vector3(0,7.46,0),Vector3(0,8.623,0),r+.169,"c06437",r+.169,24)
	rod(Vector3(0,11.631,0),Vector3(0,12.627,0),r,"707a75",r*.815,24)
	var prior=Vector3(0,13.94,r*.843)
	for j in range(1,25):
		var a=j*TAU/24.
		var offset=Vector3(sin(a),0,cos(a))
		var next=offset*r*.843+Vector3.UP*13.94
		rod(next,prior,.087,"c8af62",.087,6)
		rod(next,next-Vector3.UP*1.456,.087,"c7bd94",.087,6)
		prior=next
		rod(offset*r+Vector3.UP*.13,offset*r+Vector3.UP*7.33,.128,"596462",.128,6)
	for h in [-.571,.571]:
		rod(Vector3(h,.02,r+.49),Vector3(h,13.56,r+.49),.123,"515d60",.123,7)
	for j in 17:box(Vector3(0,.51+j*.767,r+.49),Vector3(1.173,.149,.203),"d3b260")
	for m in [-1.,1.]:
		box(Vector3(m*1.934,3.452,-r+.134),Vector3(3.84,6.819,.516),"525a60")
		box(Vector3(m*1.937,3.345,-r-.134),Vector3(3.467,6.156,.161),"687479")
		box(Vector3(m*2.112,5.162,-r-.243),Vector3(1.557,.795,.34),CHAR)
		box(Vector3(m*(r*.823),1.769,r*.604),Vector3(2.471,3.594,2.7),"596462")
		box(Vector3(m*(r*.823),3.543,r*.604),Vector3(2.712,.274,2.884),"aeb4ae")
	if k=="radar":
		for y in [12.566,14.16,15.352]:rod(Vector3(0,y,0),Vector3(0,y+1.509,0),4.44 if y==12.566 else 3.491,"445256" if y!=14.16 else "928a77",3.774,18)
	else:
		rod(Vector3(0,12.63,0),Vector3(0,13.659,0),2.531,"494e50",2.252,18)
		box(Vector3(0,14.,0),Vector3(.741,.89,.741),"ff7241",true)
