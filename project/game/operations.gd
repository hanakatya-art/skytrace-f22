extends Node3D
# Exercise controller. All courses, timings and detection rules are authored game data.
const Models=preload("res://game/models.gd")
var LABELS:Array:
	get:return jet.labels
var TYPES:Array:
	get:return ["단거리 공대공","중거리 공대공","공대지 순항미사일" if jet.cruise_load else "공대지 유도폭탄"]
const LIMITS=[7450.,20300.,11500.]
const MODES=["TWS","SECT","ACM"]
const REGIONS=["전방위 추적","전방 섹터 탐색","근거리 탐색"]
const LOBES=[PI,1.123,.463]
const RANGES=[5000.,10000.,20000.,40000.]
const POINTS=[Vector3(-16404,45,-1827),Vector3(-16011,45,-2525),Vector3(-16910,45,-2355)]
const TOWNS=[Vector3(-7870,372,6800),Vector3(-5387,809,1517),Vector3(-3341,833,-1461),Vector3(-5114,774,-4598),Vector3(7411,2721,-5146),Vector3(-16401,1212,-2021)]
const NAMES=["해온 공항","해협 대교","해온 도심","북항 부두","설령 산맥","서해 훈련장"]
var g
var models
var f
var jet
var fx
var world
var tracks=[]
var shots=[]
var threats=[]
var aircraft=[]
var radar_on=true
var range_n=2
var radar_mode:=0
var scan_clock:=0.
var sweep_rate:=1.
var scan:=0.
var lock_arm:=true
var dwell:=0.
var selected:=-1
var lock_ok:=false
var in_cone:=false
var weapon:=1
var slot={}
var pending={}
var last_launch={}
var queued:=-1.
var opening:=false
var close_left:=.0
var cooldown:=0.
var t:=0.
var ever_fired:=0
var air_score:=0
var ground_score:=0
var evades:=0
var incoming_time:=999.
var next_attack:=10.
var attacks:=0
var flare_count:=18
var flare_cd:=0.
var gun_cd:=0.
var gun_rounds:=480
var tracers=[]
var ammo_cd:=[.0,.0,.0]
var mission:=0
var score:=0
var wp:=0
var mission_total:=0
var objective_air:=0
var objective_ground:=0
var ready_time:=0.
var hit_pulse:=0.
var low_ping:=0.
var just_released:=false
var threat_index:=-1
var wings_tick:=0.
var clear_at:=0.
var midcourse:=false
var evasion_message:=""
var ground_burn=[]
var field_tracks=[]
var drone_base_speed=1.
var range_m:float:
	get:return RANGES[range_n]
var target:Dictionary:
	get:return tracks[selected] if selected>=0 and selected<tracks.size() and tracks[selected].active and radar_on else {}
var threat:Dictionary:
	get:return threats[threat_index] if threat_index>=0 and threat_index<threats.size() else {}

func setup(game):
	g=game
	f=g.f
	jet=g.jet
	fx=g.fx
	world=g.world
	name="Flight range"
	models=Models.new()

