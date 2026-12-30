extends "res://ui/ink.gd"
const Screen=preload("res://ui/instrument.gd")
var areas=[]
var hover:=""
var actions0=[]
var drawn_state:=""
var glass_corners=[]
var glass_active:=-1
const PAUSE_ITEMS=[["resume","비행 계속하기"],["map","전술 지도"],["guide","조작 안내"],["options","환경 설정"],["again","다시 비행"],["home","메인 메뉴"]]
# Keyboard navigation is independent of rendering. A second key may arrive
# before the first _draw, especially on slow systems and while switching views.
func navigation():
	match g.overlay:
		"pause":
			var out=[]
			for pair in PAUSE_ITEMS:out.append(pair[0])
			return out
		"guide":return ["back"]
		"quit":return ["back","exit"]
		"map":
			var out=["back"]
			for i in g.ops.TOWNS.size():out.append("wp"+str(i))
			return out
		"options":return ["back","quality","fullscreen","day","weather","units","assist","flip","follow","mute","quieter","louder"]
	if g.page=="result":return ["free","again","home"] if g.result_success else ["again","guide","home"]
	return []
var feeds=[]
var inputs=[]
var maps=[]
var shaded={}
var update_at=0.
var index_clock=.0
var timer=0.
var dt0=0.
var notice_cache=""
var cursor=Vector2(-1,-1)
var text_gradient:GradientTexture2D
var fade_gradient:GradientTexture2D
var edge_gradient:GradientTexture2D
var tick_no=0
var watermark=false
var scope:SubViewport
var optics:Camera3D
var lens={}
var hold_track=0.
var optical_frame=.0
var recent_view=0.
var stream_target=false

func start(game):
	bind(game)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	text_gradient=fade([.0,.426,.691,.914,1.],[.988,.956,.607,.16,.0])
	fade_gradient=fade([0.,.438,1.],[.84,.371,0.],true)
	edge_gradient=fade([0.,.47,.82,1.],[.976,.746,.332,.0])
	for i in 5:
		var vp=SubViewport.new()
		vp.size=Vector2i(480,480)
		vp.disable_3d=true
		vp.transparent_bg=false
		vp.render_target_update_mode=SubViewport.UPDATE_ONCE
		var c=Screen.new()
		vp.add_child(c)
		c.init(g,i)
		add_child(vp)
		feeds.append(vp)
		inputs.append(c)
		maps.append(vp.get_texture())
	bind_screens()
	scope=SubViewport.new()
	scope.name="Visual ID"
	scope.size=Vector2i(512,512)
	scope.render_target_update_mode=SubViewport.UPDATE_DISABLED
	scope.transparent_bg=false
	scope.world_3d=g.get_world_3d()
	optics=Camera3D.new()
	scope.add_child(optics)
	add_child(scope)
	optics.current=true
	optics.near=.42
	optics.far=38500.
	maps.append(scope.get_texture())

func bind_screens():
	g.jet.lcd_textures(maps)
	glass_active=-1
	glass_corners.clear()
	# Use each new model's actual display geometry for cockpit hit testing.
	for display in g.jet.screens:
		glass_corners.append(display.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX])

func _exit_tree():
	if is_instance_valid(g) and is_instance_valid(g.jet):
		for lcd in g.jet.screens:
			if is_instance_valid(lcd):lcd.material_override=null

func fade(stops:Array,amounts:Array,vertical:=false):
	var grad=Gradient.new()
	grad.offsets=PackedFloat32Array(stops)
	var colors=[]
	for a in amounts:colors.append(Color(.011,.043,.081,a))
	grad.colors=PackedColorArray(colors)
	var tex=GradientTexture2D.new()
	tex.gradient=grad
	tex.width=32 if vertical else 512
	tex.height=512 if vertical else 32
	tex.fill_from=Vector2.ZERO
	tex.fill_to=Vector2.DOWN if vertical else Vector2.RIGHT
	return tex

func immediate():
	update_at=0.
	paint(.0)
func paint(dt:float):
	bind(g)
	timer+=dt
	dt0=dt
	if timer>=update_at:
		if g.pop==5 and not g.watching and g.overlay=="":observe()
		for i in feeds.size():
			if g.pop==i or (i<4 and g.page=="flight" and g.view==1 and not g.watching) or (i<4 and g.page=="hangar" and g.h_pit):
				feeds[i].render_target_update_mode=SubViewport.UPDATE_ONCE
				inputs[i].queue_redraw()
		update_at=timer+(.11 if g.quality==0 else .052)
	queue_redraw()

func hit(point:Vector2)->String:
	if drawn_state!=g.page+g.overlay:return ""
	for i in range(areas.size()-1,-1,-1):
		var area=areas[i][1]
		if area is Rect2:
			if area.has_point(point):return areas[i][0]
		elif Geometry2D.is_point_in_polygon(point,area):return areas[i][0]
	return ""
func mouse_motion(at:Vector2):
	cursor=at
	var now=hit(at)
	if now!=hover:
		hover=now
		if now!="":
			if now in actions0:g.menu_cursor=actions0.find(now)
			Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND)
		else:Input.set_default_cursor_shape(Input.CURSOR_ARROW)
func add_hit(tag:String,b:Rect2,nav:=false):
	if nav:actions0.append(tag)
	areas.append([tag,b])
	return actions0.size()-1==g.menu_cursor if nav else hover==tag

func keycap(x:float,y:float,key:String,w:float=33.,c:Color=GRAY):
	w=maxf(w,sz(key,15,MONO)+18.)
	rect(x,y-12,w,24,ac(c,.104))
	rect(x,y-12,w,24,ac(c,.46),1.)
	tx(x+w*.5,y,key,15,c,MONO,1)
	return w
func btn(tag,x,y,w,h,s,filled:=false,nav:=false,points:=18):
	var on=add_hit(tag,Rect2(x,y,w,h),nav)
	if nav and not on:filled=false
	var fill=CYAN if filled else (Color(.066,.199,.253,.981) if on else Color(.019,.071,.116,.85))
	if filled and on:fill=Color("a2ffe8")
	rect(x,y,w,h,fill)
	if nav and on:
		rect(x-4,y-4,w+8,h+8,CYAN,1.4)
		rect(x-10,y+7,3,h-14,CYAN)
	if not filled:rect(x,y,w,h,ac(CYAN if on else GRAY,.88 if on else .321),1.33)
	tx(x+w*.5,y+h*.491,s,points,INK if filled else (CYAN if on else MILK),BOLD,1)
func logo(x,y,scale=1.):
	for part in [[[0,-18],[22,14],[18,14],[0,1],[-18,14],[-22,14]],[[0,6],[17,19],[0,13],[-17,19]]]:
		var pts=[]
		for p in part:pts.append(xy(x+p[0]*scale,y+p[1]*scale))
		shape(pts,MILK if part.size()>4 else CYAN)
func top_logo():
	logo(73,53)
	tx(109,51,"SKYTRACE",39,MILK,SPEED)
	line(268,36,268,70,ac(MILK,.34))
	tx(291,45,"COASTAL",14,CYAN,MONO)
	tx(291,62,"OPERATIONS",14,CYAN,MONO)
func sky_row():
	var labels=[g.LIGHT[g.time_index],g.SKY[g.weather_index],"환경 설정"]
	var tags=["day","weather","options"]
	var keys=["T","Y","F"]
	for j in 3:
		var tag=tags[j]
		var x=1087+j*151
		var active=add_hit(tag,Rect2(x,32,143,43))
		rect(x,32,143,43,ac(INK2,.91 if active else .751))
		tx(x+14,52,labels[j],17,CYAN if active else MILK,BOLD)
		keycap(x+103,53,keys[j],27,CYAN if active else GRAY)
func airframe_tabs(x:float,y:float,w:float):
	var width=(w-8.)*.5
	for i in 2:
		var px=x+(width+8.)*i
		var active=g.sukhoi==(i==1)
		var hot=add_hit("air_su57" if i else "air_f22",Rect2(px,y,width,44))
		var fg=CYAN if active or hot else MILK
		rect(px,y,width,44,Color(.044,.21,.252,.93) if active else (Color(.119,.197,.241,.93) if hot else GLASS))
		rect(px,y,width,44,ac(CYAN if active or hot else GRAY,.86 if active or hot else .4),1.32)
		if active:rect(px,y+41,width,3,CYAN)
		var path=[xy(0,-16),xy(2,-11),xy(3,-5),xy(11,4),xy(11,7),xy(6,8),xy(8,12),xy(4,13),xy(2,11),xy(0,15)]
		if not i:path=[xy(0,-16),xy(2,-10),xy(4,-8),xy(4,-5),xy(11,3),xy(11,7),xy(6,5),xy(8,11),xy(6,13),xy(3,11),xy(0,11)]
		for j in range(path.size()-2,0,-1):path.append(xy(-path[j].x,path[j].y))
		for j in path.size():path[j]+=xy(px+29,y+22)
		shape(path,fg)
		tx(px+52,y+21,"Su-57" if i else "F-22A",21,fg,MONO)
		keycap(px+width-46,y+21,"E" if i else "Q",29,CYAN if active else GRAY)

