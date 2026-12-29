"""Procedural UV sheets for the F-22A. Own patterns and stencil artwork."""
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from pathlib import Path
from scipy.ndimage import map_coordinates, gaussian_filter
import numpy as np
import math,os
R=Path('studio/maps')
R.mkdir(exist_ok=True)
rng=np.random.default_rng(33117)
size=3072
def noise(h,w,ny,nx):
 arr=rng.standard_normal((ny,nx),dtype=np.float32)
 return np.asarray(Image.fromarray(arr).resize((w,h),Image.Resampling.BICUBIC),dtype='f')
def stain(h,w):
 v=2.7*noise(h,w,15,12)
 for k,r in ((64,2.4),(128,2.2),(256,2.),(615,1.6),(1240,1.6),(2000,2.3)):
  v+=noise(h,w,k,k)*r
 v+=rng.normal(0.,3.7,(h,w)).astype('f')
 v+=1.55*noise(h,w,157,1000)
 return v
edge=(167,176,181); ink=(53,62,72); faint=(103,113,124); chalk=(176,182,186); mid=(125,135,146)
def cloth(h,w,c):
 v=stain(h,w)
 return Image.fromarray(np.clip(np.array(c,np.float32)[None,None,:]+v[:,:,None],0,255).astype('uint8'))
def typeface(h,style='bold'):
 name={'bold':'DejaVuSansCondensed-Bold','thin':'DejaVuSansCondensed','number':'DejaVuSansMono-Bold','italic':'DejaVuSans-BoldOblique'}[style]
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',h)
def stamp(im,p,txt,h,col,degree=0,style='bold',stretch=1.):
 f=typeface(h,style);box=f.getbbox(txt);shell=Image.new('RGBA',(box[2]-box[0]+10,box[3]-box[1]+10))
 ImageDraw.Draw(shell).text((5-box[0],5-box[1]),txt,font=f,fill=col)
 shell=shell.resize((max(1,int(shell.width*stretch)),shell.height),Image.Resampling.LANCZOS)
 if degree:shell=shell.rotate(degree,resample=Image.Resampling.BICUBIC,expand=True)
 im.paste(shell,(int(p[0]-shell.width*.5),int(p[1]-shell.height*.5)),shell)
def star(im,p,r,ang,colors):
 a,b=colors
 s=Image.new('RGBA',(6*r,3*r));d=ImageDraw.Draw(s)
 def pill(x,y,rx,ry,c):d.rectangle((x-rx,y-ry,x+rx,y+ry),fill=c)
 x=3*r;y=1.5*r
 pill(x,y,r*2.12,r*.34,a)
 pill(x,y,r*2.025,r*.26,b);pill(x,y,r*2.025,r*.083,a)
 d.ellipse((x-r,y-r,x+r,y+r),fill=a)
 poly=[]
 for i in range(10):
  t=math.pi*i/5
  l=(.936 if i%2==0 else .358)*r
  poly.append((x+math.sin(t)*l,y-math.cos(t)*l))
 d.polygon(poly,fill=b)
 s=s.rotate(ang,expand=True,resample=Image.Resampling.BICUBIC)
 im.paste(s,(int(p[0]-s.width/2),int(p[1]-s.height/2)),s)
