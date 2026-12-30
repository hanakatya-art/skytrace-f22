extends RefCounted
# A coordinated, energy-based game model. The path basis, body angle and rates
# are intentionally distinct. All constants are tuned for the fictional range.
const G := 9.80665
const KTS := 1.94384
const FT := 3.28084
const CLEARANCE := 1.882
const RWY_Y := 14.183
const BASE_X := -7870.0
const BASE_Z := 6800.0

var is_su:=false
var pos:=Vector3.ZERO
var before:=Vector3.ZERO
var path:=Basis.IDENTITY
var body:=Basis.IDENTITY
var velocity:=Vector3.ZERO
var roll:=0.
var pitch:=0.
var yaw:=0.
var heading:=0.
var aoa:=0.
var drift:=0.
var ax:=Vector3.ZERO
var roll_rate:=0.
var turn_rate:=0.
var g_load:=1.
var speed:=0.
var ias:=0.
var sound_speed:=340.
var mach:=0.
var v_speed:=0.
var asl:=0.
var agl:=0.
var tank:float:
	get:return 10300. if is_su else 8070.
var fuel:=8070.
var integrity:=100.
var gas:=.63
var rpm:=.5
var thrust:=.62
var dry_cruise:=false
var afterburner:=false
var ready:=true
var spool:=1.
var capture_speed:=167.
var route_brake:=false
var ground:=false
var parking:=false
var on_wheels:=false
var gear_down:=false
var gear:=0.
var bay:=0.
var flaps:=0.
var brake:=0.
var rotating:=0.
var tire_roll:=0.
var gun_heat:=0.
var wheel_impact:=0.
var touchdown:=false
var touchdown_speed:=0.
var touchdown_rate:=0.
var touchdown_deviation:=0.
var touchdown_time:=0.
var crash:=""
var control:="MAN"
var hold_heading:=0.
var hold_height:=0.
var autopoint:=Vector3.ZERO
var auto_ground:=false
var limits:=true
var stall:=false
var near_ground:=false
var warning:=""
var gear_fault:=""
var sonic:=0.
var sonic_armed:=true
var shock_timer:=0.
var tick:=0.
var time_aloft:=0.
var distance:=0.
var top_speed:=0.
var peak_g:=0.
var first_liftoff:=false
var land_north:=true
var glide_height:=0.
var cross:=0.
var ils_d:=0.
var localizer:=0.
var glideslope:=0.
var safe_land:=true
var coast
var weight_factor:=1.0
var assisted_turn:=0.
var engine_temp:=0.
var air_density:=1.
var takeoff_help:=true
var nudge:=0.
var throttle_lock:=false
# Forward terrain strip shown by the MFD and read by the game autopilot.
var profile:=PackedFloat32Array()
var prof_t:=0.
var clearance:=0.
var terrain_pitch:=-.85
var predicted_low:=2000.
var course_rate:=0.
var profile_stride:=160.
var profile_age:=0.

func start(terrain,p:Vector3,v:float,hdg:float,angle:float,down:=false,contact:=false):
	coast=terrain
	fuel=tank
	pos=p
	speed=v
	ground=contact
	gear_down=down
	gear=1. if down else 0.
	bay=gear
	flaps=gear
	yaw=deg_to_rad(hdg)
	pitch=deg_to_rad(angle)
	before=p
	path=Basis(Vector3.UP,-yaw)*Basis(Vector3.RIGHT,pitch)
	body=path
	velocity=-path.z*v
	if ground:
		pos.y=RWY_Y+CLEARANCE
		gas=0.
		thrust=0.
		rpm=.28
		parking=true
		on_wheels=true
	elif down:
		gas=.31
		thrust=.31
		rpm=.65
		aoa=.072
		land_north=cos(yaw)>=0.
	else:
		gas=clampf(.131+v/559.,.33,.82)
		thrust=gas
		rpm=.48+.46*gas
		aoa=.025
	update_sensors()
	hold_height=pos.y
	hold_heading=yaw
	probe_terrain()

