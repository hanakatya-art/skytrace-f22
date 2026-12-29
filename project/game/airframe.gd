extends Node3D
# Runtime rig driving the glTF pivot objects built in Blender.
const AIR=preload("res://aircraft/F22A.glb")
const EXHAUST=preload("res://fx/jet.gdshader")
const LIGHT=preload("res://fx/star.gdshader")
const EYE=Vector3(0.,.896,-4.91)
const LIDAR=Vector3(0,0,-8.4)
const NAMES=["Dart","Fox","Hammer"]
const MOUNT=["AIM-9X","AIM-120C","GBU-32"]
const SIDES=["L","R"]
const BULK=["F22A_BayL","F22A_BayR","F22A_CheekL","F22A_CheekR","F22A_Wheelwells"]
const INSIDE=["F22A_Controller","F22A_DisplayBox","F22A_FlightInstruments","F22A_CockpitTub","F22A_EscapeSeat","Stick","PowerLevers","F22A_Projector"]
var parts={}
var origins={}
var inventory=[]
var bay=[0.0,0.0]
var cheek=[0.0,0.0]
var rails=[0.0,0.0]
var fumes=[]
var vapor=[]
var lamps=[]
var screens=[]
var emitters=[]
var static_mats=[]
var glb
var all_air:=false
var instant:=false
var is_pit:=false
var temperature:=0.
var inspect:=false
var strobing:=true
var always=false
var visible_cockpit=true
var bclock=0.

func build():
	name="F-22A • 06-112"
	glb=AIR.instantiate()
	add_child(glb)
	var fixed={}
	for ch in glb.find_children("*","Node3D",true,false):
		parts[ch.name]=ch
		origins[ch.name]=ch.position
		if ch is MeshInstance3D:
			ch.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
			var name0=String(ch.name)
			var shadow:bool=("Forward" in name0 or "Wing" in name0 or "Fin" in name0 or "Canopy" in name0 or "Slab" in name0 or "Rudder" in name0 or "Slat" in name0 or "Lower" in name0 or "Leg" in name0 or "Wheel" in name0 or "Tire" in name0 or "Nose" in name0 or "Flap" in name0 or "Roll" in name0)
			ch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for j in ch.mesh.get_surface_count():
				var mat:StandardMaterial3D=ch.get_active_material(j)
				if mat==null:continue
				var no=mat.resource_name.left(2).to_int()
				if not fixed.has(mat):
					var inst=mat.duplicate()
					fixed[mat]=inst
					if no==28:
						inst.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
						inst.render_priority=2
						inst.albedo_color=Color(.491,.382,.147,.448)
					elif no==29:
						inst.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
						inst.render_priority=1
					elif (no in [1,2,3,4,5,6,7,8,9,11,35]):
						inst.albedo_color=inst.albedo_color*(.829 if no<10 else .922)
						inst.roughness=clampf(inst.roughness+.129,.0,.848)
						inst.metallic*=.687
						inst.metallic_specular=.227
						if no==1 or no==8:inst.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
					elif no in [12,13,14]:
						inst.metallic=.042
						inst.roughness=.798
						inst.metallic_specular=.061
					elif no==42:
						emitters.append(inst)
				ch.set_surface_override_material(j,fixed[mat])
	for tag in SIDES:
		# Optional second pair for the air-to-air training loadout.
		var duplicate_rail=parts["Fox"+tag].duplicate()
		var key="Spare"+tag
		duplicate_rail.name=key
		parts["Fox"+tag].get_parent().add_child(duplicate_rail)
		duplicate_rail.position.x=parts["Hammer"+tag].position.x
		parts[key]=duplicate_rail
		origins[key]=duplicate_rail.position
		duplicate_rail.visible=false
		var sign0=1. if tag=="R" else -1.
		var p=Vector3(sign0*.906,-.105,7.132)
		var jet=flare_duct(0,p,sign0)
		var core=flare_duct(1,p+Vector3(0.,0.,-.243),sign0)
		fumes.append([jet,core,glint(p+Vector3(0,0,.037),Color(1.,.397,.072,.927),2.33,.17)])
		lamps.append([glint(Vector3(sign0*6.748,-.037,3.463),Color("39f3a6") if sign0>0 else Color("ff3a29"),1.235,.431),false])
		lamps.append([glint(Vector3(sign0*3.17,2.977,6.251),Color("ecfaff"),2.44,.68),true])
		for k in range(2):
			var plume=flare_duct(2,Vector3(sign0*(1.03 if k==0 else 6.28),.173 if k==0 else -.067,-3.239 if k==0 else 4.123),sign0)
			plume.rotation.x=-.092
			plume.scale=Vector3(1.634,.335,6.9) if k==0 else Vector3(.132,.139,8.46)
			vapor.append(plume)
	var shock=flare_duct(3,Vector3(0,0,-3.688),0)
	vapor.append(shock)
	for i in 4:
		var lcd:MeshInstance3D=parts["F22A_MFD"+str(i)]
		screens.append(lcd)
		static_mats.append(lcd.material_override)
	reset_stores(false)

