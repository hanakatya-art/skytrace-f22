extends Node3D
const Circuit=preload("res://game/circuit.gd")
const Air=preload("res://game/flight.gd")
const Airframe=preload("res://game/airframe.gd")
const Terrain=preload("res://terrain/archipelago.gd")
const Particles=preload("res://game/effects.gd")
const Ops=preload("res://game/operations.gd")
const Mixer=preload("res://game/audio.gd")
const SORTIES=["자유 비행","이륙 훈련","착륙 훈련","공대공 요격","공대지 정밀 타격","복합 작전","통합 출격"]
const SORTIE_EN=["FREE FLIGHT","TAKEOFF","APPROACH","INTERCEPT","STRIKE","COMBINED","FULL SORTIE"]
const BRIEFS=["해안 도시와 설령 산맥을 탐색하세요.\n서쪽 훈련장에서는 자유 사격이 가능합니다.","활주로 36에서 출발합니다.\n이륙 후 바퀴를 접고 고도 250 m를 확보하세요.","활주로 36에 착륙해 완전히 정지하세요.\nJ 키로 자동 착륙 보조를 쓸 수 있습니다.","다가오는 무인 표적기 3대를 요격하세요.\n미사일 경보가 울리면 X로 플레어를 방출하세요.","해상 훈련장의 표적 2곳을 무력화하세요.\n추적 카메라로 유도폭탄의 낙하를 볼 수 있습니다.","무인 표적기 2대와 지상 표적 2곳을 처리하세요.\n남은 무장과 위협 방향을 함께 확인하세요.","엔진 시동과 이륙부터 요격, 타격, 귀환까지\n한 번의 출격으로 모두 완수하세요."]
const VIEWS=["추적","조종석","광각","무장창","관측"]
const LIGHT=["정오","일몰","야간"]
const SKY=["구름 조금","흐림","쾌청"]
const GFX=["절약","표준","높음"]
const ZOOM=[48.,75.,61.,48.,28.]
const SAVE="user://coastal.cfg"
var f
var course
var scout
var flight_team
var jet
var sukhoi:=false
var kh69:=true
var scorebooks:=[{},{}]
var display_units:=[false,true]
var building
var world
var fx
var ops
var sfx
var hud
var cam:Camera3D
var page:="home"
var overlay:=""
var previous:=""
var choice:=0
var mission:=0
var menu_cursor:=0
var view:=0
var prev_view:=0
var fullscreen:=false
var time_index:=0
var weather_index:=0
var quality:=1
var assisted:=true
var hud_on:=true
var auto_follow:=true
var help_visit:=false
var metric:=false
var pitch_flip:=false
var paused:=false
var fly_mouse:=false
var joypad:=false
var dragging:=false
var zoom:=1.
var head:=Vector2.ZERO
var menu_time:=.0
var elapsed:=.0
var clock:=0.
var noise:=0.
var watch_time:=.0
var watching:=false
var watch_shot={}
var watch_hold:=0.
var impact_point:=Vector3.ZERO
var impact_from:=Vector3.ZERO
var screen_shake:=0.
var focus_name:=""
var last_warn:=""
var warn_cd:=0.
var pop:=-1
var flash:=""
var flash_time:=0.
var show_timer:=0.
var end_text:=""
var result_success:=false
var finished:=-1.
var end_reason:=""
var intro:=0.
var hangar:=0
var exhibit
var h_turn:=true
var h_az:=-.831
var h_el:=.471
var h_range:=22.
var h_pit:=false
var h_gear:=false
var h_bays:=false
var h_flaps:=false
var h_hood:=false
var h_hood_val:=.0
var h_afterburner:=false
var h_nozzle:=false
var h_nozzle_val:=0.
var h_plan:=false
var h_align:=false
var h_ignite:=0.
var follow_cycle:=-1
var last_tick:=0.
var saved={}
var medal={}
var last_sonic:=0.
var quick_view:=false
var time_scale:=1.
var first_warn:=0.
var fade:=0.
var map_zoom:=1.
var launch_hint:=false
var was_gear=false
var cockpit_feed=[]
var static_view:=false
var downed:=false
var camera_pos0=Vector3.ZERO
var next_update=0.
var look_origin=Vector2.ZERO
var use_joystick=true
var sector_records=[]
var recorded={}
var last_rearm:=0.
var no_updates:=false
var closing:=false

func _ready():
	Engine.max_fps=120
	get_tree().auto_accept_quit=false
	cam=Camera3D.new()
	cam.name="Chase"
	add_child(cam)
	cam.near=.39
	cam.far=54000.
	cam.current=true
	world=Terrain.new()
	add_child(world)
	world.build()
	sfx=Mixer.new()
	add_child(sfx)
	sfx.setup()
	load_settings()
	var switches=OS.get_cmdline_user_args()
	if "--su57" in switches:sukhoi=true
	if "--f22" in switches:sukhoi=false
	if "--kh69" in switches:kh69=true
	if "--kab" in switches:kh69=false
	create_aircraft()
	flight_team=load("res://game/formation.gd").new()
	add_child(flight_team)
	flight_team.attach(jet,world)
	fx=Particles.new()
	add_child(fx)
	fx.build()
	f=Air.new()
	f.is_su=sukhoi
	ops=Ops.new()
	add_child(ops)
	ops.setup(self)
	set_quality(quality)
	set_sky(time_index,weather_index)
	var layer=CanvasLayer.new()
	add_child(layer)
	hud=load("res://ui/hud.gd").new()
	layer.add_child(hud)
	hud.start(self)
	home()
	if DisplayServer.get_name()!="headless":
		get_window().min_size=Vector2i(896,504)
		if fullscreen:display(true)

func create_aircraft():
	medal=scorebooks[int(sukhoi)]
	metric=display_units[int(sukhoi)]
	jet=Airframe.new()
	add_child(jet)
	jet.build(sukhoi,kh69)
	get_window().title="SKYTRACE  /  "+("Su-57  PAK FA" if sukhoi else "F-22A  RAPTOR")+"  /  Coastal Operations"

