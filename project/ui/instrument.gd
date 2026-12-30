extends "res://ui/ink.gd"
const NAMES=["NAV  /  INS","RDR  /  SEARCH","PFD  /  ATT","SYS  /  ENG","RWR  /  TERR"]
const RUSSIAN=["НАВ  /  ИНС","РЛС  /  ОБЗОР","КПИ  /  КРЕН","СИС  /  ДВИГ","СПО  /  РЕЛЬЕФ"]
var channel=0
var active=false
func init(game,i:int):
	bind(game)
	channel=i
	size=Vector2(480,480)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
func _draw():
	if g==null:return
	bind(g)
	var ru=g.sukhoi
	rect(0,0,480,480,Color("041b20") if ru else Color("050f14"))
	if channel==0:
		draw_map(Rect2(5,5,470,470))
		rect(5,2,470,50,GLASS)
		rect(5,408,470,68,GLASS)
		tx(27,432,"WP %02d    %s"%[ops.wp+1,ops.NAMES[ops.wp]],20,ORANGE,BOLD)
		tx(451,430,distance(f.pos.distance_to(ops.TOWNS[ops.wp])),21,MILK,MONO,2)
		tx(27,460,"INS  %06d   %06d"%[int(f.pos.x+32768),int(32768.-f.pos.z)],17,CYAN,MONO)
		tx(451,459,"BRG "+lead(rad_to_deg(f.bearing(ops.TOWNS[ops.wp]))),18,ORANGE,MONO,2)
	elif channel==1:
		radar(xy(240,226),170)
		tx(24,66,"ДАЛ" if ru else "RNG",16,GRAY,MONO)
		tx(452,66,"KM",16,GRAY,MONO,2)
		tx(61,423,"ЦЕЛЬ" if ru else "TRK",18,GRAY,MONO)
		if not ops.target.is_empty():
			var o=ops.target
			tx(125,423,o.id,24,CYAN,MONO)
			tx(236,423,distance(o.distance),21,ORANGE,MONO)
			tx(418,423,"TGT",20,MILK,MONO,2)
		else:tx(121,423,"---",22,GRAY,MONO)
		tx(25,460,"A/A    A/G    "+(ops.MODES[ops.radar_mode] if ops.radar_on else "STBY"),18,CYAN,MONO)
		tx(451,460,("ЗАХВАТ" if ops.lock_ok else "ПОИСК") if ru else ("LOCK" if ops.lock_ok else "SCAN"),19,ORANGE,MONO,2)
	elif channel==2:
		draw_set_transform(xy(240,230),-f.roll)
		var h=clampf(f.pitch*273,-211.,211.)
		rect(-516,-600+h,1032,600,Color("225779"))
		rect(-516,h,1032,600,Color("754f3e"))
		for j in range(-9,10):
			var y=h-j*.17453*273.
			if abs(y)>237.:continue
			var d=125 if not j else 66
			line(-d,y,d,y,MILK,2.)
			if j:tx(-d-14,y,str(j*10),19,MILK,MONO,2)
		draw_set_transform(Vector2.ZERO)
		route([xy(123,230),xy(182,230),xy(206,251),xy(240,230),xy(274,251),xy(298,230),xy(357,230)],ORANGE,5.)
		for j in [-1,1]:
			rect(240+j*182-51,210,102,42,INK)
			tx(240+j*182,230,"%d"%(speed_val() if j<0 else alt_val()),27,LIME,MONO,1)
		rect(0,417,480,63,INK)
		tx(23,449,"G %+.1f   V/S %+.1f    M %.2f"%[f.g_load,f.v_speed,f.mach],21,CYAN,MONO)
	elif channel==3:
		for i in 2:
			for j in 2:
				var at=xy(134+210*j,142+157*i)
				var pct=clampf(f.rpm if not i else f.engine_temp/1000.,0.,1.)
				var val=pct*(100. if not i else 1000.)
				cir(at,66,STEEL,11.,2.36,7.073)
				cir(at,66,ORANGE if pct>.948 else CYAN,8.,2.36,2.36+pct*4.712)
				tx(at.x,at.y-9,"%03d"%int(val),31,MILK,MONO,1)
				tx(at.x,at.y+26,("ОБ/М" if not i else "Т ГАЗ") if ru else ("RPM" if not i else "EGT"),18,ICE,MONO,1)
		tx(23,387,"ТОПЛ" if ru else "FUEL",21,CYAN,MONO)
		bar(97,380,224,14,f.fuel/f.tank,CYAN)
		tx(458,388,"%d KG"%int(f.fuel),19,MILK,MONO,2)
		var labels=["Р-74М2","Р-77М","Х-69" if g.jet.cruise_load else "КАБ-500С"] if ru else ["9X","120C","GBU"]
		for i in 3:tx(21+i*146,444,labels[i]+" ×%d"%g.jet.count_type(i),20 if ru else 22,ORANGE,MONO)
	else:terrain()
	rect(0,0,480,44,INK)
	tx(18,23,RUSSIAN[channel] if ru else NAMES[channel],22,CYAN,MONO)
	var stat=["HDG "+lead(f.heading),"%02d KM"%(ops.range_m/1000.),"HDG "+lead(f.heading),"A/B" if f.afterburner else "SUPER" if f.dry_cruise else "DRY","ALERT" if ops.threat_index>=0 else "CLEAR"][channel]
	tx(463,23,stat,22,MILK,MONO,2)
	rect(1,1,478,478,STEEL,3.)

