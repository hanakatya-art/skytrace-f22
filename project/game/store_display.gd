extends Node3D
# The exhibit copies a complete live store. Inspection cannot change ammunition.
const PIVOTS=["DartL","FoxL","HammerL","CruiseL"]
const TYPES=["단거리 공대공 미사일","중거리 공대공 미사일","공대지 유도폭탄","공대지 순항미사일"]
const LETTERING=["Р-74М2","Р-77М","КАБ-500С","Х-69"]
var names=[]
var selection:=0
var open:=false
var amount:=0.
var specimen
var wings=[]
var su:=false
var rig
var initial_range:=5.6

func attach(aircraft,k:int):
	rig=aircraft
	su=aircraft.is_su
	names=aircraft.labels.duplicate()
	if su:
		names[2]=aircraft.RU_STORES[2]
		names.append(aircraft.RU_STRIKE[2])
	choose(k)

func choose(k:int):
	selection=posmod(k,names.size())
	if is_instance_valid(specimen):
		specimen.visible=false
		specimen.queue_free()
	wings.clear()
	specimen=rig.parts[PIVOTS[selection]].duplicate()
	specimen.visible=true
	specimen.transform=Transform3D.IDENTITY
	add_child(specimen)
	for part in specimen.find_children("*","MeshInstance3D",true,false):
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	if selection==3:
		wings=[specimen.get_node("GlideLL"),specimen.get_node("GlideLR")]
	amount=0.
	open=selection==3
	initial_range=([4.61,5.82,4.48,6.09] if su else [4.59,5.603,4.71])[selection]

func station()->String:
	if not su:return "측면 발사대" if selection==0 else "주 무장창"
	if selection==0:return "날개 뿌리 무장창"
	if selection==1:return "전방 무장창  ·  요격 시 후방 추가"
	return "후방 무장창"

func note()->String:
	if not su:return ["검은색 탐색기와 짧은 날개","유선형 기수와 십자형 날개","유도폭탄의 꼬리 키트"][selection]
	return ["광학 탐색기와 여러 쌍의 앞날개","길게 뻗은 기수와 판형 꼬리날개","둥근 동체와 십자형 조종면","각진 동체와 수납식 주날개"][selection]

func pose(dt:float):
	amount=move_toward(amount,1. if open else .0,dt*1.325)
	if wings.size()==2:
		var span=deg_to_rad(78.)*smoothstep(.0,1.,amount)
		wings[0].rotation.y=-span
		wings[1].rotation.y=span

func retire():
	visible=false
	rig=null
	if is_instance_valid(specimen):
		specimen.queue_free()
		specimen=null
	wings.clear()