func reset(task:int):
	for c in get_children():
		if c is Node3D:c.visible=false
		c.queue_free()
	mission=task
	f=g.f
	jet=g.jet
	for a in [tracks,shots,threats,tracers,aircraft,ground_burn,field_tracks]:a.clear()
	air_score=0
	ground_score=0
	evades=0
	score=0
	ever_fired=0
	hit_pulse=0.
	low_ping=0.
	wp=[1,1,0,3,5,5,5][mission]
	t=0.
	radar_on=true
	radar_mode=0
	scan_clock=.0
	sweep_rate=1.
	scan=-.038
	lock_arm=true
	range_n=2
	selected=-1
	weapon=2 if task==4 else 1
	dwell=0.
	lock_ok=false
	in_cone=false
	cooldown=0.
	gun_cd=0.
	gun_rounds=150 if jet.is_su else 480
	flare_count=18
	flare_cd=0.
	incoming_time=999.
	threat_index=-1
	next_attack=7.8 if task==3 else 9.4
	attacks=0
	midcourse=false
	last_launch={}
	slot={}
	pending={}
	opening=false
	close_left=0.
	queued=-1.
	ammo_cd=[0.,0.,0.]
	objective_air=0
	objective_ground=0
	jet.reset_stores(task==3)
	if task in [3,5,6]:
		var lineup=[Vector3(-11375,1661,3460),Vector3(-12642,1821,1306),Vector3(-9820,2016,-1833)] if task==3 else [Vector3(-15266,1713,3530),Vector3(-15821,1950,1559)]
		if task==6:lineup=g.Circuit.AIR
		for p in lineup:spawn(p,false,true)
		objective_air=lineup.size()
	elif task==0:
		spawn(Vector3(-6387,873,-1122),false,false)
		spawn(Vector3(-7583,1234,-3950),false,false)
	if task in [4,5,6,0]:
		objective_ground=2 if task!=0 else 0
		for j in range(2 if task!=0 else 3):
			spawn(POINTS[j],true,task!=0)
	mission_total=objective_air+objective_ground
	for i in 2:
		var civil=models.instance("airliner")
		add_child(civil)
		aircraft.append(civil)
	for k in tracks.size():
		update_track(k,0.,true)
	auto_select()

func spawn(p:Vector3,ground:bool,objective:bool):
	var idx=tracks.size()
	var n=POINTS.find(p)
	var model=models.instance(["radar","truck","drum"][n] if ground else "drone")
	add_child(model)
	var tag=("G-%02d"%(n+1)) if ground else ("D-%02d"%(idx+1))
	var kind=["훈련 레이더","표적 차량","훈련 모듈"][n] if ground else "무인 표적기"
	tracks.append({"id":tag,"type":kind,"i":idx,"base":p,"p":p,"vel":Vector3.ZERO,"ground":ground,"seen":-5.,
		"echo":p,"object":model,"active":true,"objective":objective,"hp":1.,"distance":0.,"bearing":0.,"valid":false,
		"screen":Vector2.ZERO,"fired":false,"obstructed":false,"flying":0,"phase":idx*.89})

func move_track(o,at:float) -> Vector3:
	if o.ground:return o.base
	var m=o.i
	var q=at*drone_base_speed
	if mission==6:q=maxf(0.,at-g.course.engage) if g.course!=null and g.course.phase>=2 else .0
	var a=345.*sin(q*.164+o.phase)+q*13.*(-1 if m%2 else 1)
	var z=-3327.*sin(q*(.047+m*.003))
	return o.base+Vector3(a,151.*sin(q*.193+o.phase),z)

func update_track(i:int,dt:float,initial:=false):
	var o=tracks[i]
	if not o.active:return
	o.p=move_track(o,t)
	o.vel=(move_track(o,t+.106)-o.p)/.106
	if o.ground:
		o.object.position=o.p-Vector3.UP*6.85
		if o.type=="훈련 레이더":o.object.get_child(0).rotation.y=t*.42
	else:
		o.object.position=o.p
		if o.vel.length()>.1:
			o.object.look_at(o.p+o.vel,Vector3.UP)
			o.object.rotate_object_local(Vector3.BACK,.38*sin(o.phase+t*.628))
	o.distance=f.pos.distance_to(o.p)
	o.bearing=f.nav_angle(o.p)
	var sweep=absf(wrapf(scan-o.bearing,-PI,PI))
	if absf(o.bearing)>LOBES[radar_mode]:
		o.valid=false
		return
	if initial or (radar_on and (sweep<.035+dt*3.1 or (i==selected and dwell>.17))):
		o.obstructed=false
		if o.distance<range_m and (f.asl<3800. or o.ground):
			for j in range(1,17):
				var along=f.pos.lerp(o.p,j/17.)
				if world.floor_at(along)>along.y+11.:
					o.obstructed=true
					break
		if not o.obstructed and o.distance<=range_m:
			o.seen=t
			o.echo=o.p
	o.valid=radar_on and o.distance<=range_m and t-o.seen<=3.71 and not o.obstructed

func selectable(o)->bool:
	if mission==6:
		if g.course==null or g.course.phase not in [2,3] or o.ground!=(g.course.phase==3):return false
	return o.active and o.valid and o.ground==(weapon==2) and o.flying==0