func stores_strip():
	var air=g.choice==3
	var change=g.sukhoi and not air
	var hot=change and add_hit("strike_option",Rect2(1095,791,446,55))
	var labels=g.jet.labels
	tx(1539,718,("057   /   SU-57" if g.sukhoi else "06–112   /   F-22A")+"      ·      "+g.jet.gun_name,19,MILK,MONO,2,2)
	rect(1095,737,446,53,ac(INK,.724))
	tx(1115,762,"공대공",17,ICE,BOLD)
	tx(1519,763,"%s ×2    %s ×%d"%[labels[0],labels[1],4 if air else 2],18,MILK,MONO,2)
	rect(1095,791,446,55,Color(.066,.277,.295,.94) if hot else ac(INK,.821))
	if change:
		rect(1095,791,446,55,ac(CYAN,.91 if hot else .59),1.4)
		tx(1115,818,"공대지",17,CYAN,BOLD)
		tx(1219,818,labels[2]+" ×2",19,MILK,MONO)
		keycap(1415,818,"R",30,CYAN)
		tx(1518,818,"변경",17,CYAN,BOLD,2)
	else:
		tx(1115,818,"공대지" if not air else "요격 전용",17,ICE,BOLD)
		tx(1519,818,labels[2]+" ×2" if not air else "공대공 무장 6발",18,MILK,MONO if not air else BOLD,2)

func home_screen():
	draw_texture_rect(text_gradient,Rect2(0,0,927,900),false)
	draw_texture_rect(fade_gradient,Rect2(0,0,1600,118),false,ac(MILK,.581))
	draw_texture_rect(fade_gradient,Rect2(0,900,1600,-219),false,ac(MILK,.944))
	top_logo();sky_row()
	var title="SU-57" if g.sukhoi else "F-22A"
	tx(54,130,title,98,MILK,SPEED)
	var label_x=75+sz(title,98,SPEED)
	tx(label_x,141,"PAK FA" if g.sukhoi else "RAPTOR",42,CYAN,NUM)
	airframe_tabs(54,191,483)
	tx(58,264,"비행 선택",18,MILK,BOLD)
	tx(526,264,"01  —  07",15,GRAY,MONO,2)
	for j in range(g.SORTIES.size()):
		var y=283+j*50
		var active=add_hit("sel"+str(j),Rect2(54,y,481,47))
		var picked=g.choice==j
		if picked:
			rect(54,y,483,47,Color(.078,.244,.281,.889))
			rect(54,y,4.,47,CYAN)
		elif active:rect(54,y,483,47,ac(MILK,.107))
		var c=CYAN if picked else MILK
		tx(74,y+23,"%02d"%(j+1),17,CYAN if picked else GRAY,MONO)
		tx(126,y+22,g.SORTIES[j],21,c,BOLD)
		if j in g.medal and g.medal[j]>0:
			disk(292,y+23,4.,ORANGE)
		tx(480,y+24,g.SORTIE_EN[j],18,CYAN if picked else GRAY,NUM,2)
		if active or picked:route([xy(507,y+16),xy(514,y+23),xy(507,y+30)],c,2.3)
		if not picked:line(58,y+48,530,y+48,ac(GRAY,.13))
	var brief=g.BRIEFS[g.choice]
	if g.choice==4 and g.jet.cruise_load:brief=brief.replace("유도폭탄의 낙하","Kh-69의 날개 전개")
	var desc=brief.split("\n")
	for j in desc.size():tx(59,666+j*28,desc[j],17,Color("cee0e8"),REG)
	var active=add_hit("start",Rect2(54,735,483,66))
	rect(54,735,483,66,Color("a8ffef") if active else CYAN)
	tx(80,766,"비행 시작",23,INK,BOLD)
	tx(433,767,"ENTER",17,INK,MONO)
	line(489,768,511,768,INK,2.)
	route([xy(503,761),xy(511,768),xy(503,775)],INK,2.)
	for item in [["hangar","V","기체 점검",54,227],["guide","H","조작 안내",296,241],["explore","F9","지형 탐색",552,189]]:
		var x=item[3]
		var hot=add_hit(item[0],Rect2(x,820,item[4],46))
		rect(x,820,item[4],46,ac(MILK,.16 if hot else .069))
		keycap(x+16,843,item[1],30,CYAN)
		tx(x+63,842,item[2],17,CYAN if hot else MILK,BOLD)
	stores_strip()
	tx(1096,877,"해온 군도    /    65.5 × 65.5 km",15,GRAY,REG,0,1)
	if add_hit("quit",Rect2(1413,856,128,39)):
		tx(1540,878,"종료   ESC",15,CYAN,BOLD,2)
	else:tx(1540,878,"종료   ESC",15,GRAY,REG,2)
func showroom():
	if not g.hud_on:return
	if g.h_pit:
		rect(0,0,1600,88,GLASS)
	else:
		draw_texture_rect(edge_gradient,Rect2(0,0,594,900),false)
		draw_texture_rect(fade_gradient,Rect2(0,900,1600,-216),false)
	top_logo()
	btn("back",1393,30,155,44,"메뉴  ·  ESC")
	airframe_tabs(988,30,378)
	if not g.h_pit:
		tx(51,139,"기체 점검",38,MILK,BOLD)
		tx(52,187,"057   /   Su-57    1 : 1" if g.sukhoi else "06–112   /   F-22A    1 : 1",16,CYAN,MONO)
		var keys=["기체 전체","캐노피","쌍발 엔진","내부 무장창","조종석","무장 상세"]
		for i in keys.size():
			var y=214+i*43
			var on=add_hit("part"+str(i),Rect2(52,y,269,39))
			rect(52,y,269,39,ac(CYAN,.237) if i==g.hangar else (ac(MILK,.113) if on else GLASS))
			rect(52,y,3.,39,CYAN if g.hangar==i else ac(GRAY,.143))
			tx(72,y+21,"0"+str(i+1),15,CYAN,MONO)
			tx(123,y+20,keys[i],18,MILK if i!=g.hangar else CYAN,BOLD)
		if g.hangar==5:
			weapon_exhibit()
			return
		var options=[["demo_hood","C","캐노피",g.h_hood],["demo_gear","G","착륙장치",g.h_gear],["demo_bays","B","무장창",g.h_bays],["demo_flaps","A","조종면",g.h_flaps],["demo_boost","Z","애프터버너",g.h_afterburner],["demo_nozzle","N","노즐 확장" if g.sukhoi else "노즐 정비 개방",g.h_nozzle]]
		for i in options.size():
			var a=options[i]
			var y=479+i*48
			var hot=add_hit(a[0],Rect2(52,y,271,44))
			if hot:rect(52,y,271,44,ac(MILK,.082))
			keycap(65,y+22,a[1],31,CYAN if a[3] else GRAY)
			tx(123,y+21,a[2],18,MILK,BOLD)
			tx(316,y+21,"ON" if a[3] else "OFF",17,CYAN if a[3] else GRAY,MONO,2)
		btn("load",52,783,269,49,"탑재  /  "+("공대공" if g.jet.all_air else "다목적")+"    L")
		if g.sukhoi:btn("strike_option",52,839,269,42,"공대지  /  "+g.jet.labels[2]+"    R",false,false,16)
		if g.hangar==2:btn("demo_plan",1063,786,232,45,("후면" if g.h_plan else "상부 연결부")+" 보기  ·  T",g.h_plan)
		btn("look",1318,786,228,45,"회전  "+("멈춤" if g.h_turn else "시작")+"  ·  SPACE")
		tx(1545,859,"U 정보 숨기기     드래그 회전     휠 확대",18,MILK,BOLD,2,2)
		var labels=g.jet.labels
		var load_text=labels[0]+"  ×2   /   "+labels[1]+("  ×4" if g.jet.all_air else "  ×2   /   "+labels[2]+"  ×2")
		var desc=["전장 20.10 m    /    날개폭 14.10 m" if g.sukhoi else "전장 18.92 m    /    날개폭 13.54 m","캐노피 프레임 · 조종사 · 사출 좌석","A   추력 편향     /     N   노즐 확장" if g.sukhoi else "N   노즐 개폐     /     Z   애프터버너",load_text]
		tx(790,854,desc[g.hangar],18,MILK,BOLD,1,2)
	else:
		btn("part0",519,32,226,43,"기체 전체 보기   1")
		tx(770,53,"드래그로 둘러보기",16,GRAY)