func choose_aircraft(ru:bool):
	if page not in ["home","hangar"] or overlay!="" or ru==sukhoi:return
	display_units[int(sukhoi)]=metric
	var old=jet
	old.visible=false
	for lcd in old.screens:lcd.material_override=null
	sukhoi=ru
	create_aircraft()
	f.is_su=sukhoi
	f.fuel=f.tank
	ops.jet=jet
	ops.gun_rounds=150 if sukhoi else 480
	flight_team.attach(jet,world)
	hud.bind_screens()
	if page=="hangar":
		jet.reset_stores(old.all_air)
		for i in 2:
			jet.bay[i]=old.bay[i]
			jet.cheek[i]=old.cheek[i]
			jet.rails[i]=old.rails[i]
		if hangar==5:
			exhibit.attach(jet,mini(exhibit.selection,3 if sukhoi else 2))
			h_range=exhibit.initial_range
		if hangar==0:h_range=clampf(h_range*(1.065 if sukhoi else 1./1.065),2.5,32.65)
		hangar_camera(.0)
	else:
		home_camera(.0)
	old.queue_free()
	hud.immediate()
	sound("select")
	save_settings()

func strike_option():
	if page not in ["home","hangar"] or overlay!="" or not sukhoi:return
	if page=="home" and choice==3:
		notice("요격 임무는 공대공 무장만 사용합니다")
		return
	kh69=not kh69
	jet.cruise_load=kh69
	if page=="hangar":
		var old=[jet.bay.duplicate(),jet.cheek.duplicate(),jet.rails.duplicate()]
		jet.reset_stores(false)
		jet.bay=old[0]
		jet.cheek=old[1]
		jet.rails=old[2]
		if hangar==5:
			exhibit.choose(3 if kh69 else 2)
			h_range=exhibit.initial_range
		hangar_camera(.0)
	else:
		jet.reset_stores(false)
	hud.immediate()
	sound("click")
	save_settings()

func load_settings():
	var cfg=ConfigFile.new()
	if cfg.load(SAVE)!=OK:return
	assisted=cfg.get_value("game","assist",true)
	pitch_flip=cfg.get_value("game","invert",false)
	quality=clampi(cfg.get_value("game","graphics",1),0,2)
	auto_follow=cfg.get_value("game","track",true)
	sukhoi=cfg.get_value("game","aircraft","F22A")=="Su57"
	kh69=cfg.get_value("game","kh69",true)
	display_units[0]=cfg.get_value("game","metric",false)
	display_units[1]=cfg.get_value("game","metric_su57",true)
	time_index=posmod(cfg.get_value("game","sun",0),3)
	weather_index=posmod(cfg.get_value("game","sky",0),3)
	fullscreen=cfg.get_value("game","full",false)
	sfx.enabled=cfg.get_value("game","audio",true)
	sfx.volume=clampf(cfg.get_value("game","volume",.74),.0,1.)
	sfx.master()
	for i in SORTIES.size():
		scorebooks[0][i]=cfg.get_value("records",str(i),0)
		scorebooks[1][i]=cfg.get_value("records_su57",str(i),0)

func save_settings():
	display_units[int(sukhoi)]=metric
	var cfg=ConfigFile.new()
	cfg.load(SAVE)
	cfg.set_value("game","aircraft","Su57" if sukhoi else "F22A")
	cfg.set_value("game","kh69",kh69)
	cfg.set_value("game","metric_su57",display_units[1])
	var data={"assist":assisted,"invert":pitch_flip,"graphics":quality,"track":auto_follow,"metric":display_units[0],"sun":time_index,"sky":weather_index,"audio":sfx.enabled,"volume":sfx.volume,"full":fullscreen}
	for key in data:cfg.set_value("game",key,data[key])
	for m in scorebooks[0]:cfg.set_value("records",str(m),scorebooks[0][m])
	for m in scorebooks[1]:cfg.set_value("records_su57",str(m),scorebooks[1][m])
	cfg.save(SAVE)
func display(fs:bool):
	fullscreen=fs
	if DisplayServer.get_name()!="headless":DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fs else DisplayServer.WINDOW_MODE_WINDOWED)
func set_quality(q:int):
	quality=posmod(q,3)
	world.performance=quality
	world.cloud_quality()
	fx.quality=quality
	fx.use_lights=quality!=0
	world.light.shadow_enabled=quality>0
	world.light.directional_shadow_max_distance=196 if quality==2 else 98.
	world.update_lod(cam.position,true)
	get_viewport().msaa_3d=[Viewport.MSAA_DISABLED,Viewport.MSAA_2X,Viewport.MSAA_4X][quality]
func set_sky(hour:int,sky_type:int):
	time_index=posmod(hour,3)
	weather_index=posmod(sky_type,3)
	world.set_weather(time_index,weather_index)
	fx.scene_light=world.level
func notice(msg:String,secs:float=1.754):
	flash=msg
	flash_time=secs
func sound(k:String,gain:float=.0,playback:float=1.):
	sfx.cue(k,gain,playback)

func fresh():
	if exhibit!=null:exhibit.retire()
	if building!=null:building.visible=false
	world.visible=true
	cam.environment=null
	course=null
	scout=null
	flight_team.reset()
	fx.clear()
	jet.visible=true
	f=Air.new()
	f.is_su=sukhoi
	f.limits=assisted
	f.takeoff_help=assisted
	view=0
	head=Vector2.ZERO
	zoom=1.
	overlay=""
	previous=""
	menu_cursor=0
	pop=-1
	flash_time=0.
	elapsed=0.
	hud_on=true
	quick_view=false
	watch_hold=0.
	watching=false
	watch_shot={}
	launch_hint=false
	end_reason=""
	finished=-1.
	downed=false
	fade=0.
	fly_mouse=false
	dragging=false
	screen_shake=0.
	noise=0.
	time_scale=1.
	next_update=0.
	warn_cd=0.
	last_warn=""
	intro=0.
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func explore():
	fresh()
	page="atlas"
	f.start(world,Vector3(-5107,446,453),188.,47.,0.)
	ops.reset(0)
	ops.visible=true
	for contact in ops.tracks:contact.object.visible=contact.ground
	for civil in ops.aircraft:civil.visible=false
	jet.visible=false
	scout=load("res://terrain/lookout.gd").new()
	scout.init(cam,world)
	hud.immediate()
	sound("whoosh",-7.)

func home():
	fresh()
	page="home"
	f.start(world,Vector3(-6985,750,1350),221.,248.,0.)
	ops.reset(0)
	ops.visible=false
	menu_time=0.
	home_camera(0.)
	world.update_lod(cam.position,true)

