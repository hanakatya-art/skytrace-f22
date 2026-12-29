extends "res://terrain/archipelago.gd"
## Drop this scene at the world origin. It follows the active 3D camera, if any.
## Coordinates are in metres. North = -Z, east = +X, sea level = Y 0.
@export_enum("Noon","Sunset","Night") var hour:=0
@export_enum("Scattered","Overcast","Clear") var clouds:=0
@export_enum("Economy","Standard","High") var graphics:=1
@export var move_traffic:=true
var ready_for_flight=false

func _ready():
	performance=graphics
	build()
	light.shadow_enabled=performance>0
	light.directional_shadow_max_distance=169. if performance==2 else 98.
	set_weather(hour,clouds)
	ready_for_flight=true

func _process(delta):
	var camera=get_viewport().get_camera_3d()
	if camera!=null:update_lod(camera.global_position)
	if move_traffic:scenery.step(minf(delta,.1))
	if climate!=clouds or phase!=hour:set_weather(hour,clouds)
	if graphics!=performance:
		performance=graphics
		light.shadow_enabled=performance>0
		light.directional_shadow_max_distance=169. if performance==2 else 98.
		cloud_quality()

func obstacle_height(at:Vector3)->float:
	return maxf(floor_at(at),scenery.obstruction(at.x,at.z))
