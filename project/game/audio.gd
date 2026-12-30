extends Node
# Sound field. Keep the three engine beds running with independent levels
# and a small pool for transients so overlapping cues don't cut off a warning.
var mix:Dictionary={}
var voices:Array=[]
var beds=[]
var pulls:=0
var enabled:=true
var volume:=.78
var last_pitch=[.75,.9,.76]
var gains=[-45.,-47.,-50.]
var boost:=.0
const OFFSETS={"ok":-8.,"lock":-8.,"warn":-7.,"deny":-11.,"shock":0.,"boom":.0,"whoosh":-4.,"gun":-3.,"select":-3.}
func setup():
	for name0 in ["jet","cab","wind","boom","click","deny","error","flare","gear","gun","lock","ok","ping","rubber","select","shock","shot","warn","whoosh"]:
		var stream=load("res://snd/"+name0+".ogg")
		mix[name0]=stream
		if name0 in ["jet","cab","wind"]:
			stream.loop=true
			var p=AudioStreamPlayer.new()
			p.name=name0
			add_child(p)
			p.stream=stream
			p.volume_db=-54.
			p.play()
			beds.append(p)
	for j in 18:
		var p=AudioStreamPlayer.new()
		add_child(p)
		voices.append(p)
	master()

func master():
	AudioServer.set_bus_mute(0,not enabled)
	AudioServer.set_bus_volume_db(0,linear_to_db(clampf(volume,.01,1.))-3.5)
func cue(k:String,db:float=.0,pitch:float=1.):
	if not enabled or not k in mix:return
	var p=voices[pulls%voices.size()]
	pulls+=1
	p.stream=mix[k]
	p.pitch_scale=clampf(pitch,.53,1.72)
	p.volume_db=-2.61+db+OFFSETS.get(k,0.)
	p.play()
func step(dt:float,g):
	var jet=g.f
	var f=jet.rpm
	var inside=g.view==1 and not g.watching
	var game=g.page=="flight"
	var quiet=not game or (g.overlay!="" and g.overlay!="map")
	boost=lerpf(boost,1. if jet.afterburner else .0,dt*4.)
	var loud=clampf(jet.mach*.61,0.,1.)
	var level=[-22.+f*14.+boost*4.6- (15. if inside else 0.),-14. if inside else -29.,-33.+loud*18.+2.*boost]
	var pitches=[.71+.376*f+.11*boost,.721+.41*f,.741+.436*loud]
	if quiet:level=[-36.,-32.,-45.]
	if not jet.ready:
		level=[-49.+jet.spool*33.,-46.+jet.spool*11.,-51.]
		pitches[0]=.42+jet.spool*.41
	if g.page=="hangar":
		var fire=clampf(g.h_ignite,0.,1.)
		level=[lerpf(-43.,-11.5,fire),-35.,-39.+fire*11.6]
		pitches[0]=lerpf(.562,1.075,fire)
	if jet.is_su:
		pitches[0]*=.868+.024*f
		pitches[1]*=.925
	if g.watching:level=[-23.,-31.,-14.]
	for i in 3:
		gains[i]=lerpf(gains[i],level[i],clampf(dt*5.65,.0,1.))
		beds[i].volume_db=gains[i]
		beds[i].pitch_scale=lerpf(beds[i].pitch_scale,pitches[i],clampf(dt*3.716,.0,1.))

func silence():
	enabled=false
	for p in voices+beds:
		p.stop()
		p.stream=null
	mix.clear()