func launch(m:int):
	fresh()
	mission=m
	choice=m
	page="flight"
	ops.visible=true
	match mission:
		0:f.start(world,Vector3(-5741,726,3577),215.,354.,0.)
		1:f.start(world,Vector3(-7870,16.065,8400),0.,0.,0.,true,true)
		2:f.start(world,Vector3(-7870,206.7,11916),87.,.0,-3.,true,false)
		3:f.start(world,Vector3(-11300,1660,6724),243.,359.,0.)
		4:f.start(world,Vector3(-16404,1371,4610),180.,0.,-1.1)
		5:f.start(world,Vector3(-14640,1750,6526),216.,348.,0.)
		6:f.start(world,Vector3(-7870,16.065,8400),0.,0.,0.,true,true)
	ops.reset(m)
	if m==6:
		course=Circuit.new()
		course.init(self)
	intro=5.3
	jet.present(f,clock,false)
	flight_camera(0.)
	world.update_lod(cam.position,true)
	was_gear=f.gear_down
	sound("whoosh",-3)
	hud.immediate()
	
func showroom():
	fresh()
	page="hangar"
	if building==null:
		building=load("res://facility/hangar.gd").new()
		add_child(building)
		building.build()
		exhibit=load("res://game/store_display.gd").new()
		add_child(exhibit)
		exhibit.name="Weapon inspection"
		exhibit.visible=false
	building.visible=true
	world.visible=false
	cam.environment=building.env
	f.start(world,Vector3(0.,1.882,0.),0.,0.,0.,true,false)
	f.aoa=0.
	f.flaps=.0
	f.gas=.0
	f.thrust=0.
	f.rpm=.0
	ops.reset(0)
	ops.visible=false
	h_turn=true
	h_range=26.76 if sukhoi else 25.13
	h_el=.368
	h_az=-.831
	h_gear=true
	h_hood=false
	h_hood_val=0.
	h_flaps=false
	h_afterburner=false
	h_nozzle=false
	h_nozzle_val=0.
	h_plan=false
	h_ignite=0.
	h_align=false
	h_bays=false
	h_pit=false
	hangar=0
	hangar_camera(.0)
	world.update_lod(cam.position,true)

func play_from_debrief():
	finished=-1.
	page="flight"
	mission=0
	course=null
	# Continue from the same altitude, position and velocity, retiring mission-only threats.
	ops.reset(0)
	fx.clear()
	watching=false
	watch_shot={}
	pop=-1
	f.control="MAN"
	f.throttle_lock=false
	if f.ground:
		f.touchdown=false
		f.first_liftoff=false
		f.parking=true
		f.takeoff_help=assisted
	downed=false
	end_reason=""
	notice("자유 비행   /   W 또는 SHIFT로 재출발" if f.ground else "자유 비행으로 전환")
	sound("click")

func go_view(n:int):
	watching=false
	watch_shot={}
	view=posmod(n,5)
	zoom=1.
	head=Vector2.ZERO
	if view==4:
		camera_pos0=f.pos-f.path.z*156.+f.path.x*66.+Vector3.UP*19.
	jet.present(f,clock,view==1)
	flight_camera(.0)
	notice(VIEWS[view]+" 시점",1.176)
	sound("click",-4)
	hud.immediate()

func launch_begin():
	if not auto_follow:return
	watching=true
	watch_shot={}
	watch_hold=0.
	watch_time=0.
	look_origin=head
func launch_separated(shot):
	if not watching:return
	watch_shot=shot
	watch_time=0.
	watch_hold=0.
func launch_end(shot,_hit):
	if not watching or not is_same(watch_shot,shot):return
	watch_hold=2.447
	impact_point=shot.p
	var v=shot.dv.normalized()
	var elevation=.349 if shot.type==2 else .174
	impact_from=impact_point-v*167.+Vector3.UP*(elevation*204.)+f.path.x*41.
	impact_from.y=maxf(impact_from.y,world.floor_at(impact_from)+69.)
	noise=.656

func toggle_follow():
	auto_follow=not auto_follow
	if not auto_follow:watching=false
	elif not ops.shots.is_empty():
		launch_begin()
		launch_separated(ops.shots.back())
	notice("발사 추적 카메라  "+("켜짐" if auto_follow else "꺼짐"))
	save_settings()
func home_camera(dt:float):
	menu_time+=dt
	f.body=Basis(Vector3.UP,deg_to_rad(111.1+2.04*sin(menu_time*.164)))*Basis(Vector3.RIGHT,.069)*Basis(Vector3.BACK,-.133+.048*sin(menu_time*.236))
	f.pos=Vector3(-7044+54.*sin(menu_time*.126),695+14.*sin(menu_time*.273),1371+64.*cos(menu_time*.125))
	jet.present(f,clock,false,0.,false)
	cam.near=.632
	cam.fov=37.32 if sukhoi else 35.41
	cam.position=f.pos+Vector3(-18.21+1.3*sin(menu_time*.245),7.44+sin(menu_time*.235),18.465)
	var right=(f.pos-cam.position).cross(Vector3.UP).normalized()
	cam.look_at(f.pos-right*(5.483 if sukhoi else 5.1)+Vector3.UP*.075)
	