func terrain():
	var m=Vector2(137,168)
	var r=96.
	var danger=ops.threat_index>=0
	for k in [1,2]:cir(m,r*k/2.,STEEL,1.51)
	for k in 36:
		var v=Vector2.UP.rotated(k*TAU/36.)
		ln(m+v*r*(.834 if k%3==0 else .943),m+v*r,ac(ICE,.71))
	for k in range(4):
		var p=m+Vector2.UP.rotated(k*PI*.5)*(r+15.)
		tx(p.x,p.y,["12","3","6","9"][k],16,GRAY,MONO,1)
	jet_symbol(m,0.,12,CYAN)
	for q in ops.threats:
		if not q.fooled:
			var angle=f.nav_angle(q.p)
			var v=Vector2.UP.rotated(angle)
			var p=m+v*r*clampf(q.eta/6.47,.33,.83)
			arrow(p,angle+PI,8.,CORAL)
			cir(m,r+3.,CORAL,3.22,angle-PI*.5-.212,angle-PI*.5+.212)
	for j in range(4):
		var label=["INBOUND","TIME","TURN","FLARE"][j]
		var val=["%02d"%ops.threats.filter(func(q):return not q.fooled).size(),"%.1f S"%ops.incoming_time if danger else "---","%+.1f"%rad_to_deg(f.course_rate),"%02d"%ops.flare_count][j]
		tx(277,85+48*j,label,16,GRAY,MONO)
		tx(458,85+48*j,val,20,CORAL if j<2 and danger else CYAN,MONO,2)
	bar(278,256,173,6.,1.-ops.flare_cd/1.71,ORANGE if ops.flare_cd>0. else CYAN)
	line(17,292,463,292,STEEL,2.)
	tx(20,316,"AGL %d M"%roundi(maxf(0.,f.clearance)),18,ORANGE if f.near_ground else CYAN,MONO)
	tx(457,316,"%.1f KM"%(f.profile_stride*.024),17,GRAY,MONO,2)
	if f.profile.size()<2:return
	var ceiling=maxf(maxf(Array(f.profile).max(),f.asl)*1.21,360.)
	var floor0=maxf(minf(Array(f.profile).min(),f.asl)-500.,0.)
	var h=maxf(ceiling-floor0,330.)
	var ridge=[]
	var warning0=CORAL if f.near_ground else ORANGE
	for i in f.profile.size():
		var px=26.+i*428./24.
		var py=451.-(f.profile[i]-floor0)*108./h
		ridge.append(xy(px,py))
		if i:
			var tint=Color(.375,.145,.047) if f.near_ground else Color(.163,.281,.245)
			shape([ridge[i-1],ridge[i],xy(px,460),xy(ridge[i-1].x,460)],tint)
	route(ridge,warning0 if f.near_ground else LIME,1.691)
	var start=xy(26.,451.-(f.asl-floor0)*108./h)
	var end=xy(454.,451.-(f.asl-floor0+f.v_speed*f.profile_stride*24./maxf(30.,f.speed))*108./h)
	end.y=clampf(end.y,335.,459.)
	for i in range(12):ln(start.lerp(end,i/12.),start.lerp(end,(i+.69)/12.),CYAN,1.61)
	arrow(start,PI*.5,9.,MILK)