func weapon_exhibit():
	var display=g.exhibit
	var k=display.selection
	tx(52,502,"무장 선택",17,GRAY,BOLD)
	keycap(268,502,"TAB",51,GRAY)
	for i in display.names.size():
		var y=528+i*53
		var hot=add_hit("show_store"+str(i),Rect2(52,y,269,47))
		rect(52,y,269,47,ac(CYAN,.22) if k==i else (ac(MILK,.13) if hot else GLASS))
		rect(52,y,3,47,CYAN if k==i else ac(GRAY,.143))
		tx(73,y+23,display.names[i],19,CYAN if k==i else MILK,MONO)
		tx(303,y+23,["단거리","중거리","유도폭탄","순항미사일"][i],15,CYAN if k==i else GRAY,BOLD,2)
	var title=display.names[k]
	tx(395,159,title,63,MILK,SPEED,0,2)
	if display.su:
		tx(420+sz(title,63,SPEED),166,display.LETTERING[k],22,ICE,MONO,0,2)
	tx(400,221,display.TYPES[k],23,CYAN,BOLD,0,2)
	tx(397,789,display.station(),19,ICE,BOLD,0,2)
	tx(397,830,display.note(),22,MILK,BOLD,0,2)
	if k==3:btn("extend",1056,783,240,48,("날개 접기" if display.open else "날개 전개")+"    A")
	btn("look",1313,783,231,48,"회전  "+("멈춤" if g.h_turn else "시작")+"  ·  SPACE")
	tx(1545,859,"U 정보 숨기기     드래그 회전     휠 확대",18,MILK,BOLD,2,2)

func _draw():
	if g==null:return
	if drawn_state!=g.page+g.overlay:
		hover=""
		drawn_state=g.page+g.overlay
		Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	areas.clear();actions0.clear()
	h_sw=0
	if g.page=="home":home_screen()
	elif g.page=="hangar":showroom()
	elif g.page=="atlas":atlas()
	else:flightscreen()
	if g.page=="result" and g.overlay=="":results()
	if g.overlay!="":
		areas.clear()
		actions0.clear()
		modal()
	if g.flash_time>0 and g.page!="flight" and g.overlay=="":
		var w=sz(g.flash,17,BOLD)+51.
		rect(800-w*.5,101,w,44,GLASS)
		tx(800,122,g.flash,17,CYAN,BOLD,1)
const PANEL_NAMES=["항법","레이더","비행","엔진","경보","관측"]
const PANEL_CODE=["NAV","RDR","PFD","ENG","RWR","VID"]
const INSTRUCTION=[
 "방향키로 조종    W / S 추력    V 시점    F7 편대 비행    H 전체 조작",
 "W 또는 SHIFT로 가속    140 KT 부근에서 ↓ 기수 들기    이륙 후 G 바퀴 수납",
 "J 자동 착륙 보조    또는 하강 경로를 따라 수동 착륙 후 B 제동",
 "TAB 표적 전환    K 선회 보조    잠금 후 SPACE 발사    X 플레어",
 "3 유도폭탄    표적 잠금 후 SPACE 투하    C 추적 카메라",
 "공중 표적은 1 · 2    지상 표적은 3    잠금 후 SPACE    X 플레어"
]
const TAB_H=69.
const GLASS2=Color(.012,.049,.083,.734)
func ribbons():
	draw_texture_rect(fade_gradient,Rect2(0,0,1600,171),false,ac(MILK,.963))
	var left=g.mission
	var m=g.SORTIES[left]
	var slot=clock_str(g.elapsed)
	var size0=sz(m,22,BOLD)
	logo(53,47,.77)
	tx(85,44,m,22,MILK,BOLD)
	line(103+size0,34,103+size0,56,ac(GRAY,.721))
	tx(121+size0,46,slot,18,CYAN,MONO)
	var info="WP %02d   %s    %s"%[ops.wp+1,ops.NAMES[ops.wp],distance(f.pos.distance_to(ops.TOWNS[ops.wp]))]
	if left==0 and g.flight_team.mode>0:info+="    /    "+g.flight_team.CALLS[g.flight_team.mode]
	if left==1:info="고도  %d / 250 m     착륙장치  %s"%[int(minf(f.asl,250)),("수납" if f.gear<.01 else "전개")]
	if left==2:info="RWY 36    "+("접지   ·   B  제동" if f.ground else "활주로까지   "+distance(maxf(0.,f.ils_d)))
	if left==6:
		info="0%d / 06    %s      %05d PT"%[g.course.phase+1,g.course.focus,ops.score]
	elif left>=3:
		var rows=[]
		if ops.objective_air>0:rows.append("공중  %d / %d"%[ops.air_score,ops.objective_air])
		if ops.objective_ground>0:rows.append("지상  %d / %d"%[ops.ground_score,ops.objective_ground])
		rows.append("%05d PT"%ops.score)
		info="     ".join(rows)
	tx(34,85,info,17,MILK,BOLD,0,2)
	var gauges=[["map","M","지도"],["guide","H","조작"],["back","ESC","일시 정지"]]
	var x=1566.
	for i in range(2,-1,-1):
		var row=gauges[i]
		var w=129 if i==2 else 89
		x-=w
		var active=add_hit(row[0],Rect2(x-3,22,w,43))
		rect(x-3,22,w,43,ac(INK,.83 if active else .39))
		keycap(x+4,43,row[1],26,CYAN if active else MILK)
		tx(x+w-13,43,row[2],16,CYAN if active else MILK,BOLD,2)
		x-=8
	var tag=(g.VIEWS[g.view]+"  /  " if not g.watching else "")+("마우스" if g.fly_mouse else ("보조 조종" if g.assisted else "직접 조종"))
	if f.control!="MAN":tag={"TRK":"표적 추적","APP":"착륙 보조","NAV":"항로 추적","ALT":"고도 · 방위 유지","RTB":"기지 귀환","ING":"표적 지역 접근"}.get(f.control,"")+"   /   AP "+f.control
	tx(1559,89,tag,16,CYAN if f.control!="MAN" else MILK,BOLD,2,2)

func bearing_scale():
	var hd=f.heading
	var wp=f.bearing(ops.TOWNS[ops.wp])
	var d0=wrapf(rad_to_deg(wp)-hd,-180.,180.)
	var ra=minf(1.,48./g.cam.fov)
	var scale=9.41*ra
	h_sw=2
	for j in range(ceili((hd-266./scale)/5.),1+floori((hd+266./scale)/5.)):
		var n=posmod(j*5,360)
		var x=800+(j*5-hd)*scale
		if absf(x-800)<44.:continue
		var color0=MILK
		if n%10==0:
			var card=n%90==0
			if card:color0=CYAN
			tx(x,37,["N","E","S","W"][n/90] if card else "%03d"%n,19,CYAN if card else MILK,MONO,1)
		line(x,60 if n%10==0 else 65,x,70,color0,1.44)
	if absf(d0*scale)<265.:diamond(800+d0*scale,81,6.,ORANGE)
	if not ops.target.is_empty():
		var offset=rad_to_deg(ops.target.bearing)*scale
		if absf(offset)<265.:
			route([xy(792+offset,78),xy(800+offset,86),xy(808+offset,78)],CYAN if ops.lock_ok else CORAL,2.9)
	h_sw=0
	rect(758,21,84,45,GLASS)
	rect(758,21,84,45,CYAN,1.667)
	tx(800,43,lead(hd),28,CYAN,MONO,1)
	shape([xy(794,66),xy(806,66),xy(800,73)],CYAN)

