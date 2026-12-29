extends Node3D

const RES := 2049
const STRIDE := RES * 4
const SIZE := 65536.0
const BASE := Vector3(-7870.0, 14.0, 6800.0)
const BASE_LEN := 3430.0
const RUNWAY := 64.0
const CITY := Vector3(-3330.0, 16.0, -1380.0)
const RANGE := Vector3(-16388, 37, -2284)
var raw := PackedByteArray()
var heights: ImageTexture
var land_mesh: Array[ArrayMesh] = []
var chunks: Array[MeshInstance3D] = []
var materials: Array[ShaderMaterial] = []
var sea: MeshInstance3D
var sky_mat: ShaderMaterial
var sky: Sky
var light: DirectionalLight3D
var refl: DirectionalLight3D
var environment: Environment
var last_lod := Vector3(1e6,0,0)
var phase := 0
var climate := 0
var air := Vector3(0.73, 0.826, 0.91)
var sun := Vector3(-0.47, 0.74, 0.48)
var level := 1.0
var lamps := 0.0
var sky_col := Vector3(.124,.342,.631)
var tint := Vector3.ONE
var ambient := Vector3(0.46,0.55,0.65)
var haze := 1.0
var banks: MeshInstance3D
var bank_material: ShaderMaterial
var puffs: Node3D
var low_clouds: Node3D
var scenery
var performance := 1

func _h(i: int) -> float:
	return raw[i] * 32.0 + raw[i + 1] * 0.125 - 512.0

func ground(x: float,z: float) -> float:
	var u := clampf(x * 0.03125 + 1024.0,0.,2047.999)
	var v := clampf(z * 0.03125 + 1024.0,0.,2047.999)
	var i := int(v)*STRIDE + 4*int(u)
	return lerpf(lerpf(_h(i), _h(i+4), u-int(u)), lerpf(_h(i+STRIDE),_h(i+4+STRIDE),u-int(u)),v-int(v))

func floor_at(p: Vector3) -> float:
	return maxf(0.,ground(p.x,p.z))

func is_runway(p: Vector3,margin := 0.) -> bool:
	return abs(p.x-BASE.x) < RUNWAY*.5+margin and abs(p.z-BASE.z)<BASE_LEN*.5+margin

func shaded(path: String,params := {}) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://terrain/"+path+".gdshader")
	for p in params:
		mat.set_shader_parameter(p,params[p])
	materials.append(mat)
	return mat

func build() -> void:
	name="Haeon Archipelago"
	raw=FileAccess.get_file_as_bytes("res://terrain/coast.dat").decompress(RES*RES*4,FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==RES*RES*4,"Missing terrain raster")
	heights=ImageTexture.create_from_image(Image.create_from_data(RES,RES,false,Image.FORMAT_RGBA8,raw))
	var grain=load("res://terrain/aggregate.png")
	configure_sky(grain)
	var land=shaded("land",{"streets":load("res://terrain/streets.png"),"relief":heights, "biomes":load("res://terrain/biomes.jpg"),"grain":grain})
	for level_div in [128,64,32,16]:
		land_mesh.append(make_tile(level_div))
	for z in range(-8,8):
		for x in range(-8,8):
			var g=MeshInstance3D.new()
			g.name="Ridge_%s_%s"%[x,z]
			g.mesh=land_mesh[3]
			g.material_override=land
			g.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.position=Vector3(4096*x+2048,0,4096*z+2048)
			g.custom_aabb=AABB(Vector3(-2048,-420,-2048),Vector3(4096,4500,4096))
			chunks.append(g)
			add_child(g)
	var ocean=shaded("sea",{"relief":heights,"wind":load("res://terrain/wind.png"),"grain":grain})
	sea=MeshInstance3D.new()
	sea.name="Open water"
	var water=PlaneMesh.new()
	water.size=Vector2(137000.,137000.)
	water.subdivide_width=72
	water.subdivide_depth=72
	sea.mesh=water
	sea.material_override=ocean
	sea.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sea)
	add_clouds()
	if ResourceLoader.exists("res://terrain/districts.gd"):
		scenery=load("res://terrain/districts.gd").new()
		add_child(scenery)
		scenery.build(self)
	set_weather(0,0)
	update_lod(BASE)

