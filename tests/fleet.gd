extends SceneTree
# Exercise live model replacement, stores and menu input. Use a separate test
# profile. The file is also restored at exit so developer scores are unchanged.
var g
var bad:=0
var total:=0
var save_path:="user://coastal.cfg"
var saved=PackedByteArray()
var existed:=false

func _initialize():call_deferred("run")
func expect(ok,label):
	total+=1
	if not ok:bad+=1
	print("PASS " if ok else "FAIL ",label)
func key(k):
	var ev=InputEventKey.new()
	ev.keycode=k
	ev.pressed=true
	g._input(ev)
func pad(k):
	var ev=InputEventJoypadButton.new()
	ev.button_index=k
	ev.pressed=true
	g._input(ev)
func draw_page():
	if DisplayServer.get_name()=="headless":return
	g.hud.immediate()
	for j in 2:await RenderingServer.frame_post_draw
func click(p:Vector2,action:String):
	expect(g.hud.hit(p)==action,"control "+action+" at "+str(p))
	var ev=InputEventMouseButton.new()
	ev.button_index=MOUSE_BUTTON_LEFT
	ev.pressed=true
	ev.position=p
	g._input(ev)
func advance(n):
	for j in n:g.advance_game(.025,Vector3.ZERO,.0,false,false,false)
func runway(jet):
	var ok=true
	for id in ["WheelNL","WheelNR","WheelL","WheelR"]:
		var wheel=jet.parts[id]
		var bottom=wheel.global_position.y-(.287 if "N" in id else .449)
		ok=ok and absf(bottom)<.013
	expect(ok,"all four tyres meet the hangar floor")
