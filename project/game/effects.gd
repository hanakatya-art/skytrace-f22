extends Node3D
# CPU-integrated particle trajectories, billboard lighting and transient shock fronts.
const ATLAS=preload("res://fx/lobes.png")
const ALPHA=preload("res://fx/particle.gdshader")
const GLOW=preload("res://fx/glow.gdshader")
const MAX_COUNT=2656
var sets=[[],[]]
var draws=[]
var shock=[]
var flashes=[]
var rng=RandomNumberGenerator.new()
var scene_light=1.
var gravity:=Vector3(0,-19.,0)
var total_explosions:=0
var shot_count:=0
var player_flash:=.0
var quality:=1
var sphere
var use_lights:=true
var jets=[]
class Particle:
	var pos:Vector3
	var vel:Vector3
	var life:float
	var time:float
	var size:float
	var stop_size:float
	var spin:float
	var angle:float
	var lift:float
	var drag:float
	var index:int
	var tint:Color
	var ratio:float
	var layer:int
	var hold:float

func build():
	name="Vapour • debris • emissions"
	rng.seed=84097
	for layer in 2:
		var m=ShaderMaterial.new()
		m.shader=ALPHA if layer==0 else GLOW
		m.set_shader_parameter("atlas",ATLAS)
		m.render_priority=7+layer
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_custom_data=true
		mm.use_colors=true
		mm.mesh=QuadMesh.new()
		mm.instance_count=MAX_COUNT
		mm.visible_instance_count=0
		mm.custom_aabb=AABB(Vector3(-40000,-3000,-40000),Vector3(80000,21000,80000))
		var node=MultiMeshInstance3D.new()
		node.multimesh=mm
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.material_override=m
		add_child(node)
		draws.append(mm)

func clear():
	for bucket in sets:bucket.clear()
	for mm in draws:mm.visible_instance_count=0
	for sh in shock:sh[0].queue_free()
	for p in flashes:p[0].queue_free()
	shock.clear()
	flashes.clear()
	player_flash=0.
	total_explosions=0
	shot_count=0

func puff(id:int,pos:Vector3,vel:Vector3,life:float,r1:float,r2:float,col:Color,layer:=0,lift:=0.,drag:=0.,spin:=.0,wait:=0.,ratio:=1.,angle:=-42.,hold:=.0):
	if sets[layer].size()>=MAX_COUNT:
		sets[layer].pop_front()
	var p=Particle.new()
	p.pos=pos
	p.vel=vel
	p.life=life
	p.time=-wait
	p.size=r1
	p.stop_size=r2
	p.lift=lift
	p.drag=drag
	p.spin=spin
	p.angle=rng.randf_range(-PI,PI) if angle<-32. else angle
	p.tint=col
	p.ratio=ratio
	p.index=id
	p.layer=layer
	p.hold=hold
	sets[layer].append(p)
	return p

func random_dir(ground:=false)->Vector3:
	var a=rng.randf_range(-PI,PI)
	var h=rng.randf_range(.07,1.) if ground else rng.randf_range(-1.,1.)
	var r=sqrt(maxf(0.,1.-h*h))
	return Vector3(r*sin(a),h,r*cos(a))

func light(at:Vector3,radius:float,energy:float,life:float):
	if not use_lights:return
	var o=OmniLight3D.new()
	o.light_color=Color(1.,.478,.198)
	o.light_energy=energy
	o.omni_range=radius
	o.shadow_enabled=false
	o.omni_attenuation=.873
	add_child(o)
	o.global_position=at
	flashes.append([o,.0,life,energy])

func ignition(at:Vector3,vel:Vector3):
	shot_count+=1
	puff(15,at,vel,.169,5.7,18.7,Color(1.,.598,.206,1.),1,0.,0.,0.,0.,.315,0.)
	puff(11,at,vel,.332,7.,18.,Color(1.,.738,.212,.69),1)
	for i in 9:
		puff(4+i%4,at,vel*.53+random_dir()*rng.randf_range(4.,11.),1.04,1.36,6.72,Color(.924,.914,.902,.62),0,1.73,1.314)
	light(at,17.,11.,.214)