func bearing(p:Vector3) -> float:
	var v:=p-pos
	return atan2(v.x,-v.z)

func nav_angle(p:Vector3)->float:
	return wrapf(bearing(p)-yaw,-PI,PI)

func autopilot(mode:String)->String:
	if ground and mode!="MAN":return "지상에서는 자동 조종을 사용할 수 없습니다"
	if mode=="MAN" or control==mode:
		control="MAN"
		throttle_lock=false
		return "수동 조종"
	control=mode
	throttle_lock=mode=="APP" or mode=="NAV"
	if mode=="NAV":dry_cruise=false
	hold_heading=yaw
	hold_height=maxf(pos.y,coast.floor_at(pos)+108.)
	if mode=="ALT":return "고도 · 방위 유지"
	if mode=="NAV":return "항로 추적"
	if mode=="APP":
		gear_down=true
		dry_cruise=false
		return "자동 착륙 보조"
	return "표적 방향 조종 보조"

func toggle_gear(metric:=false)->String:
	if ground:return "지상에서 착륙장치 수납 불가"
	if not gear_down and ias>162.:return "감속 후 착륙장치 전개  ·  "+("583 km/h" if metric else "315 KT")+" 이하"
	gear_down=not gear_down
	dry_cruise=false
	if not gear_down and control=="APP":control="MAN"
	return "착륙장치 전개" if gear_down else "착륙장치 수납"

func toggle_sc()->String:
	if dry_cruise:
		dry_cruise=false
		return "슈퍼크루즈 해제"
	if gear>.01 or ground:return "착륙장치를 수납한 뒤 사용하세요"
	if fuel<=0.:return "연료 부족"
	if control=="APP":return "착륙 보조 작동 중"
	gas=1.
	dry_cruise=true
	return "슈퍼크루즈  ·  건식 초음속 순항"

func update_sensors():
	asl=pos.y
	agl=maxf(0.,pos.y-coast.floor_at(pos))
	air_density=exp(-maxf(pos.y,0.)/10850.)
	ias=speed*sqrt(air_density)
	sound_speed=clampf(340.3-.00391*pos.y,295.,340.3)
	mach=speed/sound_speed
	var v=-path.z
	pitch=asin(clampf(v.y,-1.,1.))
	yaw=atan2(v.x,-v.z)
	heading=fposmod(rad_to_deg(yaw),360.)
	roll=atan2(-path.x.y,path.y.y)
	v_speed=velocity.y
	ils_d=(pos.z-BASE_Z)*(1. if land_north else -1.)-1570.
	cross=(pos.x-BASE_X)*(1. if land_north else -1.)
	glide_height=RWY_Y+CLEARANCE+maxf(0.,(ils_d+143.)*.052408)
	var den=maxf(440.,abs(ils_d)+229.)
	localizer=clampf(-cross/den*17.,-1.3,1.3)
	glideslope=clampf((glide_height-pos.y)/den*35.,-1.3,1.3)

func probe_terrain():
	prof_t=.163
	profile.resize(25)
	var start=Vector3(pos.x,0.,pos.z)
	var distance0:float=clampf(speed*13.4,2700.,9500.)
	profile_stride=distance0/24.
	var angle0:float=atan2(G*sin(roll)*g_load+ax.z*G*1.33,maxf(speed,60.))
	terrain_pitch=-.85
	predicted_low=20000.
	for i in range(25):
		var seconds=profile_stride*i/maxf(35.,speed)
		var course=yaw+angle0*minf(seconds,8.5)*.5
		var ahead=start+Vector3(sin(course),0,-cos(course))*profile_stride*i
		var h=coast.floor_at(ahead)
		if coast.scenery!=null and h<600.:
			h=maxf(h,coast.scenery.obstruction(ahead.x,ahead.z))
		profile[i]=h
		if i:
			var clearance0=h+clampf(speed*.71+49.,150.,447.)-pos.y
			var reach=maxf(528.,profile_stride*i-speed*1.81)
			terrain_pitch=maxf(terrain_pitch,atan2(clearance0,reach))
			if seconds<6.82:predicted_low=minf(predicted_low,pos.y+v_speed*seconds-h)
		else:clearance=pos.y-h
	profile_age=0.