func tape(x:float,y:float,air:bool,tall:=true):
	var s=1 if air else -1
	var v=speed_val() if air else alt_val()
	var accent=ORANGE if (air and f.stall) or (not air and f.near_ground) else CYAN
	var sub=(20. if g.metric else 10.) if air else (20. if g.metric and f.agl<450. else (50. if g.metric else (50. if f.agl<450. else 100.)))
	var spacing=17.7 if tall else 15.882
	var hh=8 if tall else 6
	var anchor=roundi(v/sub)
	h_sw=2
	for i in range(anchor-hh,1+anchor+hh):
		var a=y+(v/sub-i)*spacing
		if i<0 or absf(a-y)<24.:continue
		var w=17 if i%5==0 else 9
		line(x,a,x-s*w,a,MILK,1.48)
		if i%5==0:tx(x-s*23,a,"%d"%int(i*sub),18,MILK,MONO,2 if air else 0)
	line(x,y-hh*spacing,x,y-20,ac(MILK,.82),1.24)
	line(x,y+20,x,y+hh*spacing,ac(MILK,.82),1.24)
	tx(x-s*35,y-hh*spacing-22,speed_units() if air else alt_units()+" MSL",16,accent,MONO,1)
	var pts=[xy(x+s*13,y),xy(x,y-20),xy(x-s*105,y-20),xy(x-s*105,y+20),xy(x,y+20),xy(x+s*13,y)]
	shape(pts,GLASS)
	route(pts,accent,1.823)
	tx(x-s*52,y,str(roundi(v)),29,accent,MONO,1,0)
	var bottom=y+hh*spacing
	var a0=2 if air else 0
	var text1="M %.2f"%f.mach if air else "%+d M/S"%roundi(f.v_speed)
	var text2="%+.1f G"%f.g_load if air else "R %d M"%int(f.agl)
	tx(x,bottom+23,text1,22,MILK,MONO,a0)
	tx(x,bottom+50,text2,18,accent,MONO,a0)
	if air and tall:tx(x,bottom+75,"AOA %+.1f"%rad_to_deg(f.aoa),17,MILK,MONO,a0)
	h_sw=0

func projection(p:Vector3)->Vector2:
	return g.cam.unproject_position(p)
func attitude():
	var c=g.cam
	var at=projection(f.pos-f.path.z*3000.)
	if not Rect2(230,117,1140,493).has_point(at):return
	var ink=LIME if g.view==1 else MILK
	var roll0=atan2(-c.basis.x.y,c.basis.y.y)
	var gap=39. if g.view==1 else 68.
	h_sw=2
	for i in range(-17,18):
		var a=deg_to_rad(i*5.)
		if absf(a-f.pitch)>.276:continue
		var offset=projection(c.position+Vector3(sin(f.yaw)*cos(a),sin(a),-cos(f.yaw)*cos(a))*2000.)
		if abs(offset.y-at.y)>151. or offset.y<113. or offset.y>(367. if g.view==1 else 500.):continue
		if g.view==1 and i%2==1:continue
		draw_set_transform(offset,-roll0)
		var extent=gap+129. if not i else gap+61.
		for side in [-1,1]:
			var thick=1.281 if i else 1.67
			if i<0:
				for n in 4:line(side*(gap+16*n),0,side*(gap+16*n+10),0,ink,thick)
			else:line(side*gap,0,side*extent,0,ink,thick)
			if i!=0:
				line(side*extent,0,side*extent,sign(i)*6,ink,thick)
				tx(side*(extent+9),0,"%d"%(i*5),15,ink,MONO,0 if side>0 else 2)
		draw_set_transform(Vector2.ZERO)
	cir(at,10.,ink,1.86)
	line(at.x-27,at.y,at.x-11,at.y,ink,2.)
	line(at.x+11,at.y,at.x+27,at.y,ink,2.)
	line(at.x,at.y-20,at.x,at.y-11,ink,2.)
	if ops.hit_pulse>0.:
		for i in range(4):
			var d=Vector2.RIGHT.rotated(.785+i*PI*.5)
			ln(at+d*15.,at+d*23.,ORANGE,2.49)
	h_sw=0

func ils():
	var arr=f.ils_d
	if f.ground or not (g.mission==2 or (f.gear_down and arr<10500. and arr>0. and absf(f.cross)<820.)):return
	var t=xy(800,322 if g.view!=1 else 277)
	var color0=Color("ffa9fa")
	h_sw=2
	for j in range(-2,3):
		if j==0:continue
		cir(t+Vector2(38*j,103),3.23,MILK,1.512)
		cir(t+Vector2(243,38*j),3.23,MILK,1.512)
	line(t.x-95,t.y+103,t.x+95,t.y+103,MILK,1.14)
	line(t.x+243,t.y-95,t.x+243,t.y+95,MILK,1.14)
	diamond(t.x+f.localizer*72,t.y+103,8.77,color0,2.5)
	diamond(t.x+243,t.y-f.glideslope*72,8.77,color0,2.5)
	tx(t.x-107,t.y+103,"LOC",17,color0,MONO,2)
	tx(t.x+243,t.y-116,"G/S",17,color0,MONO,1)
	tx(t.x,t.y+137,("RWY 36" if f.land_north else "RWY 18")+"   "+distance(maxf(0.,arr)),16,MILK,MONO,1)
	h_sw=0
func offscreen(p:Vector3,ink:Color,label:String):
	var rel:Vector3=g.cam.basis.inverse()*(p-g.cam.position)
	var v=Vector2(rel.x,-rel.y)
	if rel.z>.0:v.y+=rel.z*.74
	if v.length_squared()<.01:v=Vector2.DOWN
	var q=v.normalized()
	var at=CENTER+q*Vector2(482,237)
	var angle=q.angle()+PI*.5
	var s=1. if q.x>0 else -1.
	h_sw=2
	route([at+xy(-10,12).rotated(angle),at,at+xy(10,12).rotated(angle)],ink,3.4)
	var point=at-q*33.
	tx(point.x,point.y,label,16,ink,MONO,1)
	h_sw=0

func target_layer():
	if g.view not in [0,1,2]:return
	var occupied=[]
	var order=ops.tracks.duplicate()
	if not ops.target.is_empty():
		order.erase(ops.target)
		order.push_front(ops.target)
	for o in order:
		if not o.active or not o.valid:continue
		var focus=ops.selected==o.i
		if not focus and o.ground!=(ops.weapon==2):continue
		if g.course!=null and g.course.phase not in [2,3]:continue
		if g.mission==0 and not g.launch_hint and not ops.ever_fired and f.control!="TRK":continue
		var bnd=Rect2(123,107,1354,516 if g.view!=1 else 372)
		if g.cam.is_position_behind(o.p) or not bnd.has_point(projection(o.p)):
			if focus:offscreen(o.p,ORANGE,o.id)
			continue
		var p=projection(o.p)
		var color1=(CYAN if ops.lock_ok else ORANGE) if focus else (ICE if o.flying else CORAL)
		var w=clampf(28513./maxf(1.,o.distance),24.,56.) if focus else 11.
		var h=w*.883
		var blocked=false
		for reserved in occupied:
			if reserved.has_point(p):blocked=true
		h_sw=2
		if not blocked or focus:
			if focus:
				bracket(p.x,p.y,w,color1,2.541,.55)
				if ops.lock_ok:
					if o.ground:diamond(p.x,p.y,13.,color1,1.741)
					else:cir(p,16.,color1,1.651)
				elif ops.dwell>.0:cir(p,18.,color1,2.673,-PI*.5,-PI*.5+TAU*ops.dwell)
				var state="LOCK" if ops.lock_ok else ("STBY" if not ops.lock_arm else "RANGE" if o.distance>ops.LIMITS[ops.weapon] else ("TRACK" if ops.in_cone else "TURN"))
				var avg=1 if p.x<1126 else -1
				var a0=0 if avg>0 else 2
				var tx0=p.x+avg*(w+13)
				tx(tx0,p.y-10,o.id+"  "+state,18,color1,MONO,a0)
				tx(tx0,p.y+12,distance(o.distance),17,MILK,MONO,a0)
				occupied.append(Rect2(p.x-57 if avg>0 else p.x-213,p.y-41,263,82))
			else:
				if o.ground:diamond(p.x,p.y,w,color1,1.94)
				else:bracket(p.x,p.y,w,color1,2.036,.642)
				if o.flying:tx(p.x,p.y+23,"INB",15,ICE,MONO,1)
				else:tx(p.x,p.y+23,o.id,15,color1,MONO,1)
				occupied.append(Rect2(p.x-32,p.y-19,64,53))
		h_sw=0
	if g.course!=null and g.course.phase==4:
		var waypoint=g.course.GATES[g.course.gate]
		var range0=f.pos.distance_to(waypoint)
		var label="RTB 0%d"%(g.course.gate+1)
		if g.cam.is_position_behind(waypoint) or not Rect2(141,126,1318,396).has_point(projection(waypoint)):
			offscreen(waypoint,ORANGE,label)
		else:
			var place=projection(waypoint)
			h_sw=2
			diamond(place.x,place.y,15.,ORANGE,2.4)
			tx(place.x,place.y+35,label+"  "+distance(range0),17,ORANGE,MONO,1)
			h_sw=0
	if (g.mission==0 or f.control=="NAV") and not g.launch_hint:
		var here=ops.TOWNS[ops.wp]
		var ab=f.pos.distance_to(here)
		if not g.cam.is_position_behind(here):
			var p=projection(here)
			if Rect2(120,119,1360,406).has_point(p) and ab>160:
				h_sw=2
				diamond(p.x,p.y,12,ORANGE,1.97)
				tx(p.x,p.y+30,"WP %02d"%(ops.wp+1),16,ORANGE,MONO,1)
				h_sw=0

