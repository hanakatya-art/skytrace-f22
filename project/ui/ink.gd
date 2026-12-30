extends Control
const REG=preload("res://ui/NotoKR-Regular.otf")
const BOLD=preload("res://ui/NotoKR-Bold.otf")
const SPEED=preload("res://ui/BarlowCondensed-ExtraBoldItalic.ttf")
const NUM=preload("res://ui/BarlowCondensed-SemiBold.ttf")
const MONO=preload("res://ui/IBMPlexMono-Medium.ttf")
const CHART=preload("res://terrain/chart.png")
const MILK=Color("f3f8fa")
const GRAY=Color("b0c7d4")
const CYAN=Color("65f3d4")
const ICE=Color("84d9fa")
const LIME=Color("b4ffad")
const ORANGE=Color("ffbf67")
const CORAL=Color("ff755d")
const INK=Color("05101b")
const INK2=Color("0b1d2c")
const STEEL=Color("214151")
const GLASS=Color(.018,.052,.084,.854)
const CENTER=Vector2(800,450)
var g
var f
var ops
var world
var h_sw:=0
var h_shade=Color(0.,.02,.038,.951)
func bind(game):
	g=game
	f=g.f
	ops=g.ops
	world=g.world
func ac(c:Color,a:float):return Color(c.r,c.g,c.b,a)
func sz(t,pts:int,font=REG):
	return font.get_string_size(str(t),HORIZONTAL_ALIGNMENT_LEFT,-1,pts).x
# x left and y optical centre, align = 0 left, 1 centre, 2 right
func tx(x:float,y:float,t,pts:int,c:Color=MILK,font=REG,align:=0,outline:=-1):
	var s=str(t)
	var width=sz(t,pts,font)
	var pos=Vector2(roundf(x-width*.5*align),roundf(y+(font.get_ascent(pts)-font.get_descent(pts))*.5))
	var out=h_sw if outline<0 else outline
	if out>0:draw_string_outline(font,pos,s,HORIZONTAL_ALIGNMENT_LEFT,-1,pts,out*2,h_shade)
	draw_string(font,pos,s,HORIZONTAL_ALIGNMENT_LEFT,-1,pts,c)
func rect(x:float,y:float,w:float,h:float,c:Color,b:=0.):
	if b<=0.:draw_rect(Rect2(x,y,w,h),c)
	else:draw_rect(Rect2(x,y,w,h),c,false,b,true)
func ln(a:Vector2,b:Vector2,c:Color=MILK,w:=1.):
	if h_sw>0:draw_line(a,b,h_shade,w+1.76,true)
	draw_line(a,b,c,w,true)
func line(x:float,y:float,x2:float,y2:float,c:Color,w:=1.):
	ln(Vector2(x,y),Vector2(x2,y2),c,w)
func route(pts,c:Color,w:=1.5):
	if h_sw>0:draw_polyline(PackedVector2Array(pts),h_shade,w+1.89,true)
	draw_polyline(PackedVector2Array(pts),c,w,true)
func shape(pts,c:Color):
	draw_colored_polygon(PackedVector2Array(pts),c)
func xy(x,y):
	return Vector2(float(x),float(y))
func cir(p:Vector2,r:float,c:Color,w:=1.4,a:float=.0,b:float=TAU):
	if h_sw>0:draw_arc(p,r,a,b,72,h_shade,w+1.64,true)
	draw_arc(p,r,a,b,72,c,w,true)
func disk(x,y,r,c:Color):
	draw_circle(Vector2(x,y),r,c,true,-1.,true)
func diamond(cx,cy,r,c:Color,b:=1.7):
	route([xy(cx,cy-r),xy(cx+r,cy),xy(cx,cy+r),xy(cx-r,cy),xy(cx,cy-r)],c,b)
func bracket(cx,cy,r,c:Color,b:=2.4,t:=.33):
	for s in [-1,1]:
		for k in [-1,1]:
			var q=Vector2(s*r,k*r)+Vector2(cx,cy)
			route([q-Vector2(s*t*r,0),q,q-Vector2(0,k*t*r)],c,b)
