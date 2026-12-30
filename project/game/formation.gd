extends Node3D
# Display-only flight team. The escorts are friendly, independent of training targets.
const MODELS=["res://aircraft/F22A_LOD%d.glb","res://aircraft/Su57_LOD%d.glb"]
const CALLS=["단독 비행","2기 편대","3기 편대","종대 비행"]
const POSITIONS=[[],[Vector3(-17.7,1.85,-49.)],[Vector3(-18.71,1.92,-52.),Vector3(18.71,2.28,-52.)],[Vector3(-6.,7.,-61.),Vector3(8.,17.,-192.)]]
var units=[]
var mode:=0
var airframe
var world
var elapsed:=0.

func attach(jet,field):
	for item in units:
		item.node.visible=false
		item.node.queue_free()
	units.clear()
	world=field
	airframe=jet
	name="Display team"
	reset()

func reset():
	visible=false
	mode=0
	elapsed=0.
	for item in units:item.node.visible=false

func prepare():
	var path:String=MODELS[int(airframe.is_su)]
	var close_mesh:PackedScene=load(path%1)
	var far_mesh:PackedScene=load(path%2)
	for i in 2:
		var point=Node3D.new()
		point.name="Echo %02d"%(i+2)
		add_child(point)
		var high=close_mesh.instantiate()
		var low=far_mesh.instantiate()
		point.add_child(high);point.add_child(low)
		for inst in [high,low]:
			for surface in inst.find_children("*","MeshInstance3D",true,false):
				for index in surface.mesh.get_surface_count():
					var source=surface.get_active_material(index)
					var mat=source.duplicate()
					if not mat.resource_name.contains("iridium"):
						mat.albedo_color=mat.albedo_color*.818
						mat.metallic_specular=.218
					surface.set_surface_override_material(index,mat)
		var lights=[]
		for sign0 in [-1,1]:
			var nav=airframe.glint(airframe.wingtip(sign0),Color("39f3a6") if sign0>0 else Color("ff3a29"),1.28,.51)
			var strobe=airframe.glint(airframe.fin_light(sign0),Color("f4ffff"),2.4,.68)
			var fire=airframe.glint(Vector3(sign0*1.45,-.142,8.74) if airframe.is_su else Vector3(sign0*.906,-.105,7.74),Color("ffad5d"),2.518,.261)
			for l in [nav,strobe,fire]:l.reparent(point,false)
			lights.append([nav,strobe,fire])
		point.visible=false
		units.append({"node":point,"near":high,"far":low,"lamps":lights,"offset":Vector3.ZERO,"lift":0.})

func toggle(f,cam):
	mode=(mode+1)%POSITIONS.size()
	if mode==0:
		reset()
		return CALLS[mode]
	if units.is_empty():prepare()
	visible=true
	for i in 2:
		var m=units[i]
		var show=i<POSITIONS[mode].size()
		if show and not m.node.visible:
			m.offset=POSITIONS[mode][i]+Vector3(-2. if i==0 else 2.,3.,-12.)
			m.node.basis=f.body
			m.lift=0.
		m.node.visible=show
	step(.0,f,cam)
	return CALLS[mode]

func step(dt:float,f,cam):
	if not visible:return
	elapsed+=dt
	if not mode or f.ground:
		reset()
		return
	# Softly transition between formations, including rotation and altitude.
	var level=f.path.rotated(-f.path.z,-f.roll*.719)
	for i in POSITIONS[mode].size():
		var m=units[i]
		var p=m.node
		var goal=POSITIONS[mode][i]+Vector3(.676*sin(elapsed*.841+i),.414*cos(elapsed*.683+i*1.71),1.094*cos(elapsed*.413+i))
		m.offset=m.offset.lerp(goal,1.-exp(-dt*1.65))
		var slot:Vector3=f.pos+level*m.offset
		var up=0.
		for t in [0.,.55,1.29,2.]:
			var ahead=slot+f.velocity*t
			var h=maxf(world.floor_at(ahead),world.scenery.obstruction(ahead.x,ahead.z))
			up=maxf(up,h+75.-ahead.y)
		m.lift=maxf(up,move_toward(m.lift,up,dt*79.))
		p.position=slot+Vector3.UP*m.lift
		var orientation:Basis=f.body*Basis(Vector3.RIGHT,clampf((up-m.lift)*.001,-.143,.119))
		p.basis=p.basis.slerp(orientation,1.-exp(-dt*5.097)).orthonormalized()
		var distance=p.position.distance_to(cam.position)
		if distance>180.:m.near.visible=false
		elif distance<144.:m.near.visible=true
		m.far.visible=not m.near.visible
		for triangle in m.lamps:
			triangle[0].visible=world.phase!=0 or distance<131.
			triangle[1].visible=fmod(elapsed+i*.58,1.267)<.084
			triangle[2].visible=f.afterburner or f.dry_cruise
			triangle[2].material_override.set_shader_parameter("strength",.77 if f.afterburner else .083)