def top_sheet():
 h=w=size;fac=w/14.4;fa=h/19.8
 def xy(x,a):return (int(w/2+fac*x),int((a+.45)*fa))
 mask=Image.new('L',(w,h),0);draw=ImageDraw.Draw(mask)
 # Dark grey disruptive pattern; softened boundaries across the rolled edges
 isl=[[(.12,5.7),(.59,6.01),(.89,6.51),(1.7,7.66),(1.42,8.33),(1.88,9.5),(1.85,10.65),(2.12,11.07),(1.56,11.77),(1.82,12.16),(1.9,13.15),(1.32,14.26),(.54,14.28),(.29,13.52),(-.15,14.36),(-1.12,14.15),(-1.6,13.44),(-1.4,12.92),(-1.75,12.02),(-1.61,11.2),(-2,10.47),(-1.76,9.88),(-1.82,9.31),(-1.57,8.73),(-1.7,8.43),(-1.4,7.96),(-.91,7.11),(-.64,6.34)],
 [(2.31,9.58),(2.96,9.85),(3.34,10.55),(4.55,11.37),(4.86,11.99),(5.13,11.95),(5.61,12.31),(6.23,12.67),(6.34,13.45),(5.75,13.57),(5.34,13.76),(4.81,13.61),(4.16,14.22),(3.34,14.48),(2.65,14.38),(2.29,13.87),(2.53,12.76),(2.06,12.2),(2.37,11.72),(2.21,10.61)],
 [(1.82,16.23),(2.72,16.34),(2.92,16.02),(3.47,16.81),(4.11,17.43),(4.04,18.17),(2.92,18.54),(2.53,18.28),(2.47,17.96),(1.87,17.44),(1.72,16.73)]]
 for k,data in enumerate(isl):
  for s in ([1] if k==0 else [-1,1]):
   pts=[xy(x*s,y) for x,y in data];draw.polygon(pts,fill=218 if k==0 else 233)
 mask=np.asarray(mask.filter(ImageFilter.GaussianBlur(24)),np.float32)/255.
 y,x=np.indices((h,w),dtype='f')
 m=map_coordinates(mask,[y+noise(h,w,65,44)*6+noise(h,w,30,22)*14,x+noise(h,w,60,45)*7+noise(h,w,29,22)*14],order=1,mode='nearest')
 # accessible game texture sheet
 value=stain(h,w)+noise(h,w,11,8)*2.
 pix=np.array([158,167,175],np.float32)[None,None,:]+value[:,:,None]-m[:,:,None]*np.array([51,49,47],np.float32)[None,None,:]
 im=Image.fromarray(np.clip(pix,0,255).astype('uint8'));d=ImageDraw.Draw(im)
 def seam(points,c=ink,width=1):
  d.line([xy(*p) for p in points],fill=c,width=width,joint='curve')
 for side in [-1,1]:
  def line(pp,c=faint,w=1):seam([(side*x,a) for x,a in pp],c,w)
  def hatch(x,a,s,b,cut=.15):
   pts=[(x-s*.5+cut,a-b/2),(x+s*.5-cut,a-b*.5),(x+s/2,a-b*.5+cut),(x+s/2,a+b*.5-cut),(x+s*.5-cut,a+b*.5),(x-s*.5+cut,a+b*.5),(x-s/2,a+b*.5-cut),(x-s/2,a-b*.5+cut)]
   line(pts+[pts[0]],(76,85,96),1)
   for xx,aa in pts[::2]:
    p=xy(xx*side,aa);d.ellipse((p[0]-1,p[1]-1,p[0]+1,p[1]+1),fill=ink)
  # low-contrast tape and service stencils
  for xx,aa,ww,bb in [(1.31,7.28,.26,.47),(.41,8.04,.39,.24),(1.27,8.28,.55,.69),(.45,11.74,.56,.45),(1.45,10.77,.43,.42),(.2,9.31,.27,.31),(1.1,12.25,.29,.57),(2.32,10.54,.22,.51),(2.82,11.58,.44,.31),(3.67,12.52,.18,.23),(5.12,12.77,.26,.24),(3.14,13.68,.27,.44),(3.04,17.3,.43,.29)]:hatch(xx,aa,ww,bb,min(ww,bb)/4)
  line([(.18,7.54),(.32,7.47),(.69,7.47),(1.16,7.92),(1.6,7.92),(1.95,8.23)],(87,96,108))
  line([(.15,11.31),(.53,11.31),(.62,11.43),(1.56,11.43),(1.72,11.19)],(74,82,93))
  line([(1.57,11.35),(1.55,12.71),(1.22,13.04),(.96,13.04),(.66,12.76),(.33,12.76),(.18,12.56)],(85,98,108))
  line([(2.2,12.03),(2.73,11.53),(2.75,10.27)],(77,86,95))
  line([(3.3,12.95),(3.3,11.8),(3.79,11.35),(3.77,10.49)],(77,86,95))
  line([(4.15,11.28),(4.17,11.63),(4.57,12.06),(4.58,12.95)],(86,97,105))
  line([(2.1,13.68),(2.69,13.3),(3.28,13.3),(3.69,13.01),(5.66,13.01),(6.12,12.81)],(78,88,98))
  line([(2.3,16.55),(2.38,17.16),(2.96,17.61),(3.09,18.33)],(76,84,95))
  for xx,aa in [(1.36,8.71),(1.28,10.43),(1.91,9.86),(.44,12.18),(1.12,12.68),(5.02,13.55),(2.83,12.38),(3.03,16.88),(1.23,6.35)]:
   stamp(im,xy(xx*side,aa),'NO STEP',12,(76,82,88),degree=90*side,stretch=.79)
  for xx,aa,desc in [(1.29,8.25,'LIFT'),(1.51,10.76,'FUEL'),(.69,9.2,'DANGER'),(.69,9.33,'INTAKE'),(3.15,13.66,'LOCK')]:
   stamp(im,xy(xx*side,aa),desc,9,(191,191,175),90*side,stretch=.69)
  for i in range(7):
   x=.24+i*.112
   line([(x,13.08),(x+.08,13.14),(x+.08,13.81)],(110,120,127))
  for i in range(12):
   p=xy(side*(.33+.087*i),11.46);d.line([p,(p[0]+1,p[1]+1)],fill=ink)
  for i in range(3):
   p=xy(side*.865,12.8+i*.115);d.line([p,(p[0],p[1]+6)],fill=(169,169,158),width=3)
  stamp(im,xy(side*1.33,5.71),'CAUTION',12,(64,69,73),90*side,stretch=.75)
  stamp(im,xy(side*1.23,5.71),'INTAKE',8,(64,69,73),90*side,stretch=.79)
  for xx,aa in [(2.78,10.69),(3.13,11.05),(4.88,12.55)]:
   stamp(im,xy(side*xx,aa),'✚',11,(141,153,162),45)
 star(im,xy(-4.97,12.71),62,-90,((173,181,187),(79,87,95)))
 im.save(R/'Strata.png',compress_level=3)