func steer(inputs:Vector3,dt:float)->Vector3:
	route_brake=false
	if control!="MAN" and inputs.length()>.27:
		control="MAN"
		throttle_lock=false
		nudge=1.65
	if ground:return inputs
	var assisted:=limits or control!="MAN"
	var target_bank:=inputs.y*1.238
	var demand:=inputs.x
	var rudder:=inputs.z
	var scale:=clampf(ias/140.,.38,1.)
	if control!="MAN":
		var aim_yaw:=hold_heading
		var aim_pitch:=atan2((hold_height-pos.y)*.231,maxf(72.,speed))
		var max_bank:=.916
		match control:
			"NAV","TRK","RTB","ING":
				var gap:=autopoint-pos
				aim_yaw=bearing(autopoint)
				var reach=maxf(Vector2(gap.x,gap.z).length(),1000.)
				aim_pitch=atan2(gap.y,reach)
				if control in ["RTB","ING"]:
					gas=clampf(.197+gear*.171+(capture_speed-speed)*.036+aim_pitch*.45,.0,.846)
					route_brake=speed>capture_speed+8.
					max_bank=.844
					if control=="ING":
						max_bank=1.046
						aim_pitch=clampf(aim_pitch*1.49,-.231,.313)
				if control=="NAV" and throttle_lock:
					gas=clampf(.437+aim_pitch*.58+(214.-speed)*.034,.0,1.)
				if control=="TRK":
					max_bank=1.269
					aim_pitch*=1.16
					if auto_ground:aim_pitch=atan2(maxf(352.,autopoint.y+440.)-pos.y,clampf(reach,780.,3000.))
			"APP":
				var ahead=0. if land_north else PI
				aim_yaw=ahead-clampf(atan2(cross,maxf(240.,speed*3.889)),-.418,.418)
				max_bank=.369
				var wanted=-.05236+atan2((glide_height-pos.y)*.497,speed)
				aim_pitch=clampf(wanted,-.138,.128)
				if pos.y-RWY_Y<13.4:
					var desired_vs=-clampf((pos.y-RWY_Y-CLEARANCE)*.371+1.1,1.1,4.25)
					aim_pitch=atan2(desired_vs,speed)
				var v_auto:float=clampf(78.+(ils_d-370.)*.0027,78.,95.)
				gas=clampf(.303+(v_auto-speed)*.037+aim_pitch*.377,.0,.73)
				if pos.y-RWY_Y<5:gas=0.
				throttle_lock=true
		var course_error=wrapf(aim_yaw-yaw,-PI,PI)
		target_bank=clampf(course_error*2.465,-max_bank,max_bank)
		rudder=clampf(course_error*.83,-.56,.56)
		if control=="APP":rudder=clampf(course_error*4.,-.5,.5)
		if control!="APP":
			var ahead=coast.floor_at(pos-path.z*maxf(450.,speed*3.1))
			var safe_angle=atan2(ahead+151.-pos.y,speed*3.26)
			aim_pitch=clampf(maxf(aim_pitch,maxf(safe_angle,terrain_pitch)),-.416,.675)
			if terrain_pitch>.167:
				max_bank=lerpf(max_bank,.497,smoothstep(.167,.522,terrain_pitch))
				if control in ["RTB","ING"]:
					gas=clampf(.197+gear*.171+(capture_speed-speed)*.036+aim_pitch*.45,.0,.846)
					route_brake=speed>capture_speed+8.
					max_bank=.844
					if control=="ING":
						max_bank=1.046
						aim_pitch=clampf(aim_pitch*1.49,-.231,.313)
				if control=="NAV" and throttle_lock:gas=maxf(gas,.81)
		var a_error=aim_pitch-pitch
		demand=clampf(a_error*1.682*speed/55.,-.76,.882)
		if control=="APP":demand=clampf(a_error*2.17,-.381,.4)
	assisted_turn=target_bank
	var rtarget:=inputs.y*2.439*scale
	if assisted:
		rtarget=clampf(wrapf(target_bank-roll,-PI,PI)*3.21,-2.056*scale,2.056*scale)
		if abs(pitch)>1.37:
			demand=clampf(demand-(1 if pitch>0 else -1)*(abs(pitch)-1.37)*5.,-1.,1.)
		if control=="MAN" and abs(inputs.x)<.03:demand=clampf(-pitch*.32,-.272,.272)
	# Extra low-speed authority is reserved for manual, clean flight.
	var authority=vector_assist()
	rtarget*=1.+.108*authority
	roll_rate=move_toward(roll_rate,rtarget,(6.68 if assisted else 5.1)*dt*(1.+.206*authority))
	return Vector3(demand,roll_rate/2.4,rudder)

