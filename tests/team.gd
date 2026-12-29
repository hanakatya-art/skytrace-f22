extends SceneTree
var g
var captain
var wing
var failures=0
func _initialize():call_deferred("test")
func expect(ok,label):
	if not ok:failures+=1
	print("PASS " if ok else "FAIL ",label)
func sim(n,input):
	for i in n:g.advance_game(.036,input,0.,false,false,false)
func snap(label):
	if DisplayServer.get_name()=="headless":return
	g.flash_time=.0
	g.hud.immediate()
	for i in 2:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../qa/team_"+label+".png"))
	print("CAPTURE ",label)
func test():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.sfx.enabled=false
	g.set_quality(int(OS.get_environment("QUALITY")))
	g.set_sky(0,2)
	g.launch(0)
	g.intro=.0
	captain=g.f
	wing=g.flight_team
	g.flight_key(KEY_F7)
	sim(25,Vector3.ZERO)
	expect(wing.mode==1 and wing.units[0].node.visible and not wing.units[1].node.visible,"two-aircraft mode")
	await snap("two")
	g.flight_key(KEY_F7)
	sim(33,Vector3(.0,.22,.0))
	expect(wing.mode==2 and wing.units[0].node.visible and wing.units[1].node.visible,"three-aircraft mode")
	await snap("three")
	g.go_view(1)
	sim(19,Vector3(.099,.332,.0))
	await snap("deck")
	g.go_view(0)
	g.flight_key(KEY_F7)
	sim(86,Vector3(.01,-.146,.0))
	expect(wing.mode==3 and wing.units[0].near.visible and wing.units[1].far.visible,"distant formation LOD")
	await snap("file")
	g.flight_key(KEY_F7)
	expect(wing.mode==0 and not wing.visible,"leave team")
	for j in 2:g.flight_key(KEY_F7)
	var closest=1e4
	var clear=1e4
	var upright=true
	for i in 55:
		var pp=Vector3(8321.+i*73.,433.,2565.-i*111.)
		captain.pos=pp+Vector3.UP*g.world.floor_at(pp)
		captain.update_sensors()
		wing.step(.048,captain,g.cam)
		var left=wing.units[0].node
		var right=wing.units[1].node
		upright=upright and absf(left.basis.determinant()-1.)<.005
		closest=minf(closest,left.position.distance_to(right.position))
		for ship in [left,right]:
			closest=minf(closest,ship.position.distance_to(captain.pos))
			clear=minf(clear,ship.position.y-g.world.floor_at(ship.position))
	expect(closest>32. and clear>71. and upright,"mountain clearance "+str(clear)+" min separation "+str(closest))
	g.launch(3)
	g.flight_key(KEY_F7)
	expect(wing.mode==0 and not wing.visible,"missions keep training targets separate")
	g.action("home")
	g.action("hangar")
	expect(not wing.visible,"no model retained in hangar")
	g.sfx.silence()
	print("FAILED ",failures)
	await create_timer(.19).timeout
	quit(failures)