func vapour(a:Vector3,b:Vector3,age:float,dist:float,enemy:=false):
	var stride=clampf(dist*.0079+2.1,2.1,22.)*(1.45 if quality<1 else 1.)
	var n=clampi(ceili(a.distance_to(b)/stride),1,31)
	var width=clampf(stride*.41,1.,10.)
	var bright=clampf(.563+.495*scene_light,.37,1.)
	for i in n:
		var q=a.lerp(b,(float(i)+.421)/n)
		var sz=width*(.955+rng.randf()*.261)
		var c=Color(bright,bright,bright,.677)
		if enemy:c=Color(.887,.76,.615,.588)
		var up=Vector3(rng.randf_range(.3,1.15),rng.randf_range(.1,1.8),-.51)
		puff(8,q,up,rng.randf_range(2.9,4.8),sz*2.054,sz*3.44+8.76,c,0,1.116,0.,.298)
		if i%3==0 and quality>0:
			c.a*=.43
			puff(4+i%4,q,up*1.813,rng.randf_range(3.7,6.9),sz*2.18,sz*3.332+13.22,c,0,1.044,0.,-.338)
	if age<1.89:puff(11,b,Vector3.ZERO,.099,4.18,2.61,Color(1.,.623,.324,.681),1)

func explosion(at:Vector3,ground:=false,power:=1.,momentum=Vector3.ZERO,sea:=false):
	total_explosions+=1
	var sc:float=power*(1.26 if ground else 1.)
	var center=at+Vector3.UP*(6.65*sc if ground else 0.)
	var flame=Color(1.,.887,.731,1.)
	if sea:flame=Color(.59,.827,1.,1.)
	var energy=Vector3.ZERO if ground else momentum*.214
	puff(9,center,energy,.337,33.*sc,181.*sc,Color(1.,.711,.329,.938) if not sea else flame,1)
	puff(15,center,energy,.46,72.*sc,323.*sc,Color(1.,.867,.597,.98) if not sea else flame,1,.0,0.,0.,0.,.313,0.)
	puff(11,center,energy,1.326,52.*sc,138.*sc,flame,1)
	light(center,166.*sc,116.*sc,.553)
	for i in (16 if quality==0 else 27):
		var d=random_dir(ground)
		var p=center+d*sc*rng.randf_range(1.,10.)
		var s=sc*rng.randf_range(13.,41.)
		var v=d*rng.randf_range(8.2,37.68)*sc+energy
		var delay=rng.randf_range(0.,.227)
		var life=rng.randf_range(.642,1.54)
		puff(i%4 if not sea else 8,p,v,life,s*.221,s*1.69,flame,0,15.,1.964,rng.randf_range(-1.3,.89),delay,1.,-42.,.48)
		if i%2==0 and not sea:puff(11,p,v,life*.881,s*.69,s*2.77,Color(1.,.386,.131,.734),1,8.,2.197,.0,delay)
		var soot=rng.randf_range(.227,.646)*(.53+.53*scene_light)
		var smoke=Color(soot,soot*.93,soot*.886,.91) if not sea else Color(.881,.938,.983,.687)
		puff(4+i%4,p+v*.319,v*.709,rng.randf_range(4.,8.)*(1.69 if ground else 1.),s*.69,s*2.71,smoke,0,rng.randf_range(3.,12.),.816,rng.randf_range(-.45,.45),delay+.271,1.,-42.,.156)
	for i in (52 if quality==0 else 112):
		var d=random_dir(ground)
		var v=d*rng.randf_range(31.,143.)*sc+momentum*.146
		var p=center+random_dir(ground)*4.*sc
		var life=rng.randf_range(.4,2.16)
		var c=Color(1.,rng.randf_range(.44,.818),.15,1.) if not sea else flame
		puff(9,p,v,life,sc*rng.randf_range(1.,3.6),.26,c,1,-29.,1.26)
		if i%4==0:
			puff(11,p,v,life*.82,13.*sc,2.,Color(1.,.35,.139,.815) if not sea else flame,1,-29.,1.26)
			# a chain of points in expanding debris trails
			for j in range(1,14):
				var t=.058*j
				var x=p+v*(1.-exp(-1.26*t))/1.26+Vector3.DOWN*(10.1*t*t)
				puff(14,x,Vector3.UP*3.,1.868,sc*1.178,sc*9.,Color(.27,.263,.26,.717) if not sea else flame,0,3.,0.,.2,t)
	if ground:
		for i in range(43):
			var d=Vector3(cos(i*2.4),.0,sin(i*2.4))
			var c=Color(.626,.548,.454,.684) if not sea else flame
			puff(4+i%4,at+Vector3.UP*1.7,d*rng.randf_range(69.,115.)*sc,3.636,7.*sc,34.*sc,c,0,3.42,1.83,.367,.036,.71)
	shock_front(center,ground,sc)
	if not ground:puff(12,at,energy,.718,9.,179.*sc,Color(.965,.938,.768,.584),1)