func lock_id(k:int):
	if k!=selected:
		dwell=0.
		lock_ok=false
	selected=k
	lock_arm=true

func auto_select():
	var best=-1
	var price=INF
	for o in tracks:
		if not selectable(o):continue
		var value:float=o.distance+absf(o.bearing)*5262.
		if value<price:
			best=o.i
			price=value
	lock_id(best)

func cycle_track():
	if not radar_on:
		g.notice("레이더 전원이 꺼졌습니다  ·  R")
		return
	for step in range(1,tracks.size()+1):
		var j=posmod(selected+step,tracks.size())
		if selectable(tracks[j]):
			lock_id(j)
			g.sound("select")
			g.notice("표적 전환   /   "+tracks[j].id)
			return
	g.notice("이 무장에 맞는 표적 없음  ·  탐색 범위 확인")

func next_scan():
	radar_mode=posmod(radar_mode+1,3)
	radar_on=true
	scan_clock=0.
	scan=-.031
	if radar_mode==2:range_n=0
	if not radar_mode:range_n=2
	lock_id(-1)
	for o in tracks:
		o.seen=-5.
		o.valid=false
	g.notice("레이더   /   "+MODES[radar_mode]+"   "+REGIONS[radar_mode])
	g.sound("select")

func power():
	radar_on=not radar_on
	lock_id(-1)
	dwell=0.
	lock_ok=false
	for o in tracks:
		o.seen=-5.
		o.valid=false
	if f.control=="TRK":f.control="MAN"
	g.notice("레이더 탐색 재개" if radar_on else "레이더 대기  ·  표적 추적 중지")
	g.sound("click")

func set_range(shift:int):
	range_n=posmod(range_n+shift,2 if radar_mode==2 else RANGES.size())
	if not target.is_empty() and target.distance>range_m:lock_id(-1)
	g.notice("레이더 범위   %d km"%int(range_m*.001))
	g.sound("select")

func lock_switch():
	if target.is_empty():auto_select()
	if target.is_empty():
		g.notice("추적 가능한 표적 없음")
		return
	lock_arm=not lock_arm
	if not lock_arm:
		dwell=0.
		lock_ok=false
	g.notice("표적 추적 시작" if lock_arm else "표적 잠금 해제")
	g.sound("click")

func choose(w:int,silent:=false):
	if queued>=0.:
		if not silent:g.notice("무장 분리 후 변경 가능")
		return
	weapon=w
	auto_select()
	if not silent:
		g.sound("select")
		g.notice("%s   ·   %s"%[LABELS[w],TYPES[w]])

func acquire(dt:float):
	if not radar_on:
		dwell=0.
		lock_ok=false
		return
	if target.is_empty() or not target.valid or target.flying>0:
		auto_select()
	var o=target
	if o.is_empty():
		lock_ok=false
		dwell=0.
		in_cone=false
		return
	var line:Vector3=(o.p-f.pos).normalized()
	in_cone=(-f.path.z).dot(line)>(.35 if o.ground else .741)
	if lock_arm and in_cone and o.valid and o.distance<LIMITS[weapon]:
		dwell=minf(1.,dwell+dt*(1.826 if weapon!=1 else 1.374))
	else:dwell=maxf(0.,dwell-dt*3.73)
	var ok=dwell>=.997 and in_cone and o.distance<=LIMITS[weapon]
	if ok and not lock_ok and queued<0.:g.sound("lock",-4)
	lock_ok=ok

func fire():
	if mission==6 and g.course.phase not in [2,3]:
		g.notice("현재 비행 단계에서는 무장 사용 불가")
		return
	if f.ground or f.agl<18.:
		g.notice("지상 안전장치  ·  비행 중에만 무장 사용")
		return
	if cooldown>0. or queued>=0.:return
	slot=jet.free_slot(weapon)
	if slot.is_empty():
		g.notice("무장 없음  ·  훈련 보급 대기" if ammo_cd[weapon]>0. else "선택 무장이 탑재되지 않았습니다")
		g.sound("deny")
		return
	if (not target.is_empty() or mission in [3,4,5,6]) and not lock_ok:
		slot={}
		g.notice("잠금 필요  ·  TAB 표적 선택   K 선회 보조" if radar_on else "R 키로 레이더를 켜세요")
		g.sound("deny")
		return
	pending=target if lock_ok else {}
	queued=0.
	opening=true
	close_left=0.
	g.sound("gear",-3)
	g.notice("무장창 개방   /   "+LABELS[weapon],.76)
	g.launch_begin()