func scope_left():
	var tag=add_hit("panel1",Rect2(31,571,270,298))
	var at=Vector2(164,728)
	var r=105.
	draw_circle(at,r+11.,ac(INK,.668))
	radar(at,r,true)
	cir(at,r+9.,ac(CYAN,.97 if tag else .397),1.95)
	draw_texture_rect(fade_gradient,Rect2(0,900,1600,-98),false,ac(MILK,.786))
	var on=ops.radar_on
	rect(42,571,244,34,GLASS2)
	tx(55,588,"RDR  "+(ops.MODES[ops.radar_mode] if on else "OFF"),17,CYAN if on else ORANGE,MONO)
	tx(272,588,"%d KM   - / +"%int(ops.range_m*.001),16,MILK,MONO,2)
	tx(164,869,"[ F ]   계기 확대",16,CYAN if tag else MILK,BOLD,1,2)

func stores_right():
	var x=1281
	var w=290
	var phase=""
	var c=CYAN
	var a=ops.weapon
	var lock=ops.lock_ok
	var remaining=g.jet.count_type(a)
	if ops.queued>=.0:phase="무장창 개방"
	elif ops.ammo_cd[a]>0.:phase="훈련 보급   %.1f s"%ops.ammo_cd[a]
	elif not remaining:phase="미탑재"
	elif ops.cooldown>.01:phase="재발사 대기"
	elif f.ground or f.agl<18.:phase="지상 안전장치"
	elif not ops.radar_on:phase="레이더 대기   R"
	elif lock:phase="잠금   /   SPACE"
	elif ops.target.is_empty():phase="표적 탐색"
	elif not ops.lock_arm:phase="잠금 해제    L"
	elif not ops.in_cone:phase="선회 보조    K"
	elif ops.target.distance>ops.LIMITS[a]:phase="거리 초과"
	else:phase="표적 추적"
	if not lock:c=ORANGE if not remaining or not ops.lock_arm or not ops.radar_on else MILK
	rect(x,604,w,261,GLASS2)
	tx(x+18,628,"SMS",19,GRAY,MONO)
	tx(x+w-17,627,phase,17,c,BOLD,2)
	bar(x,649,w,3.,ops.dwell,CYAN,ac(MILK,.242))
	for i in 3:
		var y=658+i*40
		var m=i==a
		var active=add_hit("arm"+str(i),Rect2(x,y,w,39))
		if m or active:rect(x,y,w,39,ac(CYAN,.218 if m else .105))
		if m:rect(x,y,4.,39,CYAN)
		var col=CYAN if m else MILK
		if not g.jet.count_type(i):col=GRAY
		tx(x+23,y+19,str(i+1),17,GRAY,MONO)
		tx(x+59,y+19,ops.LABELS[i],20,col,MONO)
		var count="%02d"%g.jet.count_type(i) if not ops.ammo_cd[i] else "%.1fs"%ops.ammo_cd[i]
		tx(x+w-16,y+19,count,19,col,MONO,2)
	line(x+14,785,x+w-14,785,ac(GRAY,.402))
	tx(x+16,809,"GUN",17,GRAY,MONO)
	tx(x+16,843,"FLR",17,GRAY,MONO)
	bar(x+67,806,137,5,1.-f.gun_heat,CYAN if f.gun_heat<.662 else ORANGE,STEEL)
	bar(x+67,840,137,5,1.-ops.flare_cd/1.71,CYAN,STEEL)
	tx(x+w-16,809,"%03d"%ops.gun_rounds,18,MILK,MONO,2)
	tx(x+w-16,843,"X  %02d"%ops.flare_count,18,MILK,MONO,2)

func engine_strip():
	var x=480.
	var y=850.
	rect(x-19,y-24,678,47,GLASS2)
	var mode="A/B" if f.afterburner else ("S/C" if f.dry_cruise else "THR")
	var color0=ORANGE if f.afterburner else CYAN if f.dry_cruise else MILK
	tx(x,y,mode,18,color0,MONO)
	bar(x+46,y-3.1,68,7.,f.thrust,color0)
	tx(x+169,y,"%d%%"%roundi(f.gas*100),17,MILK,MONO,2)
	line(x+188,y-10,x+188,y+10,ac(GRAY,.561))
	tx(x+207,y,"FUEL",17,GRAY,MONO)
	tx(x+336,y,"%d%%"%int(f.fuel*100./f.tank),18,CYAN if f.fuel>560. else CORAL,MONO,2)
	line(x+355,y-10,x+355,y+10,ac(GRAY,.561))
	tx(x+374,y,"HP",17,GRAY,MONO)
	tx(x+466,y,"%d%%"%ceil(f.integrity),18,CYAN if f.integrity>67. else CORAL,MONO,2)
	line(x+485,y-10,x+485,y+10,ac(GRAY,.561))
	tx(x+506,y,"GEAR",17,GRAY,MONO)
	var gear0="DN" if f.gear>.994 else ("UP" if f.gear<.007 and f.bay<.001 else "...")
	tx(x+632,y,gear0,18,LIME if f.gear>.994 else MILK,MONO,2)
func observe():
	lens=ops.target
	stream_target=not lens.is_empty()
	if not stream_target:return
	var pt:Vector3=lens.p
	var direction=(pt-f.pos).normalized()
	var span=108. if lens.ground else 84.
	var aim=pt
	if lens.ground:
		span=137.
		aim=pt+Vector3.UP*1.47
	var offset:Vector3=pt-direction*minf(lens.distance*.853,span)
	if lens.ground:
		offset.y=maxf(offset.y,pt.y+31.)
	optics.position=offset
	optics.fov=28.46
	optics.look_at(aim,Vector3.UP if absf(direction.y)<.984 else Vector3.FORWARD)
	scope.render_target_update_mode=SubViewport.UPDATE_ONCE

func optical_feed(p:Rect2):
	var center=p.get_center()
	rect(p.position.x,p.position.y,p.size.x,p.size.y,INK)
	if not stream_target or lens.is_empty():
		grid(p.position.x,p.position.y,p.size.x,p.size.y,p.size.x/10.,ac(ICE,.164))
		tx(center.x,center.y-24,"NO TRACK",24,ORANGE,MONO,1)
		tx(center.x,center.y+25,"TAB 표적 선택    R 레이더",17,GRAY,BOLD,1)
		return
	draw_texture_rect(maps[5],p,false)
	var ink=CYAN if ops.lock_ok else ORANGE
	var xi=p.position.x
	var yi=p.position.y
	rect(xi,yi,p.size.x,57,GLASS)
	rect(xi,p.end.y-82,p.size.x,82,GLASS)
	tx(xi+19,yi+28,"VID    /    "+lens.id,19,CYAN,MONO)
	tx(p.end.x-19,yi+28,lens.type,18,MILK,BOLD,2)
	h_sw=2
	bracket(center.x,center.y,146.,MILK,1.611,.161)
	for v in [Vector2.LEFT,Vector2.UP,Vector2.RIGHT,Vector2.DOWN]:
		ln(center+v*9.,center+v*31.,ink,1.817)
	cir(center,3.,MILK,1.)
	tx(xi+25,yi+87,"TRK   "+lead(rad_to_deg(f.bearing(lens.p))),18,MILK,MONO)
	tx(p.end.x-25,yi+87,"LOCK" if ops.lock_ok else "TRACK",18,ink,MONO,2)
	h_sw=0
	tx(xi+19,p.end.y-55,"RNG  "+distance(lens.distance),18,MILK,MONO)
	tx(p.end.x-19,p.end.y-55,"ALT  %d M"%roundi(lens.p.y),18,MILK,MONO,2)
	var closure=(f.velocity-lens.vel).dot((lens.p-f.pos).normalized())
	tx(xi+19,p.end.y-26,"CLOS  %+d M/S"%int(closure),17,GRAY,MONO)
	tx(p.end.x-19,p.end.y-26,"훈련 표적 카메라",16,GRAY,REG,2)
