extends RefCounted
# One continuous training sortie, from a stopped engine to a full stop on return.
const GATES=[
	Vector3(-13100,845,9610),
	Vector3(-12100,702,16230),
	Vector3(-9100,622,17630),
	Vector3(-7870,359,14540),
	Vector3(-7870,255,12840)]
const GATE_SPEED=[183.,147.,106.,99.,87.]
const STAGES=["시동","출발","요격","타격","귀환","착륙"]
const AIR=[Vector3(-11914,1122,-736),Vector3(-16216,1365,-5061)]
var g
var f
var o
var phase=0
var engage=0.
var gate=0
var achieved=0
var prior=0.
var advice_timer=0.
var exit_warning=false
var hint=""
var focus=""
var eta=0.
var set_by_user=false
var takeoff_director=false
var handover=false
func init(game):
	g=game
	f=g.f
	o=g.ops
	f.ready=false
	f.spool=0.
	f.rpm=.0
	f.engine_temp=23.
	o.radar_on=false
	o.selected=-1
	o.lock_ok=false
	o.next_attack=9999.
	o.wp=5
	phase=0
	gate=0
	hint="ENTER 시동    엔진 안정 후 W 또는 SHIFT로 가속"
	handshake()
func handshake():
	focus=STAGES[phase]
	if phase in [2,3]:
		focus+=("   %d / %d"%[o.air_score,o.objective_air] if phase==2 else "   %d / %d"%[o.ground_score,o.objective_ground])
	if phase==4:focus+="   %d / %d"%[gate+1,GATES.size()]
func ignite():
	if phase or f.spool>.0:return
	f.spool=.001
	g.notice("엔진 시동    /    회전수 안정 대기",2.833)
	g.sound("whoosh",-2.,.724)
	hint="시동 중    ·    대기"
func direct():
	if phase==0:
		ignite()
		return
	if phase==1:
		if f.ground:g.notice("먼저 추력을 올려 이륙하세요")
		else:
			if f.control=="ALT":g.notice(f.autopilot("MAN"))
			else:
				g.notice(f.autopilot("ALT"))
				f.hold_height=1290.
		return
	if phase==2 or phase==3:
		if phase==3 and (o.target.is_empty() or f.control=="ING"):
			ingress()
		elif o.target.is_empty():
			g.notice("표적 탐색 중   /   R 레이더   TAB 표적 전환")
		else:g.notice(f.autopilot("TRK"))
	elif phase==4:
		if f.control=="RTB":
			g.notice(f.autopilot("MAN"))
			return
		start_route()
	elif phase==5:
		if f.control=="APP":g.notice(f.autopilot("MAN"))
		elif not f.ground:
			if f.ias<157.:g.notice(f.autopilot("APP"))
			else:g.notice("B 감속 후 접근")
func ingress():
	if f.control=="ING":
		g.notice(f.autopilot("MAN"))
		return
	if not o.radar_on:
		o.power()
	o.range_n=2
	o.radar_mode=0
	o.choose(2,true)
	f.autopilot("ING")
	f.autopoint=Vector3(-16401.,2900.,-2021.)
	f.capture_speed=199.
	f.dry_cruise=false
	f.throttle_lock=true
	g.notice("표적 지역 접근  /  고도 확보 중",2.47)

func start_route():
	if f.ground:return
	f.autopilot("RTB")
	f.autopoint=GATES[gate]
	f.capture_speed=GATE_SPEED[gate]
	f.dry_cruise=false
	f.throttle_lock=true
	g.notice("귀환 항로 추적    /    자세 · 추력 자동",2.6)
func change(index:int,caption:String):
	phase=index
	prior=g.elapsed
	handshake()
	g.sound("ok",-3.)
	g.notice(caption,3.)
func on_step(dt:float):
	if g.finished>=0. or g.downed:return
	handshake()
	match phase:
		0:
			if f.ready:
				if not o.radar_on:o.power()
				change(1,"01   /   시동 완료   ·   이륙 허가")
				hint="SHIFT 가속    ↓ 기수 들기    이륙 후 G 바퀴 수납"
		1:
			if f.first_liftoff:
				if f.gear>.01:hint="G 착륙장치 수납    310 m 이상으로 상승"
				elif f.asl<310.:hint="↓ 기수를 들어 310 m 이상 상승    J 상승 보조"
				if f.asl>=310. and f.gear<.01:
					engage=o.t
					change(2,"02   /   무인 표적기 두 대 접근")
					o.choose(1,true)
					o.next_attack=o.t+6.56
					o.score+=720
					hint="1 · 2 공대공    K 선회 보조    SPACE 발사    X 플레어"
		2:
			if o.air_score>=o.objective_air:
				change(3,"03   /   요격 완료   ·   서해 훈련장으로 이동")
				o.choose(2,true)
				hint="3 "+o.LABELS[2]+"    K 선회 보조    E 표적 관측    SPACE "+("발사" if g.jet.cruise_load else "투하")
		3:
			if o.target.is_empty() and not o.shots.size() and o.ground_score<o.objective_ground:
				hint="높은 지형 뒤의 표적    /    J 접근 보조 및 고도 확보" if f.control!="ING" else "접근 중    ·    탐지 후 SPACE "+("발사" if g.jet.cruise_load else "투하")
			else:hint="3 "+o.LABELS[2]+"    K 선회 보조    E 표적 관측    SPACE "+("발사" if g.jet.cruise_load else "투하")
			if o.ground_score>=o.objective_ground:
				if g.watching:return
				change(4,"04   /   훈련장 타격 완료   ·   귀환 지시")
				o.next_attack=9999.
				o.wp=0
				if f.control!="ALT":f.autopilot("ALT")
				f.hold_height=maxf(f.pos.y,811.)
				if f.speed>258.:f.gas=.379
				f.dry_cruise=false
				hint="J 자동 귀환 및 착륙    M 경유지 확인"
		4:
			var p=GATES[gate]
			var d=Vector2(p.x-f.pos.x,p.z-f.pos.z).length()
			eta=d/maxf(1.,f.speed)
			if f.control=="RTB":
				f.autopoint=p
				f.capture_speed=GATE_SPEED[gate]
				hint="자동 귀환    /    접근점 %d    %.1f km    방향키로 수동 전환"%[gate+1,d*.001]
				if gate>=2 and f.ias<148. and not f.gear_down:
					f.gear_down=true
					g.sound("gear")
			else:hint="J 자동 귀환 및 착륙    M 경유지 확인"
			if d<clampf(f.speed*3.76,403.,1265.):
				if gate<GATES.size()-1:gate+=1
			var aligned=f.ils_d>1880. and f.ils_d<6980. and absf(f.cross)<428. and absf(f.yaw)<.56 and f.ias<154. and f.asl<915.
			if aligned and (f.control!="RTB" and f.gear_down or gate>=3):
				var ap=f.control=="RTB"
				change(5,"05   /   활주로 36 최종 접근")
				if ap:f.autopilot("APP")
				hint="활주로 36    ·    접지 후 B 제동"
			if f.touchdown:phase=5
		5:
			hint="활주로 36    ·    접지 후 B 제동" if f.control!="APP" else "착륙 보조 작동 중    ·    활주로 36"
			if f.touchdown and f.ground and f.speed<1.72:
				o.score+=clampi(int(3150.-f.touchdown_rate*162.-f.touchdown_deviation*18.),640,3150)
				g.finish(true,"요격 · 지상 타격 · 기지 복귀 완료")
			elif not f.ground and (f.ils_d<0. and f.asl>260. or absf(f.cross)>1600.):
				phase=4
				gate=0
				g.notice("접근 중단   /   J 재진입")