func release():
	jet.present(f,g.clock,g.view==1)
	var pivot=jet.parts[slot.id]
	var trans=pivot.global_transform
	var store=jet.remove_store(slot)
	add_child(store)
	store.global_transform=trans
	ever_fired+=1
	var initial=trans.origin
	var cruise:bool=jet.cruise_load and weapon==2
	var end:Vector3=f.pos-f.path.z*(6280. if weapon<2 else maxf(441.,f.speed*5.5))
	if not pending.is_empty() and pending.active:
		end=pending.p
		pending.flying+=1
	if weapon==2:
		end.y=world.floor_at(end)+3.
	var gap=initial.distance_to(end)
	var time=clampf(gap/(1180. if weapon==1 else 977.),2.1,9.7)
	if weapon==2:time=clampf(gap/717.,3.,10.) if not cruise else clampf(gap/824.,3.6,9.4)
	var shot={"p":initial,"old":initial,"start":initial,"start_basis":f.body,"vel":f.velocity,"dv":f.velocity,"aim":end,
		"target":pending,"t":.0,"duration":time,"obj":store,"type":weapon,"side":slot.side,"bay":slot.bay,"lit":false,"done":false,"dist":gap,"cruise":cruise}
	if cruise:
		var tag=jet.SIDES[slot.side]
		shot["wings"]=[store.get_node("Glide"+tag+"L"),store.get_node("Glide"+tag+"R")]
	if weapon!=2 or cruise:
		var flame=jet.glint(Vector3.ZERO,Color("ffbe88") if cruise else Color("ffe8ad"),2.318 if cruise else 4.086,.664)
		flame.reparent(store,false)
		flame.position=Vector3(0.,.0,2.025 if cruise else (1.51 if jet.is_su else 1.59) if weapon==0 else 1.934)
		flame.visible=false
		flame.material_override.set_shader_parameter("minimum",.0126)
		shot["flame"]=flame
	shots.append(shot)
	last_launch=shot
	queued=-1.
	close_left=.316
	cooldown=.906
	if jet.count_type(weapon)==0:
		ammo_cd[weapon]=8.
	g.sound("shot" if weapon<2 else "gear",0 if weapon<2 else -1,1.13 if weapon==0 else .916)
	g.notice("%s   %s"%[LABELS[weapon],"투하" if weapon==2 and not cruise else "발사"],1.11)
	g.launch_separated(shot)
	just_released=true
	slot={}
	pending={}
	lock_id(-1)

func flight_path(shot,age:float)->Vector3:
	var u=clampf(age/shot.duration,.0,1.)
	var end:Vector3=shot.aim
	if not shot.target.is_empty() and shot.target.active:end=shot.target.p
	# Authored, time-normalized game spline. No real fire-control/guidance model.
	if shot.cruise:
		# A staged departure, coast and dive for the chase camera.
		var separate=mini(780,int(shot.duration*205.))*.001
		var drift=shot.vel*minf(age,separate)-shot.start_basis.y*(minf(age,separate)*11.7)
		if age<separate:return shot.start+drift
		var v=clampf((age-separate)/(shot.duration-separate),0.,1.)
		var launch:Vector3=shot.start+drift
		var track:Vector3=launch.lerp(end,v*(.72+.28*v))
		var descent=.36*smoothstep(.0,.69,v)+.64*pow(v,3.96)
		track.y=lerpf(launch.y,end.y,descent)
		track+=shot.start_basis.x*sin(v*TAU)*minf(65.,shot.dist*.014)
		return track
	if shot.type==2:
		var progress=u*u*(1.77-.77*u)*.713+.287*u
		var p=shot.start.lerp(end,progress)
		p.y=lerpf(shot.start.y,end.y,u*u)
		return p
	var hold=.28
	var sep=shot.vel*minf(hold,age)-shot.start_basis.y*(.84 if shot.type==0 else 3.28)*minf(1.,age/hold)
	if age<=hold:return shot.start+sep
	var t1=clampf((age-hold)/(shot.duration-hold),0.,1.)
	var a:Vector3=shot.start+sep
	var q:Vector3=a.lerp(end,t1)
	var along=lerpf(t1*t1*(2.-t1),t1,.464)
	var amount=minf(264.,shot.dist*.059)*sin(t1*PI)
	return a.lerp(end,along)+Vector3.UP*amount-shot.start_basis.z*minf(114.,shot.dist*.021)*sin(t1*TAU)