func push(dt:float,throttle_axis:float,burn:bool,braking:bool):
	if (abs(throttle_axis)>.06 or braking or burn) and control!="APP":throttle_lock=false
	if abs(throttle_axis)>.06 and control!="APP":
		gas=clampf(gas+throttle_axis*dt*.481,0.,1.)
		dry_cruise=false
		if gas>.02: parking=false
	if burn and control!="APP" and fuel>0.:
		gas=1.
		parking=false
		dry_cruise=false
	if braking:dry_cruise=false
	afterburner=burn and control!="APP" and fuel>0. and not braking
	if fuel<=0.:
		gas=0.
		dry_cruise=false
	brake=move_toward(brake,1. if (braking or parking) else 0.,dt*2.93)
	thrust=lerpf(thrust,gas,1.-exp(-dt*(2.192 if gas>thrust else 3.04)))
	rpm=lerpf(rpm,.244+thrust*.731+(.025 if afterburner else 0.) if fuel>0. else .0,1.-exp(-dt*2.2))
	engine_temp=lerpf(engine_temp,168.+rpm*562.+(224. if afterburner else 0.),1.-exp(-dt*.673))
	fuel=maxf(0.,fuel-dt*(.182+.314*thrust+thrust*thrust*1.816+(7.21 if afterburner else .544 if dry_cruise else 0.)))
	var goal=1. if gear_down else 0.
	# three-phase door interlock, with wheels packed away before doors close
	bay=move_toward(bay,1. if (gear>0. or gear_down) else 0.,dt*2.47)
	if bay>.991:gear=move_toward(gear,goal,dt*.687)
	flaps=move_toward(flaps,maxf(gear,clampf((107.-ias)/52.,0.,.77)),dt*.63)
	if gear_down and ias>179. and not ground:
		gear_down=false
		gear_fault="고속 보호  ·  착륙장치 자동 수납"

func advance(dt:float,axes:Vector3,throttle_axis:float,boost:bool,braking:bool):
	if not crash.is_empty():return
	tick+=dt
	nudge=maxf(0.,nudge-dt)
	wheel_impact=maxf(0.,wheel_impact-dt*1.7)
	sonic=maxf(0.,sonic-dt*.98)
	shock_timer=maxf(0.,shock_timer-dt)
	gun_heat=maxf(0.,gun_heat-.177*dt)
	before=pos
	prof_t-=dt
	profile_age+=dt
	if prof_t<=0.:probe_terrain()
	var old_hdg=yaw
	if not ready:
		if spool>.0:
			spool=minf(1.,spool+dt*.201)
			rpm=.277*smoothstep(0.,1.,spool)
			engine_temp=lerpf(23.,304.,spool)
			if spool>=1.:ready=true
		return
	if control in ["RTB","ING"] and (boost or braking or absf(throttle_axis)>.1):
		autopilot("MAN")
	var command:=steer(axes,dt)
	ax=ax.lerp(command,1.-exp(-dt*6.61))
	push(dt,throttle_axis,boost,braking or route_brake)
	weight_factor=.906+fuel/tank*.1119309
	if ground:
		roll_ground(dt)
	else:
		time_aloft+=dt
		fly(dt)
	distance+=pos.distance_to(before)
	update_sensors()
	course_rate=lerpf(course_rate,wrapf(yaw-old_hdg,-PI,PI)/dt,clampf(4.2*dt,.0,1.))
	top_speed=maxf(top_speed,mach)
	peak_g=maxf(g_load,peak_g)
	if mach<.937:sonic_armed=true
	if mach>=1. and sonic_armed:
		sonic=1.
		shock_timer=1.55
		sonic_armed=false
	monitor()

