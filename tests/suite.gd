extends SceneTree
var g
var errors=0
var total=0
var smooth_time=0.
func _initialize():call_deferred("run")
func expect(ok,label):
	total+=1
	if not ok:errors+=1
	print(" PASS  " if ok else " FAIL  ",label)
func clock(delta:float=.05,axes:=Vector3.ZERO,gas:=0.,boost:=false,brake:=false,gun:=false):
	g.advance_game(delta,axes,gas,boost,brake,gun)
func elapse(t:float):
	for i in ceili(t/.05):
		if g.page!="flight":return
		clock()
func record():
	var f=g.f
	var ops=g.ops
	print("[%.2f]"%g.elapsed," result:",g.result_success if g.page=="result" else g.page," end=",g.end_reason," M%.2f"%f.mach," h %.1f"%f.asl," vel=",f.velocity," pos=",f.pos," AP=",f.control," scores ",ops.air_score," / ",ops.ground_score," / ",ops.evades," hit points ",f.integrity," time ",g.elapsed," lock ",ops.lock_ok," current ",ops.target.get("id","--")," armed ",ops.LABELS[ops.weapon]," bearing ",rad_to_deg(ops.target.get("bearing",0.)))
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.quality=0
	g.sfx.enabled=false
	g.assisted=true
	g.auto_follow=true
	g.home()
	var o=g.ops
	expect(g.page=="home" and g.world.raw.size()==2049*2049*4,"scene built and map read")
	expect(g.jet.parts.size()>125 and g.jet.screens.size()==4,"rig present and MFDs wired")
	g.showroom()
	g.action("part3")
	g.action("demo_gear")
	for i in 5:g.hangar_camera(.5)
	expect(g.jet.bay[0]==1. and g.jet.rails[1]==1. and g.f.gear==1. and g.jet.parts.FoxL.visible,"gear and 4 bays open")
	g.action("load")
	g.hangar_camera(.05)
	expect(g.jet.count_type(1)==4 and g.jet.parts.SpareL.visible,"dual racks")
	g.launch(1)
	o.fire()
	expect(o.queued<0. and not g.watching,"ground inhibit")
	for i in 960:
		var v=Vector3.ZERO
		if g.f.speed>74 and g.f.pitch<.195 and g.f.asl<247:v.x=.44
		if g.f.agl>24 and g.f.gear_down:g.flight_key(KEY_G)
		clock(.05,v,1.,g.elapsed<7.)
		if g.page=="result":break
	record()
	expect(g.page=="result" and g.result_success and g.f.first_liftoff and g.f.gear==.0,"departure")
	g.launch(2)
	g.flight_key(KEY_J)
	expect(g.f.control=="APP","APP capture")
	for i in 1460:
		clock(.05)
		if g.page=="result":break
	record()
	expect(g.page=="result" and g.result_success and g.f.touchdown and g.f.touchdown_rate<3. and g.f.speed<1.72,"auto-approach and rollout")
	g.action("free")
	expect(g.page=="flight" and g.mission==0 and not g.downed,"continue free from landing")
	g.launch(0)
	g.flight_key(KEY_P)
	clock(.05)
	expect(g.f.control=="ALT","altitude hold")
	clock(.05,Vector3(.0,.984,.0))
	expect(g.f.control=="MAN","pilot override")
	g.flight_key(KEY_Z)
	elapse(37.)
	record()
	expect(g.f.dry_cruise and not g.f.afterburner and g.f.top_speed>1.3,"dry supersonic")
	g.launch(0)
	for i in 800:clock(.05,Vector3.ZERO,.0,true)
	record()
	expect(g.f.afterburner and g.f.top_speed>2.,"afterburner > Mach 2")
	g.launch(3)
	elapse(1.)
	expect(o.lock_ok and o.selected==0,"A/A search and lock")
	o.cycle_track()
	expect(o.selected==1 and not o.lock_ok,"next radar track and dwell")
	o.lock_switch()
	elapse(1.3)
	expect(not o.lock_ok,"manual lock inhibit")
	o.lock_switch()
	elapse(1.1)
	expect(o.lock_ok,"manual reacquire")
	o.set_range(-1)
	o.set_range(-1)
	expect(o.range_m==5000,"scope range")
	o.power()
	o.fire()
	expect(o.target.is_empty() and not o.radar_on and not g.watching,"radar off and no launch")
	o.power()
	elapse(4.)
	expect(o.lock_ok,"sweep reacquisition")
	g.launch(3)
	elapse(8.03)
	expect(o.incoming_time<8.,"threat warning")
	o.counter()
	elapse(5.)
	expect(o.evades==1 and o.flare_count==17 and g.f.integrity==100. and o.threats.is_empty(),"decoy success")
	g.launch(3)
	elapse(13.1)
	expect(g.f.integrity==66. and o.evades==0,"missile damage")
	g.launch(3)
	elapse(8.18)
	for i in 52:clock(.05,Vector3(0.,1.,0.))
	expect(o.evades>=1 and g.f.integrity>=100,"bank to evade")
	g.launch(3)
	g.flight_key(KEY_1)
	elapse(.91)
	o.fire()
	elapse(.56)
	expect(o.queued>0 and g.jet.cheek[0]>.95 and g.jet.rails[0]>0. and g.watching,o.LABELS[0]+" rail motion")
	elapse(.26)
	expect(o.ever_fired==1 and o.shots.size()==1 and g.jet.count_type(0)==1,"separation and inventory")
	elapse(1.04)
	expect(g.jet.cheek[0]<=.21 and not o.shots.is_empty() and o.shots[0].lit,"rail and doors close / ignition")
	elapse(3.04)
	expect(o.air_score==1 and g.watch_hold>0,o.LABELS[0]+" impact")
	g.launch(3)
	g.auto_follow=false
	g.f.pos=o.tracks[0].p+Vector3(0,0,562)
	for i in 22:clock(.05,Vector3.ZERO,0.,false,false,true)
	expect(o.gun_rounds<(146 if g.sukhoi else 467) and g.f.gun_heat>.25 and o.air_score==1,"gun burst hit and heat")
	for task in [3,4,5]:
		for follow in [false,true]:
			g.launch(task)
			g.auto_follow=follow
			var last=0
			for j in 1000:
				var can=not g.watching and o.lock_ok and o.cooldown<.001 and o.queued<0. and j-last>29
				if can:
					print("Fire ",o.LABELS[o.weapon]," ",o.target.id," t=",snappedf(g.elapsed,.01)," mode=",task," camera=",follow)
					o.fire()
					last=j
				elif o.incoming_time<3.27:o.counter()
				clock()
				if g.page=="result":break
			record()
			expect(g.page=="result" and g.result_success and o.complete(),"mission %d  follow=%s"%[task,follow])
			if task==4:expect(o.ever_fired==2,o.LABELS[2]+" release count")
			if g.result_success and g.page=="result":
				g.action("free")
				elapse(.816)
				expect(g.mission==0 and g.page=="flight" and g.f.crash.is_empty(),"free after task")
	g.launch(0)
	g.f.pos=Vector3(-15000,15.,5200.)
	g.f.path=Basis(Vector3.RIGHT,-.6)
	elapse(4.)
	expect(g.page=="result" and not g.result_success and g.downed,"terrain failure debrief")
	g.action("again")
	expect(g.page=="flight" and not g.downed and g.jet.visible and g.f.integrity==100. and o.shots.is_empty(),"reset")
	g.flight_key(KEY_M)
	g.action("wp5")
	g.escape()
	expect(g.overlay=="" and o.wp==5,"navigation map")
	g.flight_key(KEY_J)
	elapse(1.)
	expect(g.f.control=="NAV","navigation autopilot")
	g.escape()
	g.action("guide")
	g.escape()
	expect(g.overlay=="pause","modal stack")
	g.action("resume")
	g.action("home")
	expect(g.page=="home" and g.overlay=="","resume and return")
	print("TOTAL ",total," / FAILED ",errors)
	g.sfx.silence()
	await create_timer(.19).timeout
	g.queue_free()
	for n in 4:await process_frame
	quit(errors)
