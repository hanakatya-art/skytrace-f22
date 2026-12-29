extends SceneTree
var g
var fail=0
func _initialize():call_deferred("run")
func shot(k):
	var only=OS.get_environment("ONLY").split(" ",false)
	if only.size() and k not in only:return
	g.hud.immediate()
	for j in 2:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../qa/atlas_"+k+".png"))
	print("CAPTURE ",k)
func key(k):
	var e=InputEventKey.new()
	e.keycode=k
	e.pressed=true
	g._input(e)
func test(v,msg):
	if not v:fail+=1
	print(" PASS " if v else " FAIL ",msg)
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.sfx.enabled=false
	g.set_quality(int(OS.get_environment("QUALITY")))
	g.set_sky(0,0)
	g.home()
	g.medal.clear()
	await shot("home")
	key(KEY_F9)
	test(g.page=="atlas" and g.jet.visible==false and g.world.visible,"launch")
	for i in 8:
		key(KEY_1+i)
		test(g.scout.index==i and g.cam.position.y>=g.world.floor_at(g.cam.position)+3.99,"level "+str(i))
		await shot(str(i))
	key(KEY_1)
	key(KEY_T)
	await shot("sunset")
	key(KEY_T)
	await shot("night")
	key(KEY_Y)
	await shot("dim")
	key(KEY_T)
	key(KEY_Y)
	key(KEY_5)
	await shot("ridge")
	var before=g.cam.position
	key(KEY_SPACE)
	for j in 24:g.scout.step(.048,Vector3.ZERO,false)
	test(g.scout.orbit and g.cam.position.distance_to(before)>40.,"orbit path")
	g.scout.step(.043,Vector3(1.,0.,.0),true)
	test(not g.scout.orbit and g.scout.speed>60.,"manual cruise")
	key(KEY_U)
	test(not g.hud_on,"full viewport")
	key(KEY_ESCAPE)
	test(g.page=="home" and g.hud_on and g.scout==null and g.jet.visible,"restore")
	key(KEY_5)
	key(KEY_ENTER)
	test(g.page=="flight" and g.mission==4,"resume missions")
	print("FAILED ",fail)
	g.sfx.silence()
	await create_timer(.19).timeout
	quit(fail)