func arrow(at:Vector2,rot:float,r:float,c:Color):
	var pts=[]
	for p in [xy(0,-1.34),xy(.84,.716),xy(0,.35),xy(-.84,.716)]:
		pts.append(at+p.rotated(rot)*r)
	shape(pts,c)
func jet_symbol(at:Vector2,rot:float,r:float,c:Color):
	var ps=[]
	for v in [xy(0,-1.25),xy(.14,-.72),xy(.16,-.29),xy(.98,.194),xy(.98,.424),xy(.14,.23),xy(.1,.693),xy(.38,.88),xy(.36,1.1),xy(0,.96),xy(-.36,1.1),xy(-.38,.88),xy(-.1,.693),xy(-.14,.23),xy(-.98,.424),xy(-.98,.194),xy(-.16,-.29),xy(-.14,-.72)]:
		ps.append(at+v.rotated(rot)*r)
	shape(ps,c)
func lead(t:float):return "%03d"%(int(round(fposmod(t,360.)))%360)
func distance(d:float):return ("%.1f km"%(d*.001)) if d>=1000 else ("%d m"%int(d))
func speed_val():return f.ias*(3.6 if g.metric else f.KTS)
func touchdown_value()->String:return "%.0f km/h"%(f.touchdown_speed*1.852) if g.metric else "%.0f KT"%f.touchdown_speed
func speed_units():return "KM/H" if g.metric else "KIAS"
func alt_val():return f.asl if g.metric else f.asl*f.FT
func alt_units():return "M" if g.metric else "FT"
func clock_str(t:float):return "%02d:%02d"%[int(t/60),int(t)%60]
func grid(x,y,w,h,spacing,c):
	for i in range(1,int(w/spacing)+1):line(x+i*spacing,y,x+i*spacing,y+h,c)
	for j in range(1,int(h/spacing)+1):line(x,y+j*spacing,x+w,y+j*spacing,c)
func bar(x,y,w,h,t,c:Color,bed=Color("284858")):
	rect(x,y,w,h,bed)
	if t>0.:rect(x,y,w*clampf(t,0.,1.),h,c)
func chart_at(p:Vector3,b:Rect2)->Vector2:
	return b.position+(Vector2(.5,.5)+Vector2(p.x,p.z)/65536.)*b.size
func draw_map(b:Rect2,numbered:=false):
	draw_texture_rect(CHART,b,false,Color(.976,1.,1.,1.))
	grid(b.position.x,b.position.y,b.size.x,b.size.y,b.size.x/8.,ac(ICE,.185))
	var old=h_sw
	h_sw=2
	var own=chart_at(f.pos,b)
	var here=chart_at(ops.TOWNS[ops.wp],b)
	var r=ops.range_m/65536.*b.size.x
	for i in range(45):
		var a=i*TAU/45
		var a1=own+Vector2.RIGHT.rotated(a)*r
		var a2=own+Vector2.RIGHT.rotated(a+.089)*r
		if b.has_point(a1) and b.has_point(a2) and ops.radar_on:ln(a1,a2,ac(ICE,.594),1.)
	if g.course!=null and g.course.phase>=4:
		var gate0=own
		var pink=Color("f9a5ff")
		for j in range(g.course.gate,g.course.GATES.size()):
			var p1=chart_at(g.course.GATES[j],b)
			ln(gate0,p1,pink,2.)
			diamond(p1.x,p1.y,5.1,pink,1.7)
			gate0=p1
		ln(gate0,chart_at(ops.TOWNS[0],b),pink,2.)
	else:ln(own,here,ORANGE,1.54)
	for i in ops.TOWNS.size():
		var p=chart_at(ops.TOWNS[i],b)
		var c=ORANGE if i==ops.wp else MILK
		if i==0:
			line(p.x,p.y-11,p.x,p.y+11,MILK,5.)
			line(p.x,p.y-9,p.x,p.y+9,INK,1.)
		else:diamond(p.x,p.y,7.,c,1.14)
		if numbered:tx(p.x+11,p.y-7,"%02d"%(i+1),15,c,MONO)
	for o in ops.tracks:
		if not o.valid or not o.active:continue
		var p=chart_at(o.echo,b)
		if o.ground:rect(p.x-5,p.y-5,10,10,CORAL,2.)
		else:arrow(p,atan2(o.vel.x,-o.vel.z),7.,CORAL)
	for q in ops.threats:
		var p=chart_at(q.p,b)
		cir(p,5.,CORAL)
	cir(own,14.,ac(MILK,.416),1.2)
	jet_symbol(own,f.yaw,9.,CYAN)
	h_sw=old