func projected_display(index:int):
	var screen=g.jet.screens[index]
	var points=PackedVector2Array()
	for v in glass_corners[index]:
		var p=screen.global_transform*v
		if g.cam.is_position_behind(p):return PackedVector2Array()
		points.append(g.cam.unproject_position(p))
	if points.size()<3:return points
	return Geometry2D.convex_hull(points)

func glass_input():
	glass_active=-1
	if g.fly_mouse or g.dragging:return
	for i in glass_corners.size():
		var pts=projected_display(i)
		if pts.size()<4:continue
		areas.append(["panel"+str(i),pts])
		if Geometry2D.is_point_in_polygon(cursor,pts):
			glass_active=i
			draw_polyline(pts,ac(CYAN,.91),2.436,true)

func enlarged_controls(p:Rect2,panel:int):
	if panel==0:
		var inner=p.grow(-p.size.x*5./480.)
		for index in ops.TOWNS.size():
			var a=chart_at(ops.TOWNS[index],inner)
			if add_hit("wp"+str(index),Rect2(a-xy(13,13),xy(26,26))):cir(a,14.,CYAN,1.74)
		return
	if panel!=1:return
	var radius=170.*p.size.x/480.
	var center=p.position+xy(240,226)*(p.size.x/480.)
	if not ops.radar_on:
		if add_hit("radar_power",Rect2(center-xy(176,28),xy(352,56))):
			rect(center.x-176,center.y-28,352,56,CYAN,1.73)
		return
	var near0=22.
	var hover_target=-1
	var hover_point=Vector2.ZERO
	for o in ops.tracks:
		if not ops.selectable(o):continue
		var offset:Vector3=(o.p if ops.selected==o.i else o.echo)-f.pos
		var v=Vector2(offset.x,offset.z).rotated(-f.yaw)*radius/ops.range_m
		if v.length()>radius:continue
		var pos0=center+v
		var tag="pick"+str(o.i)
		areas.append([tag,Rect2(pos0-xy(14.,14.),xy(28.,28.))])
		var d=pos0.distance_to(cursor)
		if d<near0 and d<16.:
			near0=d
			hover_target=o.i
			hover_point=pos0
	if hover_target>=0:
		areas.append(["pick"+str(hover_target),Rect2(hover_point-xy(14.,14.),xy(28.,28.))])
		cir(hover_point,17.5,CYAN,1.87)
		var target=ops.tracks[hover_target]
		var x=clampf(hover_point.x-90.,p.position.x+9.,p.end.x-193.)
		var y=hover_point.y+24.
		rect(x,y,184,36,GLASS)
		tx(x+11,y+18,target.id+"  "+distance(target.distance),18,CYAN,MONO)
	
func focus_mfd():
	var panel=g.pop
	if panel<0:return
	var x=35.
	var y=247.
	var w=552.
	var p=Rect2(x+7,y+7,w-14,w-14)
	rect(x,y,w,w,INK)
	rect(x,y,w,w,ac(ICE,.68),1.)
	if panel==5:optical_feed(p)
	else:draw_texture_rect(maps[panel],p,false)
	add_hit("panel"+str(panel),p)
	enlarged_controls(p,panel)
	for j in 6:
		var ww=(w-20.)/6.
		var hot=add_hit("panel"+str(j),Rect2(x+j*(ww+4),y+w+6,ww,50))
		var col=CYAN if j==panel else (STEEL if hot else GLASS)
		rect(x+j*(ww+4),y+w+6,ww,50,col)
		tx(x+j*(ww+4)+ww/2.,y+w+21,PANEL_CODE[j],17,INK if j==panel else MILK,MONO,1)
		tx(x+j*(ww+4)+ww/2.,y+w+41,PANEL_NAMES[j],13,INK2 if j==panel else GRAY,REG,1)
	var prompt="다기능 시현기   /   F 전환    ESC 닫기"
	if panel==1:prompt="표적 클릭으로 선택    휠로 거리 조절    ESC 닫기" if ops.radar_on else "RADAR STBY를 클릭하거나 R로 탐색 재개"
	elif panel==0:prompt="경유지 클릭으로 지정    J 항로 비행    ESC 닫기"
	tx(x,y-21,prompt,17,MILK,BOLD,0,2)

func message(x:float,y:float,s:String,c:Color,pts:=18,fill:=GLASS):
	var w=sz(s,pts,BOLD)+54.
	rect(x-w*.5,y-22,w,44,fill)
	rect(x-w*.5,y-22,4.,44,c)
	tx(x,y-1,s,pts,c,BOLD,1)
func alerts():
	if g.fx.player_flash>.0:rect(0,0,1600,900,ac(CORAL,.31*g.fx.player_flash))
	if ops.threat_index>=0:
		var danger=ops.incoming_time
		var ink=CORAL if int(ops.t*6)%2 else Color("ffd5b1")
		var text0="미사일 접근   %.1f s    /    "%maxf(0.,danger)
		text0+=("X  플레어" if ops.flare_count>0 else "급선회") if danger<5.17 else "회피 준비"
		message(800,131,text0,ink,21,Color("621925"))
		if not ops.threat.is_empty() and not g.watching:
			var a=f.nav_angle(ops.threat.p)
			var origin=Vector2(800,456)
			var edge=origin+Vector2.UP.rotated(a)*Vector2(285,194)
			arrow(edge,a+PI,13.,CORAL)
			cir(edge,19.,ink,1.6)
	elif f.warning!="":message(800,130,f.warning,ORANGE,20)
	elif f.parking and g.intro<.001 and g.mission==1:message(800,130,"주차 브레이크   /   W 또는 SHIFT로 출발",ORANGE)
	elif f.brake>.355 and not f.parking:message(800,130,"브레이크 작동",ORANGE)
	var lower=767. if g.view!=1 else 719.
	if g.watching:lower=760.
	if g.pop>=0:lower=167.
	if g.flash_time>0. and (ops.threat_index<0 or not g.flash.begins_with("미사일 접근")):
		message(982 if g.pop>=0 else 800,lower,g.flash,CYAN)
	elif g.course!=null and not g.watching and g.pop<0:
		var guide0=g.course.hint
		if not f.ready and f.spool>0.:guide0="시동 중  ·  %d %%     /     RPM  %d %%"%[roundi(f.spool*100.),roundi(f.rpm*100.)]
		if g.course.phase<=1 or g.course.phase>=4 or (g.course.phase==3 and ops.target.is_empty()) or g.elapsed-g.course.prior<11.2:
			message(800,lower,guide0,MILK,17)
	elif g.intro>0. and not g.watching and g.pop<0:
		var tip=INSTRUCTION[g.mission]
		if g.mission==4:tip=tip.replace("유도폭탄",ops.LABELS[2]).replace("투하","발사" if g.jet.cruise_load else "투하")
		if g.metric:tip=tip.replace("140 KT","260 km/h")
		message(800,lower,tip,MILK,18)
	if g.fly_mouse and not g.dragging and g.overlay=="":
		var at=get_local_mouse_position()
		h_sw=1
		ln(CENTER,at,ac(ICE,.71),1.)
		cir(at,9.,CYAN,1.813)
		cir(CENTER,25.,ac(MILK,.58),1.)
		h_sw=0

func follow_screen():
	var shot=g.watch_shot
	var kind=ops.weapon if shot.is_empty() else shot.type
	var label="탄체 추적"
	if shot.is_empty():
		if g.sukhoi:
			label="날개 뿌리 발사대" if kind==0 else ("후방 무장창" if ops.slot.get("bay",0)==1 else "전방 무장창")
		else:
			label=["측면 발사대","주 무장창","폭탄 분리"][kind]
	if not shot.is_empty() and shot.cruise and shot.t<.86:label="기체 분리" if shot.t<.18 else "날개 전개"
	var value=""
	var hit=g.watch_hold>0.
	var amt=.0
	if hit:
		label="착탄 지점"
		if not shot.target.is_empty() and not shot.target.active:label="표적 명중"
		amt=1.
	elif not shot.is_empty():
		amt=clampf(shot.t/shot.duration,.0,1.)
		value="T – %.1f S"%maxf(0.,shot.duration-shot.t)
	rect(0,0,1600,72,ac(INK,.934))
	rect(0,812,1600,88,ac(INK,.934))
	logo(51,35,.68)
	tx(85,35,"WEAPON CAM",23,CYAN,NUM)
	line(233,22,233,51,STEEL,1.7)
	tx(257,35,ops.LABELS[kind],20,MILK,MONO)
	tx(800,35,label,19,MILK,BOLD,1)
	tx(1557,36,clock_str(g.elapsed),19,GRAY,MONO,2)
	bar(0,811,1600,3,amt,CYAN,STEEL)
	tx(40,854,"ESC   기체로 복귀       C   자동 추적 끄기",18,MILK,BOLD)
	tx(800,854,value,20,CYAN,MONO,1)
	tx(1557,854,"%d %s      %d %s"%[int(speed_val()),speed_units(),int(alt_val()),alt_units()],18,GRAY,MONO,2)
	alerts()

