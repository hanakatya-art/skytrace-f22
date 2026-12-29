from PIL import Image,ImageDraw
import random,math
rand=random.Random(508)
s=rand.uniform
im=Image.new('RGBA',(1024,1024))
for j in range(4):
 sheet=Image.new('RGBA',(768,768));d=ImageDraw.Draw(sheet)
 def draw(p,r,m):
  v=max(.08,min(1.,m))
  a=(int(247*v),int(246*v),int(231*v),255)
  x,y=p
  d.ellipse([x-r,y-r*.92,x+r,y+r*.88],fill=a)
 d.polygon([(359,760),(382,122),(401,122),(416,760)],'#6f6150')
 if j<2:
  for i in range(35):
   t=(i/35.)**.788
   y=48+t*589
   for u in [-1,1]:
    width=(61+259*t)*s(.563,1.121)
    xx=386+u*width
    yy=y+width*s(.068,.41)
    d.line((385,y,xx,yy),fill='#76695a',width=8)
    for k in range(13):
     f=rand.random();q=386+u*f*width;h=y+(yy-y)*f
     v=s(.352,.729)-.15*u
     for l in range(4):draw((q+s(-27,27),h+s(-27,16)),s(10,37)*(1.-f*.35),v+s(-.095,.189))
 else:
  bunch=[]
  for i in range(126):
   theta=s(0,math.tau);k=rand.random()**.476
   x=383+253*k*math.sin(theta);y=323+226*k*math.cos(theta)
   v=.36+.496*(1-y/691.)+.309*(1-x/678.)+s(-.173,.15)
   d.line((383,682,x,y),fill='#605c4a',width=7)
   bunch.append((x,y,v))
  for x,y,v in bunch:
   for k in range(28):draw((x+s(-68,64),y+s(-74,62)),s(15,41),v+s(-.226,.251))
   for k in range(60):draw((x+s(-85,65),y+s(-79,59)),s(3.,13),v+s(-.146,.274))
 sheet=sheet.resize((512,512),Image.Resampling.LANCZOS)
 im.paste(sheet,(512*(j%2),512*(j//2)))
im.save('project/terrain/canopies.png')
