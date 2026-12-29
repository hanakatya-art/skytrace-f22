extends Node3D
var island
var buf:=StreamPeerBuffer.new()
var batch_mat
var detail_mat
var light_mat
var blocks=[]
var heights:=PackedByteArray()
var lanes=[]
var controls=[]
var forests=[]
var density=1
var current=Vector3.ZERO
var elapsed:=0.
var base_node:Node3D
var cube:=BoxMesh.new()

func take() -> PackedByteArray:
	var length=buf.get_u32()
	if length==0:return PackedByteArray()
	return buf.get_data(length)[1]

func build(geo):
	name="Haeon • Civil works"
	island=geo
	var params={"streets":load("res://terrain/streets.png"),"detail":load("res://terrain/aggregate.png"),"apron":load("res://terrain/apron.png")}
	detail_mat=island.shaded("districts",params)
	params["instanced"]=true
	batch_mat=island.shaded("districts",params)
	light_mat=island.shaded("lamps")
	light_mat.render_priority=2
	var file=FileAccess.get_file_as_bytes("res://terrain/region.dat")
	var raw=file.slice(4).decompress(file.decode_u32(0),FileAccess.COMPRESSION_DEFLATE)
	buf.data_array=raw
	for j in buf.get_u32():
		var group=Node3D.new()
		group.name=take().get_string_from_utf8()
		add_child(group)
		if j==0:base_node=group
		var radius=buf.get_float()
		var data=take().to_float32_array()
		if data.size():
			var inst=batch(group,cube,batch_mat,data)
			inst.visibility_range_end=radius
			inst.visibility_range_end_margin=280.
		var arr=[]
		arr.resize(Mesh.ARRAY_MAX)
		for kind in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:
			var a=take()
			if a.is_empty():continue
			match kind:
				Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL:arr[kind]=a.to_vector3_array()
				Mesh.ARRAY_COLOR:arr[kind]=a.to_color_array()
				Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2:arr[kind]=a.to_vector2_array()
				Mesh.ARRAY_INDEX:arr[kind]=a.to_int32_array()
		if arr[Mesh.ARRAY_VERTEX]!=null:
			var mesh=ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
			var g=MeshInstance3D.new()
			g.mesh=mesh
			g.name="Infrastructure"
			g.material_override=detail_mat
			g.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			group.add_child(g)
			g.visibility_range_end=radius
			g.visibility_range_end_margin=250.
	var dots=take().to_float32_array()
	var data0=PackedFloat32Array()
	for k in range(0,dots.size(),8):
		data0.append_array(PackedFloat32Array([1,0,0,dots[k],0,1,0,dots[k+1],0,0,1,dots[k+2],dots[k+3],dots[k+4],dots[k+5],1,dots[k+6],dots[k+7],0,0]))
	var lights=batch(self,QuadMesh.new(),light_mat,data0)
	lights.name="Aerodrome and city lights"
	lights.extra_cull_margin=25.
	for i in buf.get_u32():
		var count=buf.get_u32()
		var speed=buf.get_float()
		var type=buf.get_u32()
		var ofs=buf.get_float()
		var pts=take().to_vector3_array()
		lanes.append([pts,count,speed,type,ofs])
	heights=take()
	buf=null
	start_forest()
	start_traffic()

func batch(group:Node3D,mesh:Mesh,mat:Material,data:PackedFloat32Array)->MultiMeshInstance3D:
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.use_colors=true
	mm.mesh=mesh
	mm.instance_count=data.size()/20
	mm.buffer=data
	var obj=MultiMeshInstance3D.new()
	obj.multimesh=mm
	obj.material_override=mat
	obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	group.add_child(obj)
	return obj

func obstruction(x:float,z:float)->float:
	var ix=roundi((x+10240.)*.125)
	var iz=roundi((z+7168.)*.125)
	if ix<0 or iz<0 or ix>=2048 or iz>=2304:return 0.
	return heights.decode_u16(2*(ix+iz*2048))

func lighting():
	pass

func update_lod(pos:Vector3,q:int):
	current=pos
	density=q
	for f in forests:
		var d:float=Vector2(pos.x,pos.z).distance_to(f[1])
		f[0].visible=d<8550. and pos.y<6852
		if f[0].visible:
			var keep:float=clampf((8130.-d)*.00027,.16,1.)
			f[0].multimesh.visible_instance_count=int(f[2]*keep*[.32,.818,1.][q])
	update_traffic()

