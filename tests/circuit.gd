extends SceneTree
var g
var errors:=0
func _initialize():call_deferred("run")
func report():
	var o=g.ops
	var f=g.f
	var c=g.course
	print("[%5.1f] %d gate %d  pos %d,%d h %d sp %d hdg %03d bank %d rate %.1f  ctrl %s  tgt %s  HP %d   %s"%[g.elapsed,c.phase,c.gate,f.pos.x,f.pos.z,f.asl,f.speed,f.heading,rad_to_deg(f.roll),f.v_speed,f.control,o.target.get("id","-"),f.integrity,g.end_reason])
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.sfx.enabled=false
	g.assisted=true
	g.quality=0
	var o=g.ops
	for camera in [false,true]:
		g.auto_follow=camera
		g.launch(6)
		g.flight_key(KEY_ENTER)
		var f=g.f
		var c=g.course
		var phase=-1
		var gate=-1
		var active=false
		var cd=0.
		var last=0
		for i in 6100:
			var stick=Vector3.ZERO
			var power=0.
			var burner=false
			if c.phase!=phase or c.gate!=gate or i%100==0:
				report()
				phase=c.phase;gate=c.gate
			if c.phase==1:
				if f.speed<105.:burner=true
				if f.speed>74 and f.pitch<.194 and f.asl<306:stick.x=.52
				if f.agl>26 and f.gear_down:g.flight_key(KEY_G)
			if c.phase in [2,3]:
				if c.phase==3 and o.target.is_empty() and o.shots.is_empty() and f.control!="ING":g.flight_key(KEY_J)
				if f.control not in ["TRK","ING"] and not o.target.is_empty() and not g.watching and (not o.lock_ok or c.phase==2):
					g.flight_key(KEY_K)
				if not g.watching and o.lock_ok and o.cooldown==0 and o.queued<0. and c.phase==phase and i-last>24:
					print("    fire ",o.target.id," at ",o.target.distance," m")
					o.fire()
					last=i
				if o.incoming_time<4.13:o.counter()
			if c.phase==4 and not active:
				g.flight_key(KEY_J)
				active=true
			g.advance_game(.1,stick,power,burner,false,false)
			if g.page=="result":break
		report()
		var passed=g.page=="result" and g.result_success and f.ground and f.speed<1.71 and o.air_score==2 and o.ground_score==2
		print("COMPLETE ",passed," camera=",camera," ground=",o.ground_score," air=",o.air_score," vs=",f.touchdown_rate," err=",g.end_reason)
		if not passed:errors+=1
		if (not passed) and OS.get_environment("BOTH")=="":break
	print("FAILED ",errors)
	g.sfx.silence()
	await create_timer(.21).timeout
	g.queue_free()
	for j in 4:await process_frame
	quit(errors)