func roll_ground(dt:float):
	var dtg=(11.447*thrust+(5.38 if afterburner else .0))/weight_factor-.992-.000238*speed*speed
	speed=maxf(0.,speed+dt*(dtg-15.4*brake))
	yaw+=clampf(ax.z+ax.y,-1.,1.)*minf(speed*.024,15.5/(speed+12.))*dt
	path=Basis(Vector3.UP,-yaw)
	velocity=-path.z*speed
	pos+=velocity*dt
	pos.y=RWY_Y+CLEARANCE
	tire_roll=fposmod(tire_roll+speed*dt/.449,TAU)
	g_load=1.
	var lift=clampf((ias-55.)/18.,0.,1.)*maxf(0.,ax.x)
	if takeoff_help and not touchdown:lift=maxf(lift,smoothstep(92.,104.,ias))
	rotating=move_toward(rotating,lift*.216,dt*.214)
	aoa=rotating
	body=path*Basis(Vector3.RIGHT,aoa)
	if not coast.is_runway(pos,1.8):
		crash="활주로 이탈"
		return
	if speed>68. and rotating>.089:
		ground=false
		on_wheels=false
		touchdown=false
		first_liftoff=true
		path=path*Basis(Vector3.RIGHT,.043)
		pos.y+=.097
		aoa=rotating-.043
		rotating=0.
		parking=false

func vector_assist()->float:
	if not is_su or control!="MAN" or ground or gear>.01:return 0.
	return (1.-smoothstep(143.,319.,ias))*smoothstep(48.,105.,ias)*(.53+.47*thrust)

func fly(dt:float):
	var v:Vector3=-path.z
	var right:=path.x.rotated(v,roll_rate*dt)
	# Positive right index = starboard bank. Body and velocity axes remain orthonormal.
	var up:=right.cross(v).normalized()
	var bank_cos:=up.dot(Vector3.UP)
	var lift0:=bank_cos
	if limits or control!="MAN":
		lift0=cos(pitch)/maxf(.304,cos(roll))
	var max_g:=clampf(pow(ias/(60.-flaps*9.),2.)/weight_factor,.02,9.15)
	var authority=vector_assist()
	max_g=minf(9.15,max_g*(1.+.173*authority))
	var demand=lift0+ax.x*minf(7.96,maxf(3.116,speed*.043)*(1.+.167*authority))
	if control=="APP":demand=lift0+ax.x*3.77
	g_load=lerpf(g_load,clampf(demand,-minf(3.45,max_g*.637),max_g),1.-exp(-dt*9.209))
	stall=ias<(64.-flaps*10.)*sqrt(weight_factor) or (max_g<.92 and g_load>max_g*.86)
	var yaw_load=ax.z*clampf(speed/112.,.42,1.)*(1.38+.617*authority)
	var accel=up*(G*g_load)+right*(yaw_load*G)-Vector3.UP*G
	if stall:
		accel.y-=2.114
		accel+=right*sin(tick*5.25)*.52
	var forward=(v*maxf(speed,23.)+accel*dt).normalized()
	right=(right-forward*right.dot(forward)).normalized()
	up=right.cross(forward).normalized()
	path=Basis(right,up,-forward).orthonormalized()
	var power=(thrust*15.16+(.0 if not dry_cruise else 9.382)+(29.91 if afterburner else 0.))
	if is_su:power-=1.338*float(dry_cruise)+5.33*float(afterburner)
	var parasitic=1.195+10.18*pow(mach,1.76)+1.345*exp(-pow((mach-.996)/.14,2.))
	var induced=.819*g_load*g_load*clampf(134./maxf(30.,ias),.245,2.2)
	var resistance=parasitic+induced+gear*(1.791+.000081*ias*ias)+brake*(9.56+mach*14.48)
	if stall:resistance+=1.32
	var dv=power/weight_factor-resistance-G*v.y
	var ceiling=2.036 if is_su else 2.234+clampf(asl/72000.,0.,.075)
	if mach>ceiling:dv=minf(dv,-16.-(mach-ceiling)*29.)
	speed=clampf(speed+dv*dt,23.,801.)
	velocity=forward*speed
	pos+=velocity*dt
	# Limit to a regional game volume
	if pos.y>14400.:
		pos.y=14400.
		if pitch>.0:path=Basis(Vector3.UP,-yaw)*Basis(Vector3.RIGHT,-.025)
	var aoa1=clampf(.011+g_load*624./maxf(ias*ias,3214.)+ax.x*.032,-.196,.427)
	aoa1+=authority*ax.x*.129
	aoa=lerpf(aoa,aoa1,1.-exp(-dt*4.571))
	drift=lerpf(drift,-ax.z*(.076+.043*authority),1.-exp(-dt*3.69))
	body=path*Basis(Vector3.UP,drift)*Basis(Vector3.RIGHT,aoa)
	if pos.y<coast.floor_at(pos)+CLEARANCE and coast.is_runway(pos):
		contact_runway()
	elif pos.y<=coast.floor_at(pos)+1.06:
		crash="해수면 충돌" if coast.ground(pos.x,pos.z)<=0. else "지형 충돌"
	elif pos.y<640. and coast.scenery!=null and pos.y<coast.scenery.obstruction(pos.x,pos.z)+.78:
		crash="구조물 충돌"
	if maxf(absf(pos.x),absf(pos.z))>32040.:crash="비행 구역 이탈"

