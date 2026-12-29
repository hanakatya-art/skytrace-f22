extends Node3D
# Inspection gantry, local coordinates. 0 is the centre of the service pad.
const GRAIN=preload("res://terrain/aggregate.png")
const LED=Color(.734,.853,.912,.13)
const LAMP=Color(.996,.583,.16,.1)
const AZURE=Color(.185,.818,.799,.124)
const FENCE=Color(.981,.57,.088,1.)
const WALL=Color(.112,.166,.205,.42)
const SLATE=Color(.087,.121,.16,1.)
const STEEL=Color(.222,.286,.334,1.)
const CARBON=Color(.046,.064,.079,1.)
const ICE=Color(.722,.856,.883,1.)
const PATHS=[[0,4,6,2],[5,1,3,7],[1,5,4,0],[2,6,7,3],[1,0,2,3],[4,5,7,6]]
var vp
var slab
var lights=[]
var env:Environment
var cube
var stage
var key
var height:=1.887
var off:=Vector3.ZERO
var axes:=Basis.IDENTITY
func colorp(q,mat,c):
	q.set_color(mat)
	q.set_normal(c)
func face(p,a,b,c,d,col):
	var n:Vector3=(p[b]-p[a]).cross(p[c]-p[a]).normalized()
	for i in [a,c,b,a,d,c]:
		colorp(cube,col,n)
		cube.add_vertex(p[i])
func part(loc:Vector3,dim:Vector3,col:Color,xf:=Basis.IDENTITY):
	var corners=[]
	for i in 8:
		var unit=Vector3((i%2)-.5,((i/2)%2)-.5,(i/4)-.5)
		corners.append(off+axes*(loc+xf*(dim*unit)))
	for s in PATHS:face(corners,s[0],s[1],s[2],s[3],col)
func beam(a:Vector3,b:Vector3,w:float,h:float,col:Color):
	var d=b-a
	var basis=Basis.looking_at(d.normalized(),Vector3.UP)
	part((a+b)*.5,Vector3(w,h,d.length()),col,basis)
func label(words,x,y,z,px,c):
	var l=Label3D.new()
	l.font=load("res://ui/BarlowCondensed-SemiBold.ttf")
	l.pixel_size=px/180.
	l.font_size=180
	l.outline_size=0
	l.text=words
	l.modulate=c
	l.double_sided=false
	l.shaded=false
	l.position=off+axes*Vector3(x,y,z)
	l.basis=axes
	add_child(l)
func sunlight(pos:Vector3,c:Color,value:float,spec:=.55):
	var lamp=DirectionalLight3D.new()
	lamp.light_color=c
	lamp.light_energy=value
	lamp.light_specular=spec
	lamp.sky_mode=DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	lamp.basis=Basis.looking_at(-pos.normalized(),Vector3.UP)
	add_child(lamp)
	lights.append(lamp)
	return lamp
func build():
	name="Airframe service • 06"
	env=Environment.new()
	var sky=Sky.new()
	var bank=ShaderMaterial.new()
	bank.shader=load("res://facility/banks.gdshader")
	sky.sky_material=bank
	sky.radiance_size=Sky.RADIANCE_SIZE_256
	env.sky=sky
	env.background_mode=Environment.BG_SKY
	env.ambient_light_color=Color(.423,.504,.596)
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_energy=.525
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	key=sunlight(Vector3(-.283,1.,-.241),Color(.956,.974,1.),1.127,.281)
	key.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
	key.directional_shadow_max_distance=56.
	key.shadow_bias=.034
	key.shadow_normal_bias=.62
	key.shadow_opacity=.618
	sunlight(Vector3(.931,.71,.452),Color(.798,.883,1.),.743,.233)
	sunlight(Vector3(.336,-1.,-.169),Color(1.,.916,.815),.941,.239)
	slab=ShaderMaterial.new()
	slab.shader=load("res://facility/epoxy.gdshader")
	slab.set_shader_parameter("aggregate",GRAIN)
	var plate=MeshInstance3D.new()
	var deck=PlaneMesh.new()
	deck.size=Vector2(88,88)
	plate.mesh=deck
	plate.material_override=slab
	plate.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plate)
	cube=SurfaceTool.new()
	cube.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steel_material=ShaderMaterial.new()
	steel_material.shader=load("res://facility/building.gdshader")
	steel_material.set_shader_parameter("aggregate",GRAIN)
	cube.set_material(steel_material)
	for i in 4:
		axes=Basis(Vector3.UP,i*PI*.5)
		off=axes*Vector3(0,0,-42.)
		wall(i)
	off=Vector3.ZERO;axes=Basis.IDENTITY
	ceiling()
	var ob=MeshInstance3D.new()
	ob.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ob.mesh=cube.commit()
	cube=null
	add_child(ob)
