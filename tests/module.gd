extends SceneTree
# Verify the detached module against the full rig. Both files are read from disk.
var bad=0
func _initialize():call_deferred("run")
func check(ok,label):
	if not ok:bad+=1
	print("PASS " if ok else "FAIL ",label)
func asset(env:String,label:String):
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var path=OS.get_environment(env)
	if path.is_empty():path=ProjectSettings.globalize_path("res://../output/"+label)
	var status=doc.append_from_file(path,state)
	if status!=OK:
		check(false,"read "+label)
		return null
	var obj=doc.generate_scene(state)
	root.add_child(obj)
	return obj
func run():
	var jet=asset("GLB_FILE","SKYTRACE_F22A.glb")
	var kit=asset("AFT_FILE","F22A_Aft.glb")
	if not jet or not kit:quit(1);return
	var ref=jet.find_child("*AnimationPlayer*",true,false)
	var local=kit.find_child("*AnimationPlayer*",true,false)
	if not ref or not local:quit(1);return
	var pos=Vector3(0,-.105,6.795)
	kit.position=pos
	var meshes=kit.find_children("*","MeshInstance3D",true,false)
	check(meshes.size()==11,"detached mesh count")
	for m in meshes:
		var source=jet.find_child(m.name,true,false)
		if source==null:check(false,"missing "+m.name);continue
		var same=source.mesh.get_surface_count()==m.mesh.get_surface_count()
		var materials=true
		if same:
			for i in m.mesh.get_surface_count():
				var a=m.mesh.surface_get_arrays(i)
				var b=source.mesh.surface_get_arrays(i)
				for attribute in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_INDEX,Mesh.ARRAY_TEX_UV]:
					same=same and a[attribute]==b[attribute]
				materials=materials and source.get_active_material(i).resource_name==m.get_active_material(i).resource_name
		check(same and materials and (source.global_position-m.global_position).length()<.00003,m.name+" geometry, materials, offset")
	for side in ["L","R"]:
		var k="Exhaust"+side
		var hook=kit.find_child(k,true,false)
		var source=jet.find_child(k,true,false)
		check(hook and source and hook.global_position.distance_to(source.global_position)<.00003,k+" emission point")
	for pair in [["05_FlightControls","01_Vector"],["13_NozzleInspection","02_OpenClose"]]:
		var length0=ref.get_animation(pair[0]).length
		check(local.has_animation(pair[1]) and absf(local.get_animation(pair[1]).length-length0)<.001,"duration "+pair[1])
		ref.play(pair[0])
		local.play(pair[1])
		var peak=.0
		for step in 101:
			var tm=length0*step*.01
			ref.seek(tm,true)
			local.seek(tm,true)
			for k in ["NozzleTopL","NozzleTopR","NozzleBaseL","NozzleBaseR"]:
				var a=jet.find_child(k,true,false)
				var b=kit.find_child(k,true,false)
				peak=maxf(peak,a.global_position.distance_to(b.global_position))
				peak=maxf(peak,(a.global_basis.y-b.global_basis.y).length())
		check(peak<.00003,pair[1]+" pose comparison @101 samples   deviation "+str(peak))
	print("MODULE ERRORS ",bad)
	jet.queue_free()
	kit.queue_free()
	for i in 4:await process_frame
	quit(int(bad>0))