func run():
	existed=FileAccess.file_exists(save_path)
	if existed:saved=FileAccess.get_file_as_bytes(save_path)
	var legacy=ConfigFile.new()
	legacy.set_value("records","3",1789)
	legacy.set_value("game","metric",false)
	legacy.set_value("game","audio",false)
	legacy.set_value("game","graphics",0)
	legacy.save(save_path)
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.auto_follow=false
	expect(not g.sukhoi and g.medal[3]==1789,"v1.3 profile retained")
	key(KEY_5)
	await draw_page()
	if DisplayServer.get_name()!="headless":
		click(Vector2(333,209),"air_su57")
	else:key(KEY_E)
	await process_frame
	var su=g.jet
	expect(su.is_su and g.f.is_su and g.choice==4 and g.sukhoi,"menu keeps the mission and changes airframes")
	expect(g.medal.get(3,0)==0 and g.metric,"separate records and metric default")
	expect(su==g.ops.jet and su==g.flight_team.airframe,"formation and exercise director rebound")
	expect(su.screens.size()==4 and g.hud.glass_corners.size()==4,"four MFD feeds rebound")
	expect(su.labels==["R-74M2","R-77M","Kh-69"] and su.gun_name=="GSh-30-1","Russian mixed load")
	expect(su.parts.CruiseR.scale.is_equal_approx(Vector3.ONE),"portable rig concealment removed")
	g.medal[4]=2786
	await draw_page()
	if DisplayServer.get_name()!="headless":click(Vector2(1215,817),"strike_option")
	else:key(KEY_R)
	expect(su.labels[2]=="KAB-500S" and su.free_slot(2).id=="HammerL","alternate strike load")
	key(KEY_V)
	key(KEY_4)
	for j in 48:g.hangar_camera(.045)
	expect(su.parts.HammerR.visible and not su.parts.CruiseR.visible and su.parts.FoxL.visible,"one load in each main bay")
	expect(absf(su.parts.DartR.position.y-su.origins.DartR.y+.56)<.001,"wing-root launcher lowered")
	key(KEY_L)
	g.hangar_camera(.05)
	expect(su.parts.SpareL.visible and su.count_type(1)==4 and su.count_type(2)==0,"intercept load")
	expect(absf(su.parts.SpareR.position.z-su.parts.FoxR.position.z)>4.,"tandem deployment without overlap")
	key(KEY_R)
	expect(not su.all_air and su.parts.CruiseL.visible and not su.parts.HammerL.visible,"change load while bays are open")
	var remaining=su.count_type(2)
	key(KEY_6)
	expect(g.hangar==5 and g.exhibit.selection==3 and not g.jet.visible and g.exhibit.visible,"dedicated weapons gallery")
	await draw_page()
	if DisplayServer.get_name()!="headless":click(Vector2(1101,803),"extend")
	else:key(KEY_A)
	for i in 35:g.hangar_camera(.029)
	expect(absf(g.exhibit.wings[0].rotation.y)<.001,"fold Kh-69 in the gallery")
	key(KEY_A)
	for i in 35:g.hangar_camera(.029)
	expect(g.exhibit.wings[0].rotation.y<-1.35 and g.exhibit.wings[1].rotation.y>1.35,"unfold both panels in the gallery")
	key(KEY_TAB)
	expect(g.exhibit.names[g.exhibit.selection]=="R-74M2" and su.count_type(2)==remaining,"gallery does not consume a round")
	key(KEY_3)
	expect(g.jet.visible and not g.exhibit.visible and g.exhibit.specimen==null,"exit gallery")
	key(KEY_G)
	for j in 51:g.hangar_camera(.045)
	key(KEY_N)
	for j in 44:g.hangar_camera(.045)
	expect(g.h_nozzle_val==1. and su.parts.FeatherL00.basis.get_rotation_quaternion().get_angle()>.14,"variable aperture")
	key(KEY_Z)
	for j in 53:g.hangar_camera(.045)
	expect(g.h_ignite==1. and g.h_nozzle_val==0. and su.fumes[0][0].get_parent()==su.parts.ExhaustL,"plume follows gimbal")
	key(KEY_A)
	g.clock=1.05
	g.hangar_camera(.0625)
	expect(absf(su.parts.LevconL.rotation.x)>.02 and absf(su.parts.VectorL.rotation.x)>.035 and absf(su.parts.VectorL.rotation.y)>.035,"movable forebody and vectoring exhausts")
	key(KEY_1)
	key(KEY_A)
	g.h_gear=true
	for j in 58:g.hangar_camera(.05)
	runway(su)
	key(KEY_5)
	pad(JOY_BUTTON_DPAD_LEFT)
	expect(not g.sukhoi and g.h_pit and g.jet.parts.has("NozzleTopL"),"virtual d-pad switches in the cockpit")
	expect(g.medal[3]==1789 and not g.metric and g.jet.labels==["AIM-9X","AIM-120C","GBU-32"],"F-22A record and load restored")
	await process_frame
	expect(not is_instance_valid(su),"old aircraft freed")
	pad(JOY_BUTTON_DPAD_RIGHT)
	key(KEY_ESCAPE)
	key(KEY_E)
	expect(g.sukhoi and g.medal[4]==2786,"choice and Su-57 scores persist")
	var cfg=ConfigFile.new()
	cfg.load(save_path)
	expect(cfg.get_value("records","3",0)==1789 and cfg.get_value("records_su57","4",0)==2786 and cfg.get_value("game","aircraft","")=="Su57","both histories and selection on disk")
	pad(JOY_BUTTON_X)
	expect(not g.jet.cruise_load,"virtual controller strike toggle")
	pad(JOY_BUTTON_X)
	g.action("start")
	su=g.jet
	var o=g.ops
	expect(g.page=="flight" and g.mission==4 and o.gun_rounds==150,"flight starts in selected airframe")
	key(KEY_Q)
	g.action("air_f22")
	expect(g.sukhoi and g.jet==su,"no aircraft swap in flight")
	advance(53)
	o.fire()
	advance(10)
	expect(su.bay[0]==0. and su.bay[1]>.35 and su.parts.BayAftL.rotation.z<-.5 and su.parts.BayAftR.rotation.z>.5,"only both aft leaves swing")
	advance(9)
	var shot=o.last_launch
	expect(not shot.is_empty() and shot.cruise and not shot.lit and absf(shot.wings[0].rotation.y)<.01,"separation before ignition")
	if not shot.is_empty():
		advance(17)
		expect(not shot.lit and shot.wings[0].rotation.y<-.45 and shot.wings[1].rotation.y>.45,"two wings unfold after release")
		advance(17)
		expect(shot.lit and shot.flame.visible and shot.obj.visible and not su.parts.CruiseL.visible and su.count_type(2)==1,"ignition and one store consumed")
	g.home()
	g.launch(3)
	advance(61)
	o.fire()
	advance(11)
	expect(su.bay[0]>.55 and su.bay[1]==0. and su.parts.FoxL.visible and not su.parts.SpareL.visible,"only forward bay for first R-77M")
	advance(13)
	expect(o.last_launch.obj.name.begins_with("Fox") and o.last_launch.type==1,"Russian radar missile detached")
	g.home()
	g.launch(0)
	advance(21)
	g.flight_key(KEY_F7)
	expect(g.flight_team.units[0].near.name.contains("Su57") and g.flight_team.units[0].far.name.contains("Su57"),"matching Su-57 formation pair")
	var stale=g.flight_team.units[0].node
	g.home()
	key(KEY_Q)
	await process_frame
	expect(g.flight_team.units.is_empty() and not is_instance_valid(stale),"formation cleanly retired")
	g.launch(0)
	g.flight_key(KEY_F7)
	expect(g.flight_team.units[0].near.name.contains("F22A"),"matching F-22A formation pair")
	g.home()
	for i in 4:
		key(KEY_RIGHT)
		await process_frame
	expect(g.jet.is_su==false and g.hud.glass_corners.size()==4,"repeated live swaps leave one binding per MFD")
	g.sfx.silence()
	await create_timer(.16).timeout
	if existed:
		var restore=FileAccess.open(save_path,FileAccess.WRITE)
		restore.store_buffer(saved)
		restore.close()
	else:DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
	print("TOTAL ",total," / FAILED ",bad)
	quit(1 if bad else 0)