func flightscreen():
	if not g.hud_on or g.downed or g.page=="result" or g.overlay!="":return
	if g.watching:
		follow_screen()
		return
	ribbons()
	if g.view in [0,1,2] and not (g.view==1 and g.quick_view):
		bearing_scale()
		attitude()
		ils()
		target_layer()
		var pit=g.view==1
		if g.pop<0:tape(499 if pit else 359,302 if pit else 324,true,not pit)
		tape(1101 if pit else 1241,302 if pit else 324,false,not pit)
	if g.view!=1:
		if g.pop<0:
			scope_left()
			engine_strip()
		stores_right()
	else:
		var short_text="%s   × %d     "%[ops.LABELS[ops.weapon],g.jet.count_type(ops.weapon)]
		short_text+=("LOCK" if ops.lock_ok else "RDR" if ops.radar_on else "STBY")
		tx(1564,857,short_text,19,CYAN if ops.lock_ok else MILK,MONO,2,3)
		if g.pop<0:
			glass_input()
			var help="F   계기 펼치기        .   계기판 보기"
			if g.quick_view:help="계기 클릭으로 확대      .   전방 보기"
			if glass_active>=0:help=PANEL_CODE[glass_active]+"   "+PANEL_NAMES[glass_active]+"   /   클릭으로 확대"
			tx(37,857,help,17,CYAN if glass_active>=0 else MILK,BOLD,0,3)
	focus_mfd()
	alerts()

func block(x,y,w,h):
	rect(x+13,y+16,w,h,ac(Color.BLACK,.27))
	rect(x,y,w,h,Color(.017,.052,.088,.981))
	rect(x,y,w,h,ac(ICE,.311),1.)
	rect(x,y,69,4,CYAN)
func heading(x,y,ko,code0):
	tx(x,y,ko,34,MILK,BOLD)
	tx(x+sz(ko,34,BOLD)+26,y+3,code0,18,CYAN,MONO)
func divider(x,y,w):
	line(x,y,x+w,y,ac(GRAY,.226),1.1)
func metr(x,y,w,label,val,c=MILK):
	tx(x,y,label,18,GRAY,REG)
	tx(x+w,y,val,19,c,MONO,2)
func results():
	areas.clear()
	actions0.clear()
	draw_texture_rect(text_gradient,Rect2(0,0,1327,900),false)
	rect(0,0,1600,900,ac(INK,.28))
	top_logo()
	var win=g.result_success
	var accent=CYAN if win else CORAL
	tx(69,147,g.SORTIE_EN[g.mission]+"    /    "+g.SORTIES[g.mission],20,GRAY,BOLD)
	tx(67,224,"임무 성공" if win else "비행 종료",60,accent,BOLD)
	tx(72,290,g.end_reason,22,MILK,REG)
	tx(79,364,"비행 기록",21,MILK,BOLD)
	tx(626,364,clock_str(g.elapsed),20,accent,MONO,2)
	divider(74,392,554)
	var table=[["최고 속도","M %.2f"%f.top_speed],["최대 하중","%.1f G"%f.peak_g],["이동 거리","%.1f km"%(f.distance*.001)],["잔여 연료","%d kg"%int(f.fuel)],["공중 격추","%02d"%ops.air_score],["지상 명중","%02d"%ops.ground_score],["미사일 회피","%02d"%ops.evades],["무장 발사","%02d"%ops.ever_fired]]
	if g.mission in [1,2]:
		table[4]=["착륙 속도",touchdown_value()] if g.mission==2 else ["고도","%d m"%f.asl]
		table[5]=["접지 강하율","%.1f m/s"%f.touchdown_rate] if g.mission==2 else ["상승률","%.1f m/s"%f.v_speed]
		table[6]=["중심선 편차","%.1f m"%f.touchdown_deviation] if g.mission==2 else ["속도","%d %s"%[speed_val(),speed_units()]]
		table[7]=["기체 상태","%.0f%%"%f.integrity]
	for j in range(8):
		var row=table[j]
		metr(77+292*(j%2),432+45*(j/2),250,row[0],row[1])
	divider(74,610,554)
	tx(75,661,"획득 점수",19,MILK,BOLD)
	tx(307,660,"%05d"%ops.score,49,accent,NUM,2)
	tx(502,660,"최고 기록",16,GRAY,REG,2)
	tx(620,660,"%05d"%g.medal.get(g.mission,0),26,GRAY,MONO,2)
	if win:
		btn("free",73,731,558,58,"자유 비행 계속하기",true,true,21)
		btn("again",73,801,269,50,"다시 비행",false,true)
		btn("home",356,801,275,50,"메인 메뉴",false,true)
	else:
		btn("again",73,731,558,58,"다시 비행    ENTER",true,true,21)
		btn("guide",73,801,269,50,"조작 안내",false,true)
		btn("home",356,801,275,50,"메인 메뉴",false,true)

func pause_menu():
	block(536,110,528,680)
	heading(583,174,"일시 정지","PAUSED")
	divider(582,217,435)
	tx(582,252,g.SORTIES[g.mission],19,MILK,BOLD)
	tx(1016,252,clock_str(g.elapsed),19,GRAY,MONO,2)
	var commands=PAUSE_ITEMS
	for i in commands.size():
		var label=commands[i]
		btn(label[0],582,295+i*69,436,57,label[1],i==0,true,19)
	tx(800,744,"방향키로 이동     ENTER 선택     ESC 돌아가기",16,GRAY,REG,1)
func exit_menu():
	block(527,294,546,296)
	heading(577,359,"비행 종료","QUIT")
	tx(577,426,"시뮬레이터를 종료하시겠습니까?",20,MILK,REG)
	btn("back",577,487,216,53,"취소   ESC",true,true)
	btn("exit",806,487,216,53,"종료",false,true)

func guide():
	block(92,44,1416,812)
	heading(145,110,"조작 안내","FLIGHT MANUAL")
	btn("back",1292,85,163,48,"닫기   ESC",false,true)
	divider(145,158,1310)
	var tables=[
	["01","비행 조작",[
	["↑  /  ↓","기수 내리기 · 들기"],["←  /  →","좌우 롤 및 선회"],["A  D","방향타 · 지상 조향"],
	["W  S","추력 증가 · 감소"],["SHIFT","애프터버너  ·  누르고 유지"],["Z","슈퍼크루즈 전환"],["G","착륙장치 전개 · 수납"],
	["B","공중 감속 · 지상 제동"],["Q","마우스로 조종"],["O","자세 안정 보조 전환"],["P","고도 · 방위 유지"],["J","항로 비행 · 착륙 보조"],["K","표적 추적 선회"]]],
	["02","센서와 무장",[
	["R  /  ,","레이더 전원 · 탐색 모드"],["−  /  +","탐색 거리 조절"],["TAB","다음 표적 선택"],["L","자동 잠금 전환"],["1",ops.LABELS[0]+"   "+ops.TYPES[0]],["2",ops.LABELS[1]+"   "+ops.TYPES[1]],["3",ops.LABELS[2]+"   "+ops.TYPES[2]],
	["SPACE","발사 · 투하  /  좌클릭"],["CTRL",g.jet.gun_name+"   기관포 연사"],["X","플레어 방출"],["C","발사 추적 카메라 전환"],["M","전술 지도 · 경유지 지정"],["N","다음 경유지"]]],
	["03","시점과 환경",[
	["V","시점 순환"],["F1  F2","조종석 · 추적 시점"],["F3  F4","무장창 · 관측 시점"],["RMB","우클릭 드래그 · 휠 확대"],[".","조종석 계기판 내려다보기"],["F  F5  E","계기 전환 · 경보 · 표적 관측"],["U","비행 정보 표시 전환"],["I","속도 · 고도 단위 전환"],["T  Y","시간대 · 날씨 변경"],["F8","소리 켜기 · 끄기"],["F10  F11","화질 · 전체 화면"],["BACKSPACE","비행 다시 시작"],["ESC","추적 종료 · 일시 정지"]]]
	]
	for j in 3:
		var h=tables[j]
		var x=145+j*452
		tx(x,198,h[0],18,CYAN,MONO)
		tx(x+54,197,h[1],22,MILK,BOLD)
		for n in h[2].size():
			var y=252+38*n
			var row=h[2][n]
			var face=REG if n<2 and not j or n==1 and j==1 else MONO
			rect(x,y-14,118,29,ac(ICE,.092))
			tx(x+59,y,row[0],16,CYAN,face,1)
			tx(x+138,y,row[1],17,MILK,REG)
	divider(145,751,1310)
	tx(145,790,"비행 팁",17,CYAN,BOLD)
	tx(248,790,"자동 조종 중에는 방향키로 수동 조종을 재개합니다. 접근 경보가 울리면 X 키를 누르거나 급선회하세요.",17,MILK,REG)
	tx(248,820,"메뉴와 기체 점검에서 Q · E로 기체를 바꿉니다. Su-57은 R로 공대지 무장을 바꾸고, 자유 비행에서는 F7로 편대를 전환합니다.",16,GRAY,REG)

