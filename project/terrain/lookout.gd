extends RefCounted
## Location scout. Reuses the flight map, traffic, time and weather without spawning targets.
const KEYS=["해온 도심","해협 대교","북항 부두","해온 공항","설령 산맥","군도 해안","훈련 섬","해안 지구"]
const IDS=["DOWNTOWN","CHANNEL BRIDGE","NORTH PORT","AIRFIELD 36","SEOLRYEONG","ARCHIPELAGO","RANGE ISLAND","WATERFRONT"]
const EYES=[
	Vector3(-5107,446,453),Vector3(-7596,357,2708),Vector3(-5826,239,-4181),
	Vector3(-8640,713,8922),Vector3(8321,2577,2565),Vector3(-12248,1211,2517),
	Vector3(-16633,153,-1544),Vector3(-3816,227,-2241)]
const AT=[
	Vector3(-2715,221,-1710),Vector3(-4166,109,3939),Vector3(-4834,34,-5156),
	Vector3(-7570,120,6466),Vector3(11353,1569,-2253),Vector3(-4630,709,-5325),
	Vector3(-16373,57,-1874),Vector3(-1167,110,-2896)]
var index:=0
var cam:Camera3D
var region
var velocity:=Vector3.ZERO
var drag:=false
var orbit:=false
var speed:=0.
var bearing:=0.
var angle:=0.
var dist:=100.
var origin=Vector3.ZERO

func init(camera,world):
	cam=camera
	cam.near=.59
	cam.far=54000.
	region=world
	jump(0)

func jump(n:int):
	index=posmod(n,KEYS.size())
	velocity=Vector3.ZERO
	cam.position=EYES[index]
	cam.look_at(AT[index])
	cam.fov=48.
	origin=AT[index]
	dist=cam.position.distance_to(origin)
	angle=cam.rotation.x
	orbit=false
	refresh(.0,true)

func aim(motion:Vector2):
	orbit=false
	var factor=cam.fov*.0000672
	cam.rotation=Vector3(clampf(cam.rotation.x-motion.y*factor,-1.536,1.536),cam.rotation.y-motion.x*factor,0.)

func change_fov(step:int):
	cam.fov=clampf(cam.fov*pow(1.116,step),17.,85.)

func toggle():
	orbit=not orbit
	if orbit:
		dist=clampf(cam.position.distance_to(AT[index]),200.,5400.)
		origin=cam.position-cam.basis.z*dist
		angle=cam.rotation.x
		velocity=Vector3.ZERO

func refresh(delta:float,force:=false):
	var p=cam.position
	p.x=clampf(p.x,-32170.,32170.)
	p.z=clampf(p.z,-32170.,32170.)
	var surface=maxf(region.floor_at(p),region.scenery.obstruction(p.x,p.z))
	p.y=clampf(p.y,surface+4.5,12800.)
	cam.position=p
	speed=velocity.length()
	bearing=fposmod(-rad_to_deg(cam.rotation.y),360.)
	region.update_lod(p,force)
	if delta>0.:region.scenery.step(delta)

func step(delta:float,axis:Vector3,fast:bool):
	if axis.length_squared()>.001:orbit=false
	var velocity_goal=(cam.basis.x*axis.x+Vector3.UP*axis.y+cam.basis.z*axis.z).limit_length(1.)
	velocity=velocity.lerp(velocity_goal*(789. if fast else 164.),1.-exp(-delta*6.1))
	if orbit:
		cam.rotation=Vector3(angle,cam.rotation.y+delta*.067,.0)
		cam.position=origin+cam.basis.z*dist
	else:cam.position+=velocity*delta
	refresh(delta)