func make_tile(n: int) -> ArrayMesh:
	var verts:=PackedVector3Array()
	var ids:=PackedInt32Array()
	var w:=n+3
	verts.resize(w*w)
	for j in range(w):
		for i in range(w):
			var skirt: bool = j==0 or j==n+2 or i==0 or i==n+2
			verts[i+j*w]=Vector3(clampi(i-1,0,n)*4096./n-2048.,-148. if skirt else 0.,clampi(j-1,0,n)*4096./n-2048.)
			if i>0 and j>0:
				var k:=i+j*w
				ids.append(k-w-1)
				ids.append(k-w)
				ids.append(k-1)
				ids.append(k-w)
				ids.append(k)
				ids.append(k-1)
	var a=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=verts
	a[Mesh.ARRAY_INDEX]=ids
	var m=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	m.custom_aabb=AABB(Vector3(-2048,-690,-2048),Vector3(4096,4890,4096))
	return m

func configure_sky(grain: Texture2D) -> void:
	sky_mat=shaded("sky",{"grain":grain})
	sky=Sky.new()
	sky.sky_material=sky_mat
	sky.radiance_size=Sky.RADIANCE_SIZE_128
	sky.process_mode=Sky.PROCESS_MODE_QUALITY
	environment=Environment.new()
	environment.sky=sky
	environment.background_mode=Environment.BG_SKY
	environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	environment.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	var env:=WorldEnvironment.new()
	env.environment=environment
	add_child(env)
	light=DirectionalLight3D.new()
	light.name="Solar key"
	add_child(light)
	light.directional_shadow_max_distance=135.
	light.shadow_bias=.039
	light.shadow_normal_bias=.89
	light.directional_shadow_blend_splits=true
	light.shadow_enabled=true
	light.light_angular_distance=0.
	light.sky_mode=DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	refl=DirectionalLight3D.new()
	refl.name="Aerial rim"
	refl.sky_mode=DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(refl)

func add_clouds() -> void:
	var mat=shaded("puff",{"cumulus":load("res://terrain/clouds.png")})
	mat.render_priority=-15
	var mesh=QuadMesh.new()
	mesh.size=Vector2(1,1)
	mesh.material=mat
	puffs=Node3D.new()
	puffs.name="Cumulus"
	add_child(puffs)
	low_clouds=Node3D.new()
	low_clouds.name="Stratus"
	add_child(low_clouds)
	var rng=RandomNumberGenerator.new()
	rng.seed=18717
	for i in range(167):
		var puff=MeshInstance3D.new()
		puff.mesh=mesh
		puff.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var x=rng.randf_range(-30720,30720)
		var z=rng.randf_range(-29724,28261)
		var y=rng.randf_range(2480,4020) if i<103 else rng.randf_range(930,1671)
		var wid=rng.randf_range(2011,6678)
		puff.scale=Vector3(wid,wid*rng.randf_range(.201,.409),wid*.6)
		puff.custom_aabb=AABB(Vector3(-.7,-1.,-.7),Vector3(1.4,2.,1.4))
		puff.position=Vector3(x,y,z)
		if i<103:puffs.add_child(puff)
		else:low_clouds.add_child(puff)

	var volume=ImageTexture3D.new()
	var tex=FileAccess.get_file_as_bytes("res://terrain/cumulus.dat").decompress(256*256*40*4,FileAccess.COMPRESSION_DEFLATE)
	var slices:Array[Image]=[]
	for j in 40:
		var a=j*256*256*4
		slices.append(Image.create_from_data(256,256,false,Image.FORMAT_RGBA8,tex.slice(a,a+256*256*4)))
	volume.create(Image.FORMAT_RGBA8,256,256,40,false,slices)
	bank_material=shaded("volume",{"density":volume,"grain":load("res://terrain/aggregate.png")})
	bank_material.render_priority=-86
	banks=MeshInstance3D.new()
	banks.name="Cloud volume"
	var shell=QuadMesh.new()
	shell.size=Vector2(2.,2.)
	shell.material=bank_material
	banks.mesh=shell
	banks.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	banks.custom_aabb=AABB(Vector3(-60000,-20000,-60000),Vector3(120000,60000,120000))
	add_child(banks)