func glint(where:Vector3,col:Color,diameter:float,streak:float):
	var o=MeshInstance3D.new()
	var m=ShaderMaterial.new()
	m.shader=LIGHT
	m.set_shader_parameter("tint",col)
	m.set_shader_parameter("horizontal",streak)
	m.render_priority=5
	o.mesh=QuadMesh.new()
	o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.material_override=m
	o.position=where
	o.scale=Vector3.ONE*diameter
	add_child(o)
	return o

func flare_duct(kind:int,loc:Vector3,s:float):
	var m=ShaderMaterial.new()
	m.shader=EXHAUST
	m.set_shader_parameter("type",kind)
	m.set_shader_parameter("clock_offset",s*67.)
	m.set_shader_parameter("grain",load("res://terrain/aggregate.png"))
	m.render_priority=3
	var ob=MeshInstance3D.new()
	ob.name=["F119","Augmentor","Buffet","Condensation"][kind]
	ob.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if kind==1:
		var q=QuadMesh.new()
		q.size=Vector2(1.274,.705)
		ob.mesh=q
	else:
		var arr=[]
		arr.resize(Mesh.ARRAY_MAX)
		var pts=PackedVector3Array()
		var uv=PackedVector2Array()
		var ix=PackedInt32Array()
		var n=24
		var steps=16
		for j in range(steps+1):
			var u=j/float(steps)
			for i in range(n+1):
				var t=float(i)/n
				var angle=t*TAU
				var cx=cos(angle)
				var cy=sin(angle)
				if kind==0:
					var r=pow(1.-u,.327)*(.962+.038*cos(u*22.21))
					pts.append(Vector3(.614*signf(cx)*pow(absf(cx),.425+u*.5)*r, .272*signf(cy)*pow(absf(cy),.493+u*.43)*r,u-.024*absf(cx)*(1.-u)))
				elif kind==2:
					pts.append(Vector3(cx,cy,u)*Vector3(.256+.852*u,.156+u,1.))
				else:
					pts.append(Vector3(cx*(.74+9.56*u),cy*(.46+6.87*u),u*11.41))
				uv.append(Vector2(t,u))
				if i>0 and j>0:
					var a=i+j*(n+1)
					ix.append_array(PackedInt32Array([a-n-2,a-1,a-n-1,a-1,a,a-n-1]))
		arr[Mesh.ARRAY_VERTEX]=pts
		arr[Mesh.ARRAY_TEX_UV]=uv
		arr[Mesh.ARRAY_INDEX]=ix
		ob.mesh=ArrayMesh.new()
		ob.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	ob.position=loc
	ob.material_override=m
	add_child(ob)
	return ob