def fin_sheet():
 w,h=1536,1024
 im=cloth(h,w,(151,161,172));d=ImageDraw.Draw(im)
 def at(a,z):return (int((a-10.5)*w/6.),int((3.4-z)*h/3.8))
 mask=Image.new('L',(w,h),0);draw=ImageDraw.Draw(mask);draw.polygon([at(x,y) for x,y in [(11.44,.37),(12.83,2.22),(13.65,2.83),(14.47,2.84),(14.65,2.42),(14.48,2.19),(14.84,1.53),(14.62,1.06),(15.29,.23),(13.32,.37),(12.74,.76)]],fill=218)
 im=Image.composite(cloth(h,w,(109,119,130)),im,mask.filter(ImageFilter.GaussianBlur(21)))
 d=ImageDraw.Draw(im)
 def line(pts,c=(85,91,101),th=2):d.line([at(*p) for p in pts],fill=c,width=th)
 d.rectangle([at(12.18,2.942),at(15.84,2.682)],fill='#3a434b')
 for x,z,txt,hf,sty,col in [(13.57,1.82,'FF',225,'bold',(42,47,56)),(13.84,1.025,'112',135,'bold',(42,47,56)),(13.055,1.135,'AF',62,'bold',(42,47,56)),(13.055,.94,'06',62,'bold',(42,47,56)),(13.64,2.82,'LANGLEY',41,'bold',(190,192,190))]:
  stamp(im,at(x,z),txt,hf,col,0,sty,.865)
 for pts in [[(12.1,1.44),(12.35,1.19),(12.71,1.19),(12.93,1.39)],[(12.01,.54),(12.58,1.08),(12.7,1.08),(13.1,.69),(14.45,.69),(14.63,.89)],[(13.28,2.28),(13.55,2.6),(14.28,2.6),(14.54,2.31)],[(14.71,.52),(14.96,.68),(15.23,.68)]]:line(pts,(85,94,101),2)
 for i in range(8):line([(14.9+i*.031,.34),(14.93+i*.031,.44)],(163,160,136),3)
 d.polygon([at(x,y) for x,y in [(12.44,.62),(12.62,.6),(12.61,.42),(12.53,.36),(12.44,.49)]],fill=(69,80,93))
 stamp(im,at(12.53,.5),'1',34,edge)
 im.save(R/'Tail.png')
def instrument():
 w=h=1024;im=Image.new('RGB',(w,h),(7,20,24));d=ImageDraw.Draw(im)
 lime=(112,232,165);sand=(240,187,98);aqua=(98,199,219)
 for t in range(4):
  x=256+(t%2)*512;y=256+(t//2)*512
  for i in range(4):
   d.rectangle((x-246+i,y-246+i,x+246-i,y+246-i),outline=(40,81,80))
  if t==0 or t==1:
   for r in [50,100,150,200]:d.ellipse((x-r,y-r,x+r,y+r),outline=(64,125,105),width=2)
   for i in range(72):
    k=2*math.pi*i/72
    z=18 if i%6==0 else 8
    d.line([(x+math.sin(k)*r1,y+math.cos(k)*r1) for r1 in (208,208-z)],fill=lime,width=2)
   for i in range(6):
    a,b=(x+rng.integers(-120,120),y+rng.integers(-140,140));d.polygon([(a,b-10),(a-7,b+6),(a+7,b+6)],fill=sand if i%2 else aqua)
   d.line([(x-10,y+23),(x,y-13),(x+10,y+23),(x,y+15),(x-10,y+23)],fill=lime,width=3)
   line='NAV' if not t else 'SCOPE'
  elif t==2:
   for n in range(12):
    w1=100 if not n%2 else 52
    d.line([x-w1,y+(n-6)*31,x+w1,y+(n-6)*31],fill=lime,width=2)
   for s in (-1,1):d.rectangle([x+s*174-24,y-178,x+s*174+24,y+178],outline=lime,width=2)
   d.line((x-184,y,x+184,y),fill=aqua,width=4);line='ADI'
  else:
   for k in range(4):
    for j in [-1,1]:
     a=x+j*98;b=y-132+k*96
     d.arc([a-40,b-40,a+40,b+40],140,395,aqua,width=4)
     stamp(im,(a,b),['84','720','97','05'][k],28,lime)
   line='ENG'
  stamp(im,(x,y-225),line,24,lime,style='number')
  stamp(im,(x,y+224),'RNG 20     AUTO     STBY      1/2',19,aqua,style='number')
 im.save(R/'MFD.png')
top_sheet()
fin_sheet()
instrument()
