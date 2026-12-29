extends SceneTree
var g
var bad:=0
func _initialize():call_deferred("run")
func ck(pass0:bool,k):
	if not pass0:bad+=1
	print("PASS " if pass0 else "FAIL ",k)
func shot(k):
	var only=OS.get_environment("ONLY")
	if DisplayServer.get_name()=="headless":return
	if only!="" and not only.split(" ").has(k):return
	g.hud.immediate()
	for i in 3:await RenderingServer.frame_post_draw
	var p=ProjectSettings.globalize_path("res://../qa/") + "game_"+k+".png"
	root.get_texture().get_image().save_png(p)
	print("CAPTURE ",k)
func tick(n:=60):
	for j in n:
		g.clock+=1./30.
		g.hangar_camera(1./30.)
		if g.h_ignite*g.h_nozzle_val>.0001:bad+=1
func keyboard(k:int):
	var event=InputEventKey.new()
	event.keycode=k
	event.physical_keycode=k
	event.pressed=true
	g._input(event)
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.set_quality(int(OS.get_environment("QUALITY")))
	g.home()
	keyboard(KEY_V)
	keyboard(KEY_3)
	tick()
	ck(g.hangar==2 and not g.h_afterburner and not g.h_nozzle,"inspection pose")
	await shot("exhaust")
	keyboard(KEY_T)
	tick()
	ck(g.h_plan and g.h_el>1.47,"top view")
	var tip=g.cam.unproject_position(g.f.pos+Vector3(0,.41,7.73))
	var hub=g.cam.unproject_position(g.f.pos+Vector3(0,.41,5.676))
	ck(tip.x>hub.x and absf(tip.y-hub.y)<6.,"nozzle side-on plan alignment")
	await shot("plan")
	keyboard(KEY_N)
	tick(17)
	await shot("rise")
	tick()
	ck(g.h_nozzle and not g.h_plan,"stowed plume")
	for wing in ["L","R"]:
		ck(absf(g.jet.parts["NozzleTop"+wing].rotation_degrees.x+56.)<.02 and absf(g.jet.parts["NozzleBase"+wing].rotation_degrees.x-56.)<.02,"raised "+wing)
	await shot("open")
	keyboard(KEY_Z)
	tick(52)
	ck(g.h_ignite>.99 and g.h_nozzle_val==0.,"interlock ignition")
	await shot("burn")
	g.h_az=-2.36
	g.h_el=.373
	tick()
	await shot("hot33")
	g.h_az=-1.826
	g.h_el=.64
	g.h_range=11.1
	tick()
	await shot("hotwing")
	keyboard(KEY_N)
	tick(56)
	ck(g.h_ignite==0 and g.h_nozzle_val>=.999,"interlock maintenance")
	keyboard(KEY_1)
	tick()
	keyboard(KEY_N)
	tick()
	ck(g.h_nozzle and g.hangar==2,"shortcut from fuselage")
	g.h_az=-2.44
	g.h_el=-.306
	tick()
	await shot("lowopen")
	keyboard(KEY_3)
	keyboard(KEY_A)
	tick()
	ck(not g.h_nozzle and absf(g.jet.parts.NozzleTopL.rotation.x-g.jet.parts.NozzleBaseL.rotation.x)<.05,"flight vector")
	g.launch(0)
	g.intro=0.
	for i in 115:g.advance_game(.046,Vector3(.012,0.,.0),.0,true,false,false)
	await shot("flyburn")
	print("NOZZLE ERRORS ",bad)
	g.sfx.silence()
	await create_timer(.205).timeout
	g.queue_free()
	for j in 6:await process_frame
	quit(int(bad>0))
