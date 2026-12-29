extends Node3D
## Camera-only example. Open HaeonTour.tscn in Godot and press F6.
## Standalone controls: 1–8 select viewpoints, hold a mouse button to look,
## scroll for zoom, WASD and Q/E move, Shift goes faster, Space orbits.
const Viewpoint=preload("res://terrain/lookout.gd")
@export_range(1,8,1) var first_view:=1
@onready var cam:Camera3D=$SurveyCamera
@onready var region=get_child(0)
var scout=Viewpoint.new()

func _ready():
	region.move_traffic=false
	scout.init(cam,region)
	if first_view!=1:scout.jump(first_view-1)

func _process(delta):
	var x=int(Input.is_physical_key_pressed(KEY_D))-int(Input.is_physical_key_pressed(KEY_A))
	var y=int(Input.is_physical_key_pressed(KEY_E))-int(Input.is_physical_key_pressed(KEY_Q))
	var z=int(Input.is_physical_key_pressed(KEY_S))-int(Input.is_physical_key_pressed(KEY_W))
	scout.step(minf(.10,delta),Vector3(x,y,z),Input.is_key_pressed(KEY_SHIFT))

func _unhandled_input(ev):
	if ev is InputEventMouseMotion:
		if ev.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT):
			scout.aim(ev.relative)
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index==MOUSE_BUTTON_WHEEL_UP:scout.change_fov(-1)
		if ev.button_index==MOUSE_BUTTON_WHEEL_DOWN:scout.change_fov(1)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		var key=ev.physical_keycode if ev.physical_keycode else ev.keycode
		match key:
			KEY_LEFT:scout.jump(scout.index-1)
			KEY_RIGHT:scout.jump(scout.index+1)
			KEY_SPACE:scout.toggle()
			KEY_T:region.hour=(region.hour+1)%3
			KEY_Y:region.clouds=(region.clouds+1)%3
			KEY_F10:region.graphics=(region.graphics+1)%3
			KEY_ESCAPE:get_tree().quit()
			_:
				if key>=KEY_1 and key<=KEY_8:scout.jump(key-KEY_1)