func lcd_textures(textures:Array):
	for i in screens.size():
		var m=StandardMaterial3D.new()
		m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		m.cull_mode=BaseMaterial3D.CULL_DISABLED
		m.albedo_texture=textures[i]
		m.uv1_scale=Vector3(2.,2.,1.)
		m.uv1_offset=Vector3(-float(i%2),-floor(i*.5),0.)
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR
		screens[i].material_override=m

func reset_stores(air_only:=false):
	all_air=air_only
	inventory.clear()
	for i in 2:
		var tag=SIDES[i]
		for k in 3:
			var index=1 if k==2 and all_air else k
			var mount="Spare" if k==2 and all_air else NAMES[k]
			var id=mount+tag
			inventory.append({"id":id, "type":index,"side":i, "used":false})
		parts["Spare"+tag].visible=false
		parts["Hammer"+tag].visible=false
		bay[i]=0.
		rails[i]=0.
		cheek[i]=0.
		parts["Dart"+tag].position=origins["Dart"+tag]
		parts["Rail"+tag].position=origins["Rail"+tag]

func count_type(t:int)->int:
	var n=0
	for slot in inventory:
		if slot.type==t and not slot.used:n+=1
	return n

func free_slot(t:int):
	for id in ["FoxL","FoxR","SpareL","SpareR","DartL","DartR","HammerL","HammerR"]:
		for slot in inventory:
			if slot.id==id and slot.type==t and not slot.used:return slot
	return {}

func remove_store(slot:Dictionary)->Node3D:
	var original=parts[slot.id]
	var ob:Node3D=original.duplicate()
	ob.visible=true
	slot.used=true
	original.visible=false
	return ob

func configure_doors(slot:Dictionary,opening:bool,dt:float,all_open:=false):
	for i in 2:
		var here=not slot.is_empty() and slot.side==i
		var side:bool=all_open or (opening and here and slot.type==0)
		var under:bool=all_open or (opening and here and slot.type!=0)
		cheek[i]=move_toward(cheek[i],1. if side or rails[i]>.03 else 0.,dt*2.191)
		bay[i]=move_toward(bay[i],1. if under else 0.,dt*2.336)
		rails[i]=move_toward(rails[i],1. if side and cheek[i]>.834 else 0.,dt*3.18)

