extends SceneTree
var g
func _initialize():call_deferred("run")
func run():
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.sfx.silence()
	var o=g.ops
	for i in o.TOWNS.size():
		var pt=o.TOWNS[i]
		print("MARK ",o.NAMES[i]," position ",pt," floor: ",g.world.floor_at(pt)," structure:",g.world.scenery.obstruction(pt.x,pt.z))
	for first in [1,4,5,0,3,2]:
		g.launch(0)
		var f=g.f
		g.action("wp"+str(first))
		g.flight_key(KEY_J)
		var low=INF
		var d=INF
		var n=0
		var before=o.wp
		for j in 30500:
			o.aim_system()
			f.advance(.015625,Vector3.ZERO,0.,false,false)
			var dst=f.pos.distance_to(o.TOWNS[o.wp])
			if before!=o.wp:
				print("  AT ",before," time ",j/64.," prior nearest ",int(d)," AGL ",int(low)," pose ",f.pos," heading %d"%int(f.heading)," m/s %d"%int(f.speed))
				n+=1
				before=o.wp
				d=INF
				low=INF
			d=minf(d,dst)
			low=minf(low,f.agl)
			if f.crash!="" or n>=8:break
		print("ROUTE ",first," reached ",n," last destination ",o.wp," d=%d"%d," agl=",int(low)," crash ",f.crash," position ",f.pos)
	g.queue_free()
	for j in 5:await process_frame
	quit()