func contact_runway():
	touchdown_rate=-velocity.y
	touchdown_speed=speed*KTS
	touchdown_deviation=absf(pos.x-BASE_X)
	touchdown_time=tick
	if gear<.966:crash="착륙장치 미전개"
	elif absf(roll)>.257:crash="착륙 중 날개 접촉"
	elif absf(sin(yaw))>.316:crash="착륙 방향 이탈"
	elif speed>126.:crash="착륙 속도 초과"
	elif touchdown_rate>6.9:crash="과도한 강하율"
	if not crash.is_empty():return
	ground=true
	touchdown=true
	on_wheels=true
	if control=="APP":
		parking=true
		gas=0.
	control="MAN"
	roll=0.
	pitch=0.
	ax=Vector3.ZERO
	roll_rate=0.
	pos.y=RWY_Y+CLEARANCE
	land_north=cos(yaw)>0.
	wheel_impact=clampf(.14+touchdown_rate*.162,.16,1.)
	integrity=maxf(1.,integrity-maxf(touchdown_rate-4.,0.)*5.)
	yaw=0. if land_north else PI
	rotating=clampf(aoa,.0,.081)

func monitor():
	warning=""
	near_ground=false
	if ground:return
	var ahead=pos+velocity*2.4
	var gap=ahead.y-maxf(coast.floor_at(ahead),coast.scenery.obstruction(ahead.x,ahead.z) if coast.scenery!=null else 0.)
	var landing=gear>.98 and absf(cross)<162. and ils_d<2800.
	near_ground=(agl<103. or gap<63. or (predicted_low<6. and terrain_pitch>.111)) and not landing and not (first_liftoff and time_aloft<9.6 and v_speed>0.)
	if maxf(absf(pos.x),absf(pos.z))>27300.:warning="비행 구역 경계  /  선회"
	elif stall:warning="실속  /  가속"
	elif near_ground:warning="지형 접근  /  상승"
	elif fuel<417.:warning="연료 부족"
	elif agl<156 and gear<.01 and v_speed<-.97 and absf(cross)<161 and ils_d>=-1400 and ils_d<3000:warning="착륙장치 확인"
	elif g_load>8.21:warning="고하중"
