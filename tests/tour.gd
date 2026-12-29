extends SceneTree
var demo
var failures=0
func _initialize():call_deferred("run")
func check(cond,label):
	if not cond:failures+=1
	print("PASS " if cond else "FAIL ",label)
func tap(k):
	var ev=InputEventKey.new()
	ev.keycode=k
	ev.pressed=true
	demo._unhandled_input(ev)
func run():
	demo=load("res://examples/HaeonTour.tscn").instantiate()
	root.add_child(demo)
	await process_frame
	check(demo.region.ready_for_flight and demo.cam.current,"standalone geometry")
	for k in range(8):
		tap(KEY_1+k)
		await process_frame
		check(demo.scout.index==k and demo.cam.position.y>=demo.region.obstacle_height(demo.cam.position)+4.4,"view "+str(k+1))
	tap(KEY_T)
	tap(KEY_Y)
	tap(KEY_F10)
	tap(KEY_SPACE)
	for n in 3:await process_frame
	check(demo.scout.orbit and demo.region.phase==1 and demo.region.climate==1 and demo.region.performance==2,"tour controls")
	demo.queue_free()
	for i in 3:await process_frame
	print("TOUR ERRORS ",failures)
	quit(failures)