func hangar_camera(dt:float):
	if hangar==5:
		jet.visible=false
		exhibit.visible=true
		exhibit.position=Vector3(0,3.737,0)
		exhibit.pose(dt)
		building.pose(3.737,quality)
		if h_turn and not dragging:h_az+=dt*.293
		var offset=Vector3(sin(h_az)*cos(h_el),sin(h_el),-cos(h_az)*cos(h_el))
		cam.near=.028
		cam.position=exhibit.position+offset*h_range
		cam.fov=33.4
		cam.look_at(exhibit.position)
		cam.rotate_object_local(Vector3.UP,atan(.096))
		cam.rotate_object_local(Vector3.RIGHT,-.018)
		return
	jet.visible=true
	if exhibit.visible:exhibit.retire()
	var t0=sin(clock*1.056)
	var floor_clearance=1.887+1.542*(1.-smoothstep(.02,1.,f.gear))
	if not h_pit:
		var center_delta=[.22,.789,-.147,-.57,.0][hangar]
		if hangar==2:floor_clearance=maxf(floor_clearance,4.279)
		floor_clearance=maxf(floor_clearance,.96-h_range*sin(h_el)-center_delta)
	f.pos.y=floor_clearance
	building.pose(f.pos.y,quality)
	h_hood_val=move_toward(h_hood_val,1. if h_hood else 0.,dt*.727)
	f.bay=move_toward(f.bay,1. if h_gear or f.gear>.0 else .0,dt*2.)
	if f.bay>.98:f.gear=move_toward(f.gear,1. if h_gear else 0.,dt*.777)
	f.flaps=move_toward(f.flaps,.9 if h_flaps else 0.,dt)
	f.ax=Vector3(t0,cos(clock*1.83),-.8*t0) if h_flaps else Vector3.ZERO
	# Inspection interlock: fade the demonstration flame fully before raising
	# the two ramps, and stow them both before showing thrust.
	h_ignite=move_toward(h_ignite,1. if h_afterburner and h_nozzle_val<.001 else 0.,dt*2.5)
	h_nozzle_val=move_toward(h_nozzle_val,1. if h_nozzle and h_ignite<.001 else 0.,dt*.866)
	if h_align:
		var amount=1.-exp(-dt*5.35)
		var dest=Vector3(-PI,0.,6.09) if h_nozzle else Vector3(-2.736,.086,7.269)
		if h_plan:dest=Vector3(-PI*.5,1.49,6.935)
		if sukhoi:dest.z+=1.29
		h_az=lerp_angle(h_az,dest.x,amount)
		h_el=lerpf(h_el,dest.y,amount)
		h_range=lerpf(h_range,dest.z,amount)
		if dragging or h_turn or absf(h_range-dest.z)+absf(angle_difference(h_az,dest.x))+absf(h_el-dest.y)<.001:
			h_align=false
	f.rpm=.956*h_ignite
	jet.configure_doors({},false,dt,h_bays)
	jet.present(f,clock,h_pit,h_hood_val,true,h_ignite,h_nozzle_val)
	if h_pit:
		cam.fov=75.
		cam.near=.035
		cam.position=f.pos+jet.eye
		cam.rotation=Vector3((-.637 if sukhoi else -.505)+head.y,head.x,0.)
		return
	if h_turn and not dragging:h_az+=dt*.156
	var offset=Vector3(sin(h_az)*cos(h_el),sin(h_el),-cos(h_az)*cos(h_el))
	var center=f.pos+Vector3(0.,.22,0.)
	if hangar==1:center+=Vector3(0,.569,-5.81 if sukhoi else -4.555)
	elif hangar==2:center+=Vector3(0,-.325,7.926 if sukhoi else 6.88)
	elif hangar==3:center+=Vector3(0,-.79,.537 if sukhoi else -.824)
	cam.near=.06
	cam.position=center+offset*h_range
	cam.fov=34.
	# Slide the aircraft toward the free area of the screen in camera space.
	# Keeping a local up-vector prevents unwanted roll over the top of the nacelles.
	cam.look_at(center)
	cam.rotate_object_local(Vector3.UP,atan(.102))
	cam.rotate_object_local(Vector3.RIGHT,-.008)

func watch_camera():
	cam.near=.08
	var center:Vector3
	if watch_hold>0.:
		cam.position=impact_from+(impact_from-impact_point).normalized()*16.*(2.447-watch_hold)
		cam.fov=43.115+4.7*watch_hold
		cam.look_at(impact_point+Vector3.UP*12.74+Vector3(sin(clock*94.),cos(clock*134.),0.)*noise*2.2)
		return
	var s=watch_shot
	var side=1. if (s.side if not s.is_empty() else ops.slot.get("side",0)) else -1.
	var dt=0. if s.is_empty() else s.t
	var offset=Vector3(side*6.441,-5.925,3.361)
	if (s.type if not s.is_empty() else ops.weapon)==0:offset=Vector3(side*7.116,-2.336,3.39)
	var tail=f.pos+f.body*offset
	center=f.pos+f.body*Vector3(side*.621,-.651,-.69)
	if sukhoi:
		var kind=ops.weapon if s.is_empty() else s.type
		var aft=ops.slot.get("bay",1 if kind==2 else 0)==1 if s.is_empty() else s.bay==1
		var point=Vector3(side*.342,-.719,2.726 if aft else -1.545)
		var off=Vector3(side*2.171,-6.64,2.481)
		if kind==0:
			point=Vector3(side*2.727,-.744,.719)
			off=Vector3(side*3.941,-3.442,2.91)
		tail=f.pos+f.body*(point+off)
		center=f.pos+f.body*point
	cam.fov=43.
	if not s.is_empty():
		var follow=smoothstep(.054,.893 if s.cruise else .586,dt)
		var d:Vector3=s.dv.normalized()
		var right=d.cross(Vector3.UP).normalized()
		if right.length_squared()<.098:right=f.path.x
		var up=right.cross(d).normalized()
		var near_end=smoothstep(.747,1.,dt/s.duration)
		var gap=7.47+near_end*126.+smoothstep(.44,1.52,dt)*6.42
		if s.cruise:gap-=2.551*(1.-smoothstep(.559,1.864,dt))
		var chase=s.p-d*gap+right*side*(2.668+near_end*36.)+up*(2.7+near_end*19.)
		if sukhoi:
			# Follow the store's displacement from frame one, then orbit to the chase angle.
			# This avoids crossing the airframe or losing the store below the camera.
			var start_arm:Vector3=tail-center
			var end_arm:Vector3=chase-s.p
			tail=s.p+start_arm.slerp(end_arm,follow)
			center=s.p+d*minf(gap*.29,5.)*follow
		else:
			tail=tail.lerp(chase,follow)
			center=center.lerp(s.p+d*minf(gap*.359,7.),follow)
	tail.y=maxf(world.floor_at(tail)+2.1,tail.y)
	cam.position=tail
	cam.look_at(center,Vector3.UP)
	
