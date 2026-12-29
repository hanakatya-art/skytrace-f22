extends SceneTree
var g
func _initialize():call_deferred("run")
func shot(k:String):
	var only=OS.get_environment("ONLY")
	if only!="" and not only.split(" ").has(k):return
	print("CAPTURE ",k, " ", g.cam.unproject_position(g.cam.position-g.cam.basis.z*20.))
	g.hud.immediate()
	for _j in 3:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../qa/") + "game_"+k+".png")
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.medal.clear()
	g.auto_follow=true
	g.set_quality(int(OS.get_environment("QUALITY")))
	g.home()
	await shot("home")
	g.showroom()
	g.hangar_camera(.3)
	await shot("hangar")
	g.action("part1")
	g.hangar_camera(2.)
	await shot("hood")
	g.h_hood=false
	g.action("part2")
	g.action("demo_boost")
	g.hangar_camera(2.)
	await shot("boost")
	g.h_afterburner=false
	g.action("part3")
	for j in 30:g.hangar_camera(.041)
	await shot("bombs")
	g.action("part4")
	g.hangar_camera(.1)
	await shot("office")
	g.home()
	g.action("guide")
	await shot("help")
	g.overlay="options"
	await shot("settings")
	g.launch(0)
	g.intro=.0
	await shot("coast")
	g.go_view(1)
	g.flight_camera(.0)
	await shot("pov")
	g.launch(3)
	g.intro=.0
	for j in 28:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	await shot("air")
	g.overlay="pause"
	await shot("pause")
	g.overlay="map"
	await shot("map")
	g.overlay=""
	g.pop=1
	await shot("radar")
	g.flight_key(KEY_E)
	await shot("eye")
	g.pop=-1
	g.ops.fire()
	for j in 9:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	await shot("release")
	for j in 13:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	await shot("missile")
	for j in 120:
		g.advance_game(.048,Vector3.ZERO,.0,false,false,false)
		if g.watch_hold>0. and g.watch_hold<2.03:break
	await shot("hit")
	g.launch(2)
	g.intro=.0
	await shot("approach")
	g.launch(1)
	await shot("runway")
	g.launch(4)
	g.intro=0.
	for j in 28:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	await shot("ground")
	g.flight_key(KEY_E)
	await shot("pod")
	g.pop=-1
	g.flight_key(KEY_COMMA)
	for j in 15:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	await shot("sector")
	g.finish(true,"훈련 표적 처리 완료")
	g.page="result"
	await shot("result")
	g.launch(3)
	for j in 175:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	g.flight_key(KEY_F5)
	await shot("rwr")
	g.launch(0)
	g.f.start(g.world,Vector3(5700,1648,-2243),189.,58.,1.)
	for j in 14:g.advance_game(.05,Vector3.ZERO,.0,false,false,false)
	g.flight_key(KEY_F5)
	await shot("mount")
	g.launch(0)
	g.go_view(1)
	g.quick_view=true
	g.flight_camera(.0)
	await shot("dials")
	g.sfx.silence()
	await create_timer(.19).timeout
	quit()