func cloud_quality():
	if banks==null:return
	banks.visible=performance>0 and climate!=2
	puffs.visible=performance==0 and climate!=2
	low_clouds.visible=performance==0 and climate==1
	bank_material.set_shader_parameter("quality",performance)
	var maps=load("res://terrain/overcast.png")
	for basis in materials:
		basis.set_shader_parameter("covermap",maps)
		basis.set_shader_parameter("groundcover",1. if banks.visible and phase!=2 else 0.)

func set_weather(hour:int,sky_type:int) -> void:
	phase=posmod(hour,3)
	climate=posmod(sky_type,3)
	cloud_quality()
	sun=[Vector3(-.555,.737,.401),Vector3(-.485,.164,-.878),Vector3(.673,.543,-.558)][phase].normalized()
	sky_col=[Vector3(.136,.349,.618),Vector3(.176,.231,.46),Vector3(.015,.031,.076)][phase]
	tint=[Vector3(1.053,1.019,.961),Vector3(1.27,.813,.537),Vector3(.21,.299,.44)][phase]
	ambient=[Vector3(.472,.538,.602),Vector3(.396,.412,.492),Vector3(.124,.171,.251)][phase]
	air=[Vector3(.712,.818,.909),Vector3(.941,.586,.396),Vector3(.107,.166,.264)][phase]
	level=[1.,.672,.167][phase]
	lamps=[0.,.864,1.][phase]
	haze=[1.,1.69,.695][climate]
	if climate==1:
		tint*=.69
		var g:=Vector3.ONE*air.y
		air=air.lerp(g,.51)
		sky_col=sky_col.lerp(air,.459)
		ambient*=1.09
	for mat in materials:
		mat.set_shader_parameter("sun_dir",sun)
		mat.set_shader_parameter("sunlight",tint)
		mat.set_shader_parameter("ambient_tint",ambient)
		mat.set_shader_parameter("air_tint",air)
		mat.set_shader_parameter("zenith",sky_col)
		mat.set_shader_parameter("lights_on",lamps)
		mat.set_shader_parameter("light_level",level)
		mat.set_shader_parameter("haze",haze)
		mat.set_shader_parameter("weather",1.0 if climate==1 else 0.)
	light.light_color=Color(tint.x,tint.y,tint.z).clamp()
	light.light_energy=[.927,1.448,1.11][phase]*(.672 if climate==1 else 1.0)
	light.look_at(-sun,Vector3.UP)
	light.light_specular=.488
	refl.light_specular=.284
	refl.light_color=Color(.592,.782,1.)
	refl.light_energy=.216*level+.084
	refl.look_at(Vector3(sun.x,-.367,sun.z),Vector3.UP)
	environment.ambient_light_color=Color(ambient.x,ambient.y,ambient.z)
	environment.ambient_light_energy=[.59,.741,.786][phase]
	environment.ambient_light_sky_contribution=.12
	if scenery!=null:scenery.lighting()

func update_lod(pos:Vector3,force:=false) -> void:
	if not force and pos.distance_squared_to(last_lod)<122500.:return
	last_lod=pos
	var m:float=[.65,1.,1.38][performance]
	for g in chunks:
		var r:float=pos.distance_to(g.position)
		g.visible=r<=33700.
		var lod:int=0 if r<6580.*m else (1 if r<12450.*m else (2 if r<19410.*m else 3))
		if g.mesh!=land_mesh[lod]:g.mesh=land_mesh[lod]
	if scenery!=null:scenery.update_lod(pos,performance)