func step(delta:float):
	elapsed+=delta
	if elapsed-last_move>.082 and current.y<2170.:update_traffic()

var traffic_object:MultiMeshInstance3D
var last_move:float=-99.
var anchors:Node3D

func start_forest():
	var f=FileAccess.get_file_as_bytes("res://terrain/trees.dat")
	buf=StreamPeerBuffer.new()
	buf.data_array=f.slice(4).decompress(f.decode_u32(0),FileAccess.COMPRESSION_DEFLATE)
	var m=island.shaded("trees",{"cover":load("res://terrain/canopies.png")})
	var mesh=QuadMesh.new()
	var cluster=Node3D.new()
	cluster.name="Conifers and broadleaf"
	add_child(cluster)
	for i in buf.get_u32():
		var n=buf.get_u32()
		var pivot=Vector2(buf.get_float(),buf.get_float())
		var raw=take().to_float32_array()
		var o=batch(cluster,mesh,m,raw)
		o.custom_aabb=AABB(Vector3(pivot.x-1600.,-120.,pivot.y-1600.),Vector3(3200.,1912.,3200.))
		forests.append([o,pivot,n])
		o.visible=false
	buf=null

func start_traffic():
	var types=[Color("acb3b5"), Color("315172"),Color("be342c"), Color("384344"),Color("e2dccc"),Color("c48832")]
	var rng=RandomNumberGenerator.new()
	rng.seed=25437
	anchors=Node3D.new()
	anchors.name="Ferry lines"
	add_child(anchors)
	var max_count=0
	for route in lanes:
		var path:=Curve3D.new()
		var pts=route[0]
		path.bake_interval=23.
		path.up_vector_enabled=false
		for pt in pts:path.add_point(pt)
		var length=path.get_baked_length()
		for j in route[1]:
			var u=length*(j+rng.randf_range(.1,.838))/route[1]
			var veh=null
			if route[3]==1:
				veh=ferry()
			else:max_count+=1
			controls.append([path,length,u,route[2],route[4],veh,types[rng.randi_range(0,5)],pts[pts.size()/2]])
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=cube
	mm.use_colors=true
	mm.use_custom_data=true
	mm.instance_count=max_count
	traffic_object=MultiMeshInstance3D.new()
	traffic_object.name="Passing traffic"
	traffic_object.material_override=batch_mat
	traffic_object.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	traffic_object.multimesh=mm
	add_child(traffic_object)

func ferry():
	var a=PackedFloat32Array()
	for p in [[0,0,0,9.,4.12,36,"cb6441",0],[0,3,1,8.6,3.3,28,"f3e4c7",2],[0,6,-4,7.8,2.93,11.7,"e5ebe6",0],[0,8.6,-2,.47,5,.48,"ffdb87",3],[0,-1.,32,6,.17,35,"83ced1",7]]:
		var c=Color(p[6])
		a.append_array(PackedFloat32Array([p[3],0,0,p[0],0,p[4],0,p[1],0,0,p[5],p[2],c.r,c.g,c.b,1,p[7],0,0,0]))
	return batch(anchors,cube,batch_mat,a)

func update_traffic():
	last_move=elapsed
	if traffic_object==null:return
	var mm=traffic_object.multimesh
	var count=0
	for car in controls:
		if car[5]==null and current.distance_squared_to(car[7])>25700000.:continue
		var travel=fposmod(car[2]+car[3]*elapsed,car[1]-.2)
		var p=car[0].sample_baked(travel)
		if car[5]==null and current.distance_squared_to(p)>6900000.:continue
		var d:Vector3=car[0].sample_baked(minf(travel+3.,car[1]))-p
		var theta=atan2(-d.x,-d.z)
		var b=Basis(Vector3.UP,theta)
		if car[5]!=null:
			car[5].transform=Transform3D(b,p)
		else:
			var tr=Transform3D(b.scaled_local(Vector3(2.18,1.681,5.61)),p+b.x*car[4])
			mm.set_instance_transform(count,tr)
			mm.set_instance_custom_data(count,Color(14,0,0,0))
			mm.set_instance_color(count,car[6])
			count+=1
	mm.visible_instance_count=count