func flight_camera(dt:float):
	if watching:
		watch_camera()
		return
	var act=f.body
	var bank=f.roll
	var forward:Vector3=-act.z
	var right=act.x
	var up=act.y
	cam.fov=clampf(ZOOM[view]*zoom,21.,102.)
	cam.near=.35
	var roll_axis=Basis(Vector3.FORWARD,-bank*.596)
	var stabilize=f.path*roll_axis
	if absf(f.pitch)>1.31:stabilize=f.path
	var jitter=Vector3(sin(clock*117.),sin(clock*161.+1.19),cos(clock*98.))*noise
	if view==0 or view==2:
		var radius=(22.7 if view==0 else 28.11)+(1.21 if sukhoi else 0.)
		var rise=(5.78 if view==0 else 8.64)
		var loc=stabilize*Basis(Vector3.UP,head.x)*Basis(Vector3.RIGHT,head.y)*Vector3(0,rise,radius)
		var at=f.pos+loc+jitter*.16
		at.y=maxf(at.y,world.floor_at(at)+1.63)
		cam.position=at
		cam.look_at(f.pos+stabilize*Vector3(0,2.571,-7.91),stabilize.y)
		cam.fov+=clampf(f.mach-1.,0.,1.)*3.44
	elif view==1:
		cam.near=.049
		var pitch=(-.292 if not quick_view else -.863) if sukhoi else (-.336 if not quick_view else -.653)
		var eye:Vector3=jet.eye
		if sukhoi and quick_view:eye+=Vector3(0,.013,-.121)
		cam.position=f.pos+act*eye+jitter*.003
		cam.basis=act*Basis(Vector3.UP,head.x)*Basis(Vector3.RIGHT,pitch+head.y)
		if quick_view:cam.fov=clampf(cam.fov*.851,35.,83.)
	elif view==3:
		cam.near=.079
		var a=act*(Vector3(-4.258,-8.525,4.792) if sukhoi else Vector3(-5.127,-5.796,5.66))
		var dst=f.pos+a
		dst.y=maxf(dst.y,world.floor_at(dst)+.681)
		cam.position=dst
		cam.look_at(f.pos+act*Vector3(0,-.847,.57 if sukhoi else -1.12),up)
	elif view==4:
		if camera_pos0.distance_to(f.pos)>989.:
			camera_pos0=f.pos+forward*518.+right*89.+up*32.
		cam.position=camera_pos0
		cam.position.y=maxf(cam.position.y,world.floor_at(cam.position)+12.)
		cam.look_at(f.pos,Vector3.UP)
		cam.fov=clampf(1550./maxf(1.,camera_pos0.distance_to(f.pos)),5.2,51.)*zoom

func finish(success:bool,msg:String):
	if finished>=0. or page!="flight":return
	result_success=success
	end_reason=msg
	finished=2.14 if success else 2.71
	if success:
		ops.score+=int(f.integrity*4.)+maxi(0,int(440.-elapsed))
		medal[mission]=maxi(medal.get(mission,0),ops.score)
		save_settings()
		sound("ok")
	else:
		downed=true
		jet.visible=false
		watching=false
		impact_from=cam.position
		impact_point=f.pos
		if impact_point.distance_to(impact_from)<88.:impact_from=f.pos+f.path.z*98.+Vector3.UP*46.+f.path.x*56.
		impact_from.y=maxf(impact_from.y,world.floor_at(impact_from)+42.)
		fx.explosion(f.pos,f.agl<5.,1.43,f.velocity,f.pos.y<3.)
		sound("boom")
		noise=1.
func frame_step(dt:float,axes:Vector3,gas:float,burn:bool,braking:bool,cannon:bool):
	if downed:
		fx.step(dt)
		return
	ops.aim_system()
	var prev_ground=f.ground
	var pulse=f.shock_timer
	f.advance(dt,axes,gas,burn,braking)
	if not f.crash.is_empty():
		finish(false,f.crash)
		return
	if f.shock_timer>pulse:
		sound("shock",1.)
		notice("음속 돌파   /   MACH 1",1.65)
		noise=.96
	if f.gear_fault!="":
		notice(f.gear_fault)
		f.gear_fault=""
	if prev_ground!=f.ground:
		if f.ground:
			sound("rubber",1.26)
			notice("접지   %s    ·    강하율 %.1f m/s   ·   B 제동"%[hud.touchdown_value(),f.touchdown_rate],4.)
			for j in range(8):
				fx.puff(8,f.pos+Vector3(1.6 if j%2 else -1.6,-1.71,2.42),Vector3(0,1.38,3.565),1.716,.821,7.11,Color(.831,.838,.842,.494),0,.641,.581,.132,.017*j)
			noise=.948
		else:notice("이륙   /   G 착륙장치 수납",3.)
	if f.warning!=last_warn or (f.warning!="" and warn_cd<0.):
		last_warn=f.warning
		if f.warning!="":
			sound("error",-3.86)
			warn_cd=4.42
	ops.step(dt,cannon)
	fx.step(dt)
	if ops.threat_index>=0 and watching and ops.incoming_time<2.2:
		watching=false
		notice("미사일 접근   /   X 플레어",1.6)
	if finished<0.:
		if mission==6:course.on_step(dt)
		elif mission==1 and f.first_liftoff and f.asl>=250. and f.gear<.01:
			ops.score=1650
			finish(true,"이륙 및 상승 완료")
		elif mission==2 and f.touchdown and f.speed<1.72 and f.ground:
			ops.score=clampi(int(2480.-f.touchdown_rate*159.-f.touchdown_deviation*15.),380,2480)
			finish(true,"활주로 36 착륙 완료")
		elif mission in [3,4,5] and ops.complete() and not watching:
			finish(true,"훈련 표적 처리 완료")
func advance_game(dt:float,axes:Vector3,gas:float,burn:bool,braking:bool,cannon:bool):
	elapsed+=dt
	clock+=dt
	flash_time=maxf(.0,flash_time-dt)
	warn_cd-=dt
	intro=maxf(.0,intro-dt)
	noise=maxf(0.,noise-dt*2.964)
	if f.ground:noise=maxf(noise,f.speed*.000391)
	if watching:
		watch_time+=dt
		if watch_hold>0.:
			watch_hold-=dt
			if watch_hold<=0.:
				watching=false
				watch_shot={}
	if finished>=0.:
		finished-=dt
		if finished<=0.:
			page="result"
			menu_cursor=0
			return
	var count=maxi(1,ceili(dt*95.))
	for j in count:
		frame_step(dt/count,axes,gas,burn,braking,cannon)
	jet.present(f,clock,view==1 and not watching)
	if not downed:flight_camera(dt)
	else:
		cam.fov=51.
		cam.position=impact_from
		cam.look_at(impact_point+Vector3.UP*4.9)
	world.update_lod(cam.position)
	if world.scenery!=null:world.scenery.step(dt)
	fx.sync_particles()
	if flight_team.visible:
		if downed:flight_team.reset()
		else:flight_team.step(dt,f,cam)
	
func axis(k_positive:int,k_negative:int)->float:
	return float(Input.is_key_pressed(k_positive))-float(Input.is_key_pressed(k_negative))