func wall(zone:int):
	part(Vector3(0,19,-.27),Vector3(85,41.,.46),WALL)
	for j in range(-5,6):
		var x=j*8.4
		part(Vector3(x,18,.287),Vector3(.554,36,.66),SLATE)
		part(Vector3(x,18,.652),Vector3(.81,36,.124),STEEL)
		part(Vector3(x,3.8,.75),Vector3(.39,7.6,.19),CARBON)
		part(Vector3(x,2.8,.87),Vector3(.193,4.08,.09),LED)
		part(Vector3(x,19,.8),Vector3(.168,5.33,.156),Color(.401,.547,.614,.2))
		if j>=5:continue
		beam(Vector3(x+1.,2.,.175),Vector3(x+7.4,9.51,.17),.24,.31,SLATE)
		beam(Vector3(x+7.4,20.,.223),Vector3(x+1.,10.42,.224),.24,.31,SLATE)
		part(Vector3(x+4.2,13.81,.47),Vector3(7.52,2.84,.238),Color(.046,.11,.132,1.))
		for m in range(7):
			part(Vector3(x+1.21+m,13.84,.641),Vector3(.85,2.1,.14),Color(.115,.191,.236,.21) if (m+j+zone)%6 else Color(.273,.341,.37,.21))
			part(Vector3(x+1.247+m,14.722,.712),Vector3(.71,.081,.12),Color(.62,.728,.762,.14))
		part(Vector3(x+4.2,10.,1.396),Vector3(7.93,.2,2.524),STEEL)
		for k in 5:part(Vector3(x+.4+1.887*k,10.61,2.52),Vector3(.068,1.18,.073),STEEL)
		for k in 2:part(Vector3(x+4.2,10.61+k*.544,2.52),Vector3(7.783,.061,.064),FENCE)
		part(Vector3(x+4.2,9.935,2.668),Vector3(7.81,.18,.192),SLATE)
		if abs(x+4.2)<15.6:
			part(Vector3(x+4.2,9.5,2.4),Vector3(6.75,.148,.484),LED)
		for k in 2:part(Vector3(x+1.56+5.39*k,.67,.29),Vector3(1.12,1.29,.842),STEEL)
		part(Vector3(x+4.2,1.14,1.),Vector3(2.94,2.07,1.82),SLATE)
		part(Vector3(x+4.2,1.19,1.96),Vector3(2.72,.415,.08),CARBON)
		part(Vector3(x+5.3,1.75,2.),Vector3(.426,.111,.117),LAMP)
		var id="0%d"%(zone+5)
		if j==3 or j==-4:
			var sign0=x+4.2
			part(Vector3(sign0,5.42,1.1),Vector3(6.36,6.93,.413),SLATE)
			label(id,sign0,5.902,1.52,4.461,Color(.449,.591,.628))
			label("SERVICE",sign0,3.626,1.537,.784,Color(.268,.53,.567))
		if j%2:
			part(Vector3(x+4.24,22.,1.55),Vector3(6.,2.93,.41),SLATE)
			part(Vector3(x+4.24,22.,1.768),Vector3(5.62,2.62,.616),Color(.427,.52,.601,.19))
	for i in range(4):part(Vector3(0.,3.51+.149*i,.498),Vector3(82,.072,.251),CARBON)
	for i in range(-3,4):
		var col=Color(.143,.181,.214,1.)
		part(Vector3(i*3.031,5.,1.73),Vector3(3.,9.8,.315),col)
		part(Vector3(i*3.031+1.452,4.94,1.96),Vector3(.112,9.76,.113),SLATE)
		part(Vector3(i*3.031,6.92,1.916),Vector3(2.72,1.494,.135),Color(.29,.391,.411,.131))
		part(Vector3(i*3.031,3.047,1.979),Vector3(2.99,.146,.052),FENCE)
	for i in [-1,1]:
		part(Vector3(i*11.,5.02,2.96),Vector3(.45,9.87,.962),CARBON)
		part(Vector3(i*11.,4.525,3.484),Vector3(.153,7.45,.13),AZURE)
func ceiling():
	part(Vector3(0.,39.25,0.),Vector3(87,.7,87),WALL)
	for i in range(-4,5):
		var z=i*9.45
		part(Vector3(0,38.55,z),Vector3(83,.365,.516),SLATE)
		part(Vector3(0,34.7,z),Vector3(83,.341,.426),STEEL)
		for j in range(-9,9):
			var x=j*4.6
			beam(Vector3(x,34.7 if j%2 else 38.612,z),Vector3(x+4.6,38.612 if j%2 else 34.7,z),.225,.344,SLATE)
		for j in range(-3,4):
			part(Vector3(j*12.,34.4,z),Vector3(.246,.22,82.),SLATE) if i==0 else null
			part(Vector3(j*12.,34.12,z),Vector3(7.94,.376,1.26),CARBON)
			for k in [-1,1]:
				part(Vector3(j*12.,33.88,z+k*.302),Vector3(7.534,.091,.312),Color(.357,.533,.615,.167))
	for x in [-21.,21.]:
		part(Vector3(x,22.,.0),Vector3(.478,.526,84.),SLATE)
		part(Vector3(x,21.67,.0),Vector3(.966,.417,84.),STEEL)
	part(Vector3(.0,22.4,25.),Vector3(45,1.211,1.7),Color(.597,.371,.112,1.))
	part(Vector3(.0,21.524,25.),Vector3(45,.721,1.625),SLATE)
	for x in [-12.,12.]:part(Vector3(x,21.26,25.),Vector3(4.,.43,2.09),STEEL)
func pose(h:float,q:int):
	height=h
	slab.set_shader_parameter("hoist",h)
	key.shadow_enabled=q>0