func move_shot(s,dt:float):
	s.t+=dt
	s.old=s.p
	s.p=flight_path(s,s.t)
	var dir:Vector3=(s.p-s.old)
	s.obj.global_position=s.p
	if dir.length()>.01:
		s.dv=dir/dt
		var up=Vector3.UP if absf(dir.normalized().y)<.98 else Vector3.RIGHT
		s.obj.look_at(s.p+dir,up)
	if s.cruise:
		var swing=deg_to_rad(78.)*smoothstep(.174,.62,s.t)
		s.wings[0].rotation.y=-swing
		s.wings[1].rotation.y=swing
	if not s.lit and ((s.t>.265 and s.type<2) or (s.cruise and s.t>.68)):
		s.lit=true
		s.flame.visible=true
		fx.ignition(s.p,s.vel)
		if s.cruise:g.sound("shot",-5.,.684)
	if s.lit:
		var d=minf(s.p.distance_to(f.pos),s.p.distance_to(g.cam.global_position))
		fx.vapour(s.old,s.p,s.t,d)
	var contact=(s.t>=s.duration-.0001)
	var hit_terrain=s.t>.24 and s.p.y<=world.floor_at(s.p)+.81
	if contact or hit_terrain:
		var hit=contact and not s.target.is_empty() and s.target.active
		if not s.target.is_empty():s.target.flying=maxi(0,s.target.flying-1)
		if hit:destroy(s.target)
		else:
			fx.explosion(s.p,hit_terrain or s.type==2,.68,Vector3.ZERO,s.p.y<2.)
			g.sound("boom",-5.)
		s.done=true
		s.obj.queue_free()
		shots.erase(s)
		g.launch_end(s,hit)

func destroy(o):
	if not o.active:return
	o.active=false
	o.object.visible=false
	o.hp=0.
	if o.ground:
		ground_score+=1
		ground_burn.append([o.p,t])
	else:air_score+=1
	score+=900 if o.ground else 1200
	if selected==o.i:lock_id(-1)
	fx.explosion(o.p,o.ground,1.27 if o.ground else 1.01,o.vel)
	g.sound("boom",.0,.942 if o.ground else 1.18)
	g.notice("%s    %s    +%d"%[o.id,"지상 표적 명중" if o.ground else "무인기 격추",900 if o.ground else 1200],2.32)
	hit_pulse=.86
	if mission==5 and air_score>=objective_air and ground_score<objective_ground and weapon<2:choose(2,true)

func reload(t0:int):
	for entry in jet.inventory:
		if entry.type==t0:entry.used=false
	ammo_cd[t0]=0.
	if jet.count_type(t0)>0:g.notice("훈련 보급   /   "+LABELS[t0],1.26)

func new_threat():
	var candidate={}
	var nearest=22000.
	for o in tracks:
		if o.active and o.objective and o.distance<nearest and o.distance>550.:
			candidate=o
			nearest=o.distance
	if candidate.is_empty():return
	var node=models.instance("seeker")
	add_child(node)
	node.position=candidate.p
	var flash=jet.glint(Vector3.ZERO,Color("ff5030"),7.4,.648)
	flash.reparent(node,false)
	flash.position=Vector3.BACK*1.673
	flash.material_override.set_shader_parameter("minimum",.006)
	var eta=clampf(nearest/1120.,4.7,8.6)
	threats.append({"time":0.,"p":candidate.p,"start":candidate.p,"object":node,"eta":eta,"life":eta,
		"fooled":false,"sidestep":Vector3.ZERO,"dodge":.0,"name":candidate.id})
	incoming_time=eta
	g.notice("미사일 접근   /   X 플레어  ·  급선회",2.2)
	g.sound("warn")
	low_ping=.96
	attacks+=1