func joy_axis0(id:int)->float:
	var v=Input.get_joy_axis(0,id)
	if absf(v)<.15:return .0
	return signf(v)*(absf(v)-.15)/.85
func _process(raw):
	if no_updates:return
	var dt=minf(raw,.095)
	if overlay=="":
		if page=="flight":
			var x=axis(KEY_DOWN,KEY_UP)
			var y=axis(KEY_RIGHT,KEY_LEFT)
			var z=axis(KEY_D,KEY_A)
			var throttle=axis(KEY_W,KEY_S)
			var burner=Input.is_key_pressed(KEY_SHIFT)
			var brake=Input.is_key_pressed(KEY_B)
			var cannon=Input.is_key_pressed(KEY_CTRL)
			if fly_mouse and not dragging:
				var d=(hud.get_local_mouse_position()-Vector2(800,450))/Vector2(405,307)
				x=clampf(x+signf(d.y)*maxf(0.,absf(d.y)-.086),-1.,1.)
				y=clampf(y+signf(d.x)*maxf(0.,absf(d.x)-.086),-1.,1.)
			if Input.get_connected_joypads().size() and use_joystick:
				x+=joy_axis0(JOY_AXIS_LEFT_Y)
				y+=joy_axis0(JOY_AXIS_LEFT_X)
				z+=joy_axis0(JOY_AXIS_RIGHT_X)
				throttle+=joy_axis0(JOY_AXIS_TRIGGER_RIGHT)-joy_axis0(JOY_AXIS_TRIGGER_LEFT)
				burner=burner or Input.is_joy_button_pressed(0,JOY_BUTTON_RIGHT_SHOULDER)
				brake=brake or Input.is_joy_button_pressed(0,JOY_BUTTON_LEFT_SHOULDER)
				cannon=cannon or Input.is_joy_button_pressed(0,JOY_BUTTON_X)
			if course!=null and not f.ready and (throttle>.0 or burner):course.ignite()
			if pitch_flip:x=-x
			if not dragging:head=head.lerp(Vector2.ZERO,1.-exp(-dt*6.1))
			var scaled=dt
			if watching and watch_time<1. or watching and not watch_shot.is_empty() and watch_shot.t<.565:scaled*=.594
			advance_game(scaled*time_scale,Vector3(clampf(x,-1.,1.),clampf(y,-1.,1.),clampf(z,-1.,1.)),throttle,burner,brake,cannon)
		elif page=="atlas":
			clock+=dt
			flash_time=maxf(0.,flash_time-dt)
			var direction=Vector3(axis(KEY_D,KEY_A),axis(KEY_E,KEY_Q),axis(KEY_S,KEY_W))
			scout.step(dt,direction,Input.is_key_pressed(KEY_SHIFT))
			ops.t+=dt
			for station in ops.tracks:
				if station.ground and station.type=="훈련 레이더":station.object.get_child(0).rotation.y=ops.t*.42
		elif page=="home" or page=="hangar":
			clock+=dt
			flash_time=maxf(.0,flash_time-dt)
			if page=="home":home_camera(dt)
			else:hangar_camera(dt)
			world.scenery.step(dt)
			world.update_lod(cam.position)
	else:
		flash_time=maxf(0.,flash_time-dt)
	sfx.step(dt,self)
	hud.paint(dt)
	
func pause_page(which:String):
	if overlay==which:
		overlay=previous
		previous=""
	else:
		previous=overlay
		overlay=which
	menu_cursor=0
	dragging=false
	sound("click")
func escape():
	if overlay!="":
		overlay=previous
		previous=""
		menu_cursor=0
		sound("click")
	elif page=="flight":
		if watching:watching=false
		elif pop>=0:pop=-1
		else:pause_page("pause")
	elif page=="home":pause_page("quit")
	else:home()