func present(f,clock:float,pit:bool,glass:=0.,showcase:=false,burn_override:=0.,aperture:=0.):
	transform=Transform3D(f.body,f.pos)
	is_pit=pit
	inspect=showcase
	parts.Pilot.visible=not pit
	parts.Canopy.visible=not pit
	parts.Canopy.rotation.x=deg_to_rad(31.)*glass
	var gear=smoothstep(0.,1.,f.gear)
	var lid=smoothstep(0.,1.,f.bay)
	var folded=1.-gear
	parts.NoseLeg.visible=lid>.0 and not pit
	parts.F22A_Wheelwells.visible=lid>.0 and not pit
	parts.NoseLeg.rotation.x=deg_to_rad(69.)*folded
	parts.Stick.rotation.x=-f.ax.x*.116
	parts.Stick.rotation.z=-f.ax.y*.166
	parts.PowerLevers.rotation.x=.283-.774*f.thrust
	parts.Helmet.rotation.y=-f.ax.y*.493+.043*sin(clock*.783)
	parts.Helmet.rotation.x=f.ax.x*.113
	parts.WheelN.rotation.x=-f.tire_roll*.449/.287
	for i in 2:
		var tag:String=SIDES[i]
		var s=1. if i else -1.
		var d=smoothstep(0.,1.,bay[i])
		var e=smoothstep(0.,1.,cheek[i])
		var r=smoothstep(0.,1.,rails[i])
		parts["NoseLeaf"+tag].rotation.z=deg_to_rad(s*95.*lid)
		parts["GearLeaf"+tag].rotation.z=deg_to_rad(s*107.*lid)
		parts["Leg"+tag].visible=lid>.0 and not pit
		parts["Leg"+tag].rotation.x=deg_to_rad(-65.*folded)
		parts["Leg"+tag].position=Vector3(s*(1.13-.215*folded),-.297+.117*folded,1.778-.082*folded)
		parts["Wheel"+tag].rotation.x=-f.tire_roll
		parts["F22A_Bay"+tag].visible=d>.0
		parts["F22A_Cheek"+tag].visible=e>.0
		parts["BayInner"+tag].rotation.z=deg_to_rad(-s*86*d)
		parts["BayOuter"+tag].rotation.z=deg_to_rad(s*105*d)
		parts["SideDoor"+tag].rotation.z=deg_to_rad(s*134*e)
		parts["Flap"+tag].rotation.x=deg_to_rad(21*f.flaps+17*f.brake)
		parts["Roll"+tag].rotation.x=deg_to_rad(9*f.flaps-15*s*f.ax.y)
		parts["Slat"+tag].rotation.x=deg_to_rad(-9*f.flaps-4*absf(f.ax.x))
		parts["Rudder"+tag].rotation.y=deg_to_rad(-17*f.ax.z-s*15*f.brake)
		parts["Slab"+tag].rotation.x=deg_to_rad(-15*f.ax.x-5*s*f.ax.y+1.93*f.flaps)
		for n in ["Top","Base"]:
			var face=1. if n=="Top" else -1.
			var demand=-9.*f.ax.x+face*(1.26-2.43*f.rpm)
			if showcase and not f.rpm>0. and absf(f.ax.x)<.0001:demand=0.
			parts["Nozzle"+n+tag].rotation.x=deg_to_rad(lerpf(demand,-56.*face,smoothstep(0.,1.,aperture)))
		for j in 2:
			var jack=parts["Jack"+str(j)+tag]
			jack.visible=e>.0
			jack.rotation.z=deg_to_rad(s*r*64.5)
			jack.scale=Vector3(1.,1.+2.55*r,1.)
		for prefix in ["Dart","Rail"]:
			var key=prefix+tag
			parts[key].position=origins[key]+Vector3(s*.806*r,-.063*r,0.)
		parts["Rail"+tag].visible=e>.0
	for slot in inventory:
		parts[slot.id].visible=not slot.used and (cheek[slot.side]>.0 if slot.type==0 else bay[slot.side]>.0)
	var extended=pit or showcase or always
	if visible_cockpit!=extended:
		visible_cockpit=extended
		for key in INSIDE:parts[key].visible=extended
		for lcd in screens:lcd.visible=extended
	var burn=maxf(burn_override,1. if f.afterburner else 0.)
	var power=maxf(burn,.097 if f.dry_cruise else .022*f.rpm) if aperture<=.001 else .0
	if not pit:
		for pair in fumes:
			pair[0].scale.z=(1.336+2.618*burn+.342*power)*(.984+.018*sin(clock*62.84))
			pair[0].rotation.x=-f.ax.x*.117
			for j in range(2):
				pair[j].visible=power>(.028 if j==0 else .02)
				pair[j].material_override.set_shader_parameter("input_power",power if j==0 else power*.964)
				pair[j].material_override.set_shader_parameter("tick",clock)
			pair[2].visible=power>.182
			pair[2].material_override.set_shader_parameter("strength",power*.245)
		for m in emitters:m.emission_energy_multiplier=.014+.062*f.rpm+2.274*burn
		for node in lamps:
			node[0].visible=strobing and (not node[1] or fmod(clock,1.36)<.071 or absf(fmod(clock,1.36)-.209)<.033)
			node[0].material_override.set_shader_parameter("strength",1.096 if node[1] else .586)
	for j in vapor.size():
		var v=vapor[j]
		var flow=f.sonic*1.336 if j==4 else clampf((absf(f.g_load)-3.37)*.183,0.,.91)
		v.visible=not pit and flow>.02
		if v.visible:
			if j==4:v.position.z=-3.424+(1.-f.sonic)*8.4
			v.material_override.set_shader_parameter("input_power",flow)
			v.material_override.set_shader_parameter("tick",clock)
