extends SceneTree
# Import each isolated store, exercise its clip and inspect the original pivots.
var errors:=0
func _initialize():call_deferred("run")
func expect(ok,label):
	if not ok:errors+=1
	print("PASS " if ok else "FAIL ",label)
func play(anim:AnimationPlayer,take,phase:=1.):
	anim.play(take)
	anim.seek(anim.get_animation(take).length*phase,true)
func run():
	var base=OS.get_environment("SU57_STORES")
	if base=="":base=ProjectSettings.globalize_path("res://../output/Su57_Stores")
	var table={"R-74M2":"DartR","R-77M":"FoxL","KAB-500S":"HammerR","Kh-69":"CruiseR"}
	for tag in table:
		var importer=GLTFDocument.new()
		var ctx=GLTFState.new()
		var ok=importer.append_from_file(base.path_join(tag+".glb"),ctx)
		expect(ok==OK,tag+" import")
		if ok!=OK:continue
		# Preserve the constant mount-position track on the two display clips.
		# An importer that removes immutable tracks requires a pose reset on clip change.
		var scene=importer.generate_scene(ctx,30.,false,false)
		root.add_child(scene)
		var player=scene.find_child("*AnimationPlayer*",true,false)
		var body=scene.find_child(table[tag],true,false)
		var cruise=tag=="Kh-69"
		expect(player!=null and body!=null,tag+" mount and controls")
		if body==null or player==null:
			scene.free()
			continue
		var clips=player.get_animation_list()
		expect(scene.find_children("*","MeshInstance3D",true,false).size()==(3 if cruise else 1),tag+" isolated geometry")
		expect(player.has_animation("01 Release"),tag+" release clip")
		if not player.has_animation("01 Release"):
			scene.free()
			continue
		play(player,"01 Release",0.)
		expect(body.position.length()<.002 and body.scale.is_equal_approx(Vector3.ONE),tag+" visible at origin")
		play(player,"01 Release",.76)
		expect(body.position.y<-.2 and body.position.z<0.,tag+" release motion")
		if cruise:
			var l=body.get_node("GlideRL")
			var r=body.get_node("GlideRR")
			expect(l.rotation.y<-1.2 and r.rotation.y>1.2,"wings open during playback")
			for take in ["03 Fold wings","02 Open wings","03 Fold wings"]:
				play(player,take)
				expect(body.position.length()<.002,take+" at origin")
				var deployed=take.begins_with("02")
				expect(abs(l.rotation.y+r.rotation.y)<.001 and (abs(l.rotation.y)>1.2 if deployed else abs(l.rotation.y)<.01),take+" both panels")
		for name0 in clips:
			if name0!="RESET":expect(player.get_animation(name0).length>1.,tag+" "+name0+" duration")
		scene.free()
	print("STORE ERRORS ",errors)
	quit(1 if errors else 0)