func action(k:String):
	if k=="":return
	if k.begins_with("show_store") and page=="hangar" and hangar==5:
		exhibit.choose(k.trim_prefix("show_store").to_int())
		h_range=exhibit.initial_range
		h_el=.524 if exhibit.selection==3 else .197
		h_az=-1.19
		sound("select")
		hangar_camera(0.)
		return
	if k.begins_with("site") and scout!=null:
		scout.jump(k.substr(4).to_int())
		sound("select")
		return
	if k.begins_with("sel"):
		var n=k.substr(3).to_int()
		choice=n
		sound("select")
		return
	if k.begins_with("go"):
		launch(k.substr(2).to_int())
		return
	if k.begins_with("arm"):
		launch_hint=true
		ops.choose(k.right(1).to_int())
		return
	if k.begins_with("pick"):
		var code=k.substr(4).to_int()
		if code>=0 and code<ops.tracks.size() and ops.selectable(ops.tracks[code]):
			ops.lock_id(code)
			notice("표적 선택   /   "+ops.tracks[code].id)
			sound("select")
		return
	if k.begins_with("panel"):
		var n=k.substr(5).to_int()
		pop=n if pop!=n else -1
		if n==5:launch_hint=true
		hud.immediate()
		sound("click")
		return
	if k.begins_with("wp"):
		var n=k.substr(2).to_int()
		ops.wp=n
		f.autopoint=Ops.TOWNS[n]
		notice("항법 경유지   ·   "+Ops.NAMES[n])
		sound("click")
		return
	match k:
		"air_f22":choose_aircraft(false)
		"air_su57":choose_aircraft(true)
		"strike_option":strike_option()
		"start":launch(choice)
		"explore":explore()
		"orbit":
			if scout!=null:scout.toggle();sound("click")
		"home":home();sound("whoosh",-4)
		"again":launch(mission)
		"resume":overlay="";previous="";sound("click")
		"back":escape()
		"exit":shutdown()
		"hangar":showroom();sound("whoosh",-3)
		"guide":pause_page("guide")
		"quit":pause_page("quit")
		"options":pause_page("options")
		"free":play_from_debrief()
		"map":pause_page("map")
		"radar_power":ops.power()
		"day":set_sky(time_index+1,weather_index);notice(LIGHT[time_index]+"  ·  "+SKY[weather_index],1.11)
		"weather":set_sky(time_index,weather_index+1);notice(LIGHT[time_index]+"  ·  "+SKY[weather_index],1.11)
		"quality":set_quality(quality+1);notice("그래픽   /   "+GFX[quality])
		"mute":sfx.enabled=not sfx.enabled;sfx.master()
		"louder","quieter":
			sfx.volume=clampf(snappedf(sfx.volume+(.1 if k=="louder" else -.1),.1),0.,1.)
			sfx.enabled=true;sfx.master()
		"fullscreen":display(not fullscreen)
		"units":metric=not metric
		"assist":
			assisted=not assisted
			f.limits=assisted
			f.takeoff_help=assisted
			notice("조종 보조  "+("켜짐" if assisted else "꺼짐"))
		"flip":pitch_flip=not pitch_flip
		"follow":toggle_follow()
		"look":
			h_turn=not h_turn
			h_align=false
			h_plan=false
		"demo_gear":h_gear=not h_gear;sound("gear")
		"demo_hood":h_hood=not h_hood;sound("gear",-3,.71)
		"demo_bays":h_bays=not h_bays;sound("gear",-2)
		"demo_flaps":h_flaps=not h_flaps
		"demo_boost":
			h_afterburner=not h_afterburner
			if h_nozzle:
				h_nozzle=false
				h_align=hangar==2
			sound("select")
		"demo_plan":
			if hangar!=2:action("part2")
			h_plan=not h_plan
			h_align=true
			h_turn=false
			sound("select")
		"demo_nozzle":
			if hangar!=2:action("part2")
			h_plan=false
			h_nozzle=not h_nozzle
			h_afterburner=false
			h_turn=false
			h_align=true
			sound("gear",-4,.81 if h_nozzle else .936)
		"extend":
			if hangar==5 and exhibit.selection==3:
				exhibit.open=not exhibit.open
				sound("gear",-5.,.85)
		"part5":
			if page!="hangar":return
			hangar=5
			h_pit=false
			h_afterburner=false
			h_ignite=0.
			h_nozzle=false
			h_turn=false
			h_align=false
			h_plan=false
			exhibit.attach(jet,3 if jet.cruise_load and not jet.all_air else 0)
			h_range=exhibit.initial_range
			h_az=-1.19
			h_el=.524 if exhibit.selection==3 else .197
			hangar_camera(.0)
			hud.immediate()
			sound("select")
		"part0","part1","part2","part3","part4":
			hangar=k.right(1).to_int()
			h_pit=hangar==4
			head=Vector2.ZERO
			h_turn=hangar==0
			h_az=[-.78,-.87,-2.736,-.41,.0][hangar]
			h_el=[.378,.384,.086,-1.13,.0][hangar]
			h_range=([27.35,7.42,8.559,14.1,1.] if sukhoi else [25.81,7.42,7.269,10.63,1.])[hangar]
			if hangar==3:
				h_bays=true
				h_gear=false
			if hangar==1:h_hood=true
			if hangar not in [0,1]:h_hood=false
			h_plan=false
			h_align=false
			h_nozzle=false
			if hangar!=0:h_afterburner=false
			hangar_camera(.0)
			hud.immediate()
			sound("select")
		"load":jet.reset_stores(not jet.all_air)
		"landhelp":landing_help()
	if k in ["day","weather","quality","mute","louder","quieter","fullscreen","units","assist","flip"]:
		sound("click",-4)
		save_settings()

func landing_help():
	if course!=null:
		course.direct()
		return
	if f.control=="APP":
		notice(f.autopilot("MAN"))
		return
	if mission==2 or (f.ils_d>0 and f.ils_d<13000 and absf(f.cross)<845. and f.asl<1760 and abs(sin(f.yaw))<.412):
		if f.ias>157.:notice("착륙 보조  ·  먼저 "+("550 km/h" if metric else "300 KT")+" 이하로 감속")
		else:notice(f.autopilot("APP"))
	else:notice(f.autopilot("NAV"))

func flight_key(k:int):
	if downed:return
	if k in [KEY_SPACE,KEY_TAB,KEY_1,KEY_2,KEY_3,KEY_L,KEY_K]:launch_hint=true
	match k:
		KEY_ENTER,KEY_KP_ENTER,KEY_HOME:
			if course!=null:course.ignite()
		KEY_1,KEY_KP_1:ops.choose(0)
		KEY_2,KEY_KP_2:ops.choose(1)
		KEY_3,KEY_KP_3:ops.choose(2)
		KEY_SPACE:ops.fire()
		KEY_TAB:ops.cycle_track()
		KEY_X:ops.counter()
		KEY_G:
			var prior=f.gear_down
			notice(f.toggle_gear(metric))
			if prior!=f.gear_down:sound("gear")
		KEY_Z:notice(f.toggle_sc());sound("click")
		KEY_P:notice(f.autopilot("ALT"));sound("click")
		KEY_J:landing_help()
		KEY_K:
			if course!=null and course.phase==3 and ops.target.is_empty():course.ingress()
			elif not ops.target.is_empty():notice(f.autopilot("TRK"))
			else:notice("추적할 표적이 없습니다")
		KEY_L:ops.lock_switch()
		KEY_R:ops.power()
		KEY_COMMA:ops.next_scan()
		KEY_E,KEY_F6:
			launch_hint=true
			action("panel5")
		KEY_F5:action("panel4")
		KEY_F7:
			if mission!=0:notice("편대 비행은 자유 비행에서 사용할 수 있습니다")
			elif f.ground or f.agl<65.:notice("편대 비행   /   지상고 65 m 이상에서 사용")
			else:
				notice(flight_team.toggle(f,cam)+"   ·   F7 전환",2.05)
				sound("select")
		KEY_BRACKETLEFT,KEY_MINUS:ops.set_range(-1)
		KEY_BRACKETRIGHT,KEY_EQUAL:ops.set_range(1)
		KEY_N:action("wp"+str((ops.wp+1)%Ops.TOWNS.size()))
		KEY_Q:
			fly_mouse=not fly_mouse
			notice("마우스 비행  "+("켜짐" if fly_mouse else "꺼짐"))
		KEY_V:go_view(view+1)
		KEY_F1:go_view(1)
		KEY_F2:go_view(0)
		KEY_F3:go_view(3)
		KEY_F4:go_view(4)
		KEY_C:action("follow")
		KEY_M:action("map")
		KEY_U:hud_on=not hud_on
		KEY_F:
			pop=[1,0,2,3,4,-1,-1][[-1,1,0,2,3,4,5].find(pop)]
			hud.immediate()
			sound("select")
		KEY_O:action("assist")
		KEY_I:action("units")
		KEY_BACKSPACE:launch(mission)
		KEY_PERIOD:quick_view=not quick_view
