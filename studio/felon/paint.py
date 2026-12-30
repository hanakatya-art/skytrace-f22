"""Generate original Su-57 UV sheets for SKYTRACE. Python, Pillow and NumPy."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, os, random
import numpy as np
OUT=Path(__file__).resolve().parents[1]/'maps'
rng=np.random.default_rng(57057);pr=random.Random(57)
def face(n,mono=False):
 return ImageFont.truetype(os.environ.get("SKY_FONT_MONO" if mono else "SKY_FONT","DejaVuSansMono-Bold.ttf" if mono else "DejaVuSans-Bold.ttf"),n)
def noise(size,octaves):
 w,h=size;z=np.zeros((h,w),'f')
 for step,gain in octaves:
  im=Image.fromarray(rng.normal(0,gain,(max(1,int(h/step)),max(1,int(w/step)))).astype('f'))
  z+=np.array(im.resize(size,Image.Resampling.BICUBIC))
 return z
def weather(im,level):
 z=noise(im.size,[(111,2.2),(33,1.7),(9,1.3),(2.6,.8),(1,1.25)])*level
 ar=np.asarray(im).astype('f')+z[:,:,None]
 return Image.fromarray(np.clip(ar,0,255).astype('uint8'))
def star(d,x,y,r,theta=0):
 for scale,color in [(1.,'#384b61'),(.97,'#eceae1'),(.877,'#214471'),(.814,'#faf7f2'),(.724,'#ad2337')]:
  pts=[]
  for i in range(10):
   a=theta+math.pi*i/5
   rad=scale*r*(.386 if i%2 else 1.)
   pts.append((x+rad*math.sin(a),y-rad*math.cos(a)))
  d.polygon(pts,color)
def draw_plan():
 # Broad blue field with a broken digital edge along the spine and wing shoulders.
 W,H=2250,3120
 u=lambda x:int(W*(.5+x/15))
 v=lambda a:int(H*((a+.25)/20.8))
 xy=lambda x,y:(u(x),v(y))
 im=Image.new("RGB",(W,H),"#d1d6d6")
 d=ImageDraw.Draw(im,'RGBA')
 xs=[0,1.95,2.44,3.19,4.7,5.58,6.35,7.51,8.5,9.8,10.3,11.4,12.76,13.55,14.0,14.53,15.29,15.9,16.8,17.41,18.22,18.93,19.65,20.6]
 ws=[0,.01,.305,.542,.76,.84,.8,1.07,1.26,1.98,2.5,3.26,4.15,4.86,5.74,6.12,5.33,3.85,2.97,2.33,1.38,.595,.084,0]
 for j in range(132):
  ay=-.25+j*.165
  for sign in [-1,1]:
   edge=float(np.interp(ay,xs,ws))+.052*math.sin(.84*j+sign)+pr.uniform(-.113,.109)
   for i in range(0,47):
    x=i*.165
    # Interleaved islands and steps, painted in the same projection across moving surfaces.
    r=abs(x+.082)-edge
    if 8.01<ay<10.2 and x>1.61:r+=.27
    if 11.25<ay<13.9 and abs(ay-1.12*x-7.489)<.647:r+=.332
    if 13.5<ay<15.17 and x>4.8:r+=.188
    if 17<ay<18.4 and x>2.61:r-=.23
    shade=pr.random()
    tint="#506782"
    if r<-.59:
     tint='#506985' if shade<.92 else '#526b86'
    elif r<-.318:tint=pr.choices(['#506985','#5d7694','#96aaba'],[9,3,1])[0]
    elif r<-.145:tint=pr.choice(['#506985','#506985','#748da7','#8699b0'])
    elif r<.061:tint=pr.choice(['#576e89','#738aa4','#879bb3','#c9d1d7'])
    elif r<.32:tint=pr.choice(['#bbc8d4','#8199b3','#cfd6dc','#d6dad9'])
    elif r<.59:tint=pr.choice(['#b1bcc9','#cbd2d9','#d1d6d6','#d1d6d6','#d1d6d6'])
    else:continue
    d.rectangle((min(u(x*sign),u((x+.165)*sign)),v(ay),max(u(x*sign),u((x+.165)*sign)),v(ay+.165)),tint)
 # Faint panel footprints and nonrepeating service marks on painted skin.
 for side in [-1,1]:
  def rect(x,a,w,h,c):
   d.rectangle((min(u(side*x),u(side*(x+w))),v(a),max(u(side*x),u(side*(x+w))),v(a+h)),c)
  def trace(pts,cut=(19,40,58,89),sz=1):
   d.line([xy(x*side,a) for x,a in pts],fill=cut,width=sz)
  def access(x,a,w,h):
   cut=min(.06,w*.16,h*.16)
   pts=[(x+cut,a),(x+w-cut,a),(x+w,a+cut),(x+w,a+h-cut),(x+w-cut,a+h),(x+cut,a+h),(x,a+h-cut),(x,a+cut),(x+cut,a)]
   d.polygon([xy(side*xx,aa) for xx,aa in pts],(182,198,212,pr.randint(8,32)))
   trace(pts)
   for i in range(4):
    xx=x+.025+(w-.05)*(i%2);aa=a+.025+(h-.05)*(i//2)
    x0,y0=xy(xx*side,aa)
    d.ellipse((x0-1,y0-1,x0+1,y0+1),(27,39,55,102))
  for x,a,w,h in [(.12,6.37,.27,.59),(.13,7.11,.39,.58),(.099,7.9,.29,.59),(.085,9.65,.48,.681),(.127,10.4,.287,.446),(.072,11.161,.376,.283),(.163,12.26,.328,.65),(.086,14.002,.44,.61),(.074,15.19,.341,.28),(.15,16.14,.37,.451),(.146,17.481,.324,.649),(.815,8.33,.208,.404),(1.01,9.63,.25,.47),(1.23,9.66,.322,.344),(1.28,11.1,.56,.2),(1.061,11.38,.38,.36),(1.43,12.04,.338,.42),(1.483,12.716,.53,.47),(1.212,13.226,.67,.35),(1.11,13.84,.35,.281),(2.205,9.552,.318,.65),(2.232,11.415,.245,.294),(2.311,12.23,.244,.537),(2.121,13.766,.171,.381),(2.739,12.661,.412,.21),(3.437,12.91,.566,.241),(4.351,13.614,.43,.394),(5.095,14.272,.374,.2),(3.27,14.18,.393,.31),(3.55,15.33,.423,.181),(3.781,17.907,.355,.408),(2.998,17.631,.266,.492)]:
   access(x,a,w,h)
  for a in [7.95,9.54,10.13,10.99,12.045,13.17,14.291,15.73,16.4]:
   for i in range(30):
    x=.076+i*.078
    rect(x,a,.011,.009,(11,27,44,83))
  for x,a in [(.44,7.891),(.55,10.963),(1.01,12.331),(1.98,12.78),(2.61,13.934),(3.327,12.647),(4.288,14.95),(4.75,14.499),(6.2,15.676),(3.9,17.572),(3.562,18.837),(.38,18.83)]:
   for k in [-1,1]:trace([(x-.039,a-.042*k),(x+.039,a+.042*k)],(137,32,22,184),2)
   rect(x+.071,a-.02,.153,.006,(161,64,41,179))
   rect(x+.071,a+.006,.112,.006,(157,62,45,165))
  for x,a in [(.418,6.94),(.712,8.056),(.72,12.416),(1.312,11.883),(1.48,13.623),(2.312,10.26),(2.313,11.844),(2.791,13.718),(3.38,14.987),(4.253,13.337)]:
   rect(x,a,.137,.056,(17,27,43,160))
   for k in range(2):rect(x+.013,a+.012+.019*k,.084+k*.017,.008,(235,224,191,199))
  for xx,ay in [(2.38,14.837),(3.414,15.126),(4.86,15.316),(5.22,15.467),(1.691,13.818)]:
   for r in [.051,.044,.017]:
    x,y=xy(xx*side,ay)
    rr=r*150
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=(24,36,59,125),width=1)
  for i in range(340):
   xx=pr.uniform(.026,7.);a=pr.uniform(5.,17.9)
   rect(xx,a,pr.uniform(.006,.018),pr.uniform(.026,.39),(18,31,41,pr.randint(2,14)))
  star(d,u(side*5.866),v(14.913),.587*150,side*.105)
  # Small formation and no-step bands
  for x,a in [(3.8,14.06),(2.806,12.328),(1.82,11.638)]:
   for j in range(4):rect(x+j*.068,a,.044,.008,(213,211,173,155))
  trace([(.792,11.023),(.773,11.3),(.816,11.419),(.814,12.521),(.951,12.843),(.94,14.41)],(255,235,173,96))
 for y in [7.612,11.996,13.135,15.21,16.828]:
  d.line([xy(-.025,y),xy(0,y-.044),xy(.025,y)],fill=(154,42,38,181),width=2)
 weather(im,.93).save(OUT/'Boreal.png')
def tail():
 im=Image.new('RGB',(1224,660),'#d2d7d5')
 d=ImageDraw.Draw(im,'RGBA')
 for j in range(16):
  for i in range(31):
   q=(j*.166);a=13.8+i*.166
   edge=min((a-14.894)-q*.975,(17.918-a)-q*.344,1.978-q)+pr.uniform(-.229,.132)
   if edge>-.18:
    c='#4e6784' if edge>.273 else pr.choice(['#4e6784','#637e99','#8da1b4','#bac7cd'])
    x=40*i;y=624-40*j
    d.rectangle((x,y-40,x+40,y),c)
 for q in [1.913,.626,.293]:
  d.line([(xz,(2.6-q)*240) for xz in [10,1221]],fill=(33,46,57,72),width=1)
 star(d,(16.572-13.8)*240,(2.6-1.243)*240,90)
 for i in range(14):
  x,y=pr.randint(220,942),pr.randint(140,545)
  for j in [0,4,7]:d.line([(x,y+j),(x+pr.randint(8,26),y+j)],fill=(29,52,71,112))
 weather(im,.96).save(OUT/'Falcon.png')
def metal():
 # Wrapped, heat-stained panels. U runs around the nozzle, V runs aft.
 W,H=1440,900
 z=noise((W,H),[(55,4.4),(22,2.8),(4.5,1.64),(1,3.7)])
 a=np.linspace(0.,1.,H)
 knots=[0.,.072,.189,.326,.398,.447,.527,.617,.712,.741,.797,.919,.976,1.]
 cols=['817e78','a9a08c','8a807a','605c5e','817473','6c6359','8f7460','77787c','75634f','4c4749','685e57','454753','38393c','94999c']
 y=np.array([list(bytes.fromhex(c)) for c in cols])
 ar=np.stack([np.interp(a,knots,y[:,j]) for j in range(3)],axis=1)
 z+=rng.normal(0,3.7,(1,W))+rng.normal(0,1.3,(H,1))
 z+=np.sin(np.arange(W)[None,:]*math.tau/90)*8.8
 z+=np.repeat(rng.normal(0,4.4,(1,16)),90,axis=1)
 img=Image.fromarray(np.clip(ar[:,None,:]+z[:,:,None],0,255).astype('uint8'))
 d=ImageDraw.Draw(img,'RGBA')
 for i in range(16):
  x=i*90
  for r in [3,86]:
   d.line([(x+r,0),(x+r,620)],fill=(12,18,21,130),width=2)
   d.line([(x+r+2,0),(x+r+2,620)],fill=(222,224,208,104),width=2)
   for y in range(11,642,24):
    d.ellipse((x+r-1,y-1,x+r+2,y+2),fill=(29,23,26,167))
  for j in range(9):
   x0=x+12+j*8; d.line([(x0,671),(x0,889)],fill=(191,170,132,pr.randrange(30,90)),width=2)
  for j in range(13):
   y0=j*22+33
   d.rectangle((x+9,y0,x+81,y0+8),(24,19,24,32))
   d.line([(x+11,y0),(x+80,y0)],fill=(229,214,172,69),width=2)
 for j in [20,21,278,281,334,365,489,550,593,613,650,658,868]:
  d.line([(0,j),(W,j)],fill=(13,16,19,183),width=2)
  d.line([(0,j+3),(W,j+3)],fill=(209,212,211,132),width=1)
 img.save(OUT/'Lyulka.png')
def placard():
 im=Image.new('RGB',(1536,1024),'#23343b')
 d=ImageDraw.Draw(im,'RGBA')
 for i,t in enumerate(["ПУСК","СБРОС","ОБОРОНА","НАВ","БВБ","МЕНЮ","РЛС","ОЛС","ЛЕВ","ПРАВ","ЦЕЛЬ","АВТО","ШАССИ","СЕТЬ","ТОПЛ","ОБОРОТЫ","АВАРИЯ","ПОМЕХИ","КРЕН","ОГОНЬ","ЗАХВАТ","ТЯГА","КАНАЛ","РЕЖИМ","ОБОГРЕВ","СВЯЗЬ","ДАЛЬН","ВЫСОТА","МФИ","КУРС","ФОРСАЖ","ТРИМ"]):
  x=i%8*192;y=i//8*84
  d.rectangle((x,y,x+191,y+83),'#20343c')
  d.text((x+96,y+41),t,fill='#d0ecde',font=face(min(42,218//len(t)),True),anchor='mm')
 for i,t in enumerate(['Р-74М2','Р-77М','КАБ-500С','Х-69']):
  x=i*384
  d.rectangle((x,336,x+383,479),'#c3ccd0' if i<2 else '#76817f')
  d.text((x+192,389),t,fill='#27373a',font=face(56,True),anchor='mm')
  d.text((x+192,445),'УЧЕБНАЯ   057 / 0'+str(i+1),fill='#42565e' if i<2 else '#263438',font=face(22,True),anchor='mm')
 # Registration and tiny warning decals
 for i,(text,colr,fg) in enumerate([('057','#506985','#4c6380'),('ВКС РОССИИ','#586d89','#e2e6e4'),('КАТАПУЛЬТА','#cadddf','#9a2025'),('ОПАСНО','#aa2f32','#fbebd8')]):
  x=i%2*768;y=480+i//2*240
  d.rectangle((x,y,x+767,y+239),colr)
  d.text((x+384,y+112),text,fill=fg,font=face([232,90,92,132][i]),anchor='mm',stroke_width=8 if i==0 else 0,stroke_fill='#f4f5f4')
 im.save(OUT/'Bort.png')
if __name__=='__main__':
 OUT.mkdir(exist_ok=True)
 draw_plan();tail();metal();placard()