func deflect(q,manual:bool):
	if q.fooled:return
	q.fooled=true
	q.sidestep=f.pos+f.body.x*(159. if manual else -190.)+Vector3.UP*64.+f.path.z*192.
	evades+=1
	score+=270
	g.sound("ok",-6)
	g.notice("플레어 기만 성공    +270" if manual else "회피 기동 성공    +270",1.75)

func move_threat(q,dt:float):
	q.time+=dt
	q.eta=q.life-q.time
	var u=clampf(q.time/q.life,.0,1.)
	var old:Vector3=q.p
	var end:Vector3=q.sidestep if q.fooled else f.pos
	q.p=q.start.lerp(end,u)
	q.p.y+=165.*sin(PI*u)
	q.object.position=q.p
	if q.p.distance_to(old)>.01:q.object.look_at(q.p+(q.p-old),Vector3.UP)
	fx.vapour(old,q.p,q.time,q.p.distance_to(f.pos),true)
	if not q.fooled:
		q.dodge+=dt if (absf(f.g_load)>3.2 or absf(f.roll)>.925) else -dt*.52
		q.dodge=maxf(.0,q.dodge)
		if q.dodge>1.12 and q.eta<3.6:deflect(q,false)
	if q.eta<=0.:
		if not q.fooled:
			f.integrity=maxf(0.,f.integrity-34.)
			fx.player_flash=1.
			g.notice("피격   /   기체 내구도 %d%%"%int(f.integrity))
			fx.explosion(f.pos+f.body.z*6.7,false,.38,f.velocity)
			g.sound("boom",1.)
			if f.integrity<=0:f.crash="기체 손실"
		else:
			fx.explosion(q.p,false,.348)
			g.sound("boom",-14.)
		q.object.queue_free()
		threats.erase(q)

func counter():
	if flare_cd>0. or flare_count<=0 or f.ground:return
	flare_cd=1.71
	flare_count-=1
	g.sound("flare",-1.)
	g.notice("플레어 방출    × %02d"%flare_count,1.036)
	for q in threats:
		if not q.fooled and q.eta<=5.17:deflect(q,true)
	for j in 16:
		var side=1 if j%2 else -1
		var delay=.057*(j/2)
		var p=f.pos+f.body.z*4.41+f.body.x*side*1.06+f.velocity*delay
		var v=f.velocity*.63+f.body.x*side*fx.rng.randf_range(34.,127.)+Vector3.UP*fx.rng.randf_range(-18,24)
		fx.puff(11,p,v,2.51,5.57,16.,Color(1.,.481,.164,.969),1,-19.,.57,.0,delay)
		fx.puff(9,p,v,2.38,1.79,4.268,Color(1.,.881,.722,1.),1,-19.,.57,.0,delay)
		for b in 12:
			var h=b*.107
			var x=p+v*(1.-exp(-h*.57))/.57+Vector3.DOWN*h*h*8.7
			fx.puff(14,x,Vector3.UP*.441,1.4,.943,10.,Color(.893,.889,.881,.496),0,1.,.0,1.,delay+h)
			
func gun():
	if f.ground or gun_rounds<1 or gun_cd>0:return
	if f.gun_heat>.947:
		gun_cd=2.38
		g.notice("기관포 냉각 중")
		return
	var burst=2 if jet.is_su else 4
	if f.gun_heat<=.01 or gun_rounds%(burst*6)<burst:g.sound("gun",-3.,.782 if jet.is_su else 1.)
	gun_rounds=maxi(0,gun_rounds-burst)
	gun_cd=.11 if jet.is_su else .091
	f.gun_heat+=.086 if jet.is_su else .068
	var start=f.pos+f.body*(Vector3(1.167,.434,-1.31) if jet.is_su else Vector3(-1.174,.312,-3.85))
	var v=-f.path.z
	var pick={}
	for o in tracks:
		if not o.active or o.distance>1710.:continue
		if v.dot((o.p-f.pos).normalized())>.987:
			pick=o
			break
	if not pick.is_empty():
		pick.hp-=.26 if jet.is_su else .193
		hit_pulse=.146
		v=(pick.p-start).normalized()
		if pick.hp<=.0:destroy(pick)
	for j in burst:
		var origin=start+v*j*19.3
		fx.stamp(origin,v*(f.speed+997.)+fx.random_dir()*3.11,2.46)
	fx.puff(15,start,f.velocity,.064,1.67,4.573,Color(1.,.572,.156,1.),1)