func _input(event):
	if closing or hud==null:return
	if event is InputEventMouseMotion:
		if dragging:
			if page=="atlas":
				scout.aim(event.relative)
			elif page=="hangar" and not h_pit:
				h_align=false
				h_plan=false
				h_az-=event.relative.x*.0089
				h_el=clampf(h_el+event.relative.y*.0083,-1.484,1.52)
				h_turn=false
			elif page in ["flight","hangar"]:
				head.x-=event.relative.x*.006
				head.y=clampf(head.y+event.relative.y*.005,-1.091,1.341)
		hud.mouse_motion(event.position)
		return
	if event is InputEventMouseButton:
		if event.pressed:
			var hit=hud.hit(event.position)
			if event.button_index==MOUSE_BUTTON_LEFT and not hit.is_empty():
				action(hit)
				return
			if overlay!="":return
			if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				if page=="flight" and pop==1 and hud_on and not watching and Rect2(35,247,552,552).has_point(event.position):
					ops.set_range(-1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
					hud.immediate()
					return
				var mult=.914 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.0939
				if page=="atlas":scout.change_fov(-1 if mult<1. else 1)
				elif page=="hangar":
					h_align=false
					h_range=clampf(h_range*mult,1.15 if hangar==5 else 2.5,10.5 if hangar==5 else 32.65)
				else:zoom=clampf(zoom*mult,.412,1.671)
				return
			if event.button_index==MOUSE_BUTTON_RIGHT or page in ["hangar","atlas"]:dragging=true
			elif page=="flight" and event.button_index==MOUSE_BUTTON_LEFT:ops.fire()
		else:dragging=false
		return
	var k:=0
	if event is InputEventKey and event.pressed and not event.echo:
		k=event.keycode if event.keycode else event.physical_keycode
		if (k>=KEY_A and k<=KEY_Z) or event.keycode==0:
			k=event.physical_keycode if event.physical_keycode else k
	elif event is InputEventJoypadButton and event.pressed:
		var nav:bool=page!="flight" or overlay!=""
		k={JOY_BUTTON_A:KEY_ENTER if nav else KEY_SPACE,JOY_BUTTON_B:KEY_ESCAPE if nav else KEY_X,JOY_BUTTON_Y:KEY_TAB,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_BACK:KEY_V,JOY_BUTTON_DPAD_UP:KEY_UP if nav else KEY_1,JOY_BUTTON_DPAD_DOWN:KEY_DOWN if nav else KEY_2,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT if nav else KEY_3,JOY_BUTTON_DPAD_LEFT:KEY_LEFT if nav else KEY_G,JOY_BUTTON_X:KEY_R if nav else 0}.get(event.button_index,0)
	else:return
	if k==KEY_ESCAPE:
		escape()
		return
	if k==KEY_F11:action("fullscreen");return
	if k==KEY_F10:action("quality");return
	if k==KEY_F8:action("mute");return
	if k==KEY_H and page!="atlas":
		if overlay=="guide":escape()
		elif overlay=="":action("guide")
		return
	if k==KEY_T and page!="hangar" and overlay=="":action("day");return
	if k==KEY_Y and page!="hangar" and overlay=="":action("weather");return
	if overlay!="" or page=="result":
		if k==KEY_M and overlay=="map":escape();return
		if k==KEY_BACKSPACE and page=="result":launch(mission);return
		var items=hud.navigation()
		if items.size()==0:return
		if k in [KEY_UP,KEY_W,KEY_LEFT]:menu_cursor=posmod(menu_cursor-1,items.size());sound("select",-3)
		elif k in [KEY_DOWN,KEY_S,KEY_RIGHT]:menu_cursor=posmod(menu_cursor+1,items.size());sound("select",-3)
		elif k in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE]:action(items[menu_cursor%items.size()])
		return
	if page in ["home","hangar"]:
		if k in [KEY_LEFT,KEY_RIGHT,KEY_Q,KEY_E]:
			choose_aircraft(true if k==KEY_E else false if k==KEY_Q else not sukhoi)
			return
		if k==KEY_R and sukhoi:
			strike_option()
			return
	if page=="home":
		if k in [KEY_UP,KEY_W]:action("sel"+str(posmod(choice-1,SORTIES.size())))
		elif k in [KEY_DOWN,KEY_S]:action("sel"+str((choice+1)%SORTIES.size()))
		elif k>=KEY_1 and k<=KEY_7:action("sel"+str(k-KEY_1))
		elif k in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE]:action("start")
		elif k==KEY_V:action("hangar")
		elif k==KEY_F9:action("explore")
		elif k==KEY_F:action("options")
	elif page=="atlas":
		if k==KEY_U:hud_on=not hud_on
		elif k>=KEY_1 and k<=KEY_8:action("site"+str(k-KEY_1))
		elif k in [KEY_LEFT,KEY_RIGHT]:
			scout.jump(scout.index+(1 if k==KEY_RIGHT else -1))
			sound("select")
		elif k==KEY_SPACE:action("orbit")
		elif k==KEY_F:action("options")
		elif k in [KEY_F9,KEY_BACKSPACE]:home()
	elif page=="hangar":
		if k==KEY_U:hud_on=not hud_on
		if k>=KEY_1 and k<=KEY_6:action("part"+str(k-KEY_1));return
		if hangar==5:
			if k==KEY_TAB:action("show_store"+str(exhibit.selection+1))
			elif k==KEY_A:action("extend")
			elif k==KEY_SPACE:action("look")
			return
		if k in [KEY_B,KEY_G,KEY_C,KEY_A,KEY_Z,KEY_N,KEY_T,KEY_SPACE,KEY_L]:
			action({KEY_B:"demo_bays",KEY_G:"demo_gear",KEY_C:"demo_hood",KEY_A:"demo_flaps",KEY_Z:"demo_boost",KEY_N:"demo_nozzle",KEY_T:"demo_plan",KEY_SPACE:"look",KEY_L:"load"}[k])
	elif page=="flight":flight_key(k)

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST and sfx!=null:shutdown()
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and page=="flight" and overlay=="" and not no_updates:
		overlay="pause"
		menu_cursor=0


func shutdown():
	if closing:return
	closing=true
	save_settings()
	sfx.silence()
	no_updates=true
	# Allow the mixer to drain pending playback streams before the server exits.
	await get_tree().create_timer(.18,true,false,true).timeout
	get_tree().quit()
