extends SceneTree
var g
var f
var o
var h
var failures:=0
var here:String
func _initialize():call_deferred("run")
func check(value,title):
	if not value:failures+=1
	print("PASS " if value else "FAIL ",title)
func click(p:Vector2,button:=MOUSE_BUTTON_LEFT):
	var event=InputEventMouseButton.new()
	event.position=p
	event.pressed=true
	event.button_index=button
	g._input(event)
func capture(k):
	h.immediate()
	for j in 2:await RenderingServer.frame_post_draw
	if k!="":root.get_texture().get_image().save_png(here+"/tap_"+k+".png")
func find_center(i):
	var points=h.projected_display(i)
	var total=Vector2.ZERO
	for j in points.size()-1:total+=points[j]
	return total/maxi(1,points.size()-1)
func run():
	here=ProjectSettings.globalize_path("res://../qa/")
	g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.no_updates=true
	g.auto_follow=false
	g.set_quality(0)
	g.set_sky(0,2)
	g.launch(3)
	g.go_view(1)
	g.quick_view=true
	g.flash_time=.0
	g.intro=.0
	o=g.ops
	f=g.f
	h=g.hud
	for j in 22:g.advance_game(.037,Vector3(.114,.456,0),0.,false,false,false)
	g.head=Vector2(.046,-.046)
	g.zoom=1.103
	g.flight_camera(.0)
	await capture("deck")
	print("Root ",root.get_visible_rect()," display ",root.get_texture().get_size()," bank ",rad_to_deg(f.roll))
	for i in 4:
		var pos=find_center(i)
		var k=h.hit(pos)
		check(k=="panel"+str(i),"cockpit screen %d projects to %s found %s"%[i,pos,k])
		click(pos)
		check(g.pop==i and o.queued<0.,"click display %d without firing"%i)
		g.pop=-1
	h.mouse_motion(find_center(1))
	await capture("hover")
	click(find_center(1))
	await capture("selection")
	var offset:Vector3=o.tracks[1].echo-f.pos
	var p=Vector2(42,254)+Vector2(240,226)*538./480.+Vector2(offset.x,offset.z).rotated(-f.yaw)*170.*538./480./o.range_m
	h.mouse_motion(p)
	await capture("id")
	check(h.hit(p)=="pick1","radar contact hit at %s = "%p+h.hit(p))
	click(p)
	check(o.selected==1,"designate second track")
	click(p,MOUSE_BUTTON_WHEEL_UP)
	check(o.range_m==10000. and is_equal_approx(g.zoom,1.103),"radar wheel has priority")
	o.power()
	await capture("power")
	click(Vector2(311,507))
	check(o.radar_on,"restore radar on STBY banner")
	g.action("panel0")
	await capture("chart")
	var point=h.chart_at(o.TOWNS[4],Rect2(42,254,538,538).grow(-538.*5./480.))
	check(h.hit(point)=="wp4","navigation point at %s = "%point+h.hit(point))
	click(point)
	check(o.wp==4,"change selected waypoint by clicking MFD")
	for key in ["pause","map","guide","options","quit"]:
		g.overlay=key
		await capture("")
		check(g.hud.navigation()==g.hud.actions0,"on-screen and input order agree for "+key)
	g.sfx.silence()
	print("RESULT failures ",failures)
	await create_timer(.2).timeout
	quit(failures)