func step(dt:float,trigger:bool):
	t+=dt
	cooldown=maxf(.0,cooldown-dt)
	gun_cd=maxf(0.,gun_cd-dt)
	flare_cd=maxf(0.,flare_cd-dt)
	hit_pulse=maxf(0.,hit_pulse-dt)
	low_ping=maxf(0.,low_ping-dt)
	just_released=false
	if radar_on:
		scan_clock+=dt
		if radar_mode:
			var w=scan_clock*(3.55 if radar_mode==1 else 5.98)
			scan=sin(w)*LOBES[radar_mode]
			sweep_rate=signf(cos(w))
		else:
			sweep_rate=1.
			scan=fposmod(scan+dt*TAU/2.85,TAU)
	for i in tracks.size():update_track(i,dt)
	acquire(dt)
	if trigger and (mission!=6 or g.course.phase in [2,3]):gun()
	if queued>=0.:
		queued+=dt
		jet.configure_doors(slot,true,dt)
		if jet.ready_to_drop(slot):
			release()
	else:
		close_left=maxf(0.,close_left-dt)
		if close_left<=0.:
			jet.configure_doors({},false,dt)
			opening=false
	for i in 3:
		if ammo_cd[i]>.0:
			ammo_cd[i]-=dt
			if ammo_cd[i]<=.0:reload(i)
	for s in shots.duplicate():move_shot(s,dt)
	if mission in [3,5,6] and t>=next_attack:
		next_attack=t+(13.65 if mission==3 else 11.11)
		new_threat()
	incoming_time=999.
	threat_index=-1
	for q in threats.duplicate():move_threat(q,dt)
	for i in threats.size():
		var q=threats[i]
		if not q.fooled and q.eta<incoming_time:
			incoming_time=q.eta
			threat_index=i
	if threat_index>=0 and low_ping<=0.:
		g.sound("warn")
		low_ping=.605 if incoming_time<2. else 1.09
	wings_tick-=dt
	if wings_tick<0.:
		wings_tick=.224
		for burn in ground_burn:
			if t-burn[1]<39.:
				fx.puff(5,burn[0],Vector3(4.,15.,-3.),7.,21.,79.,Color(.31,.306,.3,.627),0,1.75,.219,.61)
				fx.puff(1,burn[0],Vector3.UP*4.,.81,13.,24.,Color(1.,.727,.19,.8),0,1.,.1,.37)
		if f.integrity<55.:
			fx.puff(5,f.pos+f.path.z*7.,f.velocity*.167,3.4,3.,13.,Color(.357,.351,.37,.714),0,1.8,.287,.712)
	for i in aircraft.size():
		var a=aircraft[i]
		a.position=Vector3(-3910.-i*6080.-143.*t,1180.+i*515.,-5439.+i*7213.+sin(t*.06)*326.)
		a.rotation.y=PI*.521

func aim_system():
	if f.control=="TRK":
		if target.is_empty():f.autopilot("ALT")
		else:
			f.autopoint=target.p
			f.auto_ground=target.ground
	elif f.control=="NAV":
		f.autopoint=TOWNS[wp]
		if Vector2(f.pos.x-f.autopoint.x,f.pos.z-f.autopoint.z).length()<clampf(f.speed*2.61,495.,1638.):
			wp=posmod(wp+1,TOWNS.size())
			g.notice("경유지 통과   /   다음 "+NAMES[wp])

func complete()->bool:
	return mission_total>0 and ground_score>=objective_ground and air_score>=objective_air
