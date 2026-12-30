extends SceneTree
var failed=0
var scene
var player

func _initialize():call_deferred("run")
func check(ok,msg):
	if not ok:failed+=1
	print("PASS " if ok else "FAIL ",msg)
func at(key:String):
	return scene.find_child(key,true,false)
func frame(f:int):
	player.seek((f-1)/30.,true)
func run():
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var path=OS.get_environment("SU57_GLB")
	if path=="":path=ProjectSettings.globalize_path("res://../output/SKYTRACE_Su57.glb")
	var err=doc.append_from_file(path,state)
	if err!=OK:quit(1);return
	scene=doc.generate_scene(state)
	root.add_child(scene)
	player=at("*AnimationPlayer*")
	if not player:quit(1);return
	var clips=player.get_animation_list()
	var played=0
	var all=""
	for key in clips:
		if key=="RESET":continue
		var take=player.get_animation(key)
		check(take.length>.4 and take.get_track_count()>0,key)
		played+=1
		player.play(key)
		player.seek(take.length*.5,true)
		if key.begins_with("00"):all=key
	check(played==15,"15 clips")
	player.play(all)
	frame(1)
	check(at("CruiseR").scale.x<.002 and at("HammerR").scale.x>.997,"no double load")
	frame(18)
	check(absf(at("LevconR").rotation.x)>.011 and absf(at("SlabR").rotation.x)>.15,"moving surfaces")
	frame(88)
	for key in ["WheelL","WheelR","WheelNL","WheelNR"]:
		var floor_y=at(key).global_position.y-(.287 if "N" in key else .449)
		check(absf(floor_y+1.882)<.002,"wheel plane "+key)
	frame(111)
	check(at("Canopy").rotation_degrees.x>32.,"canopy")
	frame(214)
	check(absf(at("BayFrontR").rotation.z)>1.72 and absf(at("BayAftL").rotation.z)>1.72 and at("DartL").position.y<-.8,"tandem bays + rails")
	frame(257)
	check(at("FoxL").global_position.z<-13.,"R-77M")
	frame(358)
	check(at("CruiseR").position.y<-2. and at("HammerR").scale.x<.002 and at("GlideRR").rotation.y>1.33 and at("GlideRL").rotation.y<-1.33,"Kh-69 wings")
	frame(431)
	check(absf(at("FeatherL00").rotation.y)>.14 and absf(at("FeatherR04").rotation.x)>.14,"aperture")
	frame(449)
	check(absf(at("VectorR").rotation.y)>.07,"coupled vectoring")
	frame(582)
	check(at("DartR").global_position.z<-21. and at("DartL").global_position.z>0.,"R-74M2")
	frame(664)
	check(at("HammerR").global_position.y<-9. and absf(at("HammerR").rotation.x)>.57,"KAB-500S")
	frame(720)
	check(at("HammerR").global_position.y>-.35 and absf(at("SideDoorL").rotation.z)<.01 and at("LegL").scale.x<.002,"back to neutral")
	scene.queue_free()
	await process_frame
	print("SU GLB ERRORS ",failed)
	quit(1 if failed else 0)
