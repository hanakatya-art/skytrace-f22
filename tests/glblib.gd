extends SceneTree
var bad:=0
func _initialize():call_deferred("run")
func check(x,label):
	if not x:bad+=1
	print("PASS " if x else "FAIL ",label)
func run():
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var path=OS.get_environment("GLB_FILE")
	if path.is_empty():path=ProjectSettings.globalize_path("res://../output/SKYTRACE_F22A.glb")
	var err=doc.append_from_file(path,state)
	check(err==OK,"GLB read")
	if err:quit(1);return
	var scene=doc.generate_scene(state)
	root.add_child(scene)
	var player=scene.find_child("*AnimationPlayer*",true,false)
	check(player!=null,"animation player")
	if not player:quit(1);return
	var clips=player.get_animation_list()
	print("ACTIONS ",clips)
	var actual=0
	for key in clips:
		if key=="RESET":continue
		var anim=player.get_animation(key)
		check(anim.length>=1. and anim.get_track_count()>0,"valid "+key)
		actual+=1
		player.play(key)
		player.seek(anim.length,true)
		if key=="02_GearDown":check(absf(scene.find_child("NoseLeg",true,false).rotation.x)<.02,"down lock")
		if key=="03_GearUp":check(absf(scene.find_child("NoseLeg",true,false).rotation.x)>1.1,"up lock")
		if key=="04_OpenCanopy":check(absf(scene.find_child("Canopy",true,false).rotation.x)>.5,"canopy open")
		if key=="06_WeaponsBay":check(absf(scene.find_child("BayOuterL",true,false).rotation.z)>1.7,"main doors")
		if key=="13_NozzleInspection":
			for tag in ["L","R"]:
				var t=scene.find_child("NozzleTop"+tag,true,false)
				var b=scene.find_child("NozzleBase"+tag,true,false)
				check(absf(t.rotation.x)+absf(b.rotation.x)<.01,"stow "+tag)
				player.seek(1.56,true)
				check(absf(t.rotation_degrees.x+56)<.01 and absf(b.rotation_degrees.x-56)<.01,"inspection "+tag)
				player.seek(anim.length,true)
		var store="Dart" if key.contains("AIM9X") else "Fox" if key.contains("120") else "Hammer" if key.contains("GBU") else ""
		if store!="":
			var pos=scene.find_child(store+key.right(1),true,false).global_position
			check(pos.y<-16. if store=="Hammer" else pos.z<-41.,"release "+store+key.right(1)+" "+str(pos))
	check(actual==13,"all key actions")
	scene.queue_free()
	await process_frame
	print("GLB import failures ",bad)
	quit(1 if bad else 0)