func radar(at:Vector2,r:float,compact:=false):
	var tickcolor=Color(.276,.607,.632,.541)
	var ink=CYAN
	var label=13 if compact else 17
	disk(at.x,at.y,r,Color(.016,.092,.115,.981))
	for j in 4:cir(at,r*(j+1)/4.,tickcolor,1.28)
	for i in range(48):
		var a=i*TAU/48.
		var d=Vector2.RIGHT.rotated(a)
		ln(at+d*r*(.96 if i%3==0 else .979),at+d*r,tickcolor,1.)
		if i%6==0:ln(at,at+d*r,ac(tickcolor,.381),1.)
	var north=at+Vector2.UP.rotated(-f.yaw)*r
	disk(north.x,north.y,2.74,ORANGE)
	tx(north.x,north.y-9,"N",label,ORANGE,NUM,1)
	if ops.radar_on:
		if ops.radar_mode:
			var span=ops.LOBES[ops.radar_mode]
			for side in [-1.,1.]:
				ln(at,at+Vector2.UP.rotated(side*span)*r,ac(CYAN,.581),1.663)
			cir(at,r,ac(CYAN,.883),3.,-PI*.5-span,-PI*.5+span)
		for j in range(26):
			var a=ops.scan-j*.0189*ops.sweep_rate
			if ops.radar_mode and absf(a)>ops.LOBES[ops.radar_mode]:continue
			var p=at+Vector2.UP.rotated(a)*r
			var n=at+Vector2.UP.rotated(a-.0196*ops.sweep_rate)*r
			shape([at,p,n],ac(CYAN,.209*(1.-j/26.)))
		ln(at,at+Vector2.UP.rotated(ops.scan)*r,ac(CYAN,.821),1.624)
		var p0=f.pos
		for o in ops.tracks:
			if not o.active or not o.valid:continue
			var rel:Vector3=(o.p if ops.selected==o.i else o.echo)-f.pos
			var v=Vector2(rel.x,rel.z).rotated(-f.yaw)*r/ops.range_m
			if v.length()>r:continue
			var p=at+v
			var track=o.i==ops.selected
			var c=ORANGE if track else ac(CORAL,.82-.289*clampf((ops.t-o.seen)*.33,0.,1.))
			if o.ground:rect(p.x-4,p.y-4,8,8,c)
			else:arrow(p,atan2(o.vel.x,-o.vel.z)-f.yaw,5.786 if compact else 7.63,c)
			if track:bracket(p.x,p.y,10.612 if compact else 13.,c,1.531,.59)
			if not compact:tx(p.x+15,p.y-7,o.id,13,c,MONO)
		for q in ops.threats:
			if q.fooled:continue
			var v=Vector2(q.p.x-f.pos.x,q.p.z-f.pos.z).rotated(-f.yaw)*r/ops.range_m
			v=v.limit_length(r-3.)
			diamond(at.x+v.x,at.y+v.y,6.,CORAL,2.4)
		for q in ops.aircraft:
			var v=Vector2(q.position.x-f.pos.x,q.position.z-f.pos.z).rotated(-f.yaw)*r/ops.range_m
			if v.length()<r:cir(at+v,3.66 if compact else 5.,ICE,1.59)
	else:
		rect(at.x-r,at.y-14,2*r,29,INK2)
		tx(at.x,at.y,"RADAR STBY",label+2,ORANGE,MONO,1)
	jet_symbol(at,0.,6.35 if compact else 10.51,MILK)
