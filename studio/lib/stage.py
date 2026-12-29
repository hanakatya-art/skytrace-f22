def lighting():
 grp=collection('STUDIO   /   Render rig')
 world0=bpy.data.worlds.new('Studio skylight')
 scene.world=world0
 world0.use_nodes=True
 t=world0.node_tree.nodes.get('Background')
 t.inputs[0].default_value=(.36,.408,.524,1.)
 t.inputs[1].default_value=.75
 t.inputs[1].default_value=.49
 p=world0.node_tree.nodes.new("ShaderNodeLightPath");p.location=(-230,-400)
 n=world0.node_tree.nodes.new("ShaderNodeMixRGB");n.location=(-210,310)
 n.inputs[1].default_value=(.355,.39,.506,1.)
 n.inputs[2].default_value=(.056,.081,.131,1.)
 world0.node_tree.links.new(p.outputs[0],n.inputs[0]);world0.node_tree.links.new(n.outputs[0],t.inputs[0])
 def source(name,p,dims,power,color):
  l=bpy.data.lights.new(name,'AREA')
  l.energy=power;l.color=color;l.shape='RECTANGLE'
  l.size=dims[0];l.size_y=dims[1]
  o=bpy.data.objects.new(name,l);grp.objects.link(o)
  o.location=V(p);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 source("Key • long bank",(-7,6,14),(8.,11),2480,(.98,.938,.863))
 source("Cold edge",(9,-6,7),(4.,14.),2460,(.683,.803,1.))
 source("Peel",(-9,-11,5),(4,2),740,(1.,.83,.64))
 source("Front wash",(0,13,4.5),(8,2),770,(.82,.89,1.))
 source("Exhaust softbox",(0.,-16.,-1.1),(5.,3.5),518,(1.,.939,.875))
 source("Lower bounce",(2,1,-7),(9,8),1170,(.87,.914,1.))
 l=bpy.data.lights.new('Bounce • front office','POINT');l.energy=1.15;l.color=(.71,.877,1.);l.shadow_soft_size=.208
 o=bpy.data.objects.new('Bounce • front office',l);o.location=(0,5.211,.922);grp.objects.link(o)
 c=bpy.data.cameras.new('Raptor 70mm')
 c.lens=67;c.clip_end=250
 o=bpy.data.objects.new('Hero',c);grp.objects.link(o)
 scene.camera=o
 return o
def aim(o,eye,aim,lens=63,ortho=0):
 o.location=V(eye)
 o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.type='ORTHO' if ortho else 'PERSP'
 if ortho:o.data.ortho_scale=ortho
 o.data.lens=lens
cam=lighting()
def shoot(key,where,target=(0,0,.1),lens=64,ortho=0):
 aim(cam,where,target,lens,ortho)
 scene.render.filepath=str(ROOT/'qa'/(key+'.png'))
 bpy.ops.render.render(write_still=True)