func tactical():
	block(170,48,1260,803)
	heading(226,109,"전술 지도","HAEON   /   65.5 KM")
	btn("back",1222,83,150,46,"닫기   M",false,true)
	var area=Rect2(224,157,652,652)
	draw_map(area,true)
	rect(224,157,652,652,ac(ICE,.821),1.18)
	rect(224,157,652,43,GLASS2)
	tx(246,178,"N  ↑     HDG "+lead(f.heading),17,CYAN,MONO)
	tx(854,178,"RDR   %d KM"%(ops.range_m*.001) if ops.radar_on else "STBY",17,ICE,MONO,2)
	tx(920,176,"항법 경유지",21,MILK,BOLD)
	tx(1373,176,"BRG     /    DIST",16,GRAY,MONO,2)
	for i in ops.TOWNS.size():
		var place=ops.TOWNS[i]
		var pos=chart_at(place,area)
		var y=213+i*60
		var id="wp"+str(i)
		var active=add_hit(id,Rect2(917,y,460,52),true)
		add_hit(id,Rect2(pos.x-16,pos.y-16,32,32))
		var current=i==ops.wp
		var c=ORANGE if current else (CYAN if active else MILK)
		rect(917,y,460,52,ac(c,.149 if current else .093 if active else .042))
		if active:rect(917,y,460,52,CYAN,1.)
		tx(938,y+26,"%02d"%(i+1),17,c,MONO)
		tx(997,y+25,ops.NAMES[i],18,c,BOLD)
		tx(1247,y+26,lead(rad_to_deg(f.bearing(place))),18,c,MONO,2)
		tx(1358,y+26,distance(f.pos.distance_to(place)),17,c,MONO,2)
	divider(919,598,454)
	if g.course!=null and g.course.phase>=4:
		tx(921,635,"분홍색 경로를 따라 활주로 36으로 귀환하세요.",17,MILK,REG)
	else:tx(921,635,"숫자나 지명을 선택해 경유지를 바꾸세요.",17,MILK,REG)
	tx(921,671,"비행 중 N으로 전환하고 J로 항로를 따라갑니다.",17,MILK,REG)
	tx(921,707,"통합 출격에서 J는 단계별 비행을 보조합니다." if g.mission==6 else "착륙 훈련에서 J는 착륙 보조를 실행합니다.",16,GRAY,REG)
	jet_symbol(xy(932,777),0,10.,CYAN)
	tx(956,777,"내 기체",16,MILK,REG)
	diamond(1072,777,8.,ORANGE)
	tx(1093,777,"경유지",16,MILK,REG)
	arrow(xy(1210,777),0.,9.,CORAL)
	rect(1225,771,11,11,CORAL,2.)
	tx(1248,777,"공중 · 지상 표적",16,MILK,REG)

func toggle(x,y,text0,val,key,hotkey):
	var hot=add_hit(key,Rect2(x,y,482,62),true)
	rect(x,y,482,62,ac(CYAN,.109 if hot else .035))
	if hot:rect(x,y,482,62,CYAN,1.458)
	tx(x+22,y+31,text0,18,MILK,BOLD)
	if hotkey!="":keycap(x+188,y+31,hotkey,39,GRAY)
	tx(x+431,y+31,val,18,CYAN,BOLD,2)
	route([xy(x+449,y+24),xy(x+456,y+31),xy(x+449,y+38)],CYAN,1.55)
func opt(val):return "켜짐" if val else "꺼짐"
func settings():
	block(229,91,1142,718)
	heading(285,162,"환경 설정","PREFERENCES")
	btn("back",1140,136,174,49,"돌아가기   ESC",false,true)
	divider(286,209,1029)
	tx(286,247,"화면 및 환경",19,GRAY,BOLD)
	tx(831,247,"조종 및 소리",19,GRAY,BOLD)
	var options=[
		["그래픽 품질",g.GFX[g.quality],"quality","F10"],["전체 화면",opt(g.fullscreen),"fullscreen","F11"],
		["시간대",g.LIGHT[g.time_index],"day","T"],["날씨",g.SKY[g.weather_index],"weather","Y"],
		["속도 · 고도 단위","km/h   ·   m" if g.metric else "KIAS   ·   ft","units","I"],
		["자세 안정 보조",opt(g.assisted),"assist","O"],["상하 조작 반전",opt(g.pitch_flip),"flip",""],
		["발사 추적 카메라",opt(g.auto_follow),"follow","C"],["효과음",opt(g.sfx.enabled),"mute","F8"]]
	for j in options.size():
		var row=options[j]
		toggle(286+(j/5)*546,280+(j%5)*77,row[0],row[1],row[2],row[3])
	tx(855,619,"전체 음량",18,MILK,BOLD)
	btn("quieter",968,596,47,46,"−",false,true,22)
	bar(1031,616,122,6.,g.sfx.volume,CYAN)
	tx(1229,618,"%d%%"%roundi(g.sfx.volume*100.),18,CYAN,MONO,2)
	btn("louder",1253,596,48,46,"+",false,true,22)
	divider(286,690,1029)
	tx(286,731,"그래픽 품질에 따라 그림자와 계단 현상 완화 수준이 바뀝니다.",17,GRAY,REG)
	tx(1314,731,"변경 사항 자동 저장",16,CYAN,REG,2)
func modal():
	h_sw=0
	rect(0,0,1600,900,ac(INK,.731 if g.page=="home" else .503))
	match g.overlay:
		"quit":exit_menu()
		"pause":pause_menu()
		"guide":guide()
		"map":tactical()
		"options":settings()

func atlas():
	if not g.hud_on:return
	var s=g.scout
	draw_texture_rect(fade_gradient,Rect2(0,0,1600,205),false,ac(MILK,.912))
	draw_texture_rect(fade_gradient,Rect2(0,900,1600,-214),false)
	top_logo()
	# Clock, weather and exit are live even during the orbit.
	for j in 2:
		var key=["day","weather"][j]
		var title=[g.LIGHT[g.time_index],g.SKY[g.weather_index]][j]
		var x=1081+j*151
		var hot=add_hit(key,Rect2(x,32,143,43))
		rect(x,32,143,43,GLASS)
		tx(x+14,53,title,17,CYAN if hot else MILK,BOLD)
		keycap(x+102,53,["T","Y"][j])
	btn("back",1383,32,163,43,"메뉴   ESC")
	tx(55,123,s.KEYS[s.index],35,MILK,BOLD,0,2)
	var left=82+sz(s.KEYS[s.index],35,BOLD)
	tx(left,126,s.IDS[s.index],21,CYAN,MONO,0,2)
	tx(1544,122,"HDG %03d     ALT %05d M     FOV %02d"%[int(s.bearing),roundi(g.cam.position.y),roundi(g.cam.fov)],17,MILK,MONO,2,2)
	btn("orbit",55,724,245,44,"자동 회전  "+("켜짐" if s.orbit else "꺼짐")+"   SPACE",s.orbit,false,17)
	tx(1545,748,"WASD   이동     Q / E   하강 · 상승     SHIFT   가속     드래그   회전     휠   확대     U   화면 표시",18,MILK,BOLD,2,2)
	for i in s.KEYS.size():
		var x=55+i*187.
		var on=add_hit("site"+str(i),Rect2(x,801,180,56))
		var chosen=i==s.index
		rect(x,801,180,56,CYAN if chosen else (STEEL if on else GLASS))
		if not chosen:rect(x,801,180,56,ac(CYAN,.778 if on else .266),1.29)
		tx(x+18,828,str(i),17,INK2 if chosen else CYAN,MONO)
		tx(x+106,828,s.KEYS[i],18,INK if chosen else MILK,BOLD,1)