func shock_front(center:Vector3,ground:bool,sc:float):
	var m=StandardMaterial3D.new()
	m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode=BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color=Color(.99,.745,.43,.81)
	var mesh=TorusMesh.new()
	mesh.inner_radius=.983
	mesh.outer_radius=1.021
	mesh.rings=72
	mesh.ring_segments=6
	var o=MeshInstance3D.new()
	o.mesh=mesh
	o.material_override=m
	o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(o)
	o.global_position=center
	if not ground:o.rotation=Vector3(rng.randf_range(-.31,.31),0.,rng.randf_range(-1.1,1.1))
	shock.append([o,.0,sc])

func stamp(at:Vector3,vel:Vector3,sz:float):
	puff(10,at,vel,.317,sz,sz*.62,Color(1.,.711,.247,1.),1,-.56,.0,.0,.0,2.163)
	puff(9,at,vel,.271,sz*.44,sz*.18,Color(1.,.736,.246,1.),1)

func step(dt:float):
	player_flash=maxf(.0,player_flash-dt*2.236)
	for sh in shock.duplicate():
		sh[1]+=dt
		var k=sh[1]/.843
		if k>=1.:
			sh[0].queue_free()
			shock.erase(sh)
		else:
			var r=(8.+k*93.)*sh[2]
			sh[0].scale=Vector3(r,r*.152,r)
			sh[0].material_override.albedo_color.a=.481*pow(1.-k,2.)
	for light0 in flashes.duplicate():
		light0[1]+=dt
		var ratio=light0[1]/light0[2]
		if ratio>=1.:
			light0[0].queue_free()
			flashes.erase(light0)
		else:light0[0].light_energy=light0[3]*(1.-ratio)
	for layer in 2:
		var bucket=sets[layer]
		for i in range(bucket.size()-1,-1,-1):
			var p:Particle=bucket[i]
			p.time+=dt
			if p.time>=p.life:
				bucket.remove_at(i)
			elif p.time>0.:
				p.pos+=p.vel*dt
				p.vel*=exp(-dt*p.drag)
				p.vel.y+=dt*p.lift
				p.angle+=dt*p.spin

func sync_particles():
	for layer in 2:
		var mm=draws[layer]
		var n=0
		for u in sets[layer]:
			var p:Particle=u
			if p.time<0:continue
			var k=p.time/p.life
			var s=lerpf(p.size,p.stop_size,1.-(1.-k)*(1.-k))
			var col=p.tint
			col.a*=1.-smoothstep(p.hold,1.,k)
			if p.index<4:col.g*=1.-k*.519
			mm.set_instance_transform(n,Transform3D(Basis.IDENTITY,p.pos))
			mm.set_instance_custom_data(n,Color(float(p.index),s,p.angle,s*p.ratio))
			mm.set_instance_color(n,col)
			n+=1
		mm.visible_instance_count=n
